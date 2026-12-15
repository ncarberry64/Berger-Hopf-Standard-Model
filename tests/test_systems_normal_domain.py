"""Independent checks of the cap domain, cusp, and multiplication by Lambda."""
from fractions import Fraction as Q
import json

import mpmath as mp
import sympy as sp

from bhsm.systems import normal_domain as normal


def test_oriented_form_and_its_reflected_competitor():
    r = sp.symbols("r", positive=True)
    L = sp.pi/2
    h = sp.cot(r/2)/2
    for reflected in (False, True):
        right = -h.subs(r, sp.pi-r) if reflected else h
        for b in (h, right):
            assert sp.trigsimp(b.diff(r)+b**2) == -sp.Rational(1, 4)
        boundary = normal.form(reflected)
        assert (right-h).subs(r, L) == boundary["full_contact"]
        slope = boundary["even_left_log_derivative"]
        for g, allowed in ((sp.sin(r), not reflected), (sp.sin(r/2), reflected)):
            assert ((g.diff(r)-slope*g).subs(r, L) == 0) == allowed
    assert normal.form(True)["full_contact"] == -1
    assert normal.form(False)["full_contact"] == 0


def test_pole_choices_and_independent_first_order_norm():
    r = sp.symbols("r", positive=True)
    g = sp.sin(r/2)
    assert g.subs(r, sp.pi) != 0 and g.diff(r).subs(r, sp.pi) == 0
    with mp.workdps(46):
        def acted(t):
            return mp.cos(t)-mp.cot(t/2)*mp.sin(t)/2

        quotient = mp.quad(lambda t: acted(t)**2, [0, mp.pi])/(mp.pi/2)
        assert mp.almosteq(quotient, mp.mpf(3)/4)
        # Mirroring the left coefficient subtracts one full median trace.
        mirrored = 2*mp.quad(lambda t: acted(t)**2, [0, mp.pi/2])
        assert mp.almosteq(mirrored, 3*mp.pi/8-1)


def test_tip_asymptotics_and_inverse_obstruction():
    r = sp.symbols("r", positive=True)
    sigma = -sp.Rational(1, 2)+(r-sp.sin(2*r)/2)/sp.pi
    weight = 1-4*sigma**2
    assert sp.limit(weight/r**3, r, 0) == 8/(3*sp.pi)
    assert sp.limit((r**2*sp.sin(r)/weight)**2, r, 0) == 9*sp.pi**2/64
    assert sp.limit((sp.sin(r)*weight/r**4), r, 0) == 8/(3*sp.pi)


def test_normalized_density_and_form_after_carrier():
    record = normal.audit()
    json.dumps(record, allow_nan=False)
    assert Q(record["carrier"]["mean_Lambda_squared"]) == Q(8, 15)
    with mp.workdps(46):
        def dressed(r):
            sigma = -mp.mpf(1)/2+(r-mp.sin(2*r)/2)/mp.pi
            return mp.sin(r)*(1-4*sigma**2)

        for r in (mp.pi/8, mp.pi/3, mp.pi/2):
            row = normal.carrier(r)
            assert mp.almosteq(row["P_star"], 15*dressed(r)**2/(2*mp.pi))
        norm = mp.quad(lambda r: dressed(r)**2, [0, mp.pi])
        assert mp.almosteq(norm, 4*mp.pi/15)  # full interval, two caps
        kinetic = mp.quad(lambda r: mp.diff(dressed, r)**2, [0, mp.pi])
        quotient = kinetic/norm-mp.mpf(1)/4
        assert abs(quotient-mp.mpf(record["carrier"]["rayleigh_times_R_squared"])) < mp.mpf("1e-20")
        assert quotient > mp.mpf(3)/4
