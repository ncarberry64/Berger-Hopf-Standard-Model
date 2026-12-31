"""Depth-resolved charge, total stress, momentum transport and recovery checks."""
import numpy as np
from scipy.integrate import cumulative_simpson

from . import depth_bounds as bd, depth_local as m
from .depth_force import moments
from .gap_metric import require

AXIS = np.array([-.5, -.5, 1.])


def local(c, psi, y, v, occ):
    """Energy, pressure and momentum densities, per dt/2 for t=cos(rho)."""
    t, s, lam = c.t, c.s, c.weight
    u = m.reconstruct(c, psi)
    q, j = m.charge_and_current(c, u, occ)
    flux = 2*s*((u[0].conj()*u[1]).imag.sum(axis=0)@occ)
    d = c.primitive@q
    a, grad, vel = c.field@y, c.slope@y, c.field@v
    tr = d*d/(2*c.norm*lam*s**4)
    ta = lam*(vel**2).sum(axis=1)/2
    gr = lam*(grad**2).sum(axis=1)/2
    mag = 2*lam*(a**2).sum(axis=1)/s**2
    factor = c.lam[:, None, None]/s[:, None]
    ang = (2*(u[0].conj()*u[1]).real*factor).sum(axis=0)@occ
    product = j*a/np.sqrt(c.norm)/s[:, None]
    orbital = 2*((u[0].conj()*(c.gap@u[1].reshape(10, -1)).reshape(u[1].shape))
                 .real.sum(axis=0)@occ)/s
    axial = orbital+(lam[:, None]*(grad**2-4*(a/s[:, None])**2-vel**2)-product)@AXIS
    # i Y d_rho on the undivided half-density, evaluated by the Jacobi identity.
    radial = m.reconstruct(c, c.level[:, :, None]*psi[::-1])-factor*u[::-1]
    pr = ((u.conj()*radial).real.sum(axis=(0, 1))@occ)
    mom = ((u[1].conj()*radial[0]-u[0].conj()*radial[1]).imag.sum(axis=0)@occ)
    mom -= lam*(grad*vel).sum(axis=1)
    trace = ang-product.sum(axis=1)+3*tr+ta-gr+mag
    pressure = pr-tr+ta+gr-mag
    sign_f = -np.sign(t)*np.sqrt(1-lam)
    material = -8*sign_f*s**2/(np.pi*lam)*(tr+ta-gr-mag)
    virtual = (2*t*t-1)*pressure+t*t*trace+t*s*material
    return dict(q=q, j=j, flux=flux, gauss=d, radial=pressure, angular=trace, axial=axial,
                momentum=mom, force=virtual, electric=tr, material=material)


def measure(c, psi, y, v, occ):
    field = local(c, psi, y, v, occ)
    w, mid = c.w, len(c.w)//2
    require(abs(c.t[mid]) < 1.e-14, "median node")
    h, spin = m.budget(c, psi, y, v, occ)
    q = field["q"]
    dt_psi = -1j*m.action(c, psi, m.reconstruct(c, psi), y, q)
    qdot = -2*((m.reconstruct(c, psi).conj()*m.reconstruct(c, dt_psi)).real.sum(axis=(0, 1))@occ)
    violation = c.primitive@qdot+field["flux"]
    p = psi.reshape(-1, 4)
    return dict(north=field["gauss"][mid]/2, crossing=field["flux"][mid]/2,
                dipole=(w*c.t)@q, charge=w@q, radial=w@field["radial"],
                middle=(w*c.s**2)@field["radial"], gap=w@field["axial"],
                shear=(w*c.s**2)@field["axial"], electric=h[1], transverse=h[2],
                material=moments(c, psi, y, v, occ)@[1., -1., -1.],
                overtone=np.linalg.norm(bd.radial(psi, c)*np.sqrt(abs(occ))),
                virtual=w@field["force"], momentum=(w*c.t*c.s)@field["momentum"],
                energy=h.sum(), spin=np.linalg.norm(spin),
                continuity=np.max(abs(violation)), gram=np.linalg.norm(p.conj().T@p-np.eye(4)),
                work=-w@(field["flux"]*field["gauss"]/(c.norm*c.weight*c.s**4)))


