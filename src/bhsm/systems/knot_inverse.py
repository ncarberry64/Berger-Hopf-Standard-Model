"""Invert static Maxwell on the held flat Hopf spinor and test source constraints."""
from fractions import Fraction as Q
from math import atan, factorial, isfinite, pi, sqrt

from .gap_metric import ALPHA, CODATA, fmt, require


def inverse_profile(point):
    """Coulomb-gauge inverse curl at unit length and positive spatial hand.

    Axis +z. Multiply by g/L² for the generated signed field q B_s at X=L*point.
    """
    x, y, z = point
    t = x*x+y*y+z*z
    require(isfinite(t), "finite position required")
    d = 1+t
    if t < .01:
        # f=(r-atan(r))/r³, and h=f'(r)/r.
        f = sum((-t)**i/(2*i+3) for i in range(9))
        h = -sum(2*(i+1)*(-t)**i/(2*i+5) for i in range(9))
    else:
        r = sqrt(t)
        f = (1-atan(r)/r)/t
        h = (1/d-3*f)/t
    return (6*(x*z-y)/d**2+3*z*x*h,
            6*(y*z+x)/d**2+3*z*y*h,
            3*(1-t+2*z*z)/d**2+3*(f+z*z*h))


def mismatch_squared(gain):
    """Squared relative L² error in the field for constant aligned current."""
    require(isfinite(gain), "finite signed gain")
    mean = Q(2*factorial(3), factorial(4))
    second = Q(4*factorial(2), factorial(4))
    return 1-2*gain*mean+gain**2*second


def witness_bound_squared():
    """Lower bound on squared relative error for any pointwise aligned current."""
    a, b, c = 768, 168, 108
    x, y = 48, 18
    return Q(c*x*x-2*b*x*y+a*y*y, 18*(a*c-b*b))


def causal_bounds(charge_squared_over_Z):
    """One normalized Dirac leg. No other current or boundary field allowed."""
    ratio = charge_squared_over_Z
    require(isfinite(ratio) and ratio > 0, "positive finite q²/Z")
    g = ratio/(12*pi**2)
    any_shape = sqrt(3)*ratio/(16*pi**2)
    return {
        "q_squared_over_Z": fmt(ratio),
        "unit_chiral_gain": fmt(g),
        "constant_unit_chiral_relative_field_error": fmt(sqrt(mismatch_squared(g))),
        "seed_density_projection_ceiling": fmt(g/2),
        "arbitrary_density_projection_ceiling": fmt(any_shape),
        "arbitrary_density_relative_field_error_floor": fmt(max(0., 1-any_shape)),
        "absolute_occupation_needed_any_density_at_least": fmt(14*pi**2/ratio),
        "absolute_occupation_needed_seed_density_at_least": fmt(48*pi**2/ratio),
    }


def sourced_channels(u):
    """Symmetric overlap of two equal-width sourced fields, u=distance/(2L).

    Return the longitudinal, transverse and scalar channels in units of the
    coincident equal-axis field norm squared. Antisymmetric part projects out.
    """
    require(isfinite(u) and u >= 0, "finite nonnegative separation")
    t = u*u
    trace = 1/(1+t)**2
    if u < .1:
        longitudinal = sum(3*(i+1)*(-t)**i/(2*i+3) for i in range(10))
    else:
        longitudinal = 1.5*(atan(u)-u/(1+t))/u**3
    return longitudinal, (3*trace-longitudinal)/2, trace


def titanium_bound(spectrum):
    """Exact short-shell ceiling for arbitrary width and signed dipole amplitude."""
    labels = spectrum["reference_MHz"]
    near = labels["(0, 3)"]
    pad = spectrum["overlap_plus_dipole"]["input_stress_MHz"]
    first, second = labels["(2, -3)"], labels["(3, 2)"]
    slope = (second-first)*Q(13, 12)
    def line(eta):
        return first+slope*(eta-Q(1, 26))

    # Interpolation in the convex hull keeps the absolute perturbation <= pad.
    far_half = abs(line(Q(1, 2)))+pad
    trace_cap = max(abs(line(x)) for x in (Q(1, 3), Q(2, 3)))+pad
    rlo, rhi = Q(6, 5), Q(601, 500)
    require(rlo**2 < Q(13, 9) < rhi**2, "distance ratio")
    R = rhi**3
    scalar = max(R-1, Q(13, 9)**2-rlo**3)
    longitudinal = 3*R*(rhi-1)
    ceiling = R*far_half+trace_cap*(Q(9, 8)*scalar+longitudinal/4)
    require(ceiling < 95 < near-pad, "stress window does not exclude transfer")
    return {
        "source": spectrum["source"], "input_stress_MHz": pad,
        "status": "conditional exclusion, common width and two free signed coefficients",
        "in_plane_field_fraction_squared": ["1/2", "1"],
        "far_half_absolute_MHz_bound": str(far_half),
        "far_scalar_absolute_MHz_bound": str(trace_cap),
        "short_absolute_MHz_ceiling": str(ceiling),
        "short_absolute_MHz_below": 95,
        "short_reference_MHz": near, "short_reference_low_endpoint_MHz": near-pad,
        "relative_error_lower_bound_in_window": fmt(1-float(ceiling)/(near-pad)),
        "stress_is_experimental_uncertainty": False,
    }


def audit(materials):
    results = materials["results"]
    mixed = results["spin_spacing"]
    slope = float(mixed["transfer"]["lower_slope_at_slow_endpoint"])
    require(slope > 4, "mixed slope screen")
    return {
        "status": "static flat inversion and conditional material screens",
        "assumptions": [
            "finite-energy Maxwell field on flat R³ with constant stiffness Z, no applied field",
            "single charge convention, positive-hand normalized Hopf seed, axis +z",
            "no assumption that a moving spinor is stationary or that orbital coherence persists",
            "the material comparison provisionally transfers the symmetric field overlap to splitting",
        ],
        "constant_aligned": {
            "best_unconstrained_gain": "3/2",
            "minimum_relative_error_squared": str(mismatch_squared(Q(3, 2))),
            "rest_relative_error_squared": str(mismatch_squared(0)),
            "axial_dipole_coefficient": "q v L/2",
            "absolute_vector_first_moment_finite_for_nonzero_v": False,
        },
        "arbitrary_aligned_relative_error_squared_floor": str(witness_bound_squared()),
        "causal_one_leg": {
            "structural_unit_charge_Z16": causal_bounds(1/16),
            "ordinary_low_energy_scale": causal_bounds(4*pi*ALPHA),
            "ordinary_scale_source": CODATA,
        },
        "titanium": titanium_bound(results["titanium_spectrum"]),
        "mixed_site": {
            "source": mixed["source"], "status": "fixed-width scalar, continuous fit assumed",
            "measured_fit_slow_endpoint_log_slope": fmt(slope),
            "sourced_trace_log_slope_supremum": 4,
            "relative_error_lower_bound": fmt(1-4/slope),
            "missing_log_slope_at_least": fmt(slope-4),
        },
        "full_physical_source_derived": False, "physical_prediction": False,
    }
