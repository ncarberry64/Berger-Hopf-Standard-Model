"""Checks on the helicity basis, including exceptional low angular degrees."""
import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import coupled_geometry, coupled_shift, selection_modes
from bhsm.systems.deformation_basis import basis


KEYS = [(0, 0), (2, 0), (0, 2), (1, 1), (1, -1), (1, 0), (-1, 1), (-2, -1)]


@pytest.mark.parametrize("key", KEYS)
def test_orthogonality_and_radial_phases(key):
    y, w = roots_legendre(48)
    y, w = (y+1)/2, w/2
    count = 14
    grid = basis(key, count)
    f, b, t = grid.evaluate(y)
    np.testing.assert_allclose(f, selection_modes.radial(y, *key, count)[0], atol=1.e-13)
    np.testing.assert_allclose(t.trace(axis1=2, axis2=3), 0, atol=2.e-14)
    np.testing.assert_array_equal(t, t.swapaxes(2, 3))
    phase = np.array([1j, 1., 1.])
    assert not np.any((b/phase).imag)
    assert not np.any((t/(phase[:, None]*phase)).imag)
    for a in (f, b, t):
        block = a.reshape(len(w), a.shape[1], -1)
        gram = np.einsum("yij,ykj,y->ik", block.conj(), block, w)
        np.testing.assert_allclose(gram, np.eye(a.shape[1]), atol=2.e-12, rtol=0.)


@pytest.mark.parametrize("key", KEYS)
def test_direct_connection_and_component_derivatives(key):
    m, n = key
    y = np.linspace(.04, .96, 31)
    x, z = np.sqrt(y), np.sqrt(1-y)
    grid = basis(key, 10)
    _, b, t = grid.evaluate(y)
    df, db, dt = grid.derivative(y)
    h = 3.e-6
    samples = [grid.evaluate(y+i*h) for i in (-2, -1, 1, 2)]
    for index, exact in enumerate((df, db, dt)):
        u, v, w, a = (result[index] for result in samples)
        np.testing.assert_allclose((u-8*v+8*w-a)/(12*h), exact, atol=1.e-8, rtol=0.)

    def connection(i, coefficient):
        k = np.zeros((len(y), 1, 3, 3))
        k[:, 0, i, 0] = coefficient
        k[:, 0, 0, i] = -coefficient
        return k

    c, d = connection(1, z/x), connection(2, -x/z)
    for a, dy, rate in ((b[..., None], db[..., None], grid.omega), (t, dt, grid.tensor_curl)):
        dr = (2*x*z)[:, None, None, None]*dy
        d1 = (1j*m/x)[:, None, None, None]*a+c@a
        d2 = (1j*n/z)[:, None, None, None]*a+d@a
        if a.shape[-1] == 3:
            d1 -= a@c
            d2 -= a@d
        curl = np.stack([d1[:, :, 2]-d2[:, :, 1], d2[:, :, 0]-dr[:, :, 2],
                         dr[:, :, 1]-d1[:, :, 0]], axis=2)
        np.testing.assert_allclose(dr[:, :, 0]+d1[:, :, 1]+d2[:, :, 2], 0., atol=1.e-11)
        np.testing.assert_allclose(curl, rate[None, :, None, None]*a, atol=1.e-11, rtol=0.)
    np.testing.assert_array_equal(grid.kappa, grid.tensor_curl**2-1)


def test_low_degrees_and_curl_multiplicities():
    for key, vectors, tensors in (((0, 0), [2, -2], []), ((1, 1), [2, 4, -4], [3]),
                                  ((1, -1), [-2, 4, -4], [-3]), ((2, 0), [4, -4], [])):
        grid = basis(key, 1)
        np.testing.assert_array_equal(grid.omega, vectors)
        np.testing.assert_array_equal(grid.tensor_curl, tensors)
        assert all(np.all(np.isfinite(a)) for a in grid.evaluate(np.array([0., .5, 1.])))
    # Every weight of a degree-l transverse spin-s multiplet lies in |m|+|n| <= l+s.
    for rank in (1, 2):
        for degree in range(rank, 6):
            limit = degree+rank
            signed_count = np.zeros(2, dtype=int)
            for m in range(-limit, limit+1):
                width = limit-abs(m)
                for n in range(-width, width+1, 2):
                    b = basis((m, n), 4)
                    curls = b.omega if rank == 1 else b.tensor_curl
                    signed_count += [sum(curls == degree+1), sum(curls == -degree-1)]
            np.testing.assert_array_equal(signed_count, np.full(2, (degree+1)**2-rank**2))


def test_reproduce_first_angular_families():
    x, w = roots_legendre(45)
    y, w = (x+1)/2, w/2
    count = 8
    _, v, t = basis((1, 0), count).evaluate(y)
    tor, phi, psi = coupled_shift.harmonics(y, 1, count)
    previous_v = np.stack([1j*tor, phi, psi], axis=-1)
    previous_t = coupled_geometry.basis(y, count-1)/np.sqrt(.625)
    for a, old in ((v, previous_v), (t, previous_t)):
        both = [b.reshape(len(y), b.shape[1], -1) for b in (a, old)]
        change = np.einsum("yij,ykj,y->ik", both[0].conj(), both[1], w)
        np.testing.assert_allclose(change.conj().T@change, np.eye(old.shape[1]), atol=2.e-12)


def test_grid_batches_and_endpoints():
    grid = basis((1, -1), 3)
    y = np.linspace(0., 1., 4361)
    idx = [0, 4095, 4096, -1]
    for result, expected in zip(grid.evaluate(y), grid.evaluate(y[idx]), strict=True):
        np.testing.assert_array_equal(result[idx], expected)
