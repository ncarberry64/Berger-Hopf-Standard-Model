"""Structural inversions and registry tests for offset and twisted carbon layers."""
from hashlib import sha256
from io import BytesIO
from math import cos, fsum, pi, sin, sqrt, asin, degrees
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

WORKBOOKS = {
    "Fig4": ("cd32b6f81189b2732c33b907f6befdd110c8528719fb8ee92a285dad0e4347ff", {"Fig4": 1}),
    "supplement": ("394692b64baa1b029f53a4f8afd51013faba03df52ae080c849eb363181a68d4",
                   {"S12": 15, "S13": 18}),
}
TWIST = {"Fig4": "near 1", "S12": "1", "S13": "2.8"}
A_NM = .246
BOHR = 9.2740100657e-24  # J/T, CODATA 2022 central value
AB = (1/3, 1/3)
SP = (.5, 0.)


def check(test, msg):
    if not test:
        raise ValueError(msg)


def fmt(x):
    return format(x, ".10g")


def _sheet(book, index):
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    strings = ["".join(x.itertext()) for x in ET.fromstring(book.read("xl/sharedStrings.xml"))]
    tree = ET.fromstring(book.read(f"xl/worksheets/sheet{index}.xml"))
    for row in tree.iter(ns+"row"):
        yield {c.get("r")[0]: strings[int(c.findtext(ns+"v"))] if c.get("t") == "s"
               else "".join(c.itertext()) for c in row}


def _scan(book, sheet, label):
    import numpy as np
    from scipy.spatial import cKDTree

    rows = list(_sheet(book, sheet))[1:]
    stats = list(_sheet(book, sheet+2))[1:]
    xy = np.array([[float(r[k]) for k in "CD"] for r in rows])
    z = np.array([float(r["E"]) for r in rows])
    upper = np.array([r["A"] == "upper" for r in rows])
    keep = np.array([r["I"] == "1" for r in rows])
    stacking = np.array([r["H"] for r in rows])
    other = np.empty(len(z), dtype=int)
    for side in [upper, ~upper]:
        own = np.flatnonzero(side)
        check([int(rows[i]["B"]) for i in own] == list(range(len(own))), "index order")
        match = cKDTree(xy[~side]).query(xy[side])[1]
        check(np.array_equal(match, [int(rows[i]["F"]) for i in own]), "planar assignment")
        other[own] = np.flatnonzero(~side)[match]
    top = np.where(upper, np.arange(len(z)), other)
    bottom = np.where(upper, other, np.arange(len(z)))
    gap = z[top]-z[bottom]
    check(np.all(gap > 0) and np.max(abs(gap-[float(r["G"]) for r in rows])) < 1e-10,
          "signed vertical spacings")
    groups = {}
    for ref in stats:
        code = ref["A"]
        idx = (stacking == code) & keep
        a = gap[idx]
        check(len(a) == int(ref["B"]) and abs(a.mean()-float(ref["C"])) < 1e-10
              and abs(a.std()-float(ref["D"])) < 1e-10, "published statistics")
        pairs = sorted(set(zip(top[idx], bottom[idx])))
        groups[code] = {
            "rows": len(a), "unique_pairs": len(pairs),
            "gap_pm": fmt(100*a.mean()), "sd_pm": fmt(100*a.std()),
            "upper_pm": fmt(100*z[top[idx]].mean()), "lower_pm": fmt(100*z[bottom[idx]].mean()),
            "unique_pair_gap_pm": fmt(100*fsum(z[i]-z[j] for i, j in pairs)/len(pairs)),
        }
    check(set(groups) == {"AA", "AB", "SP"}
          and sum(g["rows"] for g in groups.values()) == int(keep.sum()), "class totals")
    return {"atom_rows": len(rows), "selected": int(keep.sum()),
            "nominal_twist_degrees": TWIST[label], "classes": groups}


def extract(directory):
    """Verify source bytes before reading cells. Network access is never needed."""
    scans = {}
    for name, (expected, tables) in WORKBOOKS.items():
        raw = (Path(directory)/(name+".xlsx")).read_bytes()
        check(sha256(raw).hexdigest() == expected, "changed input workbook "+name)
        with ZipFile(BytesIO(raw)) as book:
            for key, index in tables.items():
                scans[key] = _scan(book, index, key)
    return {"doi": "10.1038/s41563-026-02817-x", "scans": scans,
            "workbook_sha256": {k: v[0] for k, v in WORKBOOKS.items()}}


def period_nm(deg):
    factor = 2*abs(sin(deg*pi/360))
    check(factor > 0, "aligned sheets have no finite twist period")
    return A_NM/factor


def contrast(group):
    def diff(key):
        return float(group["AA"][key])-float(group["AB"][key])
    up, low = diff("upper_pm"), diff("lower_pm")
    check(abs(diff("gap_pm")-(up-low)) < 3e-7, "paired gap decomposition")
    return {k: fmt(v) for k, v in {
        "AA_minus_AB_pm": diff("gap_pm"), "deduplicated_pm": diff("unique_pair_gap_pm"),
        "AA_minus_SP_pm": float(group["AA"]["gap_pm"])-float(group["SP"]["gap_pm"]),
        "upper_pm": up, "lower_pm": low, "midplane_pm": (up+low)/2,
    }.items()}


