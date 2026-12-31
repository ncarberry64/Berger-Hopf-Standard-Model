"""Instantaneous parent subtraction at the moving meridian of the saved release."""
import numpy as np

from .equilibrium_memory import parts
from .gap_metric import require
from .lepton_optical import scales
from .organize_flow import environment
from .preparation_force import Stresses
from .preparation_waves import Waves
from .recirc_loop import T


def number(x):
    return float(f"{x:.10g}")


def without(layer, state, matching, clear_transverse=False):
    """Remove the pair, compensate its two angular inventories and recompute ray energy."""
    m, skin = layer.loop, layer.skin
    free = state.copy()
    x = free[:layer.size]
    left, right, _, _, v, *_, work = parts(layer, free)
    old = layer.shifted(layer.sources(x)[2], left, right, v)[0]
    # Carry the actual column norm, including the very small numerical drift.
    norm = x[:2*layer.r.size]@x[:2*layer.r.size]
    rigid = -layer.inventory*norm
    v0 = v[0]
    x[:2*layer.r.size] = 0.
    if clear_transverse:
        x.fill(0.)
    nu = m.bulk[0, 0]
    require(np.linalg.norm(m.k.T@m.bulk[:, 0]) < 1.e-12, "rigid sky orthogonal to shift")
    if matching == "coordinate":
        # A uniform change of incident rotation has zero projection on these shift modes.
        c = skin.c
        a = layer.shifted(layer.sources(x)[2], left, right, v)[0]
        v += np.linalg.solve(np.eye(len(v))+layer.mass*(c*m.a)@c.T, c@(old-a))
    else:
        require(matching == "relative", "velocity convention")
    dl, dr = (rigid-layer.mass*(v[0]-v0))/nu, -rigid/nu
    work[2] += left[0]*dl+right[0]*dr+nu*(dl**2+dr**2)/2
    left += dl*m.bulk[:, 0]
    right += dr*m.bulk[:, 0]
    # Apply the constant shift to the incoming side. It has zero rotation generator.
    pre_left, pre_right = parts(layer, state)[:2]
    require(abs(left[0]+layer.mass*(v[0]-v0)-pre_left[0]-rigid) < 1.e-12
            and abs(right[0]-pre_right[0]+rigid) < 1.e-12, "same angular totals")
    return free, dl


def slope(f):
    """Differentiate a polynomial through degree four about zero."""
    step = 1.e-3
    return ((f(-2*step)-f(2*step))+8*(f(step)-f(-step)))/(12*step)


def account(layer, stress, waves, state, trace, eps, rigid=0.):
    """Oriented one-sided powers of a single state. No time integration."""
    m, skin, w = layer.loop, layer.skin, waves
    x = state[:layer.size]
    l, b, memory, pos, v, a, speed, moment, delay, work = parts(layer, state)
    src = layer.sources(x)
    first, second = layer.shifted(src[2], l, b, v)
    shift = (first-second)/layer.unit
    load, pressure_flow = stress.evaluate(x, w.scale*a)
    layer_speed = v+skin.c@first
    incoming = trace[:layer.n]-memory+rigid*layer.u
    ray = trace[layer.n:layer.n+w.n]-delay
    gap = incoming-skin.u@v
    shear = w.split*(ray+w.k@a)

    pair = layer.bare(x)
    energy = dict(bare=pair, pressure_contact=w.scale*a@load,
                  angular=.5*((first**2+second**2)@(1/m.a)),
                  layer=.5*layer.mass*(v@v+pos@(skin.k2*pos)),
                  strain=.5*(speed@speed+a@(w.freq2*a)),
                  strain_ray=a@w.k.T@moment, sky=work[2])
    total = sum(energy.values())

    # Check the total budget from the individual right hand sides, independently
    # of the mixing identity. The sky integrals include recoil at the contact.
    jump = 2*eps/T*(m.q@gap)
    sjump = 2*eps/T*(w.q@shear)
    dx = layer.rate(x, src, shift)+pressure_flow
    dl = -m.rot@(l+m.bulk@m.k@first)-jump
    db = -m.rot@(b+m.bulk@m.k@second)
    dv = -skin.k2*pos+skin.u.T@jump/layer.mass
    dh = -w.rot@(moment+w.gk@a)-sjump
    ds = -w.freq2*a-w.scale*load-w.k.T@moment
    dj = slope(lambda t: layer.sources(x+t*dx)[2])
    da, dz = layer.shifted(dj, dl, db, dv)
    pressure = w.scale*speed@load
    torque = -shift@dj

    def frozen(t):
        y = x+t*dx
        return layer.bare(y)+w.scale*a@stress.evaluate(y, w.scale*a)[0]

    derivative = slope(frozen)
    sky = -(l@m.rot@m.k@first+b@m.rot@m.k@second+moment@w.rk@a)
    sky -= (incoming-eps*gap)@jump+(ray-eps*shear)@sjump
    rate = derivative+pressure+sky+((first*da+second*dz)@(1/m.a))
    rate += layer.mass*(v@dv+layer_speed@(skin.k2*pos))
    impact = layer_speed@skin.u.T@jump
    rate += speed@(ds+w.freq2*a+w.k.T@moment)+a@w.k.T@dh
    cut, stress_loss = (1-eps)*(gap@jump), (1-eps)*(shear@sjump)
    require(abs(dl[0]+layer.mass*dv[0])+abs(db[0]) < 1.e-10
            and abs(derivative-torque) < 1.e-9 and abs(rate+cut+stress_loss) < 1.e-9,
            "instantaneous work at the moving contact")
    return dict(live=total, **energy, gauss=.5*layer.r.a.lam*(src[0]@(src[0]/layer.r.gauss)),
                shift_power=torque, pressure_power=pressure, impulse_power=impact,
                angular_mixing=cut,
                shear_mixing=stress_loss, live_rate=-(cut+stress_loss),
                coordinate_speed=np.linalg.norm(layer_speed)/m.scale,
                relative_speed=np.linalg.norm(v)/m.scale), layer_speed


