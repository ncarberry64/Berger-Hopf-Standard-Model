"""Reference action exchanged by crossing and resident paths of the same history."""
import numpy as np
from scipy.special import roots_legendre

from . import association_mode as mode, association_slip as sl
from .gap_metric import require


def contribution(run, poly, p, q, weights, count, edge=False):
    """Coefficients of the mean P and PX. At the disk edge integrate the tag derivative."""
    a, b = np.sqrt((1+p)*(1+q))/2, np.sqrt((1-p)*(1-q))/2
    x, y = (p+q)/2, (p-q)/2
    f, dx, dy = sl.kin.intensity(run.bg.state[3], 1.5/run.bg.gamma, x, y)
    t = np.arange(count)*np.pi/count
    e = np.exp(1j*t)[:, None]
    z, dz = a*e+b/e, 1j*(a*e-b/e)
    v = sl.vertex(poly, z, dz, x, y)
    vk = np.fft.fft(v/e, axis=0)/count
    k = (1+np.rint(2*np.fft.fftfreq(count, 1/count)))[:, None]
    factor = -2*f*(k-p-q) if edge else k*(4*f+x*dx+y*dy)-dx
    value = weights*factor*abs(vk/(run.z-k))**2
    total = np.column_stack(((k*value).sum(axis=1), value.sum(axis=1)))
    return total.sum(axis=0), total[np.argmin(abs(k-run.z))]


def partition(run, order, count):
    poly = sl.geometry(run)
    u, w = roots_legendre(order)
    p, q = np.meshgrid(u, u, indexing="ij")
    whole, resonant = contribution(run, poly, p.ravel(), q.ravel(), np.outer(w, w).ravel()/4, count)
    theta = 2*np.pi*np.arange(4*order)/(4*order)
    c, s = np.cos(theta), np.sin(theta)
    r = (u+1)/2
    p, q = np.outer(r, c), np.outer(r, s)
    weights = np.repeat(w*r, len(theta))*np.pi/(4*len(theta))
    disk, _ = contribution(run, poly, p.ravel(), q.ravel(), weights, count)
    edge, _ = contribution(run, poly, c, s, np.full_like(s, np.pi/(4*len(s))), count, edge=True)
    return dict(order=order, samples=count, whole=whole, resonant=resonant, instantaneous_disk=disk,
                transport_at_edge=edge, crossing=disk+edge, resident=whole-disk-edge,
                reference_rate=2*run.z.imag*whole)


def weak_disk(run, order=60, count=64):
    """Integrate by parts on the crossing disk before resolving the orbital sum."""
    u, w = roots_legendre(order)
    r = (u[:, None]+1)/2
    theta = 2*np.pi*np.arange(4*order)/(4*order)
    c, s = np.cos(theta), np.sin(theta)
    p, q = (r*c).ravel(), (r*s).ravel()
    a, b = np.sqrt((1+p)*(1+q))/2, np.sqrt((1-p)*(1-q))/2
    x, y = (p+q)/2, (p-q)/2
    intensity = sl.kin.intensity(run.bg.state[3], 1.5/run.bg.gamma, x, y)[0]
    e = np.exp(1j*np.arange(count)*np.pi/count)[:, None]
    poly = sl.geometry(run)
    v = sl.vertex(poly, a*e+b/e, 1j*(a*e-b/e), x, y)
    k = (1+np.rint(2*np.fft.fftfreq(count, 1/count)))[:, None]
    power = abs(np.fft.fft(v/e, axis=0)/count/(run.z-k))**2
    moments = [(k**j*power).sum(axis=0).reshape(order, -1) for j in range(3)]
    dr = 2*sl.kin.legendre_derivatives(u, w)[0, 0]
    modes = np.fft.fftfreq(len(theta), 1/len(theta))
    weight = w[:, None]*r*intensity.reshape(order, -1)*np.pi/(4*len(theta))

    def integral(f, g):
        angular = np.fft.ifft(1j*modes*np.fft.fft(f, axis=1), axis=1).real
        term = 2*g-r*(dr@g)+(c+s)*(dr@f)+(c-s)*angular/r
        return np.sum(weight*term)

    return np.array([integral(moments[i], moments[i+1]) for i in (1, 0)])


def audit(raw):
    baseline = raw["moving_support"]["results"]["axes"]["scan"][-1]["ray_changes"][:2]
    rows = []
    for n, i in ((16, 0), (20, 1), (20, 2), (24, 1), (24, 2), (28, 0), (28, 1), (28, 2)):
        run = mode.linear(raw, i, n)
        coarse = partition(run, n+12, 2*n+12)
        fine = partition(run, n+20, 2*n+20)
        err = max(np.max(abs(fine[key]-coarse[key])) for key in fine if key not in ("order", "samples"))
        check = np.max(abs(fine["whole"]-baseline)) if n == 16 else None
        if check is not None:
            require(check < 1.e-7, "independent stationary-action comparison")
        print(n, i, fine["whole"], fine["crossing"], fine["resident"], err, flush=True)
        rows.append(dict(n=n, index=i, frequency=run.z.real, growth=run.z.imag, coarse=coarse, fine=fine,
                         earlier_comparison=check, quadrature_change=err))
        del run
    return dict(resolutions=rows, columns=["P", "PX"], tags="asymptotic past orbit disk",
                work_on_material_wall=False)
