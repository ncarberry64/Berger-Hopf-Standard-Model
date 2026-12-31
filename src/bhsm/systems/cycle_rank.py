"""A zero of the upper occupied block before one round breathing period.

See docs/cycle_rank.md. The spatial remainder is bounded as a whole. Only
the first inhomogeneous iterate is evaluated by finite harmonics.
"""
from fractions import Fraction as Q

from flint import acb, arb, ctx

from .gap_metric import require

START, STOP, SIDE = Q(".06"), Q(".8"), Q(".003")
WMAX, CMAX = Q(".00005"), Q(".0001")


def _q(a):
    return arb(a.numerator)/a.denominator


def correction(time, offset):
    """Spin-up upper entry of the first iterate in the e^(3i tau/2) frame."""
    t, d = _q(time), _q(offset)
    ang = arb.pi()+t+d
    y, u = ang.cos(), ang.sin()
    i = acb(0, 1)
    ans = acb(0)
    for k in (0, 1):
        for A, B, harmonics in (
            (arb(1), -arb(1), [(1, arb(1))]),
            (arb(2)/3, arb(4)/3, [(1, -arb(3)/8), (3, arb(1)/8)]),
        ):
            tex = (y+i*u)**k
            const = i*(2*A+B)*k/4
            mult = B*u*tex-const
            acted = (i*(2*A-B)*y+u*(-2*A+3*B*(2*k-1)/2))*tex+3*const/2
            positive = (acted+(k+arb(5)/2)*mult)/(2*k+4)
            for freq, part in [(0, const), (k+3, positive), (-k-1, mult-positive)]:
                for m, weight in harmonics:
                    for j in (-1, 1):
                        mode = j*m-k-freq
                        integral = t if mode == 0 else ((i*mode*t).exp()-1)/(i*mode)
                        ans -= part*weight*j*(i*freq*t).exp()*integral/4
    return ans/(24*arb.pi()**2)


def _integral(poly):
    return [Q(0)]+[v/(k+1) for k, v in enumerate(poly)]


def _at(poly, t):
    return sum(v*t**k for k, v in enumerate(poly))


def remainder(W=WMAX, C=CMAX):
    """Rational majorants. All polynomial coefficients are nonnegative."""
    require(0 <= W <= WMAX and 0 <= C <= CMAX, "disturbance outside tested range")
    T = STOP
    rate, b, L = Q(".01"), Q(".000225"), Q(".0082")
    sig = Q("1.05")
    require(sig*(1-rate*T) > 1 and max(6*W, 9*C) < rate, "loss of analyticity")
    v = 1/(24*Q("3.14")**2)
    f, a = Q(".02"), Q(".0093")
    r2 = Q(3, 4)+T**4/6
    require((sig*v)**2*5*((Q(".867")+Q("1.5")*T**2*Q(".817"))**2+
                          (Q("1.5")*T**3*Q(".817"))**2) < f**2
            and (sig*v)**2*5*r2 < a**2 and sig**4*14*v*v*r2/4 < L*L,
            "free displacement, potential and first iterate")
    # The exact massive free solution differs in RMS from the massless,
    # equal-weight free leg by less than .00016 in their joint RMS.
    mu = Q(".00045")
    require(1-mu**2 > Q(".999999") and mu/3+mu**2/3+mu/59 < Q(".00016")
            and 5*sig**2*Q(".00016")**2 < Q(".0004")**2,
            "free leg comparison")
    require(5*sig**2*v*v*(mu**2+(mu/30)**2)**2 < Q("5e-9")**2
            and 5*sig**2*(4*(3*mu**2+(mu/30)**2))**2 < Q("1e-5")**2,
            "initial Maxwell error and current source")
    require(b*T+L*T*T <= Q(".0055") and (Q("2.5")-3*b*T)**2 > sig**2*Q(28, 5)
            and Q("2.5")+3*Q(".0055") < Q("2.52"), "combined trial ceiling and multipliers")
    # Displacement/magnetic error, then potential error. Maxwell loss
    # acts on the known degree-one pair and the error separately.
    F = _integral([9*C*(Q(".001")+2*f)+(Q("1e-5")*(1+3*W)+30*W)/300,
                   (1+3*W)*Q("20.1")*b/300,
                   (1+3*W)*Q("20.1")*L/300])
    F[0] = Q("5e-9")
    A = _integral(F)
    A = [v*(1+3*C) for v in A]
    A[1] += 3*C*f
    # Terms in the residual apart from the corrected potential.
    dz = [Q("2.5")*W, Q(".0012")*a,
          (mu+13*W)*L+Q("1.8")*a*b, Q("1.8")*a*L, Q(0)]
    dz[1] += Q("2.52")*3*W*a
    Z = _integral([z+Q("2.52")*(1+3*W)*y for z, y in zip(dz, A)])
    require(_at(F, T) < Q(".001") and _at(Z, T) < b*T, "bootstrap")
    require(_at(Z, T) < Q(".00015") and _at(Z, START) < Q(".000008"),
            "endpoint errors")
    return _at(Z, START), _at(Z, T)


