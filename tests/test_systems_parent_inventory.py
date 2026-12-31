"""Direct Pauli and spectral tests on the two occupied spin sectors."""
import numpy as np
import pytest

from bhsm.systems.parent_inventory import X, Z, costs, prepare


@pytest.mark.parametrize("mu", [.00044593659684763, .0901, 1.5, 10.])
def test_spectral_sign_fixes_norm_ratio(mu):
    # Choose independent spin directions on the two spatial signs.
    rng = np.random.default_rng(43)
    for i in (0, 1):
        vec = np.column_stack([np.linalg.eigh(s*1.5*X+mu*Z)[1][:, i] for s in (1, -1)])
        for _ in range(12):
            rows = rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2))
            weights = abs(rows)**2
            gaps = (abs(vec)**2*weights.sum(axis=1))@np.array([1., -1.])
            assert gaps[0]*gaps[1] > 0


@pytest.mark.parametrize("angle", [0., .0001, .51])
def test_reference_minimum_against_full_complement(angle):
    rng = np.random.default_rng(7)
    for _ in range(8):
        mu, d = rng.uniform(.0001, 2), rng.uniform(-.3, .3)
        a = rng.normal(size=2)+1j*rng.normal(size=2)
        a /= np.linalg.norm(a)
        H, before, after = prepare(a, mu, d, angle)
        sea = np.linalg.eigvalsh(H)[:2].sum()
        for P, cost in zip((before, after), costs(a, mu, d, angle)):
            np.testing.assert_allclose(np.linalg.eigvalsh(P), [0, 0, 1, 1], atol=1.e-13)
            assert (np.trace(H@P)-sea).real == pytest.approx(cost)
        diff, v = np.linalg.eigh(after-before)
        np.testing.assert_allclose(diff, [-1, 0, 0, 1], atol=1.e-13)
        # Independently minimize on the kernel of the occupation difference.
        z = v[:, 1:3]
        minimum = np.vdot(v[:, 0], H@v[:, 0]).real
        minimum += np.minimum(np.linalg.eigvalsh(z.conj().T@H@z), 0).sum()
        assert minimum-sea == pytest.approx(costs(a, mu, d, angle)[0])


def test_static_cost_and_trace():
    mu = .00044593659684763
    alpha = np.linalg.eigh(1.5*X+mu*Z)[1][:, 0]
    d = -mu/(2*np.hypot(1.5, mu))
    H, p, q = prepare(alpha, mu, d, .0001)
    sea = (np.eye(4)-H/np.hypot(1.5, mu))/2
    assert 2*np.trace(H@(p-sea)).real > 5.999
    assert 2*np.trace(1.5*np.kron(Z, X)@(p-sea)).real > 5.995
    assert 2*np.trace(H@(q-p)).real == pytest.approx(2*mu)
