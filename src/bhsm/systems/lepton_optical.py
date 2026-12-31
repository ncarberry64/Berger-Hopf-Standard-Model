"""Joint mass, pressure and current response of the stationary linked optical pair."""
from fractions import Fraction

import numpy as np
from scipy.linalg import null_space

from .binding_contact import constants
from .circulation_moving import Linked
from .circulation_stress import tensor
from .gap_metric import require


def scales(electron, muon):
    """Use the archived mass ratios before looking at any comparison."""
    slots = electron["results"]["families"]
    f = muon["family"]
    require(muon["passed"] and not muon["anomaly_input"]
            and not muon["measured_lepton_mass_input_to_projection"]
            and not muon["post_comparison"]["inputs_to_projection"],
            "Operation Muon tree inputs only")
    names = slots["order"]
    require(names == ["tau", "mu", "e"] and f["slots"] ==
            [[r["k"], r["j"]] for r in slots["slots"]], "family identification")
    weights = [Fraction(1), Fraction(f["mu_tau"]), Fraction(f["e_tau"])]
    for row, weight in zip(slots["slots"], weights, strict=True):
        lo, hi = map(Fraction, row["tree_weight_relative_to_tau"])
        require(lo <= weight <= hi, "archived family weight")
    require(abs(float(weights[1]/weights[2])-float(f["mu_e"])) < 1.e-12, "common ratios")
    xe, _ = constants(electron)
    return {name: xe*float(w/weights[2]) for name, w in zip(names, weights)}


def stationary(electron, x, order=12, probe=0.):
    """Same n=5 and kinetic coefficient. Vary x=mR and the external Hopf potential."""
    require(np.isfinite(x) and 0 < x <= 2 and abs(probe) <= .01, "local optical range")
    control = electron["results"]["hopf"]["local_static"]
    params = {"results": {"hopf": {"local_static": {**control, "mR": x}}}}
    a = Linked(params, 5, order, grid=8*order+16)
    if probe:
        # Add the prescribed one-form to the linear part only. The field solve
        # continues to invert Maxwell on the instantaneous source at each step.
        a.free = a.matter(np.zeros_like(a.y), np.full_like(a.y, probe))
    c, level, _ = a.solve()
    v, p, _, _ = a.fields(c)
    f, _, _, rho, j = a.sources(c)
    electric = a.w@(rho*v)/2
    magnetic = a.w@(a.y*j*p)
    energy = 2*level-electric+magnetic
    current = 2*a.w@(a.y*j)
    scalar = 4*c[:a.m]@c[a.m:]
    amp = 2*a.w@(a.y*p)
    require(abs(a.w@f-1) < 1.e-10 and abs(a.w@rho) < 1.e-10
            and abs(4*amp-a.lam*current) < 1.e-10, "pair normalization and Maxwell")
    require(abs(energy-(2*c@a.free@c+electric-magnetic)) < 1.e-10,
            "on-shell field work counted once")
    return a, c, level, dict(energy=energy, current=current, scalar=scalar,
                             potential=amp, electric=electric, magnetic=magnetic)


def tangent(a, c, level):
    """Differentiate the stationary eigenproblem, including both returned potentials."""
    v, p, _, _ = a.fields(c)
    h = a.matter(v, p)
    def interaction(d):
        # Exact polarization of fields quadratic in the column.
        vp, pp, _, _ = a.fields(c+d)
        vm, pm, _, _ = a.fields(c-d)
        return (a.matter((vp-vm)/2, (pp-pm)/2)-a.free)@c
    feedback = np.column_stack([interaction(d) for d in np.eye(len(c))])
    require(np.max(abs(feedback-feedback.T)) < 1.e-11, "symmetric field variation")
    mass = np.roll(c, a.m)
    spin = np.where(np.arange(a.m) <= a.order, 1., -1.)
    hopf = np.r_[spin, -spin]*c
    basis = null_space(c[None, :])
    k = basis.T@(h+feedback-level*np.eye(len(c)))@basis
    spectrum = np.linalg.eigvalsh(k)
    require(np.sum(spectrum < 0) == a.m and min(abs(spectrum)) > .9,
            "indefinite stationary tangent, resolved away from zero")
    rhs = basis.T@np.stack([-mass, hopf], axis=1)
    dx, db = (basis@np.linalg.solve(k, rhs)).T
    require(abs(4*hopf@dx+4*mass@db) < 1.e-11, "mixed energy derivatives")
    return dict(dS_dx=4*mass@dx, dS_db=4*mass@db, dJ_dx=4*hopf@dx,
                dJ_db=4*hopf@db, tangent_gap=min(abs(spectrum)))


