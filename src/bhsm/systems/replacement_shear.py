"""Work on the spatial shear alone, with the same angular response and original tags."""
from copy import copy
import numpy as np
from scipy.special import roots_legendre

from . import association_slip as sl, deformation_fields as df, replacement_optical as op
from .replacement_work import projection


def kernels(run):
    wave = run.fields[df.A]
    shear, lapse = copy(wave), copy(wave)
    shear.h, shear.b = np.zeros_like(wave.h), np.zeros_like(wave.b)
    lapse.q, lapse.b = np.zeros_like(wave.q), np.zeros_like(wave.b)
    def project(f):
        sample = copy(run)
        sample.fields = {df.A:f}
        return sl.geometry(sample)
    return project(wave), project(shear), project(lapse), op._fit(run)


def integrate(run, polys, p, q, weights, count, edge=False):
    a, b = np.sqrt((1+p)*(1+q))/2, np.sqrt((1-p)*(1-q))/2
    x, y = (p+q)/2, (p-q)/2
    f, dx, dy = sl.kin.intensity(run.bg.state[3], 1.5/run.bg.gamma, x, y)
    e = np.exp(1j*np.pi*(np.arange(count)+.5)/count)[:, None]
    k = (1+np.rint(2*np.fft.fftfreq(count, 1/count)))[:, None]
    out = 0j
    for start in range(0, len(p), 512):
        j = slice(start, start+512)
        z, dz = a[j]*e+b[j]/e, 1j*(a[j]*e-b[j]/e)
        def fft(poly):
            return np.fft.fft(sl.vertex(poly, z, dz, x[j], y[j])/e, axis=0)/count
        total, shear = fft(polys[0]), fft(polys[1])
        if edge:
            drive = -2*f[j]*(k-p[j]-q[j])
        else:
            drive = k*(4*f[j]+x[j]*dx[j]+y[j]*dy[j])-dx[j]
        out += np.sum(weights[j]*drive*total*shear.conj()/(run.z-k))
        if not edge:
            # The lapse row receives conj(h)*(-Qvv/2), all remaining direct terms go to Q.
            direct = op._direct(polys[3], z, dz, x[j], y[j]).mean(axis=0)
            out += np.sum(weights[j]*f[j]*(direct-(fft(polys[2]).conj()*shear).sum(axis=0)))
    return -out


def measure(run, order, count):
    polys = kernels(run)
    u, w = roots_legendre(order)
    p, q = np.meshgrid(u, u, indexing="ij")
    whole = integrate(run, polys, p.ravel(), q.ravel(), np.outer(w, w).ravel()/4, count)
    theta = 2*np.pi*np.arange(4*order)/(4*order)
    c, s = np.cos(theta), np.sin(theta)
    r = (u+1)/2
    p, q = np.outer(r, c), np.outer(r, s)
    weights = np.repeat(w*r, len(theta))*np.pi/(4*len(theta))
    disk = integrate(run, polys, p.ravel(), q.ravel(), weights, count)
    edge = integrate(run, polys, c, s, np.full_like(s, np.pi/(4*len(s))), count, edge=True)
    return {name:projection(run.z, val) for name, val in
            dict(whole=whole, crossing=disk+edge, resident=whole-disk-edge, disk=disk, edge=edge).items()}
