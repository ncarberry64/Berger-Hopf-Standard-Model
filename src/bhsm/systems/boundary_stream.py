"""Single angular face in a passing optical population. All kicks are per reflected fraction."""
from math import pi

import numpy as np
from scipy.special import eval_jacobi

from .directional_vertices import harmonic, shape
from .gap_metric import require
from .transfer_band import modes


def hit_grid(flux, gamma, omega, order):
    """Integrate dy/(2 pi sqrt(y)) and the unit sky. Split at relative grazing."""
    x, w = np.polynomial.legendre.leggauss(order)
    r = (x+1)/2
    speed = omega*r[:, None]
    sky = np.hstack([-1+(1+speed)*(1+x)/2, speed+(1-speed)*(1+x)/2])
    sw = np.hstack([(1+speed)*w/4, (1-speed)*w/4])
    # Gauss-Chebyshev on v_psi with both radial senses explicitly present.
    az = pi*(np.arange(order)+.5)/order
    s = sky[:, :, None]
    other = np.sqrt(1-s*s)
    y = r[:, None, None]**2
    u, v = r[:, None, None]*s, np.sqrt(1-y)*other*np.cos(az)
    vr = other*np.sin(az)
    intensity = 1.5/gamma-flux.signed(u, v)
    rate = sw*w[:, None]/(2*pi*order)*abs(sky-speed)
    delta = -2*r[:, None, None]*(s-speed[..., None])/(1-speed[..., None]**2)
    y, u, v, vr, delta, weight = np.broadcast_arrays(y, u, v, vr, delta, intensity*rate[..., None])
    return tuple(a.ravel() for a in (y, u, v, vr, delta, weight))


def labels_and_norms(degree):
    labels = [(j, shear) for j in range(1, degree+1, 2) for shear in (False, True)]
    x, w = np.polynomial.legendre.leggauss(degree+4)
    norms = []
    for j, shear in labels:
        g = shape(j, shear, (1+x)/2)[0]
        norms.append(np.sqrt(w@((g*g).sum(axis=0)+g[3]**2)/2))
    return labels, norms


def source(flux, gamma, omega, degree=9, order=28):
    """Fourier coefficients of angular momentum and transverse stress after free flight."""
    y, u, v, vr, delta, weight = hit_grid(flux, gamma, omega, order)
    energy = 1+omega*delta
    require(min(energy) > 0, "future null outgoing direction")
    torque = -weight@delta
    labels, norms = labels_and_norms(degree)
    # Form both possible histories in one array. Fold back the other radial sign by time reversal.
    w = np.r_[-weight, weight*energy]
    y = np.tile(y, 2)
    u, v, vr = np.r_[u, (u+delta)/energy], np.r_[v, v/energy], np.r_[vr, vr/energy]
    mid = (u-v)*(u+v)
    co = 2*y-1-mid
    si = 2*np.sqrt(y*(1-y))*vr
    # The two radial senses are equally illuminated. The first half of the cosine grid suffices.
    times = 2*pi*np.arange(degree+1)/(2*degree+1)
    data = []
    for t in times:
        def snapshot(z):
            pos = (1+z)/2
            rows = [np.sqrt(j+1)*(w@(u*eval_jacobi(j, 0, 1, z)+v*eval_jacobi(j, 0, 1, -z)))
                    for j in range(1, degree+1)]
            for (j, shear), norm in zip(labels, norms):
                f, d, _ = harmonic(j, pos)
                value = 2*u*v*f if shear else (1-3*(u*u+v*v))*f+2*((1-pos)*u*u-pos*v*v)*d
                rows.append(-(w@value)/norm)
            return np.array(rows)
        x = mid+co*np.cos(t)
        s = si*np.sin(t)
        data.append((snapshot(x+s)+snapshot(x-s))/2 if t else snapshot(x))
    full = np.asarray(data+data[:0:-1])
    harmonics = np.fft.rfft(full, axis=0).real.T/(2*degree+1)
    harmonics[:, 1:] *= 2
    return torque, harmonics


def reduce_order(full, count, degree):
    """Restrict the same source to the angular and shape slots used by the old response."""
    size = count+1
    return np.vstack([full[:count, :size], full[degree:degree+size, :size]])


def system(flux, gamma, count, order=36):
    """Use the saved shift and strain construction. Identify the free ray frequencies."""
    a, h, o = modes(flux, gamma, count, order)
    nr = len(h)-(count+1)
    q = h[:nr, :nr]-o[:, :nr].T@np.linalg.solve(a, o[:, :nr])
    k = np.rint(np.sqrt(np.diag(q)))
    require(np.max(abs(q-np.diag(k*k))) < 1.e-10, "parent ray block")
    require(np.all(k % 2 == 0), "commensurate radial returns")
    read = np.zeros(count)
    read[:3] = [-8*np.sqrt(2)/15, 8*np.sqrt(3)/35, 16/35]
    f = np.column_stack([o.T, np.sqrt(gamma)*np.eye(len(h))[:, nr:]])
    return a, h, o, k, read, f
