"""Global exchange at a return, with strain assigned to its charged Hamiltonian terms."""
import numpy as np

from .equilibrium_memory import parts
from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_waves import Waves
from .recirc_loop import T
from .sustain_history import ARMS


def charged(parent, x, d):
    """Quadratic field forms and matter including the current interaction. Analytic in x."""
    l, stress = parent.layer, parent.stress
    r, lam = l.r, l.r.a.lam
    u, y, p, v = r.unpack(x)
    rho, j, moment = l.sources(x)
    load, flow = stress.evaluate(x, d)
    # The strain derivative with respect to p includes magnetic stiffness and current.
    bp = d@(stress.b@p)
    current = j+(r.unpack(flow)[3]+bp)/lam
    grad = lam*rho/r.gauss+d@(stress.g@rho)
    longitudinal = .5*rho@grad
    transverse = v@(v+d@(stress.w@v))/lam
    force = r.omega2*p+bp
    magnetic = p@force/lam
    interaction = -2*p@current
    z = x.copy()
    z[2*r.size:] = 0.
    free_load = stress.evaluate(z, d)[0]-.5*((stress.g@rho)@rho)
    matter = 2*(u@r.base@u+y@r.base@y)+d@free_load
    energy = dict(matter=matter, interaction=interaction, longitudinal=longitudinal,
                  transverse=transverse, magnetic=magnetic)
    require(abs(sum(energy.values())-l.bare(x)-d@load) < 1.e-10, "charged Hamiltonian split")
    # Rigid field angular momentum from electric displacement and transverse flux.
    a = r.a
    dv = a.dv[:, r.scalar]@(rho/r.gauss)
    field = a.w@(4*a.y*(1-a.y)*dv*((a.p+a.y[:, None]*a.dp)@p))
    connection = -a.w@((a.v[:, r.scalar]@rho)*a.y*(a.p@p))
    rigid = dict(field=field, matter=a.n*(u@u+y@y)+connection)
    return energy, rigid, moment, (current, force, grad), load, flow


