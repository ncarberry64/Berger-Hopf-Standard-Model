"""Independent controls on induction, resonant circulation and local self momentum."""
from fractions import Fraction

import numpy as np
import pytest
from scipy.special import eval_jacobi
from sympy import Matrix

from bhsm.systems import seed_beats as b, seed_parent_modes as m
from bhsm.systems.record_replay import assert_replay
from scripts import bhsm_seed_induction as driver


@pytest.fixture(scope="module")
def record():
    return driver.audit()


@pytest.fixture(scope="module")
def forward(record):
    return record["results"]["forward"]


@pytest.fixture(scope="module")
def parent():
    return m.Parent(4)


def test_record(record):
    # Only the fifth launch ratio (~-1.7e-9) changes. One last place in
    # compact's eight significant digits is 1e-16, plus subtraction roundoff.
    def peak_error(keys, value):
        if keys[:3] == ("results", "forward", "launch") and keys[-2:] == ("peak_ratios", 4):
            return 1e-16+np.spacing(abs(value))

    assert_replay(driver.ROOT/driver.OUTPUT,
                  "47857fc52ec6c96c0acf324a356779bd8e6253bd2e9d80bb1233faa4d2417b0e",
                  driver.encode(record), driver.encode(driver.audit()), peak_error)
    assert record["checkpoint"].startswith("21ab912d")
    for key in ("physical_flow_derived", "physical_prediction", "formal_promotion",
                "correction_selected", "FULL_BHSM_COMPLETE"):
        assert record[key] is False


def test_metric_orthogonality():
    y, psi, wt = m.grid(9)
    labels, f = m.fields(7, y, psi, wt)
    z = np.sqrt(1-y)*np.exp(1j*psi)
    a, x, v = f.transpose(2, 0, 1)
    r = z.real[:, None]*x+z.imag[:, None]*v
    gram = sum(g.T@(w[:, None]*g) for g, w in [(a, wt*y), (x, wt), (v, wt), (r, wt/y)])
    np.testing.assert_allclose(gram, np.eye(len(labels)), atol=2e-13)


def test_single_wave_and_quadrature(parent):
    z = np.zeros(parent.n, complex)
    z[0] = 1-2j
    np.testing.assert_allclose(parent.rhs(0, z), 2j*z)
    z[0] = 1
    z[parent.labels.index((-3, 1))] = 1j
    w = parent.hopf@(parent.source(z)*parent.inv)
    y, psi, weight = m.grid(4)
    np.testing.assert_allclose(w, (2/45)*np.sqrt((1-y)*8/3)*np.sin(psi), atol=1e-14)
    assert weight@(w*w) == pytest.approx(8/6075)


def test_quadrature_refinement(parent):
    refined = m.Parent(4, extra=3)
    rng = np.random.default_rng(21)
    z = rng.normal(size=parent.n)+1j*rng.normal(size=parent.n)
    np.testing.assert_allclose(parent.source(z), refined.source(z), atol=5e-13)
    np.testing.assert_allclose(parent.rhs(0, z), refined.rhs(0, z), atol=5e-13)


def test_energy_gradient(parent):
    rng = np.random.default_rng(37)
    z, e = rng.normal(size=(2, parent.n))+1j*rng.normal(size=(2, parent.n))
    eps = 1e-4
    rate = (parent.energy(z+eps*e)-parent.energy(z-eps*e))/(2*eps)
    assert rate == pytest.approx(np.vdot(e, 1j*parent.rhs(0, z)/parent.c).real, abs=1e-7)


def test_launch_and_budget(forward):
    tr = forward["trace"]
    assert tr["pressure"][0] == tr["tone"][0] == 0
    assert min(tr["pressure"][16::32]) > 4.4e-8
    assert 0 < tr["pressure"][-1] < 1e-11
    assert forward["launch"][-1]["final_other_field_share"] > 2e-5
    assert forward["launch"][-1]["peak_ratios"][2] < 0
    assert forward["conversion_needed_above"] > 37990
    assert forward["upper_at_reference"] == pytest.approx(
        forward["eta"]*forward["reference_field"]/(120*np.pi**2))


def test_branch_and_linearization(parent):
    z, nu = parent.orbit(.07)
    e = np.exp(1j*.61)
    np.testing.assert_allclose(parent.rhs(0, e*z), 1j*nu*e*z, atol=1e-13)
    jac = parent.linearization(z, nu)
    rng = np.random.default_rng(99)
    dz = rng.normal(size=parent.n)+1j*rng.normal(size=parent.n)
    h = 1e-6
    d = (parent.rhs(0, z+h*dz)-parent.rhs(0, z-h*dz))/(2*h)-1j*nu*dz
    np.testing.assert_allclose(jac@np.r_[dz.real, dz.imag], np.r_[d.real, d.imag], atol=1e-9)
    assert np.max(np.linalg.eigvals(jac).real) > .0002


