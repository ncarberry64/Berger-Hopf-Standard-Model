"""Unscaled electromagnetic sources in the shared angular geometry.

At fixed canonical displacement and magnetic flux, the time derivative is
linear even when the clock, shear and shift move. No charged terms enter here.
"""
from collections import Counter
from math import factorial, prod

import numpy as np

from .deformation_gravity import _Series, _mul


_NAMES = ("h", "q", "b", "D", "B", "gradV", "A")


def _columns(fields, batch=None):
    """Vector components are in the increasing-latitude orthonormal frame."""
    out = {k: getattr(fields, k) for k in _NAMES}
    if batch is None:
        return out
    n = len(fields.h)*(batch.stop-batch.start)
    return {k: a[:, batch].reshape((n,)+a.shape[2:]) for k, a in out.items()}


def _gradient(bg, waves, z, size):
    """Reverse differentiation of the Hamiltonian followed by the linear time term."""
    n = len(bg.y)*size
    base = {"h": np.ones(n), "D": np.repeat(bg.D, size, axis=0), "B": np.repeat(bg.B, size, axis=0)}
    var = {}
    for name in _NAMES:
        parts = {0: base[name]} if name in base else {}
        parts.update({1 << j: v[name] for j, v in enumerate(waves) if np.any(v[name])})
        var[name] = _Series(parts)
    f, q, b, d, mag, grad, _ = var.values()
    unit = _Series({0: np.broadcast_to(np.eye(3), (n, 3, 3))})
    metric, power = unit, unit
    for j in range(1, len(waves)+2):
        power = (1/j)*_mul(power, q, "ik,kj->ij")
        metric = metric+power
    epsilon = _Series({0: np.broadcast_to(np.cross(np.eye(3)[:, None], np.eye(3)), (n, 3, 3, 3))})
    flux = _mul(_mul(epsilon, d, "ijk,j->ik"), mag, "ik,k->i")
    quadratic = _mul(d, d, "i,j->ij")+_mul(mag, mag, "i,j->ij")
    energy = .5*_mul(f, _mul(metric, quadratic, "ij,ij->"))
    energy = energy-_mul(b, flux, "i,i->")+_mul(grad, d, "i,i->")
    energy.reverse()
    key = (1 << len(waves))-1
    out = {k: v.grad[key] for k, v in var.items() if key in v.grad}
    if len(waves) == 1:
        out["A"] = 1j*z*waves[0]["D"]
        out["D"] = out.get("D", 0)-1j*z*waves[0]["A"]
    return out


def _pair(bg, tests, gradient, size):
    out = np.zeros((tests.h.shape[1], size), complex)
    for k, f in gradient.items():
        a = getattr(tests, k).reshape(len(bg.y), len(out), -1)
        b = f.reshape(len(bg.y), size, -1)
        out += np.einsum("nic,njc,n->ij", a.conj(), b, bg.w, optimize=True)
    return out/bg.lam


def residual(background, waves, tests):
    """One unordered product of one to five Fourier fields."""
    if not 1 <= len(waves) <= 5:
        raise ValueError("expected one to five input waves")
    g = _gradient(background, [_columns(w) for w in waves], waves[0].z, 1)
    multiple = prod(factorial(n) for n in Counter(map(id, waves)).values())
    return _pair(background, tests, g, 1)[:, 0]/multiple


def linear(background, tests):
    """Maxwell part of H-zG, including the longitudinal constraint."""
    count = tests.h.shape[1]
    out = np.empty((count, count), complex)
    for start in range(0, count, 32):
        block = slice(start, min(count, start+32))
        size = block.stop-start
        g = _gradient(background, [_columns(tests, block)], tests.z, size)
        out[:, block] = _pair(background, tests, g, size)
    return out