def endpoint(layer, saved, delta):
    """Hold the charged column fixed on changing only the internal label."""
    model = saved["model"]
    require(saved["turns"] == 1152 and model["mu"] == layer.r.a.mu and model["eps"] == .25
            and model["scale"] == layer.loop.scale and model["mass"] == layer.mass
            and model["degree"] == layer.degree and model["winding"] == layer.r.a.n
            and model["radial_order"] == layer.r.a.order and model["strains"]
            and model["rigid_only"], "charged restart and material convention")
    state, trace = np.array(saved["state"]), np.array(saved["trace"][0])
    stress, waves = Stresses(layer, subtract_reference=False), Waves(layer)
    l, b, _, _, v, *_, work = parts(layer, state)
    require(abs(l[0]+layer.mass*v[0]-layer.inventory)+abs(b[0]+layer.inventory) < 1.e-10,
            "recorded angular balance")
    real, imag, _, _ = layer.r.unpack(state[:layer.size])
    norm = real@real+imag@imag
    scalar = 2*(real@np.roll(real, layer.r.a.m)+imag@np.roll(imag, layer.r.a.m))
    require(abs(norm-1) < 1.e-8 and abs(scalar) <= 2*norm, "column normalization")

    def ledger(s, change):
        values, rate = account(layer, stress, waves, s, trace, model["eps"], change)
        return values, rate

    full, rate = ledger(state, 0.)
    results = dict(occupied={k: number(t) for k, t in full.items()},
                   earlier_mixing_excluded=number(work[0]+work[1]), norm=number(norm),
                   scalar=number(scalar), fixed_column_mu_minus_e=number(delta*scalar))
    for name, matching, clear in (("coordinate", "coordinate", False),
                                  ("relative", "relative", False),
                                  ("remove_transverse", "coordinate", True)):
        free, dl = without(layer, state, matching, clear)
        empty, speed = ledger(free, dl)
        if matching == "coordinate":
            require(np.linalg.norm(rate-speed) < 1.e-12, "same coordinate velocity")
        else:
            require(np.array_equal(v, parts(layer, free)[4]), "same relative velocity")
        gap = full["live"]-empty["live"]
        require(gap > 0 and empty["gauss"] == 0., "reference separation and Gauss response")
        results[name] = dict(empty={k: number(t) for k, t in empty.items()},
                             paired_excess=number(gap), excess_rate=number(
                                 full["live_rate"]-empty["live_rate"]),
                             counterfactual_mu_over_e=number(1+delta*scalar/gap),
                             absolute_ratio_change_ceiling=number(2*delta*norm/gap))
    return results


def audit(electron, history, muon):
    layer = environment(electron, 5, 7, 10)
    x = scales(electron, muon)
    delta = x["mu"]-x["e"]
    fine, matched = (endpoint(layer, history["cases"][k]["restart"], delta)
                     for k in ("fine", "matched"))
    change = abs(fine["coordinate"]["paired_excess"]-matched["coordinate"]["paired_excess"])
    require(change < 1.e-7, "saved meridian comparison at both resolutions")
    return dict(status="conditional instantaneous comparison on trip 1152",
                assumptions=["same retained clock, meridian position and bulk deformation",
                             "same total angular inventory, background rigid means readjusted",
                             "same coordinate velocity or same relative velocity as labeled",
                             "fixed column internal mass variation only, no muon preparation"],
                fine=fine, matched_coordinate_excess=matched["coordinate"]["paired_excess"],
                absolute_grid_difference_below=1.e-7, fixed_column_delta_mR=number(delta),
                empirical_reference=None, relative_error=None, physical_prediction=False,
                absolute_parent_energy_derived=False, physical_mass_derived=False,
                instantaneous_power_check_below=1.e-9)
