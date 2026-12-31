"""Read the retained N12 outgoing states and project their local constraints.

The archive supplies two endpoints and scalar diagnostics at intermediate
steps. No trajectory is reconstructed here. See docs/nonround_history.md.
"""
from functools import lru_cache
from math import exp, hypot, isclose, pi, sqrt, tanh

import numpy as np

from .gap_metric import require
from .parent_clock import ORBIT, PROBE


RADIUS0 = (343/5)**(1/6)
SIGNS = (-1.)**np.arange(1, 13)
P = np.array(list(map(float, PROBE)))


def _split(vector):
    x = np.asarray(vector, dtype=float)
    require(x.shape == (98,) and np.isfinite(x).all(), "finite N12 cap state")
    return x[:37], x[37:74], x[74:]


def boundary(vector):
    """One-sided attached geometry and rates in boundary proper time."""
    q, v, m = _split(vector)
    radius = RADIUS0*exp(q[0]+SIGNS@q[1:13])
    b = float(-SIGNS@q[25:])
    lapse = exp(SIGNS@m[:12])
    rate = float(v[0]+SIGNS@v[1:13])/lapse
    db = float(-SIGNS@v[25:])/lapse
    a, d = radius*exp(b)/sqrt(2), radius*exp(-b)/sqrt(2)
    fiber = hypot(a, d)
    r4 = a*d/fiber
    return {
        "A": a, "B": d, "fiber": fiber, "R4": r4, "lapse": lapse,
        "dA_dproper": a*(rate+db), "dB_dproper": d*(rate-db),
        "dfiber_dproper": fiber*(rate+db*tanh(2*b)),
        "dR4_dproper": r4*(rate-db*tanh(2*b)),
        "normal_speed": 0.,
    }


def endpoints(witness, state):
    """Take the outgoing half of the joint checkpoint and the fine endpoint."""
    state = np.asarray(state, dtype=float)
    require(state.shape == (196,) and np.isfinite(state).all(), "joint N12 state")
    start = state[98:].copy()
    fine = witness["fine_evolution"]
    end = np.array(fine["final_state"], dtype=float)
    for x, row in ((start, fine["rows"][0]), (end, fine["rows"][-1])):
        require(isclose(boundary(x)["lapse"], row["boundary_lapse"], rel_tol=1.e-12),
                "outgoing child lapse")
        for region, key in ((slice(37), "configuration"), (slice(37, 74), "velocity")):
            require(isclose(float(np.linalg.norm(x[region]-start[region])),
                            row[key+"_displacement_norm"], rel_tol=1.e-10),
                    "outgoing child displacement")
    return start, end


@lru_cache(maxsize=4)
def _grid(points):
    """Retained trial modes, with one extra test row for each constraint."""
    z, quadrature = np.polynomial.legendre.leggauss(points)
    chi = (1+z)*pi/8
    angle = 4*chi
    k = np.arange(14.)[:, None]
    co = np.cos(k*angle)
    dc = -4*k*np.sin(k*angle)
    shift = np.sin(angle)*co[:-1]
    ds = 4*np.cos(angle)*co[:-1]+np.sin(angle)*dc[:-1]
    return chi, quadrature*pi/8, co, dc, shift, ds


def _clock(q, m, chi):
    """Radial metric, lapse and shift at one specified interior coordinate."""
    j = np.arange(12)
    ck, cj = np.cos(4*(j+1)*chi), np.cos(4*j*chi)
    c = RADIUS0*exp(q[0]+q[1:13]@ck+np.sin(2*chi)**2*(q[13:25]@cj))
    n = exp(m[:12]@ck)
    beta = float(np.sin(4*chi)*(m[12:]@cj))
    return {
        "C": c, "lapse": n, "shift": beta, "coordinate_line_tilt": c*beta/n,
        "null_rates": [-beta-n/c, -beta+n/c],
    }


def _record(lapse, shift):
    return {
        "uniform": float(lapse[0]), "probe": float(P@lapse[1:4]),
        "lapse": lapse[1:13].tolist(), "shift": shift[:12].tolist(),
        "omitted_lapse_13": float(lapse[13]), "omitted_shift_12": float(shift[12]),
    }


def _proper_fraction(q, chi, weights, denominator):
    """Conditional comparison keeping f=chi, the pole and the same median."""
    # Reuse the quadrature on each prefix [0, chi_i]. The factors 1/4
    # from sin^2(chi)*cos^2(chi) cancel against the common normalization.
    ratio = chi[:, None]/(pi/4)
    nodes = ratio*chi[None, :]
    x = np.cos(4*nodes)
    win = np.sin(2*nodes)**2
    cheb = np.polynomial.chebyshev.chebval
    c = RADIUS0*np.exp(cheb(x, q[:13])+win*cheb(x, q[13:25]))
    cumulative = (ratio*win*c)@weights
    return cumulative/denominator


