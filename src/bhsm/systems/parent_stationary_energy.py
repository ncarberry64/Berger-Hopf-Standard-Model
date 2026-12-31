"""Matched stationary optical energies with a moving layer and raw directional stress."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from .exchange_levels import Levels
from .gap_metric import require
from .lepton_optical import scales
from .organize_flow import Response, environment
from .preparation_waves import Waves

ARCHIVE = "artifacts/systems/level_exchange.json"
DIGEST = "7fe190f65ca51eea051c0d4d498b2f48180f36bd5fc4930f59791230249f4a5a"


def saved():
    raw = (Path(__file__).resolve().parents[3]/ARCHIVE).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == DIGEST, "stationary branch archive")
    return json.loads(raw)


def model(electron, x, degree=7, order=10, empty=False):
    """The compensating inventories vanish with the occupation, not with the charge."""
    control = electron["results"]["hopf"]["local_static"]
    params = {"results": {"hopf": {"local_static": {**control, "mR": x}}}}
    l = environment(params, 5, degree, order)
    if empty:
        l.inventory = 0.
        l.start.fill(0.)
        l.history.fill(0.)
        l.speed = 0.
    return Response(l)


def inputs(response, state):
    l = response.layer
    sources = l.sources(state)
    a, b = response.shifts(sources[2]/l.unit)
    load = response.stress.evaluate(state, np.zeros(4))[0]
    return sources, a, b, -response.shape@load


def matrix(response, levels, state):
    """Field vertices in the same column basis as the free massive operator."""
    l = response.layer
    x, a, b, d = inputs(response, state)
    p = l.r.unpack(state)[2]
    v = levels.channels(x, p, a, b, d)[1:].sum(axis=0)
    return levels.p@v@levels.p.T


def solve(response):
    """Reconstruct the positive 6.5 column and field by the saved simultaneous map."""
    l = response.layer
    levels = Levels(l)
    index = int(sum(levels.e < 6.5))
    r = l.r
    c = r.a.seed.copy()
    p = np.zeros(r.a.field_order)
    for _ in range(25):
        state = np.r_[c, 0*c, p, 0*p]
        x, a, b, d = inputs(response, state)
        h = r.base+matrix(response, levels, state)
        e, v = np.linalg.eigh(h)
        col = v[:, index]*np.sign(v[0, index])
        flow = l.rate(state, x, (a-b)/l.unit, e[index])+response.stress.evaluate(state, d)[1]
        step = flow[-len(p):]/r.omega2
        if max(np.linalg.norm(col-c), np.linalg.norm(step)) < 2.e-13:
            require(max(abs(flow)) < 1.e-9 and 1-(c@r.a.seed)**2 < .15**2
                    and p@(r.omega2*p) < .09**2*r.a.lam, "stationary charged saddle")
            return state, e[index]
        c, p = col, p+step
    raise ValueError("stationary pair did not converge")


def ledger(response, state, occupied=True):
    """Rebuild both skies, local boundary motion and tensor energy before subtraction."""
    l = response.layer
    m, skin, w = l.loop, l.skin, Waves(l)
    sources, a, b, d = inputs(response, state)
    _, left, right, v = l.prepared(state)
    first, second = l.shifted(sources[2], m.bulk@left, m.bulk@right, v)
    speed = v+skin.c@first
    winding = l.r.a.n if occupied else 0.
    rigid = m.scale*np.array([m.bulk[0]@left+l.mass*v[0], m.bulk[0]@right])
    require(max(abs(rigid+[winding, -winding])) < 1.e-10, "total angular inventory")
    # A steady angular distribution has zero incident mismatch at every latitude.
    angular = [first-a, second-b, speed[1:], left-skin.u@v,
               m.rot@(left+m.k@a), m.rot@(right+m.k@b), (right+l.start)[l.mean]]
    require(max(np.linalg.norm(x) for x in angular) < 1.e-10, "return and layer closure")
    load = response.stress.evaluate(state, d)[0]
    shape = d/w.scale
    free = (abs(w.rot).sum(axis=0) > 0) | (w.split > 0)
    sky = -free.astype(float)*(w.k@shape)
    force = w.freq2*shape+w.scale*load+w.k.T@w.bulk@sky
    require(max(abs(force)) < 1.e-10 and max(abs(w.split*(sky+w.k@shape))) < 1.e-10
            and max(abs(w.rot@(sky+w.k@shape))) < 1.e-10, "bulk pressure and shear")
    bare = l.bare(state)
    angular_sky = .5*(left@m.bulk@left+right@m.bulk@right)
    material = .5*l.mass*(v@v)
    shift = .5*((first**2+second**2)@(1/m.a))
    stress_work = d@load
    tensor_sky = .5*sky@w.bulk@sky
    strain = .5*shape@(w.freq2*shape)
    coupling = shape@w.k.T@w.bulk@sky
    tensor = stress_work+tensor_sky+strain+coupling
    parent = angular_sky+material+shift+tensor
    total = bare+parent
    require(abs(tensor-.5*stress_work) < 1.e-10 and
            abs(total-response.minimum(state, sources[2]/l.unit)) < 1.e-10, "energy closure")
    return dict(bare=bare, angular_sky=angular_sky, material=material, shift=shift,
                pressure_work=stress_work, tensor_sky=tensor_sky, strain=strain,
                tensor_coupling=coupling, tensor_net=tensor, parent_with_coupling=parent,
                total=total, scaled_first=rigid[0], scaled_second=rigid[1],
                coordinate_rate=speed[0]/m.scale, relative_flex_norm=np.linalg.norm(v[1:])/m.scale,
                strain_norm=np.linalg.norm(d), norm_angular_source=np.linalg.norm(sources[2]))


def read(response):
    state, level = solve(response)
    result = ledger(response, state)
    l = response.layer
    c, _, _, _ = l.r.unpack(state)
    return dict(**result, frequency=level, x=l.r.a.mu, mass_slope=2*c@np.roll(c, l.r.a.m),
                contrast=1-2*c@l.r.mass@c)


def branch_bound(electron, archive):
    """Extend the saved stationary derivative bounds to a common massive free basis."""
    control = archive["results"]["steady"]["control"]
    require(all(0 < s < cap for s, cap in zip(control["slope"], [.525, .072, .018], strict=True))
            and control["self_map"] < .071, "stationary response bounds")
    response = model(electron, 0.)
    l = response.layer
    levels = Levels(l)
    # The free spinors in both mass blocks have the same spatial column.
    # All other vertices are block diagonal. At zero potential the resulting
    # Hamiltonian correction is affine in the weight of the first block.
    norms = []
    for i in (0, l.r.a.m):
        state = np.zeros(l.size)
        state[i] = 1.
        norms.append(np.linalg.norm(matrix(response, levels, state), 2))
    gap = np.hypot(7.5, 1.501)-np.hypot(6.5, 1.501)
    require(max(norms) < .034 and gap > .977, "free branch and perturbation")
    width = .034+.15*.525+.09*.072
    factor = max((.525+.072)/(.977-2*width), 2*.072+.018)
    require(width < .12 and width/(.977-width) < .15 and factor < .81, "branch contraction")
    return dict(free_gap_lower=.977, potential_norm_upper=.12, projector_radius=.15,
                field_radius=.09, contraction_upper=.81, max_mass_times_radius=1.501,
                interval_certified=False)


def rounded(row):
    return {k: float(f"{v:.11g}") if abs(v) > 1.e-14 else 0. for k, v in row.items()}


def audit(electron, muon, exchange=None):
    """Use the saved +6.5 branch and its pressure bounds, without a trajectory replay."""
    archive = saved() if exchange is None else exchange
    bound = branch_bound(electron, archive)
    reference = next(row for row in archive["results"]["steady"]["branches"] if row["level"] == 6.5)
    x = scales(electron, muon)
    require(0 < x["e"] < x["mu"] < x["tau"] <= bound["max_mass_times_radius"], "branch interval")
    empty = model(electron, 0., empty=True)
    baseline = ledger(empty, np.zeros(empty.layer.size), occupied=False)
    require(max(abs(v) for v in baseline.values()) == 0., "unoccupied perturbation")
    cases = {}
    for name, mass in x.items():
        row = read(model(electron, mass))
        refined = read(model(electron, mass, 9, 12))
        require(max(abs(refined[k]-row[k]) for k in row) < 1.e-8, "higher resolution")
        step = .0002
        lo, hi = (read(model(electron, mass+t))["total"] for t in (-step, step))
        require(abs((hi-lo)/(2*step)-row["mass_slope"]) < 1.e-9, "stationary derivative")
        cases[name] = row
    e, m = cases["e"], cases["mu"]
    for old, new in (("live", "total"), ("contrast", "contrast"), ("angular", "norm_angular_source"),
                     ("frequency", "frequency")):
        require(abs(e[new]-reference[old]) < 6.e-8, "saved electron summary")
    width = bound["potential_norm_upper"]
    bound_delta = (m["x"]-e["x"])*(m["x"]+e["x"]+2*width)/(6.5-width)
    delta = m["total"]-e["total"]
    require(0 < delta < bound_delta and 0 < m["mass_slope"] < 2, "mass sensitivity")
    pair = rounded(dict(total_difference=delta, representative_ratio=m["total"]/e["total"],
                        bare_difference=m["bare"]-e["bare"],
                        parent_difference=m["parent_with_coupling"]-e["parent_with_coupling"],
                        bound_difference=bound_delta, bound_ratio=1+bound_delta/e["total"]))
    # The common parent offset and any common clock conversion cancel in this ratio.
    for key in ("total_difference", "bare_difference", "parent_difference"):
        pair[key] = round(pair[key], 12)
    tau = cases["tau"]
    high = np.hypot(6.5, bound["max_mass_times_radius"])+width
    require(m["x"] < width < tau["x"], "split at the sign change")
    lower = (tau["x"]-width)**2/high-(width-m["x"])**2/(6.5-width)
    spacing = delta/(tau["total"]-m["total"])
    require(lower > .28 and 0 < spacing < bound_delta/lower < .017,
            "stationary spacing bound")
    ref = float(muon["post_comparison"]["spacing_ref"])
    require(ref > 0, "positive archived spacing")
    return dict(status="conditional stationary optical response", assumptions=[
                    "fixed common optical clock and unit radius with n=5 and raw tensor loads",
                    "occupation and rigid compensation removed together to keep total momentum zero",
                    "same static layer and isotropic parent reference, cost of formation omitted",
                    "first positive branch with stationary relative velocities and rigid drift",
                    "saved finite matrix bounds, no directed rounding or continuum proof"],
                archive=ARCHIVE, branch=bound, empty=rounded(baseline),
                cases={k: rounded(v) for k, v in cases.items()}, mu_minus_e=pair,
                slope_check_error_below=1.e-9, resolution_change_below=1.e-8,
                spacing=round(spacing, 10), spacing_upper=.017,
                empirical_reference={"operation_muon_post_comparison_spacing": ref},
                relative_error=round(spacing/ref-1, 9), physical_prediction=False,
                stability_derived=False, pole_mass_derived=False, global_minimum=False)
