"""Full first-order angular blocks, radial identities and inverse tests."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import eval_jacobi, roots_legendre

from bhsm.systems import depth_domain as study


def _saved(name):
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return json.loads((folder/(name+".json")).read_text(encoding="utf-8"))


def _angular(n):
    """Product basis, ordered by orbital weight first. Couple via Fz."""
    j = n/2
    m = np.arange(-j, j+1)
    plus = np.diag(np.sqrt((j-m[:-1])*(j+m[:-1]+1)), -1)
    generators = [(plus+plus.T)/2, (plus-plus.T)/(2j), np.diag(m)]
    orbital = np.array([np.kron(a, np.eye(2)) for a in generators])
    spin = np.array([np.kron(np.eye(n+1), a) for a in (study.mi.X, study.mi.Y, study.mi.Z)])
    total = orbital+spin/2
    d3 = np.eye(2*n+2)*1.5+2*(spin@orbital).sum(axis=0)
    # Choose the positive Clebsch-Gordan convention on the aligned branch.
    _, u = np.linalg.eigh((d3+total[2]/(4*n+4)).real)
    u *= np.sign(u[abs(u).argmax(axis=0), np.arange(u.shape[1])])
    return spin, orbital, total, d3, u


@pytest.mark.parametrize("n", range(6))
def test_branch_exponents_and_independent_metric_variation(n):
    spin, orbital, total, d3, u = _angular(n)
    np.testing.assert_allclose(u.T@u, np.eye(2*n+2), atol=3.e-15)
    eigenvalues = np.diag(u.T@d3@u).real
    magnetic = np.diag(u.T@total[2]@u).real

    def squashed(eps):
        a, c = np.exp(-eps/2), np.exp(eps)
        return (np.eye(2*n+2)*(c/(2*a*a)+1/c)
                +2*np.einsum("k,kij->ij", [1/a, 1/a, 1/c], spin@orbital))

    derivative = -squashed(1.e-20j).imag/1.e-20
    for row in study.channels(n):
        lam = row["eigenvalue"]
        selected = np.isclose(eigenvalues, lam)
        sign = np.sign(lam)
        assert selected.sum() == n+1+sign
        m = magnetic[selected]
        cols = u[:, selected]
        np.testing.assert_allclose(np.diag(cols.T@spin[2]@cols),
                                   sign*2*m/(n+1), atol=3.e-14)
        np.testing.assert_allclose(sign*np.diag(cols.T@derivative@cols),
                                   study.angular_gap(n, sign, m), atol=4.e-14)
        # The squared lower coefficient must beat the endpoint strict inequality.
        coefficient = lam**2-abs(lam)
        assert row["bare_L2"] == (coefficient > 15/4)
        assert row["bare_H1_zero_trace"] == (coefficient > 35/4)


@pytest.mark.parametrize("lam", [1.5, -2.5, 5.5, -4.5])
def test_complete_jacobi_radial_pairs(lam):
    l = abs(lam)
    z, w = roots_legendre(64)
    rho = np.arccos(z)
    weight = w/np.sin(rho)
    f = study.lowest(rho, lam)
    np.testing.assert_allclose((f*f)@weight, [1., 1.], atol=1.e-13)
    pairs = []
    for h in range(4):
        def pair(r):
            t = np.cos(r)
            a = l-np.sign(lam)/2
            b = l+np.sign(lam)/2
            return study.lowest(r, lam)*np.array([eval_jacobi(h, a, b, t),
                                                  eval_jacobi(h, b, a, t)])
        u = pair(rho)
        slope = pair(rho+1.e-18j).imag/1.e-18
        acted = np.array([slope[1], -slope[0]])+lam/np.sin(rho)*u[::-1]
        np.testing.assert_allclose(acted, (l+.5+h)*u, atol=2.e-12)
        norm = (u*u)@weight
        assert norm[0] == pytest.approx(norm[1], abs=1.e-13)
        pairs.append(u/np.sqrt(norm[0]))
    for component in np.moveaxis(np.array(pairs), 1, 0):
        np.testing.assert_allclose((component*weight)@component.T, np.eye(4), atol=2.e-13)


@pytest.mark.parametrize("lam", [-4.5, 5.5])
def test_signed_free_transport_pressure_and_gauss_work(lam):
    rho = np.linspace(.02, np.pi-.02, 351)
    s = np.sin(rho)
    mu, spin, time = .24, .73, .14
    eps = 1.e-19
    d = study.precession(time, lam, mu, np.pi/4)
    det = study.precession(time+1j*eps, lam, mu, np.pi/4).imag/eps
    np.testing.assert_allclose(det, 2*np.cross([abs(lam)+.5, 0., mu], d), atol=4.e-14)
    row = study.readings(rho, lam, d, spin)
    dt = study.readings(rho, lam, det, spin)
    dr = {k: v.imag/eps for k, v in study.readings(rho+1j*eps, lam, d, spin).items()}
    np.testing.assert_allclose(dr["cap_charge"], row["charge"], atol=2.e-14)
    np.testing.assert_allclose(dt["cap_charge"], -row["flux"], atol=2.e-14)
    np.testing.assert_allclose(dt["charge"], -dr["flux"], atol=2.e-14)
    np.testing.assert_allclose(dr["radial_pressure"],
                               row["angular_trace"]/np.tan(rho), atol=2.e-14)

    # Rebuild the local density matrix and derivative stress before integration.
    u, v = study.lowest(rho, lam)
    up, vp = study.lowest(rho+1j*eps, lam).imag/eps
    cross = u*v*(d[0]-1j*d[1])
    np.testing.assert_allclose(-2*cross.imag, row["flux"], atol=2.e-14)
    np.testing.assert_allclose(-2*spin*cross.real, row["current"], atol=2.e-14)
    np.testing.assert_allclose(-(u*u-v*v)*d[2], row["charge"], atol=2.e-14)
    np.testing.assert_allclose((u*vp-v*up)*d[0], row["radial_pressure"], atol=2.e-14)
    carrier = 1-(1-2*(rho-s*np.cos(rho))/np.pi)**2
    kappa = 4.2*carrier*s**3
    electric = row["cap_charge"]/kappa
    energy_rate = dt["cap_charge"]*electric
    np.testing.assert_allclose(-row["flux"]*electric, energy_rate, atol=2.e-14)
    assert max(abs(energy_rate)) > .001


def test_inverse_occupations_and_energy_cost():
    parent, coupled = _saved("parent_return"), _saved("coupled")
    result = study.audit(parent, coupled)
    fit = result["stationary_inverse"]
    r, mu, current, generator, gap, budget = study.prior_targets(parent, coupled)
    spin, orbital, total, _, u = _angular(4)
    u = u[:, 4:]
    pos, neg = study.occupation(fit["central_probability"], fit["real_coherence"], generator)
    for state in (pos, neg):
        assert np.trace(state) == pytest.approx(1.)
        assert np.linalg.eigvalsh(state)[0] >= 0
    avg, diff = u@(pos+neg)@u.T/2, u@(pos-neg)@u.T/2
    np.testing.assert_allclose(study.mi.expect(2*diff, total), [0., 0., generator], atol=1.e-13)
    polar = study.mi.expect(avg, spin)
    np.testing.assert_allclose(polar, [fit["spin_x"], 0., 0.], atol=2.e-12)
    np.testing.assert_allclose(study.mi.expect(diff, spin), [0., 0., generator/5], atol=1.e-13)
    x = 6/np.hypot(6, mu)
    axial = np.einsum("ij,akj,bik->ab", avg, spin, orbital).real
    stress = 2*x/study.ZETA*(np.eye(3)/2+axial+axial.T)
    np.testing.assert_allclose(stress, np.diag(stress.diagonal()), atol=2.e-13)
    assert stress[0, 0] == pytest.approx(stress[1, 1])
    assert stress[2, 2]-stress[0, 0] == pytest.approx(-gap, abs=5.e-12)

    # Integrate in the original folded, median-to-pole coordinate.
    t, w = roots_legendre(64)
    y, w = (t+1)*np.pi/4, w*np.pi/4
    c = np.cos(y)
    carrier = 1-((2*y+np.sin(2*y))/np.pi)**2
    old = 15*carrier**2*c/(2*np.pi*study.ZETA)
    density = c**11/study.sine_integral(11)
    source = -2*x*density*polar[0]/study.ZETA
    assert w@(old*c*c)*current == pytest.approx(2*w@(source*c*c), abs=2.e-12)
    assert abs(w@(old*c**4)*current-2*w@(source*c**4)) > .002
    diff_sq = (source/8)**2+(density*generator/(10*study.ZETA*c))**2
    reduction = (source**2/study.CAP+diff_sq/(5*np.pi**2))*c/(4*r*carrier)
    assert 12*x/study.ZETA-2*w@reduction > fit["even_fields_lower_bound_rE"] > budget
    beat = result["free_beat"]
    g = 2*w@(density**2/(r*study.ZETA*study.CAP*36*carrier*c))
    assert beat["gauss_energy_coefficient_RE"] == pytest.approx(g, abs=1.e-12)
    assert not beat["coupled_recovery_proved"] and not result["physical_prediction"]


@pytest.mark.parametrize("lam", [-4.5, 5.5])
def test_oriented_density_conventions_against_coupled_grid(lam):
    from bhsm.systems import depth_local as local

    grid = local.grid(1.1, .21, count=3, waves=5, order=64)
    weight = 1.5
    index, = np.flatnonzero((grid.lam == lam) & (grid.mag == weight))
    spin = np.sign(lam)*2*weight/5
    d = study.precession(.15, lam, grid.mu, np.pi/4)
    delta = d[0]*study.mi.X+d[1]*study.mi.Y+d[2]*study.mi.Z
    occ, vec = np.linalg.eigh(delta)
    psi = np.zeros((2, *grid.level.shape, 2), complex)
    psi[:, index, 0, :] = vec
    u = local.reconstruct(grid, psi)
    q, j, flux = local.densities(grid, u, occ)
    row = study.readings(np.arccos(grid.t), lam, d, spin)
    for calculated, key in [(q*grid.s/2, "charge"), (j[:, 2]*grid.s/2, "current"),
                            (flux/2, "flux"), (grid.primitive@q/2, "cap_charge")]:
        np.testing.assert_allclose(calculated, row[key], atol=3.e-13)
    field = 2*row["cap_charge"]/(grid.norm*grid.weight*grid.s**3)
    coulomb = .5*(q*grid.w)@(grid.poisson@q)
    assert coulomb == pytest.approx((grid.w*row["cap_charge"]/grid.s)@field, abs=2.e-13)
