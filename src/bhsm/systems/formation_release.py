"""Project a free formation disturbance on the archived charged, reflecting parent response."""
from types import SimpleNamespace

import numpy as np
from scipy.special import roots_legendre

from . import equilibrium_bend as bend, equilibrium_junction as junction
from .gap_metric import require

TRIALS = ("inherited", "smooth_face")


def background(joint, electron, circulation, power):
    """Rehydrate the two-sided solution without a stationary or spectral root search."""
    row, = [s for s in joint["results"]["stationary"]["cases"] if s["load"] == 4.]
    require(power in row["positive"], "only positive stored populations")
    sky, = [p for p in row["populations"] if p["power"] == power]
    co = row["coefficients"]
    a = junction.split_grid(electron, circulation["results"]["moving"]["first_above_95"],
                            co["spin_order"])
    require(co["quadrature"] == len(a.y), "reuse the stationary split grid")
    c = np.asarray(co["charge_coefficients"])
    fields = junction.tensor(a, c, row["eigenvalue"])
    poly = junction.Poly
    s = poly(co["half_scale"], domain=[.5, 1.])
    # Only the value and derivative operations of Population are required.
    flux = junction.Population.__new__(junction.Population)
    flux.slopes = np.asarray(row["tangential"])-row["normal"]
    flux.low = tuple(poly(sky["low_"+k], domain=[0., .5]) for k in ("even", "odd"))
    flux.cross = poly(co["shear"], domain=[0., .5])
    for k in ("even", "odd"):
        setattr(flux, k, (poly(co["first_"+k], domain=[.5, 1.]),
                          poly(co["second_"+k], domain=[0., .5])))
    return SimpleNamespace(a=a, c=c, fields=fields, s=s, scale=s(np.maximum(a.y, 1-a.y)),
                           flux=flux, gamma=row["gamma"], w=row["w"], center=row["center"],
                           ell=row["ell"], minimum=sky["lower_bound"])


def release(x, v):
    """Positive azimuthal coefficient for the old cubic and a smooth contact control."""
    y = abs(x)**2
    dh = v*(3*y-2)+6*x*(v*x.conj()).real
    hv = v*(3*abs(v)**2-2)
    f = -(5*dh+25*hv)/2
    return np.stack((f, (2*y-1)**2*f), axis=-1)


def spectrum(a, b):
    """The old polynomial has frequencies through three and the windowed one through seven."""
    angle = np.arange(16)[:, None, None]*(np.pi/8)
    c, s = np.cos(angle), np.sin(angle)
    series = release(a*c+b*s, b*c-a*s)
    return np.fft.fft(series, axis=0)/16


def free_density(z, n, order=24):
    """Volume projection on full passing orbits, including those that miss the contact."""
    p, w = roots_legendre(order)
    p, q = np.meshgrid(p, p, indexing="ij")
    a, b = np.sqrt((1+p)*(1+q))/2, np.sqrt((1-p)*(1-q))/2
    field = bend.coefficients(a+b, 1j*(a-b), n)
    seed = spectrum(a+b, 1j*(a-b))
    wt = np.outer(w, w)/4
    top = min(7, 2*n+1)
    return sum(np.einsum("ij,ijk,ijl->kl", wt, field[k].conj(), seed[k])/(z+1j*k)
               for k in range(-top, top+1, 2))


def incident(z, order):
    """Difference between the two free histories that arrive at a mirror encounter."""
    mu, u, _, _ = bend.ec.directions(order)
    c = np.sqrt(.5)
    positive = spectrum(c, -c*mu+1j*u)
    negative = spectrum(c, c*mu+1j*u)
    return sum((negative[k]-positive[k])/(z+1j*k) for k in range(-7, 8, 2))


def forcing(z, rays, order, n):
    """Return pressure and density from initial data alone, before the induced motion."""
    require(z.real > 0., "forward transport in the right half-plane")
    out = np.zeros((n+2, len(TRIALS)), complex)
    out[1:] = free_density(z, n)
    pos = sum(o/(z+1j*k) for k, o in rays.fourier.items())
    neg = sum(o.conj()/(z+1j*k) for k, o in rays.fourier.items())
    jump = incident(z, order)
    mu, w = rays.mu, rays.w
    for sign, t, phase, _, _ in rays.sides:
        own, other = (pos, neg) if sign == 1 else (neg, pos)
        r = np.exp(-z*t)*phase
        extra = sign*jump/(1-r)[..., None]
        # The direct pressure of a common free source cancels between the two sides.
        out[0] += np.einsum("ij,ijl->l", w*sign*mu**2*(1+r), extra)
        out[1:] += np.einsum("ij,ijk,ijl->kl", w*mu, other-r[..., None]*own, extra)
    return out


