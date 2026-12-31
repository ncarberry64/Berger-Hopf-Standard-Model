"""Two manuscript checks. Inputs are manuscript numbers, not external data."""
from math import cos, exp, log, pi, sin

from .gap_metric import require


def laplacian(chi, monopole, projected_dipole, radius):
    """Spatial scalar, its unit-sky Laplacian and full spatial Laplacian."""
    require(0 < chi < pi and radius > 0, "regular sphere chart")
    c, s = cos(chi), sin(chi)
    f = monopole*c+projected_dipole*s
    df = -monopole*s+projected_dipole*c
    ddf = -f
    sky = -2*projected_dipole*s
    return f, sky, (ddf+2*c/s*df+sky/s**2)/radius**2


def canonical_squared(vertex, kinetic):
    """One positive kinetic coefficient and a fixed source convention."""
    require(kinetic > 0, "positive photon kinetic coefficient")
    return vertex**2/kinetic


def audit(symbol):
    for a, b in ((1., 0.), (0., 1.), (.37, -.41)):
        for chi in (.31, 1.74, 2.89):
            f, _, full = laplacian(chi, a, b, 2.)
            require(abs(full+3*f/4) < 1e-14, "radial contribution to dipole")
    witness = symbol["cutoff_halving_witness"]
    ratio = witness["electric_integral"]/witness["magnetic_integral"]
    require(abs(ratio-witness["derivative_ratio"]) < 1e-12 and ratio < .91
            and not symbol["claim_boundary"]["physical_photon_pole_derived"],
            "retain the finite-cutoff scope of the earlier symbol test")
    start, end, log_interval = 12*pi**2, 137.036, 12.1
    beta = (end/start-1)/log_interval
    require(abs(start*(1+beta*log_interval)-end) < 1e-12, "calibration")
    # For this control only, hold the vertex fixed within each convention.
    # Both branches are normalized at the SAME starting inverse alpha.
    c1 = 4*pi/canonical_squared((4*pi)**.5/start, 1/end)
    c2 = 4*pi/canonical_squared((4*pi)**.5, end)
    require(abs(c1-start**2/end) < 1.e-12 and abs(c2-end) < 1.e-12, "common start")
    later = 1+(start-1)*exp(-.013*log_interval)
    required_beta = -log((end-1)/(start-1))/log_interval
    require(later < start < end and required_beta < 0, "direction of running")
    return dict(
        spatial=dict(unit_eigenvalue=3, multiplicity=4, sky_dipole_eigenvalue=2,
                     sky_dipole_multiplicity=3, includes_radial_factor=True),
        fine_structure=dict(
            source="NightCrawler HARA-FSC v1.0 C sections 1, 3, 4 and B appendix",
            geometric_inverse_fraction=round(start, 10), target_inverse_fraction=end,
            assumed_log_interval=log_interval, calibrated_beta=round(beta, 10),
            fixed_vertex_control_after_separate_initial_matching={
                "kinetic_Xi_inverse_alpha": round(c1, 10),
                "kinetic_reciprocal_Xi_inverse_alpha": end,
                "signed_relative_difference_first_vs_target": round(c1/end-1, 10),
                "signed_relative_difference_second_vs_target": 0.,
                "second_uses_target": True},
            revised_logistic_if_same_identification={
                "beta_as_stated": .013, "inverse_low": round(later, 10),
                "signed_relative_difference_vs_target": round(later/end-1, 10),
                "beta_needed_if_fitted": round(required_beta, 10)},
            same_vertex_and_fraction_equivalent=False,
            earlier_finite_cutoff_derivative_ratio=round(ratio, 10),
            physical_kinetic_coefficient_selected=False),
        scope="manuscript consistency and normalized comparison only",
        empirical_reference=None, relative_error=None, physical_prediction=False)
