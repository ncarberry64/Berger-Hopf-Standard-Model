"""Alternative magnetic orientations in the positive pressure comparison."""
from math import factorial

from sympy import Poly, Rational, Symbol, jacobi

from .gap_metric import require


def density(row, r, t):
    k, j = row["k"], row["j"]
    d, z = abs(r-j), abs(k-r-j)
    s = min(r, j, k-r, k-j)
    norm = Rational((k+1)*factorial(s)*factorial(s+d+z), factorial(s+d)*factorial(s+z))
    return Poly(norm*(1-t)**d*t**z*jacobi(s, d, z, 2*t-1)**2, t)


def audit(saved):
    rows = saved["modes"]
    t = Symbol("t")
    # r(3,0) and r(3,1) determine the entire affine assignment through (0,0).
    choices = []
    for r0 in range(4):
        for r1 in range(4):
            a, b = Rational(r0, 3), r1-r0
            if all((a*v["k"]+b*v["j"]).is_integer and 0 <= a*v["k"]+b*v["j"] <= v["k"]
                   for row in rows.values() for v in row):
                choices.append((int(a), b))
    require(len(choices) == 6, "affine count")

    def p(key, multiple):
        v = rows[key[0]][int(key[1])]
        r = multiple*v["j"]
        direct, mirror = [density(v, i, t) for i in (r, v["k"]-r)]
        require(direct.as_expr().subs(t, 1-t).expand() == mirror.as_expr(), "reflection")
        return direct

    require(7*p("E1", 0)**2 == 30*Poly(1-t, t)*p("E2", 0), "extreme identity")
    require(sum(Rational(7*22, 88)**i/factorial(i) for i in range(4)) > Rational(30, 7),
            "exponential bound")
    prior = saved["positive_weight"]
    require(["D1", "D2"] in prior["excluded_by_pair_sum"], "saved diagonal exclusion")
    group = ("E2", "U1", "D1", "D2")
    gap = sum(p(key, 2) for key in group)-1
    ceiling = sum(prior["charged_slot_upper_millionths"][key] for key in group)
    require(gap.eval(0) > 0 and gap.count_roots(0, 1) == 0 and ceiling < 10**6,
            "twice j exclusion")
    return dict(through_origin=choices, extreme_bound="30/7", twice_j_sum_ceiling_millionths=ceiling,
                accepted_under_common_positive_weight=[], arbitrary_superpositions_excluded=False)
