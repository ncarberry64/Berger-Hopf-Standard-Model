"""Forward checks of the new route tests, independent of the archived answer files."""
from fractions import Fraction as F

import numpy as np
import pytest
from scipy.special import eval_legendre
from sympy import Matrix, Rational, binomial

from bhsm.systems import seed_distributed as d, seed_velocity as v, seed_split_cost as c
from bhsm.systems import spike_period
from scripts import bhsm_seed_routes as driver


@pytest.fixture(scope="module")
def record():
    return driver.audit()


@pytest.fixture(scope="module")
def rows():
    return driver.load(driver.ROOT, driver.MAP)["results"]["modes"]


@pytest.fixture(scope="module")
def prior():
    return driver.load(driver.ROOT, driver.MINIMUM)["results"]


def test_bytes_and_limits(record):
    assert driver.encode(record) == (driver.ROOT/driver.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    for name in ("physical_flow_derived", "correction_selected", "formal_promotion", "physical_prediction"):
        assert not record[name]


def test_pin(tmp_path):
    f = tmp_path/driver.MAP
    f.parent.mkdir(parents=True)
    f.write_text("{}")
    with pytest.raises(ValueError, match="changed input"):
        driver.load(tmp_path, driver.MAP)


@pytest.mark.parametrize("split", [-1., 0., .4, 1., 2., 3.])
def test_signed_around_and_through(record, split):
    r = record["results"]["distributed"]
    new = spike_period.response(.25, .625, through=split)
    v0 = split-r["through"]
    assert new["around"] == pytest.approx(2-split)
    assert new["circulation_cost"] == pytest.approx(r["stiffness"]*v0**2/2)
    assert new["period"] == pytest.approx(r["stiffness"]*v0)


def test_speed_and_pressure_quadrature(rows, prior, record):
    data = record["results"]["velocity"]
    target = v.saved_blocks(prior)
    z, w = np.polynomial.legendre.leggauss(38)
    y, phi = (z[:, None]+1)/2, 2*np.pi*np.arange(79)/79
    value = d.evaluate(d.coefficients(data), y, phi)
    assert np.max(abs(value.mean(axis=1))) < 1.e-12
    moments = d.project(rows, value, y, phi, w[:, None]/158)
    pressure = d.project(rows, value**2, y, phi, w[:, None]/158)
    for s, row in rows.items():
        q = np.array([r["q"] for r in row])
        speed = (q[:, None]+q[None, :])*moments[s]/2
        assert np.linalg.norm(speed-np.array(target[s], float)) < 2.e-12
        assert pressure[s][0, 0].real == pytest.approx(float(F(data["mean_square"])))
    for a, b in ("UD", "NE"):
        exact = [float(F(r)) for r in data["pressure_difference"][a+b]]
        assert np.allclose((pressure[a]-pressure[b]).diagonal(), exact, atol=1.e-11)
    assert float(F(data["sparse_mean_square"])) > 2000*float(F(data["mean_square"]))


def test_real_phase_hidden_from_linear_response():
    y, phi = np.array([.05, .6, .97]), np.array([1., 2., 3.])
    angles = np.arange(9)*2*np.pi/9
    terms = {(3, 1): .1-.2j, (2, 2): .03, (0, 0): -1.5}
    h = np.array([d.hidden(terms, 10., .8, y, phi, a) for a in angles])
    assert np.max(abs(h.mean(axis=0))) < 1.e-13
    expected = (1-y)*d.evaluate(terms, y, phi)+10*(1-eval_legendre(11, 2*y-1))
    assert np.allclose(.8*(h*h).mean(axis=0), expected)


def test_offset_moments():
    poly = d.offset_polynomial()
    for j in range(11):
        assert v.integral(poly*v.Poly((1-v.Y)*v.Y**j, v.Y)) == Rational(1, j+1)


@pytest.mark.parametrize("case", ["round", "archived"])
def test_radial_certificates(case, rows, record):
    result = record["results"]["pressure"]["radial_at_rest"][case]
    # E[y^j] for the beta density by ratios of binomial coefficients.
    n = result["degree"]
    polys = c.readouts(rows)
    weights = list(map(Rational, result["weights"]))
    moments = [sum(a*binomial(i+j, j)/binomial(n+1+j, j)
                   for i, a in zip(result["indices"], weights)) for j in range(11)]
    actual = Matrix([sum(p.nth(j)*moments[j] for j in range(11)) for p in polys])
    assert actual == c.required(rows, Rational(result["x"]))
    assert min(weights) > 0 and sum(weights)+Rational(1, 10000) == Rational(result["upper"])
    assert F(result["lower"]) < F(result["upper"]) < F(result["lower"])*F(2501, 2500)


@pytest.mark.parametrize("angle", [.035, .18, .36, .493])
@pytest.mark.parametrize("rate", [-.31, .31])
def test_between_saved_snapshots(rows, prior, record, angle, rate):
    defect, offset = d.sample(rows, prior, record["results"]["velocity"], angle, rate, .15, .7, 39)
    assert defect < 5.e-7 and offset > 0


def test_passive_charge_curvature(rows, prior):
    for x in (-.98, -.5, 0., .4, 4.):
        angle = 1.e-4
        b, _ = d.rotations(rows, prior, angle)
        from scipy.linalg import expm
        lam = d.bare(rows, x)
        moved = {}
        for s in b:
            u = expm(1j*angle*b[s])
            moved[s] = u.conj().T@lam[s]@u
        h = moved["D"]-moved["U"]-moved["E"]+moved["N"]
        assert np.linalg.det(h[:2, :2]).real < 0
        assert h[0, 0].real/angle**2 == pytest.approx(-(827*x+13)/252, abs=2.e-6)


def test_derivative_span(record):
    raw = record["results"]["strain"]
    a = Matrix([[Rational(t) for t in r] for r in raw["derivative_rows"]])
    assert a*Matrix([0, 1, -1]) == Matrix([-36, -48, -8, 8])
    assert Matrix([[-264744, 322492, -491099, 252505]])*a == Matrix.zeros(1, 3)
    assert Rational(raw["determinant"]) != 0