def report(c, orbit, start, steps=256, tol=2.e-9, profiles=None):
    times, history = m.follow(c, orbit, start, steps=steps, tol=tol)
    if profiles is not None:
        before = local(c, *orbit[:3], orbit[-1])
        profiles["depth_fraction"] = (2*np.arccos(c.t[::-1])/np.pi-1).round(12).tolist()
        for name, i in [("launch", 0), ("half", steps//4), ("one", steps//2)]:
            now = local(c, *m.unpack(c, history[i]), orbit[-1])
            profiles[name] = {k: (c.s*(now[k]-before[k]))[::-1].round(12).tolist()
                              for k in ["q", "radial", "axial"]}
    data = [measure(c, *m.unpack(c, pos), orbit[-1]) for pos in history]
    z = {key: np.array([row[key] for row in data]) for key in data[0]}
    for a, b, scale in [("momentum", "virtual", 1), ("north", "crossing", -1),
                        ("electric", "work", 1)]:
        z[a+"_defect"] = z[a]-z[a][0]-scale*cumulative_simpson(z[b], x=times, initial=0.)
    return z

def axial_launch(c, orbit, excess, sign, odd):
    """Turn the kick onto the axis. Project off the x position to preserve total torque balance."""
    psi, y, v, _, _ = orbit
    factor = c.t if odd else 1.
    x = y[:, 0]
    kick = c.field.T@((c.w*c.weight*c.s**32*factor)*(c.field@x))
    kick -= x*((kick@x)/(x@x))
    result = v.copy()
    result[:, 2] += sign*np.sqrt(2*excess)*kick/np.linalg.norm(kick)
    return m.pack(psi, y, result)


def mass_control(r, mr, excess):
    answer = {}
    for ratio in (0, 1, 2):
        c = m.grid(r, ratio*mr, 8, 16, 81)
        orbit = m.balance(c)
        initial = measure(c, *orbit[:3], orbit[-1])
        pulse = m.launch(c, orbit, excess, 1, pulse=True)[0]
        z = report(c, orbit, pulse, steps=128)
        item = dict(peak_charge=float("%.5g" % max(abs(z["north"]-initial["north"]))),
                    peak_pressure=round(max(abs(z["middle"]-initial["middle"])), 10))
        if ratio == 0:
            # Same depth profile, directed along x instead of z in the planar limit.
            axial = axial_launch(c, orbit, excess, 1, True)
            p, y, v = m.unpack(c, axial)
            kick = v-orbit[2]
            rotated = m.pack(p, y, orbit[2]+kick[:, [2, 1, 0]])
            for name, pose in (("odd_x", rotated), ("odd_z", axial)):
                tmp = report(c, orbit, pose, steps=128)
                item[name] = float("%.5g" % max(abs(tmp["north"]-initial["north"])))
                require(max(abs(tmp["spin"])) < 1.e-10, "massless angular balance")
            require(max(item["peak_charge"], item["odd_x"]) < 1.e-12 and
                    item["odd_z"] > 6.7e-5, "planar conjugation")
            for key in ("odd_x", "peak_charge"):
                item[key] = "below 1e-12"
        answer[str(ratio)] = item
    require(abs(answer["2"]["peak_charge"]/answer["1"]["peak_charge"]-2) < .01,
            "small mass response control")
    return answer



LABELS = ("shift_plus", "shift_minus", "pulse_plus", "pulse_minus",
          "pulse_odd_plus", "pulse_odd_minus", "pulse_even_plus")
OBS = ("north", "crossing", "radial", "middle", "shear", "gap", "electric",
       "transverse", "material", "overtone", "momentum")


def launches(c, orbit, budget):
    out = {}
    for name in LABELS:
        sign = -1 if name.endswith("minus") else 1
        if "_odd_" in name or "_even_" in name:
            out[name] = axial_launch(c, orbit, budget, sign, "_odd_" in name)
        else:
            out[name] = m.launch(c, orbit, budget, sign, pulse=name.startswith("pulse"))[0]
    return out


def examine(c, orbit, z, ref, excess, start):
    def peak(a):
        return float(np.max(abs(a)))

    errors = {k: peak(z[k]) for k in ("gram", "charge", "spin", "continuity",
                                      "north_defect", "electric_defect", "momentum_defect")}
    errors["energy"] = peak(z["energy"]-ref["energy"]-excess)
    require(max(errors.values()) < 3.e-8 and errors["energy"] < 1.e-10 and
            errors["electric_defect"] < 5.e-13, "transport and work")
    shift = peak(z["north"]-ref["north"]) > .02
    require(peak(z["north"]-ref["north"]) < 7.e-5 or shift, "response scales")
    if shift:
        require(min(z["overtone"]) > .02 and min(z["middle"]-ref["middle"]) > .00035,
                "persisting overtone and middle pressure")
    increments = moments(c, *m.unpack(c, start), orbit[-1])-moments(c, *orbit[:3], orbit[-1])
    return dict(launch_moments=increments.round(14).tolist(),
                maximum_errors={k: float("%.3g" % a) for k, a in errors.items()},
                range_from_reference={k: [round(min(z[k])-ref[k], 14), round(max(z[k])-ref[k], 14)]
                                      for k in OBS},
                samples_from_reference={k: (z[k][::4]-ref[k]).round(13).tolist() for k in OBS})


def audit(parent):
    old = parent["results"]
    r = old["radial"]["radius"]
    mr = float(old["radial"]["mR_intrinsic"])
    c = m.grid(r, mr, 12, 24, 121)
    orbit = m.balance(c)
    psi, y, v, omega, occ = orbit
    ref = measure(c, psi, y, v, occ)
    bg = moments(c, psi, y, v, occ)
    ends = []
    for f in (0., 1.):
        p, a, _, _, o = m.rotate(c, f)
        ends.append(round(sum(m.load_gap(c, p, o, a)), 8))
    require(abs(ref["gap"]) < 1.e-9 and -.258 < ref["shear"] < -.257 and
            abs(ref["virtual"]) < 1.e-8, "integrated and weighted pressures")
    budgets = {name: row["impulse_energy"]*m.ZETA for name, row in old["contact"]["pulses"].items()}
    excess = budgets["out"]
    starts = launches(c, orbit, excess)
    bounds = {"out": bd.comparison(c, orbit, starts),
              "in": bd.comparison(c, orbit, launches(c, orbit, budgets["in"]), larger=True)}
    profiles = {}
    z = {name: report(c, orbit, start, steps=512, profiles=profiles if name == "shift_plus" else None)
         for name, start in starts.items()}
    results = {name: examine(c, orbit, z[name], ref, excess, start) for name, start in starts.items()}
    shift, pulse = z["shift_plus"], z["pulse_plus"]
    require(shift["north"][0] < -.022 and shift["north"][256] > .022 and
            abs(shift["crossing"][128]) > .022 and np.ptp(pulse["radial"]) > .09
            and np.ptp(pulse["north"]) < 5.e-10, "current and pressure response")
    jratio = bg[2]/results["pulse_plus"]["launch_moments"][1]
    require(0. < jratio < 8.5e-9, "Coulomb capacity")
    odd = z["pulse_odd_plus"]["north"]-ref["north"]
    even = z["pulse_even_plus"]["north"]-ref["north"]
    ratio = max(abs(odd))/max(abs(pulse["north"]-ref["north"]))
    require(max(abs(odd)) > 6.7e-5 and max(abs(even)) < 1.e-12 and ratio > 3.e5,
            "axial parity experiment")
    coarse = m.grid(r, mr, 8, 16, 81)
    prior = m.balance(coarse)
    check = {}
    for name, start in launches(coarse, prior, excess).items():
        if name.endswith("minus") or "_even_" in name:
            continue
        if "_odd_" in name:
            # The sign-changing excitation has a larger high-frequency tail.
            fine = m.grid(r, mr, 16, 32, 161)
            plus = m.balance(fine)
            trial = report(fine, plus, axial_launch(fine, plus, excess, 1, True),
                           steps=256, tol=5.e-10)
        else:
            trial = report(coarse, prior, start, steps=256, tol=5.e-10)
        check[name] = {k: float("%.4g" % max(abs(trial[k]-z[name][k][::2]))) for k in OBS}
        require(max(check[name][k] for k in OBS if k != "material") < 5.e-6 and
                check[name]["material"] < .001, "resolution check "+str(check[name]))
    return dict(shift_profiles=profiles, peak_ratio=round(ratio), mass_controls=mass_control(r, mr, excess),
                grid=[12, 24, 121], check_grid=[8, 16, 81], odd_check_grid=[16, 32, 161], differences=check,
                mean_gap_endpoints=ends, occupation=round(occ[1], 10), omega=round(omega, 10),
                mean_gap_terms=np.round(m.load_gap(c, psi, occ, y), 10).tolist(),
                energy_rH=round(ref["energy"]/m.ZETA, 10),
                prior_rH=round(sum(old["contact"]["energies"]), 10),
                background={k: round(ref[k], 14) for k in OBS},
                background_moments=bg.round(16).tolist(), maximum_coulomb_fraction=round(jratio, 13),
                budgets_RH={k: round(a, 14) for k, a in budgets.items()},
                sample_unit="median-pole-median", times=np.linspace(0., 2., 129).tolist(),
                histories=results, history_budget="out", continuous=bounds,
                assumptions=["fixed reciprocal cap metric and identity material",
                             "vectorlike charged continuation with frozen intrinsic mass scale",
                             "invariant angular ensemble and prepared populations"],
                localized=False, physical_prediction=False, restoration_established=False)
