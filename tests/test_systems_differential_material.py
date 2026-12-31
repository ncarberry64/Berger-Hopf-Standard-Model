"""Check the material variation using energies, independent of the adjoint formula."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import differential_material as dm, axial_response as ar
from bhsm.systems import renewal_profile as pr, renewal_stress as rs
from bhsm.systems import return_contact as rc, mixed_induction as mi


@pytest.fixture(scope="module")
def reference():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def read(key):
        return json.loads((path/(key+".json")).read_bytes())

    old, r, *_ = ar.inputs(*[read(key) for key in ("parent_return", "mixed_flow", "slice_path", "coupled")])
    return read("renewal"), pr.form(old, r, n=40, order=288, shapes=28), pr.form(old, r)


def cut_energy(sol, width, step):
    # A true interior approximation to dF = -F. Both label endpoints stay fixed.
    pat, m, dx = sol.contact, sol.material, sol.dx
    x = pat.caps.x
    s = np.cos(x)
    tail = m.lam/(1+m.F)
    cutoff = np.exp(-tail/width)
    stretch = m.F*(1-cutoff)
    lam = m.lam+2*step*m.F*stretch-(step*stretch)**2
    density = m.density*(1-step*(1-cutoff-m.F*cutoff/width))
    assert min(density) > 0
    P = 15/8*lam**2*density
    # Form the actual Hamiltonian in a common frame. The physical parent radius,
    # intrinsic clock and canonical momenta are fixed during the variation.
    d = pat.caps
    b = pat.ratio
    h = pat.samples()[0]
    q, y, v, z, w, scalar, _ = rc.unpack(pat.pose)
    energy = 0.
    read = []
    for u, vel, norm in zip((y, z), (v, w), rs.CAPS):
        U = d.basis.T@u
        pi = (s*m.lam)[:, None]*(d.basis.T@vel)
        electric = h*pi/(s*lam)[:, None]
        magnetic = 2*h*U/(s[:, None]*b)
        radial = (d.slope.T@u)/(h*b)
        energy += (dx*s*lam)@(electric**2+magnetic**2+radial**2).sum(axis=1)/2
        read.append((dx*P/s)@(U/h)/(b*b*np.sqrt(norm*pat.r)))
    k = (dx*P/s)@(h*h).sum(axis=1)/(2*b)
    energy += mi.expect(q, rc.hamiltonian(d, 0., scalar/rc.SCALE, *read)+(k-mi.K)*mi.T)
    energy += d.inertia*(1+scalar/rc.SCALE)**2*(read[1]@read[1])/8
    strain = pat.strain
    geometry = 6*(s*sol.shear_slope)**2+6-8*np.exp(2*strain)+2*np.exp(8*strain)
    return energy+np.pi**2*pat.r*((dx*s*lam)@geometry)


def test_polar_moment_from_normalized_variation(reference):
    _, sol, _ = reference
    wanted = dm.moment(sol).sum()
    errors = []
    for width in (1.e-3, 1.e-4, 1.e-5):
        step = 1.e-3*width
        slope = (cut_energy(sol, width, step)-cut_energy(sol, width, -step))/(2*step)
        errors.append(abs(slope-wanted))
    assert errors[2] < errors[1] < errors[0] and errors[2] < 2.e-5


def test_force_sign_and_resolution(reference):
    renewal, sol, old = reference
    np.testing.assert_allclose(dm.moment(sol), dm.moment(old), atol=2.e-6)
    result = dm.audit(renewal, sol)
    assert result["cap_moment"]["sum"] > 1.44
    assert result["join_moment_lower_in_comparison"] > 64.
    assert result["after_moment_cancellation"]["relative_acceleration_coefficient_parent_time"] > .84


@pytest.mark.parametrize("u", [.55, pr.K/2, .8])
def test_compact_annulus_work(u):
    # Rescale the tip to y in (1,2). A compact variation of Lambda' keeps
    # its integral fixed and varies the logarithmic and direct terms together.
    t, weights = roots_legendre(48)
    y, w = 1.5+t/2, weights/2
    bump = np.poly1d([1., -1.])**3*np.poly1d([-1., 2.])**3
    ell, A = 2/(2*u+1), u*u+3

    def cost(step, q):
        lam = ell*y**(2*u+1)+step*bump(y)
        f = np.sqrt(y**(2*u)+step*bump.deriv()(y)/2)
        grad = (2*u*y**(2*u-1)+step*bump.deriv(2)(y)/2)/(2*f)
        X = grad**2+3*f*f/y**2
        return w@(lam*y**3*X**4/8+q*q*y**(12*u)/(2*lam*y**3))

    def work(q):
        h = 1.e-4
        return (cost(h, q)-cost(-h, q))/(2*h)

    coefficient = A**3*sum(dm.gradient(u))
    predicted = coefficient*(w@(y**(8*u-4)*bump.deriv()(y)))/4
    assert work(0.) == pytest.approx(predicted, rel=1.e-6)
    displacement = ell*A*A*dm.displacement(u)
    assert abs(work(displacement)) < 1.e-8
    assert work(displacement) == work(-displacement)


def test_flux_powers(reference):
    renewal, sol, _ = reference
    row = dm.audit(renewal, sol)["electric_comparison"]
    assert row["required_displacement_power"] < 4 < row["bare_H1_little_o_power"]
    assert row["unweighted_density_power"] < 0.
    assert row["field_power"] < -1.