def local(vector, points=96, *, proper_profile=False):
    """Derivatives of the bare cap, including the retained vacuum trace.

    Each 'parts' entry contains the same projections as the total. The
    first omitted projections are diagnostics outside the retained chart.
    proper_profile=True substitutes only the spatial response in this test.
    """
    q, v, m = _split(vector)
    chi, weights, co, dc, shift, ds = _grid(points)
    s, c = np.sin(chi), np.cos(chi)
    win = np.sin(2*chi)**2
    mode = win*co[:12]
    prime = 2*np.sin(4*chi)*co[:12]+win*dc[:12]
    scale = RADIUS0*np.exp(q[:13]@co[:13])
    radial, shape = q[13:25]@mode, q[25:]@mode
    C, A, B = scale*np.exp(radial), scale*c*np.exp(shape), scale*s*np.exp(-shape)
    up = q[:13]@dc[:13]
    cp = up+q[13:25]@prime
    ap, bp = up+q[25:]@prime-s/c, up-q[25:]@prime+c/s
    base = v[:13]@co[:13]
    lc, la, lb = base+v[13:25]@mode, base+v[25:]@mode, base-v[25:]@mode
    n = np.exp(m[:12]@co[1:13])
    log_prime = m[:12]@dc[1:13]
    beta, dbeta = m[12:]@shift[:12], m[12:]@ds[:12]
    hc, ha, hb = (lc-beta*cp-dbeta)/n, (la-beta*ap)/n, (lb-beta*bp)/n
    mean = (hc+3*ha+3*hb)/7
    tc, ta, tb = hc-mean, ha-mean, hb-mean
    shear2 = tc**2+3*ta**2+3*tb**2
    vol = weights*C*A**3*B**3
    nv = n*vol
    if proper_profile:
        fraction = _proper_fraction(q, chi, weights, weights@(C*win))
        loc = 1-(1-fraction)**2
    else:
        loc = 1-4*(-.5+2*chi/pi-np.sin(4*chi)/(2*pi))**2
    normal = -beta/n
    x = 1/C**2+3*(c/A)**2+3*(s/B)**2-normal**2
    g = 1+x**3
    inertia = np.sum(vol*loc*g/n)
    require(inertia > 0 and np.isfinite(inertia), "positive localized cap inertia")
    fr = vol*loc/(8*ORBIT**2*inertia**2*n)
    edge = boundary(vector)
    # Raw lapse derivative includes the derivative of the test function.
    curvature = (3/A**2+3/B**2+3/C**2*(log_prime*(ap+bp)+ap**2+bp**2+3*ap*bp))
    zero = np.zeros(13)
    parts = {
        "spatial": (co@(nv*curvature)+dc@(3*nv*(ap+bp)/C**2), zero),
        "cosmological": (co@(-nv*(15*5**(1/3)/8)), zero),
        "expansion": (co@(nv*21*mean**2),
                      shift@(6*vol*mean*(cp+3*ap+3*bp))+ds@(6*vol*mean)),
        "shear": (co@(-.5*nv*shear2),
                  shift@(-vol*(tc*cp+3*ta*ap+3*tb*bp))-ds@(vol*tc)),
        "eta": (co@(-nv*loc*(.5*x+.125*x**4+g*normal**2)),
                shift@(-vol*loc*g*normal)),
        "FR": (co@(fr*(6*x**2*normal**2-g)), shift@(fr*6*x**2*normal/n)),
        "trace": ((-59/30*edge["lapse"]/edge["R4"])*(-1.)**np.arange(14), zero),
    }
    ln, sh = (np.sum(vecs, axis=0) for vecs in zip(*parts.values()))
    result = _record(ln, sh)
    result["canonical_energy"] = float(-ln[0]-m[12:]@sh[:12])
    result["parts"] = {key: _record(*pair) for key, pair in parts.items()}
    if proper_profile:
        columns = [shift[:12]@(factor*power)
                   for factor in (-vol*g*normal, vol*6*x**2*normal/n**2)
                   for power in (fraction, fraction**2)]
        result["shift_columns"] = np.column_stack(columns).tolist()
    # For a proper-length-normalized response on the same cap ending at
    # sigma=0, sigma'/sigma_0'=C divided by its W-weighted average.
    avg_c = float(weights@(C*win)/(weights@win))
    mid = _clock(q, m, pi/8)
    result["flow"] = {
        "midpoint": mid,
        "sampled_lapse_range": [float(n.min()), float(n.max())],
        "sampled_mean_expansion_range": [float(mean.min()), float(mean.max())],
        "sampled_shear_norm_max": sqrt(float(shear2.max())),
        "sampled_min_eta_legendre": float(g.min()),
        "sampled_max_abs_shift_tilt": float(np.max(abs(C*normal))),
        "cap_volume_normalized": float(vol.sum()),
        "cap_volume_proper_rate": float(vol@(lc+3*la+3*lb))/edge["lapse"],
        "proper_length_response_midpoint_slope_ratio": mid["C"]/avg_c,
        "sampled_response_slope_ratio_range": [float(C.min())/avg_c, float(C.max())/avg_c],
    }
    return result


