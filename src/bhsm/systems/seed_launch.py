"""Localized displacement of a reflecting tube and its radiation in the cubic scalar sector."""
from math import pi

import numpy as np
from scipy.optimize import brentq

from .formation_gravity import modes
from .forward_tube import flight, sky
from .gap_metric import require

PAIRS = ((1, 0), (3, 0), (2, 1))
K = np.array([-2., 14., 6.])
H_WEIGHT = 3*np.array([60., 100., -80.])/16
E_WEIGHT = 3*np.array([-34., -18., 26.])/16
OM, RATIOS = np.array([(m["frequency"], m["spatial_change"]) for m in modes()]).T
# At x=pi/4, in the outward direction. Each real spatial harmonic has norm squared 1/8.
GRAD = np.array([-5., -3., -np.sqrt(3)])/np.sqrt(8)
NORMAL = np.array([1., -1., np.sqrt(3)])/np.sqrt(8)


def pulse():
    """Unit integrated normal motion times one angular Fourier coefficient."""
    g, k = GRAD, NORMAL
    return np.stack([0*g, 0*g, 6*(g+k), 2*(7*g-k)/3], axis=-1)


def initial(c):
    """Convert optical brightness [a1,a3,b1,b3] to (h,u) and their time derivatives."""
    a, b, d, e = np.moveaxis(np.asarray(c), -1, 0)
    return -(3*a+b)/60, (a+b)/60, -(3*d+9*e)/60, (d+9*e)/60


def split(h, u):
    fast = (u-RATIOS[0]*h)/(RATIOS[1]-RATIOS[0])
    return np.stack([h-fast, fast], axis=-1)


def orbit(c, t):
    """Free gravitational comparison after sampling a particular contact state."""
    h, u, dh, du = initial(c)
    a, b = split(h, u), split(dh, du)
    th = np.asarray(t)[..., None, None]*OM
    position = a*np.cos(th)+b*np.sin(th)/OM
    rate = -a*OM*np.sin(th)+b*np.cos(th)
    h2 = position.sum(axis=-1)**2-h*h
    energy = (rate@RATIOS)**2+13*(position@RATIOS)**2-du**2-13*u**2
    return H_WEIGHT*h2+E_WEIGHT*energy


def phase_average(c):
    h, u, dh, du = initial(c)
    a, b = split(h, u), split(dh, du)
    power = (a*a+(b/OM)**2)/2
    return (H_WEIGHT*(power.sum(axis=-1)-h*h)
            + E_WEIGHT*(power@((13+OM**2)*RATIOS**2)-du**2-13*u**2))


def initial_rate(c):
    h, u, dh, du = initial(c)
    return h*(2*H_WEIGHT*dh-10*E_WEIGHT*du)


def quadratic():
    """Phase reduction for real impulses. Columns multiply s1²,s2²,2s1s2,2(c1c2−1)."""
    _, _, dh, du = initial(pulse())
    a, b = split(dh, du).T
    slow, fast = OM
    u, v = RATIOS
    p = a*a*(H_WEIGHT+E_WEIGHT*(13-slow**2)*u*u)/slow**2
    q = b*b*(H_WEIGHT+E_WEIGHT*(13-fast**2)*v*v)/fast**2
    r = a*b*(H_WEIGHT+13*E_WEIGHT*u*v)/(slow*fast)
    s = a*b*E_WEIGHT*u*v
    return np.stack([p, q, r, s], axis=-1)


def weights(width, curvature=True):
    """Squared spatial Fourier weights on a balanced bump. One group has two mirrored pairs."""
    a = np.array([1., 1., 2.])*np.exp(-2*width*np.array([1., 9., 5.]))
    return a*K**2 if curvature else a


def phase_conditions(row):
    p, q, r, s = row
    return np.array([-s, p-s, q-s, (p-s)*(q-s)-r**2])


def tests_of_shape(width):
    coeff = weights(width)@quadratic()
    margins = phase_conditions(coeff)
    near = coeff@np.array([*OM**2, 2*np.prod(OM), -np.sum(OM**2)])
    return dict(width=width, coefficients=coeff, local_growth=near, margins=margins,
                positive_test=bool(np.min(margins) > 0), phase_mean=weights(width)@phase_average(pulse()))


