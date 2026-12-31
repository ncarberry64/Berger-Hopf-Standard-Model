"""Second variation of the orbital population during the cubic Einstein/transport release."""
from math import pi

import numpy as np
from scipy.optimize import brentq
from scipy.special import eval_legendre, roots_legendre

from .formation_gravity import modes
from .gap_metric import require

GROUPS = ("first", "cube", "mixed")


def wave(t):
    """All entries per unit initial h'. Energy and the averaged imprint are quadratic."""
    t = np.asarray(t)
    h, u, dh, du = np.zeros((4,)+t.shape)
    for row in modes():
        w, g, q = row["frequency"], row["release_slope"], row["spatial_change"]
        b = g*np.sin(w*t)/w
        v = g*np.cos(w*t)
        h, u, dh, du = h+b, u+q*b, dh+v, du+q*v
    return h, u, dh, du


def changes(t):
    """Squared-amplitude changes for path frequencies one and three."""
    h, u, dh, du = wave(t)
    delta = np.array([25*((h+u)**2+(dh+du)**2-1.),
                      25*((h+3*u)**2+((dh+3*du)**2-1.)/9)])
    cost = du**2+13*u**2
    require(np.max(abs(delta-np.array([5*h*h-cost, 3*cost-5*h*h]))) < 2.e-12,
            "transport and metric energies")
    return delta


def power(x, y, m, n, r):
    """Squared ray Fourier coefficients of the positive azimuthal part at r = 1,3."""
    a, b = ((1+x)**2-y*y)/4, ((1-x)**2-y*y)/4
    c, d = ((1+y)**2-x*x)/4, ((1-y)**2-x*x)/4
    if (m, n) == (1, 0):
        return (a*(3*a+6*b-2)**2 if r == 1 else 9*a*a*b)/4
    if (m, n) == (3, 0):
        return (9*a*a*b if r == 1 else a**3)/4
    require((m, n) == (2, 1), "canonical cubic")
    return 3*(a*a*d+4*a*b*c-4*a*a*b if r == 1 else a*a*c)/4


def imprint(x, y, m, n, r):
    """Average over free flight phase and both longitudes. Includes both ray signs."""
    step = 1.e-20
    out = 0.
    for s in (-1, 1):
        a, b = s*x, s*y
        w = power(a, b, m, n, r)
        dx = np.imag(power(a+1j*step, b, m, n, r))/step
        dy = np.imag(power(a, b+1j*step, m, n, r))/step
        out += 4*(3*w+(a-m/r)*dx+(b-n/r)*dy)
    return out


def paired(x, y, m, n, r):
    return (imprint(x, y, m, n, r)+imprint(y, x, m, n, r))/2


def coefficients(d1, d3):
    """Sign-even, axis-balanced response on 1, X^2+Y^2, (X^2-Y^2)^2."""
    return np.array([[13*d1+21*d3, 6*d1-66*d3, -99*d1+45*d3],
                     [-27*d1-3*d3, 126*d1+6*d3, -99*d1+45*d3],
                     [15*d1-d3, -66*d1+30*d3, 99*d1-45*d3]])/32


def verify_orbits():
    """Check reductions on the full diamond with a product quadrature."""
    v, w = roots_legendre(18)
    x, y = (v[:, None]+v)/2, (v[:, None]-v)/2
    weight = np.outer(w, w)/4
    def average(z):
        return np.sum(z*weight)
    basis = np.array([np.ones_like(x), x*x+y*y, (x*x-y*y)**2])
    errors = []
    for r in (1, 3):
        raw = [paired(x, y, m, n, r) for m, n in ((1, 0), (3, 0), (2, 1))]
        even = np.array([(z+z.T)/2 for z in raw])
        expected = np.einsum("ij,jkl->ikl", coefficients(int(r == 1), int(r == 3)), basis)
        errors.append(np.max(abs(expected-even)))
        for z in raw:
            errors += [abs(average(z)-1/8), abs(average(z*eval_legendre(4, x+y))),
                       abs(average(z*eval_legendre(4, x-y))), abs(average(z*x)), abs(average(z*y))]
        choice = (raw[1]+raw[2])/2
        direct = (3*(5*(x+y)**2-1) if r == 1 else 9*(x+y)**2-1)/16
        complement = (raw[0]+paired(x, -y, 2, 1, r))/2
        errors.extend([np.max(abs(choice-direct)), np.max(abs(choice+complement-.25))])
    require(max(errors) < 1.e-11, "path weights, stress-invisible harmonic and global ledger")
    return max(errors)


