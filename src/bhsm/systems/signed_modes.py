"""Conditional reconstruction on the existing local p Z + m X charged symbol."""
from fractions import Fraction as Q

import sympy as sp

from .phase_bounds import check, val
from .pole_inertia import project


def _exact(x):
    expr = x if isinstance(x, sp.Expr) else sp.Rational(val(x))
    check(expr.is_real is True and expr.is_number and not expr.has(sp.Float),
          "require real exact samples")
    return expr


def _clean(x):
    return sp.expand(sp.radsimp(sp.cancel(x)))


def invert(mass, radius, pairs):
    """Each row is (n, shift at +p_n, shift at -p_n) in the same energy unit.

    Assume a fixed physical momentum chart and an energy-independent insertion
    A I + X_1 X + Y_1 Y + (Z_1 + V p) Z. Keep Y_1 unresolved.
    """
    m, r = map(val, (mass, radius))
    check(m > 0 and r > 0, "positive reference scales required")
    data = []
    seen = set()
    for level, plus, minus in pairs:
        check(type(level) is int and level >= 0 and level not in seen, "invalid or repeated level")
        seen.add(level)
        p = Q(2*level+3, 2)/r
        energy = sp.sqrt(m*m+p*p)
        a, b = _exact(plus), _exact(minus)
        data.append((energy, _clean(energy*(a+b)/2), _clean(energy*(a-b)/(2*p))))
    check(len(data) >= 3, "three distinct levels needed")
    (e0, f0, z), (e1, f1, _), (e2, f2, _) = data[:3]
    slope = _clean((f1-f0)/(e1-e0))
    v = _clean(((f2-f1)/(e2-e1)-slope)/(e2-e0))
    a = _clean(slope-v*(e0+e1))
    x = _clean((f0-a*e0-v*(e0**2-m*m))/m)
    for energy, even, odd in data:
        check(_clean(odd-z) == 0, "odd response depends on the level")
        check(_clean(even-a*energy-m*x-v*(energy**2-m*m)) == 0,
              "even response fails quadratic test")
    return {"identity": a, "mass_axis": x, "orthogonal_axis": None, "chiral_axis": z,
            "momentum_factor": v, "rest_change": _clean(a+x), "rest_momentum_change": -z,
            "inertia_change": _clean(x-2*m*v), "extra_levels_checked": len(data)-3}


def _symbol(sign):
    # Dimensionless control. E is measured from the positive root at energy 2.
    energy, eps, b, phi, p = sp.symbols("e eps B phi p")
    scalar = 2*eps-b+2*phi-eps*b+5*eps*phi
    x, y, z = 2+3*eps, sign*2*eps+b+2*phi, (1+eps)*p+5*eps-2*b+3*phi
    determinant = (2+energy-scalar)**2-x*x-y*y-z*z
    return determinant, energy, eps, b, phi, p


def _probe(sign, metric):
    determinant, energy, eps, b, phi, p = _symbol(sign)
    source, off = (phi, b) if metric else (b, phi)
    poly = sp.Poly(determinant.subs(off, 0), energy, eps, source, p)
    blocks = {alpha: [[Q(c)]] for alpha, c in poly.terms() if sum(alpha) <= 3}
    blocks[(0,)*4] = [[0]]
    return project(blocks, rest_energy=2, left=[1], right=[1])


def audit():
    determinant, energy, eps, b, phi, p = _symbol(1)
    shift = (-determinant.diff(eps)/determinant.diff(energy)).subs(
        {eps: 0, b: 0, phi: 0, energy: sp.sqrt(4+p*p)-2})
    pairs = [(n, shift.subs(p, sp.Rational(2*n+3, 2)), shift.subs(p, -sp.Rational(2*n+3, 2)))
             for n in range(4)]
    recovered = invert(2, 1, pairs)
    responses = []
    for sign in (1, -1):
        magnetic = _probe(sign, False)
        lapse = _probe(sign, True)
        for probe in (magnetic, lapse):
            check(probe["energy_change"] == str(recovered["rest_change"])
                  and probe["rest_momentum_change"] == [str(recovered["rest_momentum_change"])]
                  and probe["inertia_change"] == [[str(recovered["inertia_change"])]],
                  "pole and discrete inverse disagree")
        # The generic projector returns minus the slope in its signed source.
        responses.append([magnetic["moment_change"], str(-Q(lapse["moment_change"]))])
    check(responses == [["0", "7"], ["2", "3"]], "orthogonal-axis ambiguity lost")
    return {
        "scope": "exact synthetic test on the canonical local symbol, fixed chart, no physical inputs",
        "recovered_from_signed_levels": {k: None if v is None else str(v)
                                          for k, v in recovered.items()},
        "moment_and_lapse_changes_for_opposite_hidden_terms": responses,
        "physical_carrier_to_symbol_map": None,
    }