def _test_profile(vector, points):
    """Separate proper-length test at the unchanged state, with free strengths."""
    data = local(vector, points, proper_profile=True)
    # For any choice of total normalizing measure, Lambda is in span(U,U^2).
    # Give eta and FR independent coefficients of BOTH powers, a relaxation.
    columns = np.asarray(data["shift_columns"])
    basis = columns/np.linalg.norm(columns, axis=0)
    geometric = (np.array(data["parts"]["expansion"]["shift"])
                 + data["parts"]["shear"]["shift"])
    coeff, _, rank, singular = np.linalg.lstsq(basis, geometric, rcond=None)
    require(rank == 4 and singular[-1] > .02, "independent proper profile columns")
    residual = geometric-basis@coeff
    gap = float(np.linalg.norm(residual))
    return {
        "fixed_endpoint_median": {
            "canonical_energy": data["canonical_energy"], "uniform": data["uniform"],
            "probe": data["probe"], "lapse": data["lapse"], "shift": data["shift"],
        },
        "free_normalization_and_strengths": {
            "normalized_column_min_singular": float(singular[-1]),
            "minimum_shift_residual_norm": gap,
            "max_component_floor": gap/sqrt(12),
            "unit_shift_test": (residual/gap).tolist(),
        },
    }


def _sample(vector):
    data = local(vector)
    check = local(vector, 192)
    for row in (data, check):
        require(max(map(abs, row["lapse"]+row["shift"]+[row["canonical_energy"]])) < 1.e-10,
                "saved cap constraints")
    first, second = _test_profile(vector, 96), _test_profile(vector, 192)
    gap_key = "minimum_shift_residual_norm"
    key = "free_normalization_and_strengths"
    gap = first[key][gap_key]
    require(gap > .0025 and abs(second[key][gap_key]-gap) < 1.e-10,
            "proper length shift projection and quadrature check")
    return {
        "boundary": boundary(vector),
        "retained": data,
        "proper_profile_test": first,
        "quadrature_192": {
            "retained_max_abs_constraint": max(map(abs, check["lapse"]+check["shift"]
                                                    + [check["canonical_energy"]])),
            "proper_profile_min_shift_residual_norm": second[key][gap_key],
        },
    }


def audit(certificate, witness, state):
    """Consume the pinned direct N12 certificate, witness and joint state array."""
    ball = certificate["certified_root_ball"]
    require(certificate["order"] == 12 and certificate["points"] == 96
            and certificate["source_checkpoint_SHA256"] == witness["checkpoint_SHA256"]
            and ball["unique_unchanged_F12_root_exists_in_ball"]
            and not ball["center_itself_claimed_as_exact_root"]
            and all(row["validation_passed"] and row["DIRECT_N12_COMPLETE_PERSISTENT_CHILD_CERTIFIED"]
                    for row in (certificate, witness)), "N12 provenance")
    start, end = endpoints(witness, state)
    fine, coarse = witness["fine_evolution"], witness["coarse_evolution"]
    rows = fine["rows"]
    require(fine["completed"] and coarse["completed"]
            and len(rows) == fine["requested_steps"]+1
            and fine["requested_steps"] == 2*coarse["requested_steps"]
            and fine["coordinate_duration"] == coarse["coordinate_duration"]
            and all(r["finite"] and r["inside_persistence_domain"]
                    and r["boundary_lapse"] > 0 for r in rows), "positive duration witness")
    # Reconstruct only the archived clock quadrature from its saved samples.
    proper = 0.
    for before, after in zip(rows, rows[1:]):
        dt = after["coordinate_time"]-before["coordinate_time"]
        proper += dt*(before["boundary_lapse"]+after["boundary_lapse"])/2
        require(dt > 0 and isclose(proper, after["child_proper_time"], rel_tol=1.e-12),
                "saved boundary clock")
    require(isclose(proper, fine["child_proper_duration"], rel_tol=1.e-12)
            and max(r["maximum_constraint_residual"] for r in rows)
            == fine["maximum_constraint_residual"] < 1.e-10, "saved constraint history")
    return {
        "scope": "finite N12 retained cap, outgoing center and numerical fine endpoint",
        "source": {
            "root_ball_radius": ball["radius"],
            "center_exact_root": False,
            "coarse_fine_relative_difference": witness["coarse_fine_relative_difference"],
            "coarse_fine_R4_difference": abs(boundary(coarse["final_state"])["R4"]
                                             - boundary(end)["R4"]),
            "coordinate_duration": fine["coordinate_duration"],
            "boundary_proper_duration": fine["child_proper_duration"],
            "max_constraint_residual": fine["maximum_constraint_residual"],
            "max_Dirac_condition": fine["maximum_Dirac_condition_number"],
            "intermediate_diagnostic_rows": len(rows)-2,
        },
        "birth": _sample(start), "fine_endpoint": _sample(end),
        "proper_profile_refitted": False, "charged_feedback_in_archive": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