def row(electron, x, order):
    """Compare the energy derivatives with the local stress and source integrals."""
    a, c, level, r = stationary(electron, x, order)
    field = tensor(a, c, level)
    load = r["energy"]-x*r["scalar"]
    trace = a.w@(field["pressure"]+field["p11"]+field["p22"])
    require(abs(load-trace) < 1.e-9 and abs(a.w@field["energy"]-r["energy"]) < 1.e-9
            and abs(a.w@field["scalar"]-r["scalar"]) < 1.e-9, "independent stress trace")
    require(a.residual(c, level) < 1.e-9, "enlarged stationary residual")
    slack = 4-r["current"]**2-r["scalar"]**2
    require(slack >= -1.e-12, "anticommuting current and mass bound")
    slope = tangent(a, c, level)
    return dict(**r, **slope, x=x, contrast=a.contrast(c), pressure_work=load,
                d_work_d_log_radius=-x*x*slope["dS_dx"], circle_slack=slack)


def variation_check(electron, x, r):
    """Refit the fields at both signs of both independent perturbations."""
    for i, slopes in enumerate(((r["scalar"], r["dJ_dx"], r["dS_dx"]),
                                (-r["current"], r["dJ_db"], r["dS_db"]))):
        def at(s):
            return stationary(electron, x+s if not i else x, probe=s if i else 0.)[-1]
        step = .002 if i else .0002
        left, lo, hi, right = (at(j*step) for j in (-2, -1, 1, 2))
        for k, expected in zip(("energy", "current", "scalar"), slopes):
            slope = ((left[k]-right[k])+8*(hi[k]-lo[k]))/(12*step)
            limit = 1.e-11 if i and k == "current" else 1.e-8
            require(abs(slope-expected) < limit,
                    "re-equilibrated energy and current slopes")


def audit(electron, circulation, muon):
    """Compare stationary responses at one common, externally fixed optical scale."""
    saved = circulation["results"]["moving"]["selected"]
    require(saved["power"] == 5, "same spatial sector")
    cases = {}
    for name, x in scales(electron, muon).items():
        base, fine = (row(electron, x, order) for order in (12, 20))
        require(max(abs(base[k]-fine[k]) for k in base) < 1.e-9 and
                abs(base["dJ_db"]-fine["dJ_db"]) < 1.e-13, "optical response resolution")
        variation_check(electron, x, base)
        cases[name] = {k: float(f"{v:.9g}") if k in {"dJ_db", "d_work_d_log_radius"}
                       else round(float(v), 10) for k, v in fine.items()}
    e, m, t = (cases[k] for k in ("e", "mu", "tau"))
    for k, old in (("energy", "pair_energy"), ("current", "hopf_current"),
                   ("potential", "hopf_potential"), ("contrast", "contrast")):
        require(abs(saved[old]-e[k]) < 1.e-9, "saved reference pair")
    require(e["energy"] < m["energy"] < t["energy"]
            and e["current"] > m["current"] > t["current"]
            and 0 > e["dJ_db"] > m["dJ_db"] > t["dJ_db"]
            and e["pressure_work"] > m["pressure_work"] > t["pressure_work"],
            "resolved family ordering")
    return dict(status="conditional stationary optical response",
                assumptions=["one common optical radius and scalar amplitude",
                             "retained Operation Muon tree ratios and fixed spatial n=5",
                             "added column and subtracted partner on the same Maxwell field",
                             "external uniform Hopf potential varied at zero"],
                cases=cases, residual_and_refinement_below=1.e-9, slope_error_below=1.e-8,
                probe_current_slope_error_below=1.e-11, indefinite_stationary_tangent=True,
                physical_prediction=False, physical_mass_derived=False, pauli_moment_derived=False,
                stability_derived=False, empirical_reference=None, relative_error=None)