def check_pole(parent, rays, z, v, order):
    """Compare a differentiated pencil with the response to the actual release near the pole."""
    n = parent.number-1
    delta = 1.e-5
    scalar = []
    response = []
    check = []
    keep = np.r_[0, 2:len(v)]
    for step in (-delta, delta):
        m, _ = parent.pencil(z+step, rays)
        rhs = np.zeros((len(m), len(TRIALS)), complex)
        rhs[parent.i] = -forcing(z+step, rays, order, n)
        out = np.zeros_like(rhs)
        out[keep] = np.linalg.solve(m[np.ix_(keep, keep)], rhs[keep])
        response.append(step*out[0])
        scalar.append(v@m@v)
        check.append(np.max(abs(m@out-rhs)))
    return (scalar[1]-scalar[0])/(2*delta), np.mean(response, axis=0), max(check)


def project(model, item):
    """Test excitation of the saved simple pole. No amplitudes are chosen by minimizing growth."""
    n, spin, wave, order, body = item["orders"]
    parent = bend.Bend(model, n, spin, wave)
    rays = bend.Returns(model, n, order, body)
    z = complex(item["growth"], item["phase_rate"])
    v = np.r_[1., [complex(*c) for c in item["scale"]+item["lapse"]]]
    g = np.r_[1., parent.projection, np.zeros(n), 1+z*z, np.zeros(n)]
    m, _ = parent.pencil(z, rays)
    rhs = forcing(z, rays, order, n)
    rate, direct, error = check_pole(parent, rays, z, v, order)
    require(abs(rate) > 1., "simple projected zero")
    load = v[parent.i]@rhs
    q = -load/rate
    d = q*complex(*item["separation"])
    # The non-gauge minor away from the driven row must be invertible for this reduction.
    singular = np.linalg.svd(m[2:, 2:], compute_uv=False)[-1]
    err = dict(archived_mode=max(abs(m@v)), left=max(abs(v@m)), coordinate=max(abs(m@g)),
               incident_coordinate=max(abs(g[parent.i]@rhs)), residue=max(abs(q-direct)),
               forced_equations=error)
    require(max(err.values()) < 1.e-7 and singular > 1.e-6, "excited mode and coordinate check")
    pair = bend.ec.pair
    trials = {}
    for j, key in enumerate(TRIALS):
        trials[key] = dict(pressure=pair(rhs[0, j]), lapse_projection=pair(load[j]-rhs[0, j]),
                           projection=pair(load[j]), contact=pair(q[j]), direct_pole=pair(direct[j]),
                           charge_zero=pair(q[j]*complex(*item["charge_zero"])),
                           circumference=pair(q[j]*complex(*item["circumference"])),
                           separation=pair(d[j]), magnitude=abs(d[j]))
    return dict(orders=item["orders"], exponent=pair(z), denominator=pair(rate),
                reduced_minimum_singular=singular, residuals=err, trials=trials)


def audit(joint, electron, circulation):
    """Release a third directional moment into both loaded populations at setting four."""
    saved = joint["results"]["bend"]
    require(saved["load"] == 4., "archived first bend")
    cases = []
    for case in saved["cases"]:
        model = background(joint, electron, circulation, case["power"])
        scan = [project(model, r) for r in case["scan"]]

        def change(i, j):
            return max(abs(scan[i]["trials"][key]["magnitude"]-scan[j]["trials"][key]["magnitude"])
                       for key in TRIALS)
        quadrature, profiles = change(-3, -2), change(-2, -1)
        require(quadrature < 1.e-5 and profiles < .001, "release projection refinements")
        cases.append(dict(power=case["power"], scan=scan, quadrature_change=quadrature,
                          profile_change=profiles, sky_lower_bound=model.minimum))
    return dict(load=saved["load"], cases=cases, angular_order=1, new_root_search=False,
                status="conditional growing response to an initially stress-free change of directions",
                assumptions=["existing reflected two-sided populations and scalar gravitational projection",
                             "inherited cubic as weak initial data, smooth face control on both sides",
                             "per signed brightness amplitude, positive Fourier coefficient"],
                full_gravity_solved=False, preparation_selected=False, physical_prediction=False,
                empirical_reference=None, relative_error=None, encapsulation_proved=False)