def inverse(near, far):
    """Conditional screen, constant registry load and one Fourier mode per scan."""
    def d(x):
        return float(x["AA_minus_AB_pm"])
    ratio = d(far)/d(near)
    r = period_nm(1)/period_nm(2.8)
    check(1/r**4 < ratio < 1, "no finite positive bending-only inverse")
    w = (1-ratio)/(ratio*r**4-1)
    q = 4*pi/(sqrt(3)*period_nm(1))
    def above_ab(v):
        return d(v)-float(v["AA_minus_SP_pm"])
    pred = ratio*above_ab(near)
    ref = above_ab(far)
    return {
        "ratio": fmt(ratio), "tension_only_ratio_floor": fmt(1/r**2),
        "bend_only_dimensionless_load_ratio_Dq4_over_K_at_1deg": fmt(w),
        "effective_bending_length_nm": fmt(w**.25/q),
        "independent_shape_test_SP_minus_AB_pm": {
            "calculated": fmt(pred), "reference": fmt(ref),
            "absolute_miss_pm": fmt(abs(pred-ref)), "relative_error": fmt(abs(pred/ref-1)),
            "status": "one amplitude misses central values, tiny reference relative to spreads"},
        "status": "two-point conditional inversion across scans, no measured elastic constant",
    }


def star(s, order=1):
    u, v = s
    if order == 3:
        a, b = u-v, u+2*v
    else:
        check(order in (1, 4), "unknown harmonic")
        a, b = sqrt(order)*u, sqrt(order)*v
    return fsum(cos(2*pi*t) for t in (a, b, a+b))


def interpolate(aa, ab, sp, order):
    """Treat class means as point values only for this identifiability example."""
    c = 2*(aa-ab)/9
    b = (ab+c/2-sp)/4
    if order == 3:
        return (aa-3*(c+b), c, b)
    check(order == 4, "second shell required")
    return (aa-3*c, c+b, -b)


def height(s, params, order):
    h, a, b = params
    return h+a*star(s)+b*star(s, order)


def covariance(s, params, order):
    _, a, b = params
    return (a*a*star(s)+b*b*star(s, order))/2


def slide(aa, ab, sp):
    models = {}
    for order in (3, 4):
        params = interpolate(aa, ab, sp, order)
        for s, value in [((0, 0), aa), (AB, ab), (SP, sp)]:
            check(abs(height(s, params, order)-value) < 1e-9, "class interpolation")
        v = covariance((0, 0), params, order)
        shifted = covariance(AB, params, order)
        q = 4*pi/(sqrt(3)*period_nm(1))
        models[str(order)] = {
            "mean_and_two_amplitudes_pm": list(map(fmt, params)),
            "interface_variance_pm2": fmt(v), "AB_slide_covariance_pm2": fmt(shifted),
            "AB_slide_correlation": fmt(shifted/v),
            "SP_slide_covariance_pm2": fmt(covariance(SP, params, order)),
            "SP_over_AB_moment_change_for_bilinear_response": fmt(
                (v-covariance(SP, params, order))/(v-shifted)),
            "AB_slide_rms_mismatch_pm": fmt(sqrt(2*(v-shifted))),
            "rms_gradient_at_1deg_pm_per_nm": fmt(q*sqrt(1.5*(params[1]**2+order*params[2]**2))),
        }
    single = ab+(aa-ab)/9
    return {
        "first_harmonic_SP_pm": {
            "calculated": fmt(single), "reference": fmt(sp), "relative_error": fmt(abs(single/sp-1)),
            "absolute_miss_pm": fmt(abs(single-sp))},
        "two_shell_models": models,
        "status": "Fig4 class centers as point values, rigid registry, identical interfaces",
        "trilayer_measurement": None, "trilayer_relative_error": None,
    }


def magnetic():
    area, density = 130, 2.36e12
    period = sqrt(2*area/sqrt(3))
    unit = BOHR/(area*1e-18)*1e9
    return {
        "source": "https://arxiv.org/pdf/2006.08053#page=2",
        "temperature_K": "2.1", "trained_mT": [-200, 200], "read_mT": 22,
        "area_nm2": area, "density_cm_inverse_squared": fmt(density),
        "nominal_filling": fmt(density*area*1e-14),
        "area_inferred_period_nm": fmt(period),
        "ideal_twist_deg_from_area": fmt(degrees(2*asin(A_NM/(2*period)))),
        "ideal_pattern_shift_one_bond_nm": fmt(period/sqrt(3)),
        "reported_peak_muB_per_cell": [2, 4], "spin_only_scale_at_filling_three_muB": 1,
        "equivalent_cell_loop_nA": [fmt(2*unit), fmt(4*unit)],
        "residual_equivalent_nA_at_low_peak_after_spin_allowance": fmt(unit),
        "observed_loop_current_nA": None, "relative_error": None,
        "status": "different bilayer sample, published magnetization inversion, assumed loop area",
    }


def audit(data):
    scans = data["scans"]
    deltas = {k: contrast(scan["classes"]) for k, scan in scans.items()}
    return {
        "source": data["doi"],
        "status": "reconstructed height contrasts with separate transport and magnetic comparisons",
        "atom_rows": sum(x["atom_rows"] for x in scans.values()),
        "selected": sum(x["selected"] for x in scans.values()),
        "contrasts": deltas,
        "assumptions": [
            "relative heights in pm, no independence of atom rows",
            "nominal twists only, both small angles taken as 1 degree for sensitivity",
            "rigid registry with lattice constant 0.246 nm for period and offset calculations",
            "no shared sample or absolute height calibration across magnetometry and microscopy",
        ],
        "period_nm": {str(d): fmt(period_nm(d)) for d in (1, 2.8)},
        "elastic_screen": {k: inverse(deltas[k], deltas["S13"]) for k in ("S12", "Fig4")},
        "offset_test": slide(*(float(scans["Fig4"]["classes"][k]["gap_pm"])
                               for k in ("AA", "AB", "SP"))),
        "magnetic_cell": magnetic(),
        "spacetime_compression_measured": False, "knot_geometry_selected": False,
        "magnetism_derived_from_spacing": False,
    }
