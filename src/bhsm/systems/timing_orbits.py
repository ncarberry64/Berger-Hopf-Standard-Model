"""Optical winding rates sampled in the first harmonic pair of the moving geometry."""
import numpy as np
from scipy.special import roots_legendre

from . import coupled_rays, coupled_response, coupled_sky
from .gap_metric import require
from .selection_rays import intensity


def derivative(nodes, weights):
    """Nodal differentiation of polynomials at Gauss-Legendre points."""
    barycentric = (-1.)**np.arange(len(nodes))*np.sqrt(weights*(1-nodes**2))
    delta = nodes[:, None]-nodes[None]
    np.fill_diagonal(delta, np.inf)
    diff = (barycentric[None]/barycentric[:, None])/delta
    np.fill_diagonal(diff, -diff.sum(axis=1))
    return diff


def source(row, norm, axis):
    """Clock, tensor, and shift Fourier coefficients with unit dominant charged coefficient per axis."""
    def get(name):
        re, im = np.array(row["profile"][name]).T
        return re+1j*im

    z = complex(row["leading"]["frequency"], row["leading"]["growth"])
    h, q, beta = [get(name)/norm for name in ("lapse", "tensor", "shift")]
    if axis:
        # The opposite column is conjugated with reversed shift.
        h, q, beta = h.conj(), q.conj(), -beta.conj()
        z = -z.conjugate()
    return z, h, q, beta


def harmonics(p, r, h, q, beta):
    """Positive phase coefficients and the angle mean of the direct quadratic term.

    p, r are in the source's native coordinates. A translation of orbital origin
    for the second source is immaterial after averaging the two longitudes.
    """
    j, n, count = len(h)-1, len(q)//2, len(beta)//2
    x, y = (p+r)/2, (p-r)/2
    a, b = np.sqrt((1+p)*(1+r))/2, np.sqrt((1-p)*(1-r))/2
    m = max(j+1, count, n+1)
    phase = (np.arange(m)+.5)*np.pi/(2*m)
    keys = np.arange(1-2*m, 2*m, 2)
    co, si = np.cos(keys[:, None]*phase)/m, np.sin(keys[:, None]*phase)/m
    full = np.r_[h, q, beta]
    first = np.empty((m, len(p)), complex)
    second = np.empty_like(first)
    direct = np.zeros(len(p))
    for i, t in enumerate(phase):
        fields, tv = coupled_sky._sample(t, x, y, a, b, j, count, n)
        first[i], second[i] = fields.real@full, fields.imag@full
        for left in (True, False):
            signal = fields if left else fields.conj()
            h0 = signal[:, :j+1]@h
            tq = signal[:, j+1:j+1+2*n]@q
            vt = np.einsum("nki,k->ni", tv if left else tv.conj(), q)
            direct += (.5*np.sum(abs(vt)**2, axis=1)-abs(tq)**2+2*(h0.conj()*tq).real)/(2*m)
    return keys, co@first+si@second, direct


def gradients(d, p, r, k, value, source_axis):
    """Differentiate after removing square roots at the edges of the orbit square."""
    n = d.shape[0]
    if k is None:
        base, bp, br = 1., 0., 0.
    else:
        a = np.where((k%4 == 1)[:, None], 1., -1.)
        b = -a if source_axis else a
        base = .5*np.sqrt((1+a*p)*(1+b*r))
        bp, br = a/(2*(1+a*p)), b/(2*(1+b*r))
    stripped = (value/base).reshape(-1, n, n)
    dp = (d@stripped).reshape(value.shape)
    dr = (stripped@d.T).reshape(value.shape)
    return bp*value+base*dp, br*value+base*dr


def angular_rate(p, r, value, grad, target):
    """Phase velocities of the two circular components."""
    vp, vr = grad
    if target:
        return (1-p)*vp-(1+r)*vr+value
    return (1+p)*vp+(1+r)*vr-value


