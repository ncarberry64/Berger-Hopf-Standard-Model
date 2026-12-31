"""One-site comparison with the original Fourier spin Hamiltonian."""
from math import factorial

import numpy as np
import pytest

from bhsm.systems import deformation_spin as spin
from bhsm.systems.spin_energy import spin_energy
from test_systems_fourth_action import sample


def test_spin_energy_mixed_derivatives():
    jax = pytest.importorskip("jax")
    bg, a, b, _ = sample()
    a.z, b.z = .37j, -.52j
    for wave in (a, b):
        spin._gradients(bg.y, wave)
    y = bg.y[0]
    rng = np.random.default_rng(479)
    jets, densities = [], []
    for p in bg.ket:
        p.rows = p.rows+1j*rng.normal(size=p.rows.shape)
        p.radial = p.radial+1j*rng.normal(size=p.radial.shape)
        p.key = (p.key[0], -2)
        angles = [1j*(np.arange(2)+n)[:, None]*p.rows[0]/radius
                  for n, radius in zip(p.key, (np.sqrt(y), np.sqrt(1-y)))]
        jets.append(np.stack([p.rows[0], p.radial[0], *angles]))
        densities.append(spin.bilinear(p, p))

    def coefficient(degree):
        total = 0.
        for i in range(degree+1):
            op = spin.op(bg, [a]*i+[b]*(degree-i))
            u, v = (spin.contract(op, density)[0] for density in densities)
            total += (u-v)/(factorial(i)*factorial(degree-i))
        return total

    def site(t):
        def delta(name):
            return t*(getattr(a, name)[0]+getattr(b, name)[0]).real
        return spin_energy(y, bg.mu, bg.S[0]+delta("u"), 1+delta("h"),
                           delta("b"), delta("db").T, delta("q"), delta("dq"),
                           delta("tq"), bg.V[0]+delta("V"), bg.A[0]+delta("A"),
                           np.asarray(jets))

    # Degree nine covers every product of the two retained fourth-order series
    # and the lapse. Compare the first five coefficients with mixed variations.
    with jax.enable_x64(True):
        t = np.polynomial.chebyshev.chebpts1(12)
        values = np.asarray(jax.jit(jax.vmap(site))(t))
    poly = np.polynomial.polynomial.polyfit(t, values, 9)
    np.testing.assert_allclose(poly[:5], [coefficient(k) for k in range(5)], atol=1.e-10, rtol=1.e-10)