def width_test():
    """Work in z=exp(-8*width). Track the sign of the determinant on the entire interval."""
    from numpy.polynomial import Polynomial
    a = (weights(0.)[:, None]*quadratic())[[0, 2, 1]]
    p, q, r, s = [Polynomial(x) for x in a.T]
    det = (p-s)*(q-s)-r*r
    exact = np.array([-224910., 91449., -2354761., 6082272., 34459152.])
    require(np.max(abs(det.coef-10240000/3141*(3/3200)**2*exact)) < 1.e-8,
            "exact width polynomial")
    roots = [float(x.real) for x in det.roots() if abs(x.imag) < 1.e-10 and 0 < x.real < 1]
    # Positive roots in (0,1) map to positive roots after z=x/(1+x).
    var = Polynomial([0., 1.])
    transformed = sum(v*var**i*(1+var)**(4-i) for i, v in enumerate(det.coef))
    require(len(roots) == 1 and np.count_nonzero(np.diff(np.sign(transformed.coef))) == 1,
            "one determinant crossing")
    z = roots[0]
    for test in (-s, p-s, q-s):
        require(test(z) > 0 and min(test.deriv()(z), test.deriv()(1)) > 0,
                "positive above determinant threshold")
    critical = -np.log(z)/8
    sign = brentq(lambda width: tests_of_shape(width)["local_growth"], 0., 1.)
    return dict(determinant_ascending=det.coef, transformed=transformed.coef,
                critical_width=critical,
                initial_sign_change=sign, z_critical=z, effective_sigma_angle=np.sqrt(2*critical))


def jumps(index, mu, u, v):
    """Complex brightness tests for each ray, outward minus inward at phi=psi=0."""
    a = 1/np.sqrt(2.)
    r = np.broadcast_to(mu, u.shape)

    def evaluate(d):
        # Terms with one, two or three velocity factors in the homogeneous cubic.
        x, y = -a*d+1j*u, a*d+1j*v
        if index == 0:
            unit = a*a*(2*x+x.conj()-2*(x+y+y.conj()))
            second = a*(x*x+2*abs(x)**2-2*(abs(y)**2+x*(y+y.conj())))
            third = x*(abs(x)**2-2*abs(y)**2)
        elif index == 1:
            unit = 3*a*a*x
            second = 3*a*x*x
            third = x**3
        else:
            unit = np.sqrt(3.)*a*a*(2*x+y)
            second = np.sqrt(3.)*a*(x*x+2*x*y)
            third = np.sqrt(3.)*x*x*y
        return np.array([second, -second, unit+3*third, (unit-third)/3])/4
    return evaluate(r)-evaluate(-r)


def memory(index, order, cells, end):
    """Causal kernel for pressure and all four projected radiation sources, per unit speed."""
    mu, u, v, w = sky(order)
    m, n = PAIRS[index]
    jump = jumps(index, mu, u, v)
    base = np.concatenate([np.broadcast_to(16*mu, (1, *u.shape)), 96*jump.conj()])*mu**2*w
    source = base.reshape(5, -1)
    fresh = source.real.sum(axis=1)
    require(np.max(abs(fresh-np.r_[2., pulse()[index]/2])) < 1.e-10, "exposed contact")
    steps = cells*end
    answer = np.zeros((5, steps+1))
    answer[:, 0] = fresh
    # Linear interpolation of speed between time nodes. No prehistory.
    for tau, p, q in flight(.5, mu, u, v)[1:]:
        times = tau.ravel()
        phase = (p**m*q**n).conj().ravel()
        increment = phase.copy()
        active = np.arange(len(times))
        leg = 1
        while len(active):
            active = active[times[active]*leg < end]
            t = times[active]*(leg*cells)
            ix = t.astype(int)
            f = t-ix
            for row, weights_row in zip(answer, source):
                response = (weights_row[active]*phase[active]).real
                row[:-1] += np.bincount(ix, response*(1-f), minlength=steps)
                row[1:] += np.bincount(ix, response*f, minlength=steps)
            phase[active] *= increment[active]
            leg += 1
    return answer


