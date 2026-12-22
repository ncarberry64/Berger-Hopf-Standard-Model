"""External Hopf-soliton comparison. No charge or model coefficient is imported."""
from fractions import Fraction as Q
from math import sin


# Specific Zenodo deposits. Digests refer to the reviewed PDF files.
SOURCES = {
    "electron": ("22966145", "Toroidal_Electron_Full_Paper.pdf",
                 "d276a2fdb6cb59f5893ab85612f20e014e06825c574e016b0873161f25fb3f37"),
    "gauged": ("20963184", "The Gauged Faddeev-Niemi Soliton - g-Factor and Magnetic Moment.pdf",
               "a4d059cddb40353caa98b307991bc508cda369285e682f4fa840df16b1d8cc73"),
    "current": ("19625984", "Antenna_Impedance.pdf",
                "3ab62f82a8d39614f9b6a97f07981d5bb17c6bbb5bd6c902189c6da44245e564"),
    "materials": ("22136864", "Condensed Matter Analogs of Hopf Vacuum Solitons.pdf",
                  "cc0cb6e5e6a6056bb120f4058ca8012479eaeab44dbca5db540b9ab67137d445"),
}


def shifted_helicity(t, hopf=1):
    """Paper on gauging, Eq. 6.5, along e a = t A_H on a closed three-sphere."""
    if type(hopf) is not int:
        raise ValueError("integer bare Hopf sector required")
    return (1-Q(t))**2*hopf


def rotation_weight(first, second):
    """Charge of n1+i n2 = 2 conjugate(z1) z2 under a diagonal phase."""
    return Q(second)-Q(first)


def wave_divergence(x, y, amplitude):
    """Leading divergence of F_0i from the two light waves, full area-form convention."""
    return amplitude**2*sin(y-x)


def weighted_density_change(depth):
    """Torus average of cos(x)cos(z) times the local gauge change, in units 1/(4 pi²)."""
    if not 0 < depth < 1:
        raise ValueError("use a nonsingular texture with 0 < depth < 1")
    return Q(depth)/8


def texture_energy(p, q, k2, k4):
    """Period mean in the two-term comparison, using unnormalized azimuth p x, q y."""
    if not (p > 0 and q > 0):
        raise ValueError("two nonzero positive wave numbers required for the period mean")
    p2, q2 = Q(p)**2, Q(q)**2
    return Q(k2)*(p2+q2/2)/2 + Q(k4)*p2*q2/4


def mixed_difference(energy, p, r, q, s):
    """Mixed finite difference. Normalize only under the two-term hypothesis."""
    if p == r or q == s:
        raise ValueError("distinct positive wavenumbers required on both axes")
    if min(p, r, q, s) <= 0:
        raise ValueError("positive wavenumbers required")
    delta = energy(p, q)-energy(p, s)-energy(r, q)+energy(r, s)
    return delta, 4*delta/((Q(p)**2-Q(r)**2)*(Q(q)**2-Q(s)**2))


def audit():
    # All rational examples are controls on the algebra, not inferred parameters.
    points = (Q(0), Q(1, 2), Q(1))
    helicity = {str(t): str(shifted_helicity(t)) for t in points}
    delta, inferred = mixed_difference(lambda p, q: texture_energy(p, q, 3, 5), 2, 1, 3, 1)
    return {
        "status": "external comparisons and algebraic counterexamples only",
        "deposits": {k: {"doi": "10.5281/zenodo."+i, "pdf": fn, "sha256": sha}
                     for k, (i, fn, sha) in SOURCES.items()},
        "assumptions": [
            "unit CP1 lift, one smooth target sphere and trivial electromagnetic bundle",
            "static time-independent lift for the zero electric flux example",
            "two nonparallel scalar waves for the leading divergence test",
            "dimensionless synthetic texture energies at fixed coefficients, full periods",
        ],
        "static": {"bare_H": 1, "gauss_charge_in_e": 0, "postulated_charge_in_e": 1,
                   "status": "different quantities, no Gauss-law identification"},
        "berry_curvature_over_target_area_form": "1/2",
        "area_form_wave_divergence_over_amplitude_squared_at_x0_y_pi_over_2": 1,
        "target_charge": {"common_weights_1_1": str(rotation_weight(1, 1)),
                          "relative_weights_0_1": str(rotation_weight(0, 1))},
        "zero_monopole_flux": {"input": "e a = t A_H, bare H = 1",
                               "shifted_helicity_by_t": helicity},
        "gauge_change": {"depth": "1/2", "unweighted_average": 0,
                         "weighted_mean_times_4pi_squared": str(weighted_density_change(Q(1, 2)))},
        "two_direction_test": {
            "p_choices": [2, 1], "q_choices": [3, 1], "input_k2": 3, "input_k4": 5,
            "mixed_difference": str(delta), "reconstructed_k4": str(inferred),
            "synthetic_relative_error": str(abs(inferred-5)/5),
            "status": "identifies k4 only within the stated functional",
        },
        "empirical_reference": None, "relative_error": None,
        "charge_from_linking_derived": False, "material_coefficient_transferred": False,
        "physical_prediction": False,
    }