def measure(row, response, norm, order):
    """Return the second-order rate coefficients in the two resonant components."""
    nodes, weights = roots_legendre(order)
    d = derivative(nodes, weights)
    x, y, _, _, w, f, drive, fx = coupled_rays._grid(response.state, response.p.gamma, order)
    _, _, fy = intensity(response.state[3], 1.5/response.p.gamma, x, y)
    p, r = x+y, x-y
    density = [(1-p)*(1-r)/4, (1+p)*(1-r)/4]
    fields = np.zeros((8, 2, 2))
    torque = np.empty(2)
    signals, projections = [], []
    for axis in (0, 1):
        omega, h, q, beta = source(row, norm, axis)
        keys, values, direct = harmonics(p, -r if axis else r, h, q, beta)
        grad = gradients(d, p, r, keys, values, axis)
        dg = gradients(d, p, r, None, direct, axis)
        signals.append((omega, keys, values, direct, grad, dg))
        j = np.argmin(abs(keys-omega))
        a = values[j]
        projections.append((abs(a)**2, *((part[j]*a.conj()).imag for part in grad)))
    for axis, (omega, keys, values, direct, grad, dg) in enumerate(signals):
        k = keys[:, None]
        delta = (k*drive-(fy if axis else fx))/(omega-k)*values
        window = -2j*np.pi*(omega-k)
        step = np.expm1(window)/window
        torque[axis] = -2*w@np.sum((delta*values.conj()).imag, axis=0)
        for i, wt in enumerate(density):
            rate = angular_rate(p, r, values, grad, i)
            explicit = angular_rate(p, r, direct, dg, i)
            ref = w*wt/((w*wt)@f)
            product = 2*(delta.conj()*rate).real
            fields[0, i, axis] = ref@(f*explicit)
            fields[1, i, axis] = ref@product.sum(axis=0)
            fields[2, i, axis] = 2*ref@(f*np.sum(abs(rate)**2, axis=0))
            fields[3, i, axis] = 2*ref@(f*np.sum(abs(rate*step)**2, axis=0))
            fields[4, i, axis] = ref@product[np.argmin(abs(k-omega))]
            # Also follow the phase of the orbit's actual resonant projection.
            power, dp, dr = projections[i]
            extra = 1j*((k*p-1)*dp+(k*r-(-1)**axis)*dr)*values
            ref = w/((w*power)@f)
            fields[5, i, axis] = ref@(f*power*explicit)
            fields[6, i, axis] = ref@(power*product.sum(axis=0))
            fields[7, i, axis] = 2*ref@np.sum((delta.conj()*extra).real, axis=0)
    return fields, torque


def audit(row, response):
    """Winding diagnostics for the supplied field pair, with angular balance."""
    z, column = coupled_response.restore_leading(response, row)
    norm = column[np.argmax(abs(column[:response.d.n]))]
    expected = 2*z.imag*response.angular(column[:, None])[2, 0]/abs(norm)**2
    small, _ = measure(row, response, norm, 36)
    fine, torque = measure(row, response, norm, 44)
    parity = np.array([-1, -1, 1, 1, -1, -1, -1, -1])
    checks = dict(refinement=np.max(abs(fine-small)),
                  exchange=np.max(abs(fine-parity[:, None, None]*fine[:, ::-1, ::-1])),
                  torque=np.max(abs(torque-np.array([expected, -expected]))))
    require(max(checks.values()) < 1.e-10, "optical phase quadrature, exchange and angular balance")
    return dict(orders=[36, 44], checks=checks, torque=torque,
                axes=["phi", "psi"], unperturbed_rates=[-1., 1.],
                matter_axis_amplitude=abs(norm),
                rate_shift=fine[:2].sum(axis=(0, 2)),
                projection_rate_shift=fine[5:].sum(axis=(0, 2)),
                instantaneous_spread=np.sqrt(fine[2].sum(axis=1)),
                circuit_spread=np.sqrt(fine[3].sum(axis=1)),
                rows="observed axis", columns="source axis",
                curvature=fine[0], transport=fine[1], resonant_transport=fine[4],
                projection_curvature=fine[5], projection_transport=fine[6],
                projection_phase_advection=fine[7],
                assumptions=["unit dominant charged coefficient on each axis",
                             "fixed leading pattern with exponential spatial strain",
                             "brightness-weighted rates in canonical optical variables"],
                collective_shift_derived=False, nonlinear_geometry_solved=False)