def projected(h2, cost, angular):
    d1 = 5*h2-cost
    d3 = 3*cost-5*h2
    rows = coefficients(d1, d3)
    preference = (15*h2+6*cost)/8
    shape = dict(zip(GROUPS, angular*rows[:, 1]))
    shape.update(hopf=angular*preference)
    half = (rows[1]+rows[2])/2
    require(np.max(abs(half[0]+5*h2/8)) < 1.e-11 and
            np.max(abs(half[1]-preference)) < 1.e-11 and
            np.max(abs(rows[0]+rows[1]+2*rows[2]-np.array([cost, 0*cost, 0*cost]))) < 1.e-10,
            "Hopf and fully isotropic power averages")
    return dict(h2=h2, cost=cost, uniform_change=-5*h2/8, preference=preference,
                mean_energy=cost/4, unsigned_second_relative=h2/8+3*cost/10,
                orbit_weights=rows, aligned_shape=shape)


def sample(t, angular):
    h, u, dh, du = wave(t)
    changes(t)
    return dict(time=t, lapse=h, scale=u, clock=h+u, lapse_rate=dh, scale_rate=du,
                **projected(h*h, du*du+13*u*u, angular))


def means(angular):
    """Average coefficients of the quadratic variation, not the full nonlinear solution."""
    h2 = cost = 0.
    for row in modes():
        w, g, q = row["frequency"], row["release_slope"], row["spatial_change"]
        h2 += .5*(g/w)**2
        cost += .5*(q*g)**2*(1+13/w**2)
    return projected(h2, cost, angular)


def audit(prior):
    old = prior["results"]["tube"]
    center = old["controls"]["central"]
    angular = center["angular"][2]
    averaged = means(angular)
    t0 = brentq(lambda t: wave(t)[0], 3., 5.)
    crossing = sample(t0, angular)
    require(crossing["aligned_shape"]["cube"] < 0 < crossing["aligned_shape"]["hopf"],
            "clock return distinguishes two preparations")
    times = np.linspace(0., 2*pi/modes()[0]["frequency"], 321)
    series = sample(times, angular)
    need = old["central_angular_per_tension_threshold"]/averaged["preference"]
    # For the stationary projection, the cross term integrates away in the first two modes.
    passive_limit = 2/(averaged["preference"]-2*averaged["uniform_change"])
    return dict(status="second variation around uniform radiation, aligned frozen-tube diagnostic",
                assumptions=["degree-three scalar release with the same hidden initial sky and no external drive",
                             "no initial second-order orbital change, no collision during this variation",
                             "average over both azimuths and free path phase at fixed time",
                             "the archived stationary stiffness is applied to the projected distribution only"],
                orbit_reduction_error=verify_orbits(), groups=GROUPS, center_angular=angular,
                first_clock_return=crossing, mean_coefficients=averaged,
                mean_threshold_on_intensity_times_amplitude_squared=need,
                stationary_mean_max_amplitude_squared_for_residue_bound=passive_limit,
                equal_power_by_hopf_order={"absolute_three": 1, "absolute_one": -1},
                cube_power_interval=[4/9, 13/22], fourth_projection=0,
                sample=dict(time=times, lapse=series["lapse"], scale=series["scale"],
                            aligned_shape=series["aligned_shape"], preference=series["preference"],
                            mean_energy=series["mean_energy"]),
                positive_uniform_margin=False, nonlinear_stability_proved=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)


def source_rows(loop, order=20):
    """Third sky moment tested at the meridian, in the existing crossing measure."""
    from scipy.special import eval_jacobi

    v, w = roots_legendre(order)
    r = (1+v[:, None, None])/2
    s2 = (1+v[None, :, None])/2
    angle = pi*(np.arange(2*order)+.5)/order
    rs = r*np.sqrt(s2)
    y = r*r
    rad = np.sqrt(1-s2)*np.sin(angle)
    base = rs**2-(1-y)*(1-s2)*np.cos(angle)**2
    co, si = 2*y-1-base, 2*r*np.sqrt(1-y)*rad
    degree = len(loop.a)
    phase = 2*pi*np.arange(2*degree+1)/(2*degree+1)
    weights = np.outer(w, w)[:, :, None]/(8*order)
    unit = np.ones_like(base)
    columns = [unit*rs, 0*unit]
    for j in range(1, degree+1):
        values = [eval_jacobi(j, 0, 1, base+co*np.cos(t)+si*np.sin(t)) for t in phase]
        a = np.sqrt(2*(j+1))*rs*np.fft.rfft(values, axis=0)/len(phase)
        columns.append(a[0].real)
        for b in a[1:j+1]:
            columns.extend((2*b.real, -2*b.imag))
    z = np.stack(columns).reshape(len(columns), -1)
    weighted = z*np.broadcast_to(weights, base.shape).ravel()
    require(np.max(abs(weighted@z.T-loop.q)) < 1.e-11, "same angular contact basis")
    # f0 = -5 DH -25 H(V) for Im z1(3y-2) and Im z1^3, evaluated at phi=0.
    a = (1-y)*rad**2
    sky = -5*np.sqrt(s2)*np.array([3*y-2+5*(3*(a+s2)-2), 3*y+5*(3*a-s2)])
    rows = sky.reshape(2, -1)@weighted.T
    require(np.max(abs(rows[:, 0]-np.array([-45., 35.])/48)) < 1.e-12, "rigid slip control")
    return rows