def boundary():
    """Enclose the first iterate on the four sides of the time-angle box."""
    with ctx.workprec(112):
        for t, sign, lower in [(START, 1, "-0.0000005"), (STOP, -1, "0.000203")]:
            for k in range(-12, 13):
                z = correction(t, SIDE*k/12)
                require(sign*z.real > arb(lower), "real boundary samples")
        for k in range(38):
            t = START+(STOP-START)*k/37
            for d in (SIDE, -SIDE):
                require(abs(correction(t, d).imag) < arb(".00042"), "imaginary boundary samples")
    ell = Q(".0082")
    theta = 2*ell*STOP**2
    along = 6*ell*STOP**2+2*ell*STOP
    require(theta < Q(".011") and along < Q(".045"), "grid extension")
    # Initial positive gap (weight variation included), angular loss on
    # the right side, and negative imaginary slope of the free spinor.
    lo, hi = Q(".00044"), Q(".00045")
    gap_min = lo*(Q(".266")-(2+2*hi)/30)/(4*Q("1.001"))
    gap_max = hi*(Q(".267")+(2+2*hi)/30)/(4*Q(".999"))
    require(gap_min > Q(".000021") and gap_max < Q(".000038"), "upper block gap")
    require(hi**2*STOP/4 < Q("5e-8"), "phase error")
    wide = SIDE+Q("5e-8")
    require(Q(".501")*wide**2/2 < Q(".0000023")
            and Q(".499")*(SIDE-Q("5e-8")-wide**3/6) > Q(".00149"),
            "free side bounds")
    # Opposite spin stays nonzero. Remove it by a scalar Schur complement.
    require(Q(".499")*(2*START-wide-(2*START-wide)**3/6)
            -ell*STOP**2-Q(".00015") > Q(".05")
            and hi**2/3*STOP*ell*STOP**2 < Q("4e-10")
            and Q(".00015")**2/Q(".05")+Q("4e-10") < Q(".0000005"), "second spin and frame")
    left = Q(".000021")-Q(".0000005")-theta*SIDE/24-Q(".000008")-Q(".0000005")
    right = Q(".000203")-theta*SIDE/24-Q(".000038")-Q(".0000023")-Q(".00015")-Q(".0000005")
    side = Q(".00149")-Q(".00042")-along/100-Q(".00015")-Q(".0000005")
    require(min(left, right, side) > Q(".00001"), "signs on the entire boundary")
    return left, right, side


def audit(recovery, restoration, induction, parent, finite):
    old = recovery["results"]["finite_time"]
    require(old["margin"]["relative_degree"] == -1 and old["margin"]["abs_weight_at_most"] == "mu0/30"
            and Q(old["limits"]["duration"]) == Q(1, 40)
            and restoration["results"]["weights"]["weight_parameter"] == "s = 2 p_low - 1"
            and parent["results"]["antipodal"]["phase_on_both_deficits"] == "pi"
            and Q(".00044") < Q(induction["mu0"]) == Q(finite["results"]["screened"]["mu0"]) < Q(".00045")
            and Q(finite["results"]["screened"]["q_squared_over_Z"]) == Q(1, 16),
            "same preparation and electromagnetic strength")
    remainder()
    boundary()
    return {
        "scope": "temporal gauge, full spatial Maxwell response plus bounded coefficient disturbances",
        "assumptions": ["same four initial half-densities and longitudinal electric displacement",
                        "no initial free radiation or spatial photon potential",
                        "same fixed round chart and rest frame aligned to nonzero scalar",
                        "no extra electric sources, smooth continuation with stated bounds"],
        "abs_s_at_most": "mu0/30", "Dirac_budget": str(WMAX), "metric_budget": str(CMAX),
        "interval_open": [str(START), str(STOP)], "angle_offset_at_most": str(SIDE),
        "spinor_error_below_at_end": "0.000150", "boundary_margin_above": "0.000010",
        "upper_block_rank_loss_within_budget": True,
        "physical_couplings_selected": False, "degree_after_rank_loss_determined": False,
        "all_parent_histories_excluded": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