def layer(kernel, k, load, cells, position=1., velocity=0.):
    """Implicit trapezoid including all visits. Signed pressure on the wall is -load*drag."""
    count = kernel.shape[1]
    x, v, drag = np.zeros((3, count))
    x[0], v[0] = position, velocity
    half = .5/cells
    d = kernel[0, 0]
    drag[0] = d*velocity
    denom = 1+half*(half*k+load*d)
    reverse = np.ascontiguousarray(kernel[0, ::-1])
    for j in range(1, count):
        delayed = reverse[-1-j:-1]@v[:j]
        mid = x[j-1]+half*v[j-1]
        v[j] = (v[j-1]-half*(k*(mid+x[j-1])+load*(drag[j-1]+delayed)))/denom
        x[j] = mid+half*v[j]
        drag[j] = delayed+d*v[j]
    work = .5*half*load*np.cumsum((v[1:]+v[:-1])*(drag[1:]+drag[:-1]))
    error = .5*(v[1:]**2+k*(x[1:]**2-position**2)-velocity**2)+work
    return x, v, drag, np.max(abs(error))


def integrated(kernel, k, load, cells, position, velocity):
    """Integrate pressure in time before interpolating across the initial velocity jump."""
    count, half = kernel.shape[1], .5/cells
    displacement = np.zeros(count)
    d = kernel[0, 0]
    reverse = np.ascontiguousarray(kernel[0, ::-1])
    area, speed = 0., velocity
    for j in range(1, count):
        past = reverse[-1-j:-1]@displacement[:j]
        mid = displacement[j-1]+half*speed
        target = area+half*(2*position+displacement[j-1]+mid)
        speed = (velocity-k*target-load*(d*mid+past))/(1+half*(half*k+load*d))
        displacement[j] = mid+half*speed
        area = target+half**2*speed
    return position+displacement


def stream(kernel, v, cells):
    """Free optical flight between jumps on the fixed sphere. No Einstein force on this leg."""
    source = np.array([np.convolve(w, v)[:len(v)] for w in kernel[1:]])
    t = np.arange(len(v))/cells
    result = np.zeros_like(source)
    for j, r in enumerate((1, 3)):
        # a'=r² b, b'=-a gives a+i r b at frequency -r.
        phase = np.exp(1j*r*t)
        y = phase*(source[j]+1j*r*source[j+2])
        value = np.cumsum((y[:-1]+y[1:])/(2*cells))*phase[1:].conj()
        result[j, 1:] = value.real
        result[j+2, 1:] = value.imag/r
    return result.T


def response(order, cells, end, loads, growth=None):
    out = {v: [] for v in loads}
    for j, k in enumerate(K):
        kernel = memory(j, order, cells, end)
        for strength in loads:
            x, v, d, err = layer(kernel, k, strength, cells)
            c = stream(kernel, v, cells)
            require(err < 1.e-8, "moving wall work")
            controlled = np.zeros_like(x)
            if j == 0 and growth is not None:
                r = growth[strength]
                scale = 2/(2-r*r)
                rem = integrated(kernel, k, strength, cells, 1-scale, scale*r)
                controlled = rem+scale*np.exp(-r*np.arange(len(x))/cells)
            out[strength].append(np.column_stack((x, v, d, c, controlled)))
    return {k: np.stack(a, axis=1) for k, a in out.items()}


def launch(record, width):
    """For a displacement of complex coefficient exp(-width*|k|²), combine both axes."""
    c = record[..., 3:7]
    # Each real cosine starts at twice the complex coefficient. There are 2,2,4 directions.
    weight = 8*weights(width, False)
    return phase_average(c)@weight, initial_rate(c)@weight


