"""Tensor time rotation and shift couplings of the signed frame and spatial metric."""
import numpy as np

from . import coupled_geometry as geometry, coupled_vertex as vertex
from .gap_metric import require


def vector_data(y, count):
    """Shift vector and metric Lie derivative, retaining the azimuthal Fourier phases."""
    vec = np.zeros((len(y), 2*count, 3), complex)
    e = np.zeros((len(y), 2*count, 3, 3), complex)
    if not count:
        return vec, e
    v = geometry.shifts(y, count)
    vec[:, :count, 2] = v.tor
    vec[:, count:, 0], vec[:, count:, 1] = 1j*v.pr, v.ph
    e[:, :count, 0, 2] = e[:, :count, 2, 0] = v.rs
    e[:, :count, 1, 2] = e[:, :count, 2, 1] = 1j*v.ps
    e[:, count:, 0, 0] = 1j*v.rr
    e[:, count:, 1, 1] = 1j*v.pp
    e[:, count:, 2, 2] = 1j*v.ss
    e[:, count:, 0, 1] = e[:, count:, 1, 0] = v.rp
    return vec, e


def blocks(mode, state, count, ts):
    """Return G_qq, H_qb and the geometric projection before division by tensor mass.

    Tensors must be transverse and trace-free on the reference unit sphere. Indices
    of ts are latitude, tensor profile and two orthonormal frame coordinates.
    """
    a = mode.a
    y, w = a.y, a.w
    require(ts.ndim == 4 and ts.shape[0] == len(y) and ts.shape[2:] == (3, 3),
            "tensor profiles in the reference orthonormal frame")
    require(count >= 0, "nonnegative shift count")
    first, second = vertex.spin(mode, state)
    epsilon = np.zeros((len(y), 3, 3))
    epsilon[:, 0, 1], epsilon[:, 1, 0] = second, -second
    epsilon[:, 0, 2], epsilon[:, 2, 0] = -first, first
    # eps_bcd S_d conjugate(T_bi), leaving the two indices c,i free.
    normal = np.einsum("y,ybc,ykbi->ykci", w/8, epsilon, ts.conj())
    gyro = -1j*np.einsum("ykci,ylci->kl", normal, ts)
    vec, strain = vector_data(y, count)
    spin = np.einsum("ykci,ylci->kl", normal, strain)
    # Integrate the shift derivative by parts before contracting the nearly
    # constant S^2. The divergence of the test tensor vanishes identically.
    gamma = a.lam/3
    s = 1+gamma*state[1][0]
    dr = 2*np.sqrt(y*(1-y))*state[1][1]
    motion = 1j*np.einsum("y,yki,yli->kl", w*s*dr, ts[:, :, 0].conj(), vec)
    matrices = gyro, spin, motion
    require(max(np.max(abs(m.imag), initial=0.) for m in matrices) < 1.e-10,
            "real tensor and shift amplitudes after azimuthal phases")
    require(np.max(abs(gyro-gyro.T), initial=0.) < 1.e-10, "symmetric tensor time form")
    return tuple(m.real for m in matrices)
