"""Spatial resolution and equal-rotation comparisons on the saved optical slice."""
import numpy as np
from scipy.special import eval_jacobi, roots_legendre

from .gap_metric import require
from .organize_flow import environment, number
from .sm_surface_flux import profiles


def concentration(count, angle):
    """Largest probability on a centered arc of length 2*angle."""
    diff = np.subtract.outer(np.arange(count), np.arange(count))
    return np.linalg.eigvalsh(np.sinc(diff*angle/np.pi)*angle/np.pi)[-1]


def required(target, angle):
    count = 1
    while concentration(count, angle) < target:
        count += 1
        require(count < 256, "angular band scan")
    return dict(count=count, previous=number(concentration(count-1, angle)) if count > 1 else None,
                allowed=number(concentration(count, angle)))


def positive_half(d):
    """Check the sign of the odd density away from the half cut."""
    q, r = np.polynomial.legendre.legdiv(d, [0., 1.])
    size = 4096
    j = np.arange(len(q))
    derivative = abs(q)@(j*(j+1)/2)
    lower = min(np.polynomial.legendre.legval(np.arange(size+1)/size, q))-derivative/(2*size)
    require(max(abs(r)) < 1.e-12 and lower > 0., "signed density on each solid torus")
    return number(lower)


def carrier(y, power, strength):
    """Positive real modulation. Return complex Fourier coefficients."""
    require(power >= 1 and abs(strength) < 1, "winding-preserving comparison")
    size = 4*power+1
    z = np.sqrt(y[:, None])*np.cos(2*np.pi*np.arange(size)/size)
    f = (1+strength*(2*y[:, None]-1)*z)**power
    f /= np.sqrt(np.mean(f**2, axis=1))[:, None]
    wave = np.fft.rfft(f, axis=1)/size
    square = np.fft.rfft(f*f, axis=1)/size
    require(max(abs(square[:, 0]-1)) < 1.e-12 and np.max(abs(square.imag)) < 1.e-12,
            "angular mean and reflection")
    return wave.real[:, :power+1], square.real


def cap(d, angle, power, strength, order=180):
    """Ball around z1=1. Integrate the actual azimuthal interval for each y."""
    t, w = roots_legendre(order)
    t = (t+1)/2
    c, s = np.cos(angle), np.sin(angle)
    y = c*c+s*s*t*t
    arc = np.arctan2(s*t, c)
    rho = np.polynomial.legendre.legval(2*y-1, d)
    _, sq = carrier(y, power, strength)
    m = np.arange(1, 2*power+1)
    fraction = arc/np.pi+2*np.sum(sq[:, 1:]*np.sin(arc[:, None]*m)/m, axis=1)/np.pi
    return (w*t)@(rho*fraction)*s*s


def energies(d, coupling, power, strength, count=48, order=180):
    """Additional longitudinal Gauss energy. Bound omitted rows by Parseval."""
    x, w = roots_legendre(order)
    y, w = (x+1)/2, w/2
    rho = np.polynomial.legendre.legval(x, d)
    wave, sq = carrier(y, power, strength)
    size, tail = 0., 0.
    k = np.arange(count)
    for m in range(1, 2*power+1):
        src = rho*sq[:, m]
        degrees = 2*k+m
        modes = (eval_jacobi(k[:, None], 0, m, x)*y**(m/2) *
                 np.sqrt(degrees+1)[:, None])
        projected = modes@(w*src)
        size += sum(projected**2/(degrees*(degrees+2)))
        residual = src-projected@modes
        tail += (w@residual**2)/((2*count+m)*(2*count+m+2))
    spread = 2*wave[:, 1:]**2@np.arange(1, power+1)**2
    return coupling*size, coupling*tail, float(w@spread)


def perturbations(d, coupling, power):
    strength = .5
    cost, tail, spread = energies(d, coupling, power, strength)
    fine, fine_tail, _ = energies(d, coupling, power, strength, count=68, order=260)
    require(abs(fine-cost) <= tail+1.e-12 and 0 < cost, "positive price under refinement")
    angles = [np.pi/6, np.pi/4, np.pi/3, np.pi/2]
    cases = {k: [number(cap(d, x, power, s)) for x in angles]
             for k, s in (("plus", strength), ("minus", -strength))}
    require(abs(cases["plus"][-1]+cases["minus"][-1]) < 1.e-9, "half-sphere reversal")
    return dict(power=power, magnitude=strength, **cases, additional_gauss=number(fine),
                parseval_tail=number(fine_tail), change_under_refinement=number(abs(fine-cost)),
                unweighted_sideband_variance=number(spread))


def audit(electron, history):
    layer = environment(electron, 5, 7, 10)
    checks = {}
    for key, case in history["cases"].items():
        state = np.array(case["restart"]["state"][:layer.size])
        _, source, data = profiles(layer, state)
        d = np.zeros(max(layer.r.scalar)+1)
        d[layer.r.scalar] = source
        target = data["torus"]
        h = cap(d, np.pi/2, 1, 0.)
        require(abs(h) < 1.e-11, "reference hemisphere")
        checks[key] = dict(odd_factor_minimum=positive_half(d), total_positive=target,
                           hemisphere_power_8=number(cap(d, np.pi/2, 8, .5)))
        if key == "fine":
            selected = d, target
    d, target = selected
    angles = [np.pi/6, np.pi/4, np.pi/3, np.pi/2]
    power = [1, 2, 4, 8, 16]
    prices = [perturbations(d, layer.r.a.lam, k) for k in power]
    require(all(0 < v["plus"][-1] < target for v in prices), "common envelope bound")
    return dict(status="instantaneous angular comparison on a fixed reference geometry",
                assumptions=["same normalized real modulation for both columns",
                             "no reoptimization of transverse fields or parent geometry",
                             "bandwidth in a fixed smooth optical frame"],
                snapshot=checks, degrees=[30, 45, 60, 90], target=target,
                unmodified=[number(cap(d, x, 1, 0.)) for x in angles],
                required_consecutive_frequencies=[required(target, x) for x in angles],
                trials=prices, self_generated=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
