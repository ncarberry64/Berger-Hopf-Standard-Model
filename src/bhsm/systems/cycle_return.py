"""Charge and current obstruction to a common return. See docs/cycle_return.md."""
from fractions import Fraction as Q
from math import ceil, factorial

from .gap_metric import require

W = C = Q("0.0005")
LAM = Q(".00317")
FB = Q(".017")
SPEED = Q(".999999")
DURATION = Q("6.4")
TRIAL = tuple(map(Q, (".45", ".08", ".012", ".002")))


def majorant(y, f, z, a):
    """Comparison rates in analytic norms (y,f) and ordinary RMS (z,a)."""
    m = FB+f
    spatial = (20+12*y)*y
    rms = (Q("11.36")+4*y)*z
    phi = Q(".005")+LAM*spatial/3+2*C*m
    vector = Q(".0041")+f/2
    dy = (Q("2.5")+3*y)*(W+phi+(1+3*W)*vector)
    df = 9*C*(f+2*FB)+LAM*((1+3*W)*spatial+30*W)
    dz = W+Q(".00212")+Q(".00173")+Q("1.42")*(
        LAM*rms/3+Q(".58")*C*m+W*Q(".00173")+(1+W)*a)
    da = LAM*((1+W)*rms+4*W)/2+C*m
    return dy, df, dz, da


def propagate():
    """Monotone interval comparison. Round each step up to multiples of 1e-12."""
    radius = Q(21, 20)
    require(radius*(1-DURATION/150) > 1 and max(6*W, 9*C) < Q(1, 150),
            "remaining analytic width")
    require(1/(32*Q("3.14")**2) < LAM and Q("1.42")**2 > 2
            and Q(".58")**2 > Q(1, 3), "Maxwell and norm constants")
    require(2*LAM/3 < Q(".00212")
            and (2*LAM/3)**2*2/3 < Q(".00173")**2, "free potentials")
    require(all(5*radius**2*rhs < bound for rhs, bound in [
        (Q(".00212")**2, Q(".005")**2), (Q(".00173")**2, Q(".0041")**2),
        (LAM**2*14/3, FB**2)]), "first-harmonic conversion")
    state = (Q(0),)*4
    unit = 10**12
    result = []
    for i in range(1, 641):
        box = tuple(v+b/100 for v, b in zip(state, TRIAL))
        rates = majorant(*box)
        require(all(r < b for r, b in zip(rates, TRIAL)), "comparison box")
        state = tuple(v+Q(ceil(r*unit/100), unit) for v, r in zip(state, rates))
        if i % 100 == 0 or i == 640:
            result.append(state)
    return result


def trig(x, cosine=False):
    """Rational Taylor value and uniform next derivative error."""
    return (sum((-1)**j * x**n/Q(factorial(n))
                for j in range(19) for n in [2*j+(not cosine)]),
            x**(37+(not cosine))/Q(factorial(37+(not cosine))))


def audit(recovery, restoration, induction, parent, finite):
    mu = Q(induction["mu0"])
    screen = finite["results"]["screened"]
    span = recovery["joint_conclusion"]["s_interval_open"]
    smax = Q(".000061")
    require(span == restoration["results"]["weights"]["degree_minus_one_open_interval"]
            and max(abs(Q(v)) for v in span) < smax
            and parent["results"]["antipodal"]["net_electric_charge"] == 0
            and parent["results"]["antipodal"]["phase_on_both_deficits"] == "pi"
            and Q(screen["mu0"]) == mu and Q(screen["q_squared_over_Z"]) == Q(1, 16),
            "unchanged two-level and common electric conventions")
    omega_min = 4/(4+mu**2)
    require(omega_min*(1-smax**2)*(1-mu**2) > SPEED,
            "joint lower bound for amplitude times beat frequency")
    history = propagate()
    one, end = Q(".0046"), Q(".0363")
    require(history[0][2] < one and history[-1][2] < end
            and Q("1.734")**2 > 3, "RMS errors")
    # Current bounds apply to the signed moment in the common spatial frame.
    dd = lambda z: 4*(1+z)*z
    dj = lambda z: 4*(Q("1.734")+z)*z/3
    require(dd(end) < Q(".154") and dj(end) < Q(".086")
            and dj(TRIAL[2]) < SPEED**2*Q(5, 6), "uniform and early separation")
    cosine, ce = trig(Q(1), True)
    sine, se = trig(Q(1))
    require(SPEED*(cosine-ce)-dd(one) > Q(".52")
            and cosine+ce+1-SPEED+dd(one) < Q(".56")
            and SPEED*(sine-se-(1-SPEED))-dj(one) > Q(".83"), "one-cycle mismatch")
    for n in range(1, 7):
        v, error = trig(Q(n))
        require(SPEED*(abs(v)-error-n*(1-SPEED))-dj(end) > Q(".055"),
                "current nonzero on prescribed cycle")
    # Monotonicity of cosine on [0,pi] and [pi,2pi], sine on [3pi/2,5pi/2].
    right, err = trig(Q("5.2"), True)
    require(max(cosine+ce+1-SPEED, right+err)+dd(end) < Q(".70"), "middle dipole")
    before, err = trig(Q("6.18"))
    after, err2 = trig(DURATION)
    require(-SPEED*(before+err)-dj(end) > Q(".016")
            and SPEED*(after-err2-DURATION*(1-SPEED))-dj(end) > Q(".029"),
            "directed current reversal")
    for tau in (Q("6.18"), DURATION):
        v, error = trig(tau, True)
        require(SPEED*(v-error-tau*(1-SPEED))-dd(end) > Q(".839"),
                "positive-side current reversal")
    return {
        "scope": "conditional obstruction to exact pattern recurrence in a fixed chart",
        "assumptions": ["antipodal launch, no free transverse data, no independent photon source",
                        "round Coulomb gauge for photon, constant-mass free reference",
                        "bounds on the actual time dependent coefficients throughout"],
        "limits": {"abs_s_at_most": str(smax), "end": str(DURATION),
                   "dirac": str(W), "constitutive": str(C), "radius_decay_rate": "1/150"},
        "analytic_leg_field_and_RMS_leg_vector_upper": {
            time: [str(float(x)) for x in row]
            for time, row in zip(("1", "2", "3", "4", "5", "6", "6.4"), history)},
        "dipole_at_one_between": ["0.52", "0.56"],
        "current_moment_at_one_below": "-0.83",
        "no_exact_comoving_pattern_return_through": "6.18",
        "nonzero_current_at_prescribed_periods": list(range(1, 7)),
        "positive_dipole_current_moment_zero_between": ["6.18", "6.4"],
        "current_zero_implies_full_return": False,
        "actual_parent_budgets_proved": False, "relative_recovery_excluded": False,
        "winding_established_by_moments": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
