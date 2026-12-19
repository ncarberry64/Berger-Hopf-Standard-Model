"""After a simple crossing on the round slice, with Gauss and both Killing modes.

Each leg uses (upper+, upper-, lower+, lower-).  The signs label the
spatial eigenspinors. The orthogonal deficit is evolved, not frozen.
See docs/flow_winding.md for the uniform comparison and its limitations.
"""
from fractions import Fraction as Q
from math import pi

from .gap_metric import require, fmt


def moments(leg, h):
    """Coefficients of density (minus 1), gradient current and Killing current."""
    u, v, w, r = leg
    z = u.conjugate()*v+w.conjugate()*r
    a, b = u.conjugate()*r, v.conjugate()*w
    p, n = (u.conjugate()*w).real, (v.conjugate()*r).real
    return (2*z.real, 2*h*z.imag, -2*(a-b).imag, 2*h*(a+b).real,
            2*h*(p+n), 2*h*(p-n))


def sources(state):
    return tuple(x-y for x, y in zip(moments(state[:4], 1), moments(state[4:8], -1)))


def evolution(state, mu, g):
    """Coulomb projection. Last four entries are q*a, q*a' in both directions."""
    B, F, dB, dF = state[8:]
    C, D, _, _, T, U = sources(state)

    def leg(values, h):
        u, v, w, r = values
        z = g*(C-1j*h*D)/24
        p, n = 1.5-h*(B+F)/2, -1.5-h*(B-F)/2
        return (-1j*(mu*u+z*v+p*w), -1j*(mu*v+z.conjugate()*u+n*r),
                -1j*(-mu*w+z*r+p*u), -1j*(-mu*r+z.conjugate()*w+n*v))

    return (*leg(state[:4], 1), *leg(state[4:8], -1), dB, dF, g*T/2-4*B, g*U/2-4*F)


def _bound(time, mu_bound, g_bound):
    """Norm distance on each leg from massless, unloaded evolution."""
    return mu_bound*time+g_bound*(time/12+time*time/4)


def _window(label, end_bound, c2, s2, cs, mu_bound, g_bound):
    # Exact values for cos(theta)^2, sin(theta)^2 and their product, theta=3*t/2.
    require(c2+s2 == 1 and cs*cs == c2*s2, "trigonometric data")
    upper = (s2-4*cs)/9
    lower = (c2+4*cs)/9
    charge = (-8*(c2-s2)+8*cs)/9
    delta = _bound(end_bound, mu_bound, g_bound)
    # Each unloaded expectation changes by <= 3 times the window half-width.
    gap = min(abs(upper), abs(lower))-2*delta-Q(3, 200)
    contact = abs(charge)-4*delta-Q(3, 200)
    require(gap > 0 and contact > 0, "cannot separate the two rest components or charge")
    return {
        "center_tau": label, "tau_upper_bound": int(end_bound),
        "comparison_upper_lower_gaps": [str(upper), str(lower)],
        "loaded_gap_abs_lower_bound": str(gap),
        "minimum_rescaled_column_norm_lower_bound": str(2*gap/3),
        "absolute_charge_cosine_lower_bound": str(contact),
        "charge_cosine_sign": 1 if charge > 0 else -1,
        "relative_winding": int(lower < 0)-int(upper < 0),
    }


def audit(prior, electron, bubble):
    """Exact sign tests on windows. Floating diagnostics do not decide the result."""
    old = prior["results"]
    event = old["formation"]["formation"]
    A, b = Q(event["upper_amplitude"]), Q(event["lower_imaginary_amplitude"])
    require((A, b) == (Q(2, 3), -Q(1, 3)) and event["relative_winding_after"] == -1
            and event["upper_jacobian_at_event"] == "-4/27", "saved simple crossing")
    surface = electron["results"]["surface"]
    transport = bubble["results"]["transport"]
    q2_z = Q(old["localized_binding"]["controls"]["structural_unit_charge_Z16"]["q_squared_over_Z"])
    require(Q(surface["charged_leg_structural_charge"]) == -1 and q2_z == Q(1, 16)
            and surface["lowest_R_frequency"] == 2
            and not transport["maxwell_projection"]["invariant_subspace_of_loaded_Dirac"],
            "same electromagnetic control and omitted modes")
    mu = Q(transport["mu"])
    mu_bound, g_bound = Q(1, 2000), q2_z/9  # pi > 3
    require(0 < mu < mu_bound, "saved electron mass range")
    windows = [_window(label, Q(t), c2, s2, cs, mu_bound, g_bound)
               for label, t, c2, s2, cs in (
                   ("pi/6", 1, Q(1, 2), Q(1, 2), Q(1, 2)),
                   ("2 atan(7)/3", 1, Q(1, 50), Q(49, 50), Q(7, 50)),
                   ("pi/2", 2, Q(1, 2), Q(1, 2), -Q(1, 2)),
                   ("5 pi/6", 3, Q(1, 2), Q(1, 2), Q(1, 2)))]
    total_gap = b*b-2*_bound(Q(3), mu_bound, g_bound)
    sequence = [r["relative_winding"] for r in windows]
    require(total_gap > 0 and sequence == [-1, 0, 1, -1], "loss and return of winding")
    # Local checks on the projected generator at the event.
    state = (float(A), -float(A), 1j*float(b), 0, 1, 0, 0, 0, 0, 0, 0, 0)
    g = float(q2_z)/pi**2
    C, D, J, K, T, U = sources(state)
    rate = evolution(state, float(mu), g)
    # Exact polarization identity for a real quadratic form.
    plus = sources([x+y for x, y in zip(state, rate)])
    minus = sources([x-y for x, y in zip(state, rate)])
    dC, dD, _, _, dT, dU = [(x-y)/2 for x, y in zip(plus, minus)]
    require(abs(C-float(Q(event["charge_cosine_over_q_per_volume"]))) < 1.e-14 and
            D == K == T == U == 0 and abs(dC-3*J) < 1.e-14 and
            abs(dD-3*K-20*g/243) < 1.e-14 and dT > 0 and dU > 0, "initial moments")
    north = 2*C/(3*pi)
    saved = float(event["northern_charge_over_q"])
    require(abs(saved-north) < 1.e-10 and abs(2*dC/(3*pi)-2*J/pi) < 1.e-14,
            "signed northern cap normalization")
    return {
        "scope": "fixed round Coulomb projection with evolving opposite-spin reference deficit",
        "controls": {"mu": str(transport["mu"]), "q_squared_over_Z": str(q2_z),
                     "initial_transverse_field_and_velocity": "zero"},
        "time_over_R": ["0", "3"], "window_half_width": "1/200",
        "windows": windows, "relative_winding_sequence": sequence,
        "minimum_additional_rest_column_zero_events": 4,
        "occupied_plus_minus_gap_lower_bound": str(total_gap),
        "occupied_density_times_volume_lower_bound": str(total_gap**2/2),
        "archived_northern_charge_over_q": "-0.3772561614",
        "corrected_northern_charge_over_q": fmt(north),
        "initial_transverse_current_rates": [fmt(dT), fmt(dU)],
        "initial_continuity_error_cosine_and_axial": ["0", fmt(dD-3*K)],
        "initial_omitted_squared_norm_per_leg": fmt(3*(g*C/6)**2/16),
        "integrated_signed_charge_over_q": "0",
        "raw_local_continuity_exact": False, "unchanged_link_in_projection": False,
        "exact_periodicity_derived": False, "full_Dirac_Maxwell_solved": False,
        "physical_prediction": False,
    }