def source(layer, rows, selection):
    """Instantaneous source overlap only. Azimuthal symmetry excludes both mixed directions."""
    from .cycle_beat import matched
    from .equilibrium_memory import parts
    from .recirc_loop import T

    m = layer.loop
    projection = source_rows(m)
    err = np.max(abs(projection-source_rows(m, 24)))
    _, first, _, vel = matched(layer)
    initial = projection@(first-layer.skin.u@vel)
    require(max(err, np.max(abs(initial))) < 1.e-12, "contact convergence and matched launch")
    result = {}
    for name, record in rows.items():
        memory, v = parts(layer, np.array(record["state"]))[2:5:2]
        inc = np.array(record["trace"][0][:layer.n])-memory
        gap = inc-layer.skin.u@v
        require(abs(gap[1]) < 1.e-14, "no inherited flux column")
        impulse = -2*record["model"]["eps"]*m.scale/T*(projection@gap)
        p = impulse[1]**2/(impulse@impulse)
        # Hypothetical isolation of these two projections at unit total power.
        slopes = {}
        for label in ("mean_coefficients", "first_clock_return"):
            k = selection[label]["aligned_shape"]
            slopes[label] = (1-p)*k["first"]+p*k["cube"]
        result[name] = dict(overlap=impulse, cube_share=p, isolated_axis_mean=slopes)
    return dict(status="one contact in optical intensity units, projection before subsequent flight",
                tests=["sine_first", "sine_cube"], rigid_gap=projection[:, 0], matched_gap=initial,
                quadrature_error=err, cases=result, mixed_and_second_zero=True)


def readout(electron, restart, prior, contact, selection):
    """Apply the same projected distribution to instantaneous angular-work probes."""
    from .equilibrium_memory import parts
    from .formation_contact import drag
    from .parent_stationary_energy import model

    rows = {"e": restart["trials"]["e"], **restart["comparisons"]}
    l = model(electron, rows["e"]["model"]["mu"]).layer
    matrices = drag(l.degree)
    out = {}
    for name, record in rows.items():
        v = parts(l, np.array(record["state"]))[4]
        torque = -2*record["model"]["eps"]/(pi*l.loop.scale)*(matrices@v)
        require(np.max(abs(torque[1:]-contact["cases"][name]["torque_derivatives"])) < 1.e-14,
                "same torque convention")
        singular = np.linalg.svd(torque, compute_uv=False)
        require(singular[-1] > 1.e-12, "separate intensity, preference and fourth harmonic")
        predictions = {}
        for key in ("first_clock_return", "mean_coefficients"):
            sample_data = selection[key]
            coeff = [sample_data["unsigned_second_relative"], sample_data["preference"], 0.]
            delta = coeff@torque
            x, y, h = np.linalg.lstsq(torque.T, delta, rcond=None)[0]
            h2, energy = 8*(2*y/5-x)/5, x-y/15
            residual = max(abs(h2-sample_data["h2"]), abs(energy-sample_data["mean_energy"]), abs(h))
            require(residual < 1.e-9, "torque inversion control")
            predictions[key] = dict(torque=delta, power=delta@v/l.loop.scale, inversion_error=residual)
        out[name] = dict(singular_values=singular, **predictions)
    old = prior["results"]["tube"]["controls"]
    thresholds = {}
    for label, c in old.items():
        need = np.array(c["required_per_tension"])[1:]/c["angular"][2:]
        thresholds[label] = dict(y=c["y"], per_preference=need,
                                 per_mean_amplitude_squared=need/selection["mean_coefficients"]["preference"])
    return dict(status="synthetic sensitivities per background intensity times squared release amplitude",
                assumptions=["fixed reference cuts and unit optical scale",
                             "linear variation of drag in a fixed stationary incident sky",
                             "1431 velocities as probe directions with all other terms subtracted",
                             "separate balancing load required away from the central tube"],
                cases=out, contact_source=source(l, rows, selection),
                required_strength=thresholds, measured=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