def test_sustainment_is_distinct_from_stability(forward):
    orbits = forward["relative_equilibrium"]
    assert [q["modes"] for q in orbits] == [30, 56, 90]
    for q in orbits:
        assert q["scaled_energy"] == pytest.approx(forward["scaled_energy"])
        assert q["growth"] > .00035 and q["pressure"] > 0 and q["ratios"][2] < 0


@pytest.mark.parametrize("index", b.BALANCED)
def test_local_source_in_coordinates(index):
    j, m1, p = index
    a, d, q = abs(m1), abs(p), m1-p
    c, norm, gain = map(float, b.coefficients(index))
    y, wt = np.polynomial.legendre.leggauss(32)
    y, wt = .5+.5*y, .5*wt
    r = 1-y
    base = y**(a/2)*r**(d/2)
    f = base*eval_jacobi(j, d, a, 2*y-1)
    df = f*(a/y-d/r)/2
    if j:
        df += base*(j+d+a+1)*eval_jacobi(j-1, d+1, a+1, 2*y-1)
    scale = np.sqrt(wt@(f*f))
    f, df = f/scale, df/scale
    # Orthonormal radial, phi and psi components at angular phase zero.
    R = np.array([0*y, np.sqrt(y), -np.sqrt(r)]).T
    grad = np.array([2*np.sqrt(y*r)*df, 1j*m1*f/np.sqrt(y), 1j*p*f/np.sqrt(r)]).T
    u = np.cross(R, grad)-c*f[:, None]*R-1j*q*grad/c
    assert wt@(abs(u)**2).sum(axis=1) == pytest.approx(norm)
    flow = np.cross(u.real, u.imag)
    for k, poly in enumerate(b.self_source(index)):
        result = np.polynomial.polynomial.polyval(y, np.array(poly.all_coeffs()[::-1], float))
        np.testing.assert_allclose(result, flow[:, k+1]*np.sqrt([y, r][k]), atol=1e-9)
    np.testing.assert_allclose((-1j*q/c*u*R).sum(axis=1).imag*2/(3*(c*c-4)),
                               gain*f, atol=2e-14)


@pytest.mark.parametrize("case", ["round", "archived"])
def test_traveling_load(case, record):
    rows = driver.load(driver.ROOT, driver.MAP)["modes"]
    data = record["results"]["beats"]["cases"][case]
    weights = [float(Fraction(v)) for v in data["traveling"]["beta"]]
    y, wt = np.polynomial.legendre.leggauss(24)
    y, wt = (y+1)/2, wt/2
    angles = 2*np.pi*np.arange(31)/31
    phi, time = .35, .57
    w = np.zeros((len(y), len(angles)))
    for (j, m1, p), beta in zip(b.BALANCED, weights):
        f = y**(abs(m1)/2)*(1-y)**(abs(p)/2)*eval_jacobi(j, abs(p), abs(m1), 2*y-1)
        w += np.outer(f*np.sqrt(2*beta/(wt@(f*f))), np.cos(m1*phi+p*angles+7*time+j))
    load = (w*w).mean(axis=1)

    def intensity(s, i):
        k, q = (rows[s][i][key] for key in ("k", "q"))
        return (k+1)*y**q*eval_jacobi((k-q)//2, 0, q, 2*y-1)**2

    moments = [wt@(load*(intensity(u, i)-intensity(d, i)))
               for u, d in ("UD", "NE") for i in (1, 2)]
    moments.append(wt@(load*eval_jacobi(3, 0, 0, 2*y-1)))
    np.testing.assert_allclose(moments, [float(Fraction(v)) for v in data["target"]], atol=2e-9)
    assert data["averaged"]["mean"] < wt@load
    assert min(data["traveling"]["scaled_diagonal"]) > 1e5


def test_direction_and_subset_obstruction(record):
    rows = driver.load(driver.ROOT, driver.MAP)["modes"]
    matrix = Matrix.hstack(*(b.family_reaction(rows, i) for i in b.BALANCED))
    assert matrix[:7, :].det() != 0
    for j, m1, p in b.BALANCED:
        assert b.family_reaction(rows, (j, -m1, -p)) == -b.family_reaction(rows, (j, m1, p))
    assert record["results"]["beats"]["self_test"]["nonsingular"] == 5040


@pytest.mark.parametrize("case", ["round", "archived"])
def test_symmetric_compensation(case, record):
    data = record["results"]["beats"]["cases"][case]
    paired = data["paired"]
    assert paired["matrices"] == 5040*64
    assert paired["elimination"][-1]["unresolved"] == paired["common_sign"] == 1
    assert all(b.reaction((0, p-7, p))[0][1] < 0 for p in range(1, 8))
    t = data["traveling"]
    diag = t["scaled_diagonal"]
    assert float(Fraction(t["scaled_odd"])) == pytest.approx(diag[4]-diag[3]/3)
    assert diag[4]-diag[3]/3 > 450000
    y, wt = np.polynomial.legendre.leggauss(32)
    y = (y+1)/2
    diff = 4*y*(3*y-2)**2-4*y**3
    for j in range(1, 9):
        f = y*eval_jacobi(j, 0, 1, 2*y-1)
        assert abs(wt@((f+f[::-1])*diff)) < 1e-14