def read(parent, w, row):
    """Use the right limit for incoming rays, with all state variables at the saved cut."""
    l = parent.layer
    r, skin, m = l.r, l.skin, l.loop
    lam, eps = r.a.lam, row["model"]["eps"]
    state = np.asarray(row["state"])
    x = state[:l.size]
    left, right, memory, pos, v, d, vel, moment, delay, work = parts(l, state)
    rho, _, angular = src = l.sources(x)
    a, b = l.shifted(angular, left, right, v)
    shift = (a-b)/l.unit
    energies, rigid, _, (current, force, grad), load, flow = charged(parent, x, w.scale*d)
    dx = l.rate(x, src, shift)+flow
    _, _, p, canonical = r.unpack(x)
    dp = r.unpack(dx)[2]
    # Complex step through the same real polynomials, including the change in shape.
    h = 1.e-20j
    trial = x+h*dx
    varying, turning, change, *_ = charged(parent, trial, w.scale*(d+h*vel))
    rates = {key: value.imag/h.imag for key, value in varying.items()}
    torque = {key: value.imag/h.imag for key, value in turning.items()}
    dangular = change.imag/h.imag
    drho = l.sources(trial)[0].imag/h.imag
    cross = np.einsum("j,jkl->kl", shift, l.cross)
    power = dict(electric_to_magnetic=2*force@dp/lam, current_to_transverse=2*current@dp,
                 charge_to_longitudinal=grad@drho, angular_to_transverse=-rho@cross@dp,
                 angular_to_charged=-shift@dangular, strain_to_charged=w.scale*vel@load,
                 strain_to_magnetic=w.scale*vel@((parent.stress.b@p)@p)/lam,
                 strain_to_transverse=w.scale*vel@((parent.stress.w@canonical)@canonical)/lam,
                 strain_to_longitudinal=.5*w.scale*vel@((parent.stress.g@rho)@rho))
    p_ang, p_str = power["angular_to_charged"], power["strain_to_charged"]
    p_mag = power["electric_to_magnetic"]
    power.update(angular_to_matter=p_ang-power["angular_to_transverse"],
                 strain_to_matter=p_str-sum(power["strain_to_"+k] for k in
                                             ("transverse", "longitudinal", "magnetic")))
    # The two contacts and their sky rates are the original return equations.
    lag = np.asarray(row["trace"][0])
    incident = lag[:l.n]-memory
    wave = lag[l.n:l.n+w.n]-delay
    gap = incident-skin.u@v
    shear = w.split*(wave+w.k@d)
    jump = 2*eps/T*(m.q@gap)
    sjump = 2*eps/T*(w.q@shear)
    dl = -m.rot@(left+m.bulk@m.k@a)-jump
    dr = -m.rot@(right+m.bulk@m.k@b)
    dv = -skin.k2*pos+skin.u.T@jump/l.mass
    ds = -w.freq2*d-w.scale*load-w.k.T@moment
    dm = -w.rot@(moment+w.gk@d)-sjump
    da, db = l.shifted(dangular, dl, dr, dv)
    sky = dict(first=-left@m.rot@m.k@a-(incident-eps*gap)@jump,
               second=-right@m.rot@m.k@b, tensor=-moment@w.rk@d-(wave-eps*shear)@sjump)
    stored = dict(shift=.5*((a*a+b*b)@(1/m.a)),
                  material=.5*l.mass*(v@v+pos@(skin.k2*pos)),
                  strain=.5*(vel@vel+d@(w.freq2*d)), coupling=d@w.k.T@moment, rays=work[2],
                  contact_loss=work[0], shear_loss=work[1])
    parent_rates = dict(shift=(a*da+b*db)@(1/m.a),
                        material=l.mass*(v@dv+(skin.k2*pos)@(v+skin.c@a)),
                        strain=vel@(ds+w.freq2*d), coupling=vel@w.k.T@moment+d@w.k.T@dm,
                        rays=sum(sky.values()), contact_loss=(1-eps)*gap@jump,
                        shear_loss=(1-eps)*shear@sjump)
    rigid.update(first_rays=m.scale*left[0], material=m.scale*l.mass*v[0],
                 second_rays=m.scale*right[0])
    torque.update(first_rays=m.scale*dl[0], material=m.scale*l.mass*dv[0],
                  second_rays=m.scale*dr[0])

    def residuals(values):
        pair = values["field"]+values["matter"]
        return [pair+values["first_rays"]+values["material"], -pair+values["second_rays"]]

    error = max(abs(z) for z in [
        rates["magnetic"]-p_mag-power["strain_to_magnetic"],
        rates["transverse"]+p_mag-power["current_to_transverse"]
        -power["angular_to_transverse"]-power["strain_to_transverse"],
        rates["longitudinal"]-power["charge_to_longitudinal"]-power["strain_to_longitudinal"],
        sum(rates.values())-p_ang-p_str,
        sum(rates.values())+sum(parent_rates.values()),
        p_ang+parent_rates["shift"]+parent_rates["material"]+parent_rates["contact_loss"]
        +sky["first"]+sky["second"],
        p_str+parent_rates["strain"]+parent_rates["coupling"]+parent_rates["shear_loss"]
        +sky["tensor"], *residuals(torque)])
    require(error < 1.e-10 and min(parent_rates["contact_loss"], parent_rates["shear_loss"]) >= 0,
            "angular and strain power, rigid torques and contact losses")
    rigid_error = max(abs(z) for z in residuals(rigid))
    require(rigid_error < 2.e-8, "archived rigid inventory")
    return dict(charged_energy=energies, charged_rates=rates, powers=power,
                charged_net=sum(rates.values()), parent_energy=stored, parent_rates=parent_rates,
                ray_rates=sky, live_parent_net=sum(parent_rates[k] for k in
                                                  ("shift", "material", "strain", "coupling", "rays")),
                rigid=rigid, torque=torque, rigid_error=rigid_error, rate_error=error,
                field_rate_correction=max(abs(dp-canonical)))


def audit(electron, history, prior):
    require(history["turns"] == prior["turns"] == 1431 and set(history["comparisons"]) == set(ARMS),
            "five simultaneous cuts")
    rows = {"e": history["trials"]["e"], **history["comparisons"]}
    spec = rows["e"]["model"]
    parent = model(electron, spec["mu"])
    l = parent.layer
    w = Waves(l)
    require((spec["winding"], spec["degree"], spec["radial_order"], spec["eps"], spec["mass"],
             spec["scale"], spec["strains"], spec["rigid_only"]) ==
            (5, 7, 10, .25, l.mass, l.loop.scale, True, True), "saved optical equations")
    cases = {}
    for name, row in rows.items():
        require(row["model"] == spec and row["turns"] == 1431, "same moving parent")
        case = read(parent, w, row)
        previous = prior["results"]["transfer"]["field"][name]["field_rate_correction"]
        require(abs(case["field_rate_correction"]-previous) < 1.e-14, "same full magnetic rate")
        cases[name] = case
    return dict(status="instantaneous global exchange at five saved right limits", cases=cases,
                assumptions=["fixed optical units and reflected charged pair",
                             "strain energy of each charged term counted with that term",
                             "nonrigid shifts counted with the parent, loss registers separate",
                             "saved incoming trace at zero lag of the next trip"],
                physical_prediction=False, empirical_reference=None, relative_error=None,
                grounding_verified=False, restoring_force_derived=False, stability_proved=False)
