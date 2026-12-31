"""Independent checks of passing-path freedom on the saved smooth parent."""

import numpy as np
import pytest
from numpy.polynomial.legendre import leggauss, legvander

from bhsm.systems import electron_sky as sk
from bhsm.systems.encapsulation_contact import build
from scripts.bhsm_deformation import inputs


@pytest.fixture(scope="module")
def stationary():
    saved = inputs()
    a, state = build(saved["electron"], saved["circulation"])
    assert a.n == 5
    return 4.5/a.lam, state[3], sk.audit(a, state)


def test_moment_map_has_exactly_the_predicted_band():
    # Independent sky quadrature with the first phase direction as polar axis.
    v, w = leggauss(12)
    t = np.sqrt(1-v[:, None]**2)*np.cos(np.arange(24)*np.pi/12)
    rows = []
    for y in (leggauss(10)[0]+1)/2:
        x, z = np.sqrt(y)*v[:, None], np.sqrt(1-y)*t
        p, q = x+z, x-z
        u, s = legvander(p, 7), legvander(q, 7)
        for probe in (1., p, q, p*p, q*q):
            rows.append(np.einsum("abi,ab,abj->ij", u, probe*w[:, None]/48, s))
    mat = np.stack(rows)
    i, j = np.indices((8, 8))
    band = abs(i-j) <= 2
    assert abs(mat[:, ~band]).max() < 1.e-13
    assert np.linalg.matrix_rank(mat[:, band], tol=1.e-10) == band.sum()
    for pair in ((2, 4), (1, 5)):
        bad = np.zeros((8, 8))
        bad[pair] = 1.
        with pytest.raises(ValueError, match="preserve the stress"):
            sk.Population(None, bad)


def test_populations_keep_stress_and_change_directions(stationary):
    bath, original, (low, high, report) = stationary
    assert report["local_moment_error"] < 1.e-10 and report["energy_error"] < 1.e-9
    x = np.array([.21, -.39, .47])
    y = np.array([.74, .41, .13])
    for pop in (low, high):
        assert pop.base is original
        value, dx, dy = pop.directional_intensity(bath, x, y)
        np.testing.assert_allclose(value, bath-pop.signed(x, y), atol=1.e-11, rtol=0)
        np.testing.assert_allclose(value, bath-pop.signed(-y, -x), atol=1.e-11, rtol=0)
        h = 1.e-20
        np.testing.assert_allclose(dx, -pop.signed(x+1j*h, y).imag/h, atol=1.e-10, rtol=0)
        np.testing.assert_allclose(dy, -pop.signed(x, y+1j*h).imag/h, atol=1.e-10, rtol=0)
    assert abs(low.signed(x, y)-high.signed(x, y)).max() > .1


def test_variance_and_dual_witness(stationary):
    bath, original, (low, high, report) = stationary
    nodes, w = leggauss(52)
    w /= 2
    p, q = np.meshgrid(nodes, nodes, indexing="ij")
    x, y = (p+q)/2, (p-q)/2
    energy = report["energy"]
    ref, simple, optimum = [(bath-pop.signed(x, y))/energy for pop in (original, low, high)]
    for name, f in (("least_variance", simple), ("max_inventory", optimum)):
        entry = report["populations"][name]
        assert f.min()*energy >= entry["polynomial_floor"] > 700
        assert abs(w@f@w-1) < 1.e-13
        assert abs(w@(f**.75)@w-entry["inventory"]) < 1.e-13
    for f in (ref, optimum):
        assert abs(w@((f-simple)*(simple-1))@w) < 1.e-13
        assert w@((f-1)**2)@w > w@((simple-1)**2)@w
    gcoeff, g = sk._dual(nodes, w, ref, 16)
    i, j = np.indices(gcoeff.shape)
    assert not gcoeff[abs(i-j) > 2].any()
    assert abs(w@((ref-optimum)*g)@w) < 1.e-13
    tangent = w@(.75*g*ref+.25*g**-3)@w
    feasible = w@(optimum**.75)@w
    assert report["archived_inventory"] < w@(simple**.75)@w < feasible
    for dual in (report["dual"], report["refined_dual"]):
        assert dual["floor"] > .5 and dual["dual_radius"] < .14
        assert dual["lower"] <= feasible <= dual["upper"]
        assert abs(dual["upper"]-tangent) < 1.e-12
        assert .99985469 < dual["lower"] < dual["upper"] < .99985471


def test_elastic_endpoint_budgets(stationary):
    _, _, (_, _, report) = stationary
    budget = report["budget"]
    energy = report["energy"]
    ceiling = report["dual"]["upper"]
    n, w = leggauss(42)
    p, q = n[:, None], n[None, :]
    for name, b, d in (("uniform", 0., 0.), ("rigid", 30., 30.), ("matched", 30., 80/3)):
        row = budget["equal_energy_launch"][name]
        start = 1+(b*(p-q)-d*(p+q))/(2*energy)
        assert ceiling < row["initial_lower"] <= w@(start**.75)@w/4+1.e-14
        assert row["min_energy_factor"] > 1.00017
        assert row["minimum_missing_fraction"] > .00013
    assert .007 < budget["original_surface_inventory_deficit"] < .0071
    assert -13 < budget["optical_energy_change"] < -12.99
    assert report["comparison_only"] and not report["flow_selected"]
