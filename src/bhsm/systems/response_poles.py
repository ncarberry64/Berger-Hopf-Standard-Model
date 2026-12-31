"""Mass, residue and soft magnetic projections on the same two-channel legs."""
from fractions import Fraction as Q
from math import isfinite

from .phase_bounds import box, check


def _bounds(**values):
    return {key: box(value).decimal(18) for key, value in values.items()}


def soft(mass, left_log_slope, right_log_slope, odd_log_slope, transverse):
    """Pole units, slopes in squared momentum. Transverse is before the residue."""
    check(mass > 0 and all(isfinite(v) for v in
          (mass, left_log_slope, right_log_slope, odd_log_slope, transverse)), "real rest pole")
    h = mass**2*(left_log_slope+right_log_slope)
    u = 2*mass**2*odd_log_slope-h
    norm = 1-u
    check(norm > 0 and isfinite(norm), "positive pole normalization")
    return dict(charge=1., inverse_residue=norm, kinetic_slope=h, ward=u/norm,
                transverse=transverse/norm, anomaly=(u+transverse)/norm)


def _screen(e, mu, floor):
    """Only the charge calibration and a necessary spectral-gap condition are used."""
    check(0 < e < mu < Q(1, 2) and floor > 0, "ordered light slots")
    ceiling = 2*e/(1-e)
    return _bounds(e_tau=e, mu_tau=mu, electron_ward_ceiling=ceiling,
                   electron_transverse_floor=floor-ceiling,
                   electron_fraction_floor=1-ceiling/floor,
                   electron_gap_mass_ceiling_if_no_remainder=e*(1+2/floor),
                   muon_gap_mass_ceiling_if_no_remainder=mu*(1+2/floor))


def _joint(w, e, mu, floor, joint):
    """The low-center triangle with dispersion of the chirality-changing numerator."""
    gap = w-mu-(1-w)*e
    lower = joint["low_centers"]
    lo, hi = map(Q, lower["signed_gap"])
    check(0 < lo <= gap <= hi and hi-lo < Q(1, 10**16), "inconsistent charged mass gap")
    forced = (2*gap-(1-w)*e*(2*e/(1-e)))/mu
    check(forced > 0, "forced negative muon Ward part")
    return _bounds(gap=gap, tau_slope_floor_if_all_ward_parts_zero=gap/w,
                   muon_ward_ceiling_if_tau_slope_zero=-forced/(1+forced),
                   muon_transverse_floor_if_tau_slope_zero=floor+forced/(1+forced))


def audit(operation_muon, charged_results):
    """Forward constraints first, archived comparison second. No physical pole data."""
    op = operation_muon
    family = op["family"]
    check(op["passed"] and op["calibration"]["source"] == "Rb2020"
          and not op["measured_lepton_mass_input_to_projection"] and not op["anomaly_input"]
          and op["physical_anomaly"] is None and not op["older_subtotal_used"]
          and family["slots"] == [[0, 0], [5, 2], [9, 3]], "original charged slots")
    z = Q(op["alpha_over_pi"])
    universal = Q(op["coefficients"]["universal_two"])
    check(universal < 0 and 0 < z < -1/(4*universal), "local magnetic calibration")
    floor = z/2+z*z*universal
    e0, mu0 = (Q(family[name]) for name in ("e_tau", "mu_tau"))
    w = (mu0-e0)/(1-e0)
    forward = _screen(e0, mu0, floor)
    thresholds = _bounds(two_loop_floor=floor, mass_over_gap_floor_if_no_remainder=floor/(2+floor),
                         vertex_weight=w)
    joint = charged_results["joint"]
    lo, hi = map(Q, joint["before_comparison"]["vertex_weight"])
    check(lo <= w <= hi and not joint["physical_prediction"], "same two vertices")
    ref = op["post_comparison"]
    check(ref["inputs_to_projection"] is False, "held-out comparison")
    e, mu = (Q(ref[name]) for name in ("e_tau", "mu_tau"))
    tested = _screen(e, mu, floor)
    link = _joint(w, e, mu, floor, joint)
    return dict(status="conditional charged pole and magnetic bounds",
                assumptions=["stable simple charged poles, same clock and renormalization",
                             "parity-even soft projection in the symmetric Ward convention",
                             "positive block measure with common gap above tau",
                             "ratio-independent floor for the local lepton truncation through two loops",
                             "joint test only: affine zero-frequency numerator and low kinetic centers"],
                thresholds=thresholds, tree_ratios=forward, archived_ratios=tested,
                joint_low_centers=link, empirical_reference="Operation Muon archived mass ratios only",
                relative_error=None, physical_prediction=False, physical_poles_derived=False,
                physical_anomalies=None)
