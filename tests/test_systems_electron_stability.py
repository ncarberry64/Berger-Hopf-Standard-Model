"""Independent rotating-frame and full field checks for the fixed-cap oscillators."""
from dataclasses import replace
import json
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.systems import coupled, electron_equilibrium as eq, electron_stability as st


@pytest.fixture(scope="module")
def model():
    folder = Path(__file__).resolve().parents[1]/"artifacts/systems"

    def read(key):
        return json.loads((folder/(key+".json")).read_bytes())

    with mp.workdps(52):
        p = coupled.parameters(read("slice_path"), read("baseline")["results"]["family"]["kernel"])
        electron = read("electron")
        yield p, electron


def test_exact_parent_ratio_and_weight_inequalities(model):
    p, data = model
    t = st.tangent(p, data["results"]["electron"])
    zeta = mp.quad(lambda x: (1-((2*x+mp.sin(2*x))/mp.pi)**2)**2*mp.cos(x), [0, mp.pi/2])
    assert mp.almosteq(15*zeta/(2*mp.pi), t.radius/p.radius)
    for j in range(1, 50):
        x = mp.pi*j/100
        F = (2*x+mp.sin(2*x))/mp.pi
        h = (1-F**2)/mp.cos(x)**3
        assert 8/(3*mp.pi) < h < 1
    # The first nonconstant even polynomial attains the weighted derivative gap.
    def y(x):
        return 6*mp.sin(x)**2-1
    assert abs(mp.quad(lambda x: y(x)*mp.cos(x)**4, [0, mp.pi/2])) < mp.mpf("1e-47")
    a = mp.quad(lambda x: mp.diff(y, x)**2*mp.cos(x)**4, [0, mp.pi/2])
    b = mp.quad(lambda x: y(x)**2*mp.cos(x)**4, [0, mp.pi/2])
    assert mp.almosteq(a, 12*b)


def test_linearization_from_cartesian_equations(model):
    p, data = model
    saved = data["results"]["electron"]
    t = st.tangent(p, saved)
    state = saved["static_relative_equilibrium"]
    r, R = p.radius, t.radius
    a, z = 1+mp.mpf(state["scalar_shift"]), mp.mpf(state["electron_z"])
    w, b = mp.mpf(state["projected_weak"]), mp.mpf(state["projected_hypercharge"])
    m = p.masses[2]
    pp = replace(p, masses=(m,))
    W = 2*mp.pi**2*r**3*p.v0**2
    A = 2*m*a*mp.sqrt(1-z*z)
    # Quotient the scalar angle at a nontrivial point on the orbit.
    th = mp.mpf(".713")
    c, s = mp.cos(th), mp.sin(th)

    def reduced(z, rel, a, P, w, b):
        x = mp.sqrt(1-z*z)
        u = (a*c, a*s, P*c+z*s/a, P*s-z*c/a, x*mp.cos(rel+th), x*mp.sin(rel+th), z)
        item = coupled.matter(r, r, w, b, u, pp)
        da, dd, dpa, dpd, dx, dy, dz = item["du"]
        spin_rate = (u[4]*dy-u[5]*dx)/(x*x)
        scalar_rate = (c*dd-s*da)/a
        radial_force = dpa*c+dpd*s-z*scalar_rate/a
        return mp.matrix([dz, spin_rate-scalar_rate, c*da+s*dd, radial_force, *item["sources"]])

    jac = mp.jacobian(reduced, (z, 0, a, 0, w, b))
    def agrees(first, second):
        assert abs(first-second) < mp.mpf("1e-9")*max(abs(second), mp.mpf("1e-20"))
    agrees(jac[0, 1], A)
    agrees(-A*jac[1, 0]*R**2, t.bare)
    agrees(jac[2, 3], 1/W)
    agrees(-jac[3, 2]*R**2/W, t.scalar)
    agrees(jac[1, 2]*R/mp.sqrt(W), t.cross)
    agrees(-jac[3, 0]*R/mp.sqrt(W), t.cross)
    agrees(jac[4, 2]*R/mp.sqrt(5*mp.pi**2*W), t.coupling)
    agrees(jac[4, 4]/(5*mp.pi**2), t.lift)
    agrees(jac[1, 4], jac[4, 0])
    agrees(jac[1, 5], jac[5, 0])


@pytest.mark.parametrize("n", [2, 5])
def test_unsplit_two_field_pencil_and_energy_signature(model, n):
    p, data = model
    saved = data["results"]["electron"]
    t = st.tangent(p, saved)
    K, M, overlap = st.matrices(n, 52)
    # Assemble the generalized eigenproblem in the original weak and hypercharge axes.
    dim = 2*n+2
    mass = mp.zeros(dim)
    stiffness = mp.zeros(dim)
    mass[0, 0], mass[1, 1] = -1, 1
    stiffness[0, 0], stiffness[1, 1] = -t.bare, t.scalar
    stiffness[0, 1] = stiffness[1, 0] = t.spin*t.cross
    s = saved["static_relative_equilibrium"]
    r, a, delta = p.radius, 1+mp.mpf(s["scalar_shift"]), mp.mpf(s["projected_weak"])-mp.mpf(s["projected_hypercharge"])
    W = 2*mp.pi**2*r**3*p.v0**2
    difference = mp.zeros(dim, 1)
    for axis, scale in enumerate(eq.scales()):
        first = 2+axis*n
        mass[first:first+n, first:first+n] = M
        stiffness[first:first+n, first:first+n] = K
        for j in range(n):
            d = overlap[j]/mp.sqrt(scale)
            difference[first+j] = (-1)**axis*d
            stiffness[0, first+j] = stiffness[first+j, 0] = t.spin*d*(1+2*axis)/(2*r)
            stiffness[1, first+j] = stiffness[first+j, 1] = (
                difference[first+j]*t.radius*mp.sqrt(W)*a*delta/(2*r*r))
    stiffness += W*a*a/(4*r*r)*difference*difference.T
    eigenvalues, vectors = mp.eig(mass**-1*stiffness)
    assert all(abs(mp.im(v)) < mp.mpf("1e-30") and v.real > 0 for v in eigenvalues)
    order = sorted(range(dim), key=lambda i: eigenvalues[i].real)
    assert eigenvalues[order[0]].real < 6.3 and eigenvalues[order[2]].real > 10.9
    for j in range(dim):
        v = vectors[:, j]
        assert (((v.H*mass*v)[0].real < 0) == (j == order[1]))
    row = st.oscillation(t, lambda f: mp.fdot(overlap, mp.lu_solve(K-f*M, overlap)))
    assert abs(row["squared_conformal_frequency"]-eigenvalues[order[1]]) < mp.mpf("1e-28")
    assert row["shift"] < 0


def test_dynamic_effect_reverses_adiabatic_shift(model):
    p, data = model
    study = st.audit(p, data)
    assert study["bounded_reduced_linear_evolution"]
    assert not any(study[k] for k in ("pole_obstruction_removed", "shape_dynamics_included",
                                      "nonlinear_stability_established", "physical_prediction"))
    static = study["instantaneous_gauge"]
    dynamic = study["propagating_gauge"]
    assert mp.mpf(dynamic["shift"]) < 0 < mp.mpf(static["shift"])
    assert mp.mpf(dynamic["proper_frequency"]) < mp.mpf(static["proper_frequency"])
    assert mp.mpf(dynamic["radial_gain"]) < 0 < mp.mpf(static["radial_gain"])