def template(r, load, order=128):
    """Energy norm and initial returning pressure of the decaying first-mode sky."""
    mu, u, v, w = sky(order)
    norm, pressure = 0., 0.
    for tau, p, _ in flight(.5, mu, u, v)[1:]:
        ratio = np.exp(r*tau)*p.conj()
        depart = -8*r*mu/(1-ratio)
        norm += np.sum(w*mu*abs(depart)**2*np.expm1(2*r*tau)/(8*r))
        pressure -= 2*load*np.sum(w*mu**2*(ratio*depart).real)
    factor = 2/(2-r*r)
    cost = 2/(2-r*r)
    require(abs(load*norm-(2-r*r)) < 1.e-6 and
            abs(pressure+2*load*r+2-r*r) < 1.e-6, "dual mode normalization")
    return dict(rate=r, intensity_per_tension=load, weighted_sky_norm_squared=load*norm,
                minimum_energy=cost, template_multiple=factor,
                required_inward_discounted_impulse=2/r, initial_acceleration=2+factor*pressure)


def audit(prior, formation):
    """Use the archived rates and angular scale, with no additional electron evolution."""
    prev = prior["results"]["tube"]
    factor = formation["results"]["selection"]["center_angular"]
    require(abs(factor-prev["controls"]["central"]["angular"][2]) < 1.e-12, "pressure normalization")
    rates = {v["intensity_per_tension"]: v["exponent"] for v in prev["isotropic_growth"]}
    scans = [tests_of_shape(w) for w in (.05, .1, .15, .1543, .2, .3)]
    require(scans[2]["positive_test"] and not scans[3]["positive_test"]
            and scans[3]["local_growth"] > 0 > scans[4]["local_growth"], "two sign criteria")
    width = .1
    low = response(64, 192, 4, rates, rates)
    high = response(112, 384, 4, rates, rates)
    t = np.arange(4*384+1)/384
    results = []
    for strength, r in rates.items():
        fine = high[strength]
        change = abs(fine[::2]-low[strength]).max(axis=(0, 1))
        require(change[0] < .0002 and change[-1] < .0002 and max(change) < .004, "time and sky refinement")
        x, v, pressure = np.moveaxis(fine[..., :3], -1, 0)
        controlled = fine[:, 0, -1]
        require(np.min(x[:, 0]) > .99999 and np.max(abs(x[:, 1:])) <= 1.00001
                and np.max(abs(controlled)) <= 1.00001, "sign of relative energy")
        target = 2*x[:, 0]+r*v[:, 0]
        share = 1-2*np.exp(r*t)/target
        mean, rate = launch(fine, width)
        sample = np.array([24, 96, 192, 384, 768, 1152, 1536])
        spacing = slice(None, None, 12)
        results.append(dict(**template(r, strength), max_grid_change=change,
                            sampled_times=t[sample], sampled_state=fine[sample, :, :7],
                            sampled_controlled_first=controlled[sample], sampled_fraction=share[sample],
                            ray_work_per_mode=.5*(K*(1-x[sample]**2)-v[sample]**2),
                            projected_mean=factor*mean[sample], projected_initial_rate=factor*rate[sample],
                            time=t[spacing], free_first=x[spacing, 0], prepared_first=controlled[spacing],
                            supplied_fraction=share[spacing], cube=x[spacing, 1], mixed=x[spacing, 2]))
    return dict(status="linear motion with all specular returns and a separate free radiation comparison",
                assumptions=["central thin reflecting tube, fixed unit reference, equal isotropic skies",
                             "unit displacement per real Fourier mode, zero initial speed",
                             "minimum preparation is an initial radiation perturbation in the energy norm",
                             "scalar cubic projection uses the contact data as an independent release",
                             "no contact or material stress included on the free gravity comparison"],
                pairs=PAIRS, stiffness=K, surface_gradient=GRAD, normal_cubic=NORMAL,
                initial_pulse=pulse(), phase_polynomial=quadratic(), width_test=width_test(),
                width_examples=scans, width_for_finite_comparison=width,
                state_columns=["displacement", "speed", "negative_force_per_load", "a1", "a3", "b1", "b3"],
                grids=[[64, 192], [112, 384]], cases=results,
                sufficient_initial_sky_supplied=False, nonlinear_stability_proved=False,
                empirical_reference=None, relative_error=None, physical_prediction=False)
