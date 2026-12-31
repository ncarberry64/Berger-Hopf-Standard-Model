"""Checks independent of the saved pattern output, plus its exact reconstruction."""
import copy
from fractions import Fraction
from math import acos, cos, pi, sin, sqrt

import numpy as np
import pytest
from scipy.integrate import quad
from sympy import Matrix, Rational, Symbol, diff, simplify
from sympy import cos as C, sin as S

from scripts import bhsm_seed_patterns as driver
from bhsm.systems import seed_patterns as sp, seed_collision as sc
from bhsm.systems.spike_period import response


@pytest.fixture(scope="module")
def record():
    return driver.audit()


def test_bytes_and_scope(record):
    assert driver.encode(record) == (driver.ROOT/driver.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    assert not any(record[k] for k in record if k.endswith("_derived"))
    assert not record["physical_prediction"] and not record["formal_promotion"]


def test_input_pin(tmp_path):
    path = tmp_path/driver.BUNDLE
    path.parent.mkdir(parents=True)
    path.write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed input"):
        driver.load(tmp_path, driver.BUNDLE)


def test_labels(record):
    r = record["results"]["internal"]
    assert len(r["left_basis"]) == 16
    assert r["exchange_charges"]["outside"] == {"1/3": 3, "-1/3": 3, "4/3": 3, "-4/3": 3}
    assert r["exchange_charges"]["color"] == {"0": 6}
    assert r["exchange_charges"]["weak"] == {"1": 1, "-1": 1}
    assert [r["left_basis"][m]["Q"] for m in (15, 23, 9, 17)] == ["0", "-1", "2/3", "-1/3"]
    assert record["results"]["additive_dimensions"] == {"paired_only": 7, "all_pairs": 3}


def test_squares_and_singlets(record):
    r = record["results"]["internal"]
    h = {frozenset((a, b)) for a, b, *_ in r["higgs_pairs"]}
    assert len(h) == 16
    for square in r["squares"]:
        for i, m in enumerate(square):
            assert {m, square[i-1]} in h
            far = square[i-2]
            assert (m ^ far) == 24
            assert abs(sp.weights(m)[2]-sp.weights(far)[2]) == (m.bit_count() > 0 and (m & 24) in (8, 16))


def test_ledger_mismatch():
    x = copy.deepcopy(driver.load(driver.ROOT, driver.FLAVOR))
    x["reset_spectral_seed"]["sectors"]["u_c"]["singlet"]["modes"][1][1] += 1
    with pytest.raises(ValueError, match="unpaired mode"):
        sp.sectors(x)


def test_spectral_degeneracies(record):
    r = record["results"]
    ties = r["coincidences"]["exceptional_x"]
    assert len(ties) == 12 and ["N1", "N2"] in ties["0"] and ["U1", "D1"] in ties["0"]
    for x, groups in ties.items():
        assert Fraction(x) > -1
        for group in groups:
            rows = [r["modes"][s][int(i)] for s, i in group]
            assert len({m["K"]+Fraction(x)*m["slope"] for m in rows}) == 1
    for a, b in ("NE", "UD"):
        for i in (1, 2):
            assert r["modes"][a][i]["omega"]-r["modes"][b][i]["omega"] == -6


def test_minimal_profiles(record):
    r = record["results"]["common_scalar_exchange"]
    for name, count, dets in [("full_rank", 4, ["1/90", "-8/735"]),
                              ("all_direct", 12, ["-23/9828", "-103/8820"])]:
        assert r[name]["necessary_and_sufficient"] == count
        for key, det in zip(("UD", "NE"), dets):
            a = Matrix([[Rational(x) for x in row] for row in r[name]["witness"][key]["matrix"]])
            assert a.det() == Rational(det)
            assert bool(all(a)) == (count == 12)
            assert a.T*a != Matrix.eye(3)


def test_profiles_by_independent_bernstein_subdivision(record):
    # Exact power-to-Bernstein conversion and exact midpoint subdivision.
    from math import comb
    from sympy import Poly
    t = Symbol("t")
    e = 10*t**3*(84*t**3-168*t**2+105*t-20)**2
    d = 7*(20*t**3-30*t**2+12*t-1)**2
    light = 9*t**4*(28*t**2-42*t+15)**2
    for poly in [e+d-Rational(3, 5), light+d-Rational(3, 25)]:
        def certify(weights, depth):
            if min(weights) > 0:
                return True
            if depth == 0:
                return False
            left, right = [], []
            while weights:
                left.append(weights[0])
                right.append(weights[-1])
                weights = [(a+b)/2 for a, b in zip(weights, weights[1:])]
            return certify(left, depth-1) and certify(right[::-1], depth-1)
        p = Poly(poly, t)
        n = p.degree()
        initial = [sum(p.nth(j)*comb(k, j)/comb(n, j) for j in range(k+1)) for k in range(n+1)]
        assert certify(initial, 12)
    assert len(record["results"]["positive_weight"]["excluded_by_pair_sum"]) == 3


def test_wave_equation():
    x, y, t, b = map(Symbol, "xytb")
    psi = C(t)*(C(x)+2*C(y)+b*S(x))-(2*C(2*t)-S(2*t))*C(2*x)/4
    assert simplify(diff(psi, t, 2)-diff(psi, x, 2)-diff(psi, y, 2)) == 0


def test_fold_and_area():
    for tilt in (0., .125):
        time = sc.fold(tilt)
        r = sc.ratio(time, -1)
        x = -acos(r**(-1/3))
        assert abs(sin(x)*(r*cos(x)-1)+tilt*cos(x)) < 1.e-12
        assert abs(r*cos(2*x)-cos(x)-tilt*sin(x)) < 1.e-12
        assert sc.ratio(time, 1) > r
    t = sc.fold()-1.e-6
    assert sc.section(t, -1, True)[0]/(sc.ratio(t, -1)-1)**1.5 == pytest.approx(16/(3*sqrt(2)), rel=2.e-5)
    assert not sc.section(sc.END, -1, True).any()


@pytest.mark.parametrize("sign,inner", [(-1, False), (-1, True), (1, True), (1, False)])
def test_moving_energy(sign, inner):
    t, h = .16, 1.e-6
    def energy(z):
        return sc.section(z, sign, inner)[1]
    _, _, flux, change = sc.section(t, sign, inner)
    assert (energy(t+h)-energy(t-h))/(2*h) == pytest.approx(change-flux, abs=3.e-8)


def test_incoming_power_and_lost_enclosure(record):
    r = record["results"]["collision"]
    first, last = [r[key]["individual_sum"] for key in ("merge", "retain")]
    assert first["initial"] == last["initial"] and first["outward"] < 0
    assert first["final"] == 0 < last["initial"] < last["final"]
    for case in ("merge", "retain"):
        row = r[case]
        assert abs(row["individual_sum"]["gain"]+row["remainder_inside_gain"]+row["exterior_gain"]) < 1.e-8


def test_shape_work():
    # Integrate the two tip forces without using the analytic terminal energies.
    def force(a, moving):
        r = response(a, 3/8+a if moving else 5/8, through=0., points=96)
        return 2*pi*(moving*r["outer_tip"]-r["inner_tip"])
    for moving, target in [(True, -.5103717293), (False, .002998097588)]:
        assert quad(force, .25, 0., args=(moving,))[0] == pytest.approx(target, abs=1.e-8)


def test_cycle_rigidity_and_visible_fluctuations(record):
    r = record["results"]["cycle"]
    a, b, h = [Fraction(r["weights"][k]) for k in ("D1", "U1", "origin")]
    assert (a+b+h, 48*(a+b), 36*b) == (1, 35, 1)
    assert r["determinant"] == 1728

    def gap(cycles):
        A, B = np.asarray(cycles).T
        d, u = np.exp(-48*A), np.exp(-48*A-36*B)
        e = np.exp(-35*A-B)
        return float(d.mean()**float(a)*u.mean()**float(b)-e.mean())

    assert abs(gap([(.06, .01)]*2)) < 1.e-15
    assert gap([(.06, .01), (.06, .02)]) > 1.e-6
    assert gap([(.06, .01), (.08, .01)]) > 1.e-6
