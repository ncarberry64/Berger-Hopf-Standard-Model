"""A depth-local disturbance of the charged doublet and two reciprocal caps.

Fixed parent geometry and material. Angular clock t/r, energy rE.
The scalar phase and its momentum are eliminated at zero neutral Gauss charge.
"""
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

from . import mixed_induction as mi
from . import return_radial as radial
from .gap_metric import require

ZETA = radial.ZETA
NEUTRAL = mi.Q/8 + mi.S/4
SCALE = 1.e15  # evolve the tiny deviation of the scalar about one


@dataclass(frozen=True)
class Caps:
    mu: float
    inertia: float
    stiffness: float
    d: np.ndarray
    g: np.ndarray
    h: np.ndarray
    x: np.ndarray
    weight: np.ndarray
    basis: np.ndarray
    slope: np.ndarray


def coefficients(mu, r, v0, order):
    x, dx, eigen, overlap, u, ux = radial.basis(order, 192)
    tail = 2*(np.pi/2-x-np.sin(x)*np.cos(x))/np.pi
    weight = dx*tail*(2-tail)*np.cos(x)
    g = overlap/np.sqrt(radial.CAP*r*ZETA**2)
    h = overlap/np.sqrt(5*np.pi**2*r*ZETA**2)
    return Caps(mu, 2*np.pi**2*(r*v0)**2, (r*v0)**2/8, eigen/ZETA**2,
                g, h, x, weight, u, ux)


def hamiltonian(c, ell, rho, a, b):
    """State derivative at fixed canonical data, scalar amplitude 1+rho."""
    s = 1+rho
    return (mi.energy_operator(a, c.mu*s) + ell/(2*c.inertia*s*s)*mi.T
            - np.einsum("i,ijk->jk", b, NEUTRAL))


def acceleration(c, q, ell, rho, b):
    s = 1+rho
    return (ell**2/(c.inertia**2*s**3) - c.stiffness*rho*(2+rho)*s
            - s*(b@b)/4-c.mu*mi.expect(q, mi.M)/c.inertia)


def steady(c):
    """Continue the common-field root with both neutral components active."""
    ref = radial.rotation(c.mu, c.d, c.g)

    def trial(x, evaluate=False):
        ax, az, bx, bz, ell, scalar, omega = x
        a, b = np.array([ax, 0., az]), np.array([bx, 0., bz])
        rho = scalar/SCALE
        h = hamiltonian(c, ell, rho, a, b) - omega*mi.S[2]/2
        _, vec = np.linalg.eigh(h)
        q = (vec*[-1., 0., 0., 1.])@vec.conj().T
        j = -mi.expect(q, mi.Q)
        jn = mi.expect(q, NEUTRAL)
        denom = c.d[:, None]-np.array([omega**2, omega**2, 0.])
        y = c.g[:, None]*j/denom
        t = c.h[:, None]/denom
        chi = c.h@t
        z = t*(jn/(1+c.inertia*(1+rho)**2*chi/4))
        if evaluate:
            return q, y, z, scalar, omega
        return np.r_[(a-c.g@y)[[0, 2]], 1.e6*(b-c.h@z)[[0, 2]],
                     ell-mi.expect(q, mi.T)/2,
                     acceleration(c, q, ell, rho, b)*SCALE/(2*c.stiffness),
                     mi.expect(q, mi.S[2])/2+omega*(y[:, 0]@y[:, 0]+z[:, 0]@z[:, 0])]

    seed = [c.g@ref.position, 0., 0., -2/c.inertia, 1., 0., ref.omega]
    fit = root(trial, seed, tol=1.e-12)
    require(np.linalg.norm(trial(fit.x)) < 1.e-10, "coupled rotation residual")
    q, y, z, scalar, omega = trial(fit.x, True)
    v, w = omega*y@mi.TURN.T, omega*z@mi.TURN.T
    return pack(q, y, v, z, w, scalar, 0.), omega


def pack(q, y, v, z, w, scalar, rate):
    return np.concatenate((np.ascontiguousarray(q).view(float).ravel(),
                           y.ravel(), v.ravel(), z.ravel(), w.ravel(), [scalar, rate]))


def unpack(x):
    q = np.ascontiguousarray(x[:32]).view(complex).reshape(4, 4)
    return (q, *x[32:-2].reshape(4, -1, 3), x[-2], x[-1])


def derivative(c, state, omega):
    q, y, v, z, w, scalar, rate = unpack(state)
    ell = mi.expect(q, mi.T)/2
    a, b, rho = c.g@y, c.h@z, scalar/SCALE
    h = hamiltonian(c, ell, rho, a, b)-omega*mi.S[2]/2
    dy = -c.d[:, None]*y-c.g[:, None]*mi.expect(q, mi.Q)
    jn = mi.expect(q, NEUTRAL)-c.inertia*(1+rho)**2*b/4
    dz = -c.d[:, None]*z+c.h[:, None]*jn
    turn = omega*mi.TURN.T
    return pack(-1j*(h@q-q@h), v-y@turn, dy-v@turn, w-z@turn, dz-w@turn,
                rate, SCALE*acceleration(c, q, ell, rho, b))


def budget(c, state):
    q, y, v, z, w, scalar, rate = unpack(state)
    ell, rho = mi.expect(q, mi.T)/2, scalar/SCALE
    a, b = c.g@y, c.h@z
    s = 1+rho
    matter = mi.expect(q, hamiltonian(c, 0, rho, a, b))
    scalar_part = (ell**2/(2*c.inertia*s**2) + c.inertia*((rate/SCALE)**2/2
                   + c.stiffness*(rho*(2+rho))**2/4 + s**2*(b@b)/8))
    photon = ((v*v+c.d[:, None]*y*y).sum())/2
    neutral = ((w*w+c.d[:, None]*z*z).sum())/2
    angular = mi.expect(q, mi.S)/2+np.sum(np.cross(y, v)+np.cross(z, w), axis=0)
    return np.array([matter, scalar_part, photon, neutral]), angular


def packet(c, base, excess, sign, power=32):
    """Velocity impulse parallel to the prepared photon profile before projection."""
    q, y, v, z, w, scalar, rate = unpack(base.copy())
    kernel = (c.basis*(c.weight*np.cos(c.x)**power))@c.basis.T
    motion = kernel@y
    v += sign*motion*np.sqrt(2*excess)/np.linalg.norm(motion)
    return pack(q, y, v, z, w, scalar, rate)


def angular_gap(tensor):
    return tensor[2, 2]-(tensor[0, 0]+tensor[1, 1])/2


def pressure(c, state):
    """Integrated axial pressure excess, its magnetic part and the virial boundary."""
    q, y, v, z, w, scalar, _ = unpack(state)
    a, b = c.g@y, c.h@z
    j = -mi.expect(q, mi.Q)
    jn = mi.expect(q, NEUTRAL)-c.inertia*(1+scalar/SCALE)**2*b/4
    # The scalar gradient is included in jn. Isotropic terms leave the gap unchanged.
    tensor = -np.outer(a, j)-np.outer(b, jn)
    magnetic, boundary = 0., 0.
    for u, speed in ((y, v), (z, w)):
        field = (2/(ZETA*np.cos(c.x)))[:, None]*(c.basis.T@u)
        grad = (c.slope.T@u)/ZETA
        bb = field.T@(c.weight[:, None]*field)
        tensor += grad.T@(c.weight[:, None]*grad)-bb-speed.T@speed
        magnetic -= 2*angular_gap(bb)
        boundary += angular_gap(u.T@speed)
    return angular_gap(tensor), magnetic, boundary


def continuous(c, base, initial, omega):
    """Validate the hypotheses of the analytic time bounds in return_contact.md."""
    q, y, v, z, w, scalar, _ = unpack(base)
    require(869000 < c.inertia < 870000 and 5500 < c.stiffness < 5510
            and 0 < c.mu < .00045 and c.d[0] > 2.09**2
            and np.linalg.norm(c.g) < .09 and np.linalg.norm(c.h) < .186, "comparison constants")
    require(abs(scalar/SCALE) < 1.e-12 and np.linalg.norm(c.h@z) < 2.4e-6
            and np.linalg.norm(c.g@y) > .0607 and np.linalg.norm(c.g@v) > .127
            and np.linalg.norm(mi.expect(q, mi.Q)) > .115, "reference margins")
    require(np.linalg.norm(np.vstack([y, z])) < .70
            and np.linalg.norm(np.vstack([v, w])) < 1.46, "orbit sizes")
    b = 2*np.sqrt(c.weight)/(ZETA*np.cos(c.x))
    require(np.linalg.norm(b*(c.basis.T@y[:, 0])) > 1.41 and
            np.linalg.norm(b[:, None]*(c.basis.T@np.column_stack([y[:, 2], z[:, 2]]))) < .00003,
            "magnetic directions")
    dv = unpack(initial)[2]-v
    level = np.linalg.norm(dv)
    k = np.sqrt(.12*.18)
    end = 2*np.pi*ZETA
    upper = .02845*np.exp(.001*6.67)
    require(level < .02845 and 6.66 < end < 6.67 and 2.10 < omega < 2.11
            and upper*np.cosh(k*6.67) < .044 and upper*.18*np.sinh(k*6.67)/k < .041,
            "continuous field and state comparison")
    require(c.d[1] > omega**2 and 1 < omega/np.sqrt(c.d[0]) < 1.01, 'phase test')
    primary = c.g[0]*np.linalg.norm(dv[0, :2])-np.linalg.norm(c.g[1:])*np.linalg.norm(dv[1:])
    require(abs(c.g@y[:, 2]) < 1.e-12 and np.linalg.norm(dv[:, 2]) < 1.e-12 and
            np.linalg.norm(dv[:, 1]) < 1.e-12, "planar free comparison to stated precision")
    for duration, fraction, any_axis in ((3.335, .60, .40), (6.67, .24, .04)):
        integral = upper*(np.cosh(k*duration)-1)/.12
        require(primary-1.01*.09**2*integral > fraction*np.linalg.norm(c.g@dv),
                "unreturned projection")
        require(primary/np.sqrt(2)-1.01*.09**2*integral-1.e-9 > any_axis*np.linalg.norm(c.g@dv),
                "orientation-independent distance")
    end_term = (.70*.044+.044/2.09*(1.46+.044)+.70*.02845)/6.66
    require((1.41-.044)**2-2*(.044+.00003)**2-end_term > 1.84, "mean axial excess")
    return dict(duration=round(float(end), 9), field_difference_below=.044, state_trace_distance_below=.041,
                projected_magnetic_over_two_above=.058, projected_electric_above=.123,
                projected_current_above=.074, error_fraction_above_first_round_trip=.60,
                error_fraction_above_whole_run=.24, any_axis_fraction_above_first_round_trip=.40, any_axis_fraction_above_whole_run=.04,
                mean_axial_excess_above=1.84)


def harmonics(c):
    k = np.arange(len(c.d))*2+1
    rows = np.cos(np.outer(c.x, k))
    trans = np.linalg.lstsq(rows, c.basis.T, rcond=None)[0]
    require(np.max(abs(rows@trans-c.basis.T)) < 1.e-8, "odd cosine representation")
    return k, trans


def nonvanishing(c, base, omega):
    """Pointwise control on the inner collar for these finite radial spaces."""
    k, trans = harmonics(c)
    nodes = np.linspace(0., np.pi/8, 4097)
    grid = np.cos(np.outer(nodes, k))@trans
    half = nodes[1]/2
    bound = np.max(np.linalg.norm(grid, axis=1))+half*np.linalg.norm(k)*np.linalg.norm(trans, 2)
    y = unpack(base)[1][:, 0]
    floor = np.min(grid@y)-half*np.sum(abs(k*(trans@y)))
    require(floor > .915 and bound < 11 and .915*omega-11*.044 > 1.43
            and .915-11*.044/2.09 > .68, "inner strength")
    return dict(maximum_depth="pi/8", electric_coefficient_above=1.43,
                potential_coefficient_above=.68, pointwise_continuum_bound=False)


def collar(c, cut=np.pi/8):
    """Exact polynomial space evaluated on a separate quadrature of the inner region."""
    from scipy.special import roots_legendre

    t, weight = roots_legendre(96)
    x = np.r_[cut*(1+t)/2, cut]
    k, trans = harmonics(c)
    u = np.cos(np.outer(x, k))@trans
    ux = (-k*np.sin(np.outer(x, k)))@trans
    p = np.cos(x)*(1-((2*x+np.sin(2*x))/np.pi)**2)
    dw = p[:-1]*weight*cut/2
    g, grad = u[:-1], ux[:-1]/ZETA
    b = 2*g/(ZETA*np.cos(x[:-1, None]))
    mass = g.T@(dw[:, None]*g)
    slope = grad.T@(dw[:, None]*grad)
    curl = b.T@(dw[:, None]*b)
    flux = -p[-1]*np.outer(u[-1], ux[-1])/ZETA**2
    return mass, slope, curl, flux


def inside(matrices, fields):
    """Energy, radial pressure, outward flux in both inner caps."""
    mass, grad, curl, flux = matrices
    kinetic, magnetic, outward = 0., 0., 0.
    for y, v in fields:
        kinetic += np.sum(v*(mass@v))+np.sum(y*(grad@y))
        magnetic += np.sum(y*(curl@y))
        outward += np.sum(v*(flux@y))
    return np.array([(kinetic+magnetic)/2, (kinetic-magnetic)/2, outward])


def observe(c, base, state, matrices, omega):
    """Separate actual transfer including interference from energy of the difference."""
    q, y, v, z, w, scalar, _ = unpack(state)
    q0, y0, v0, z0, w0, _, _ = unpack(base)
    dy, dv, dz, dw = y-y0, v-v0, z-z0, w-w0
    parts, angular = budget(c, state)
    difference = ((dv*dv+dw*dw+c.d[:, None]*(dy*dy+dz*dz)).sum())/2
    err = np.linalg.norm(c.g@dv-omega*mi.TURN@(c.g@dy))
    de, pr, fl = inside(matrices, ((dy, dv), (dz, dw)))
    real = inside(matrices, ((y, v), (z, w)))
    actual_j = -mi.expect(q, mi.Q)
    actual_n = mi.expect(q, NEUTRAL)-c.inertia/4*(1+scalar/SCALE)**2*(c.h@z)
    source = (c.g@matrices[0]@v)@actual_j+(c.h@matrices[0]@w)@actual_n
    j = -mi.expect(q-q0, mi.Q)
    jn = (mi.expect(q-q0, NEUTRAL) - c.inertia/4 *
          ((1+scalar/SCALE)**2*(c.h@z)-(1+base[-2]/SCALE)**2*(c.h@z0)))
    work = (c.g@matrices[0]@dv)@j+(c.h@matrices[0]@dw)@jn
    return np.r_[parts.sum(), np.linalg.norm(angular), difference, err, de, pr, fl, work,
                 real, pressure(c, state), np.linalg.norm(q@q@q-q), np.linalg.norm(c.h@dz),
                 parts[0]+parts[1], np.linalg.norm(c.g@v), np.linalg.norm(c.g@y), source]


def evolve(c, base, omega, excess, sign, steps=512, tol=2.e-10):
    initial = packet(c, base, excess, sign)
    bounds = continuous(c, base, initial, omega)
    times = np.linspace(0., 2*np.pi*ZETA, steps+1)
    sol = solve_ivp(lambda _, state: derivative(c, state, omega), (0., times[-1]),
                    initial, method="DOP853", rtol=tol, atol=tol/200, t_eval=times)
    require(sol.success and len(sol.t) == len(times), "causal evolution")
    matrices = collar(c)
    values = np.array([observe(c, base, row, matrices, omega) for row in sol.y.T])
    return times, values.T, bounds


def comparison(c, base, omega, excess, steps=1024, tol=2.e-10):
    """Matched opposite kicks cancel the part linear in the initial velocity."""
    from scipy.integrate import cumulative_simpson

    def accumulated(x):
        return cumulative_simpson(x, x=times, initial=0.)

    signs = []
    for sign in (1, -1):
        times, rows, bounds = evolve(c, base, omega, excess, sign, steps, tol)
        (energy, angular, diff, err, inside_diff, radial_diff, diff_flux, work,
         inner, radial_pressure, flux, gap, mag, bd, spectral, neutral, matter,
         electric, potential, source) = rows
        require(np.ptp(energy) < 5e-10 and np.max(angular) < 2e-10
                and np.max(spectral) < 2e-10, "constrained energy, momentum and spectrum")
        require(abs(energy[0]-sum(budget(c, base)[0])-excess) < 1.e-12, "kick energy")
        require(max(abs(inner-inner[0]+accumulated(flux-source))) < excess*7e-6
                and max(abs(inside_diff-inside_diff[0]+accumulated(diff_flux-work))) < excess*4e-7,
                "resolved collar flux and work")
        require(max(abs(accumulated(gap-mag)+bd-bd[0])) < 2.e-9, "pressure virial")
        require(min(electric) > .123 and min(potential) > .058 and max(neutral) > 1.e-9,
                "electromagnetic contact and neutral response")
        signs.append(rows)

    positive, negative = signs
    pair = (positive+negative)/2
    efflux = accumulated(pair[10])/excess
    pair_work = accumulated(pair[19])/excess
    inner_change = (pair[8]-pair[8, 0])/excess
    inner_pressure = (pair[9]-pair[9, 0]+pair[4, 0])/excess
    relative = pair[3]/pair[3, 0]
    require(max(abs(inner_change+efflux-pair_work)) < 4.e-7, "paired balance")
    third, echo = 3*steps//16, 15*steps//32
    require(.77 < efflux[third] < .79 and .06 < efflux[echo] < .09
            and min(relative) > .78 and min(relative) < .80, "outgoing and returning work")

    def f(x):
        return round(float(x), 7)

    samples = {}
    for name, i in (("launch", 0), ("outward", third), ("return", echo),
                    ("second_outward", 5*steps//8), ("end", steps)):
        samples[name] = dict(time=f(times[i]), signed_outward_transfer=f(efflux[i]),
                             source_work_inner=f(pair_work[i]), inner_field_change=f(inner_change[i]),
                             radial_pressure_excess=f(inner_pressure[i]), error_fraction=f(relative[i]),
                             mean_angular_gap_at_sample=f(pair[11, i]))
    return dict(
        impulse_energy=excess, continuous=bounds, samples=samples,
        initial_inner_fraction=f(pair[4, 0]/excess), peak_sampled_export=f(max(efflux)),
        least_sampled_error_fraction=f(min(relative)),
        peak_absolute_matter_and_scalar_change_fraction=f(max(abs(pair[16]-pair[16, 0]))/excess),
        single_sign_export_at_outward_sample=[f(accumulated(s[10])[third]/excess) for s in signs],
        mean_angular_gap=[f(accumulated(s[11])[-1]/times[-1]) for s in signs],
        profile=dict(time=[f(t) for t in times[::steps//128]],
                     export=[f(v) for v in efflux[::steps//128]],
                     pressure=[f(v) for v in inner_pressure[::steps//128]],
                     error=[f(v) for v in relative[::steps//128]]))


def audit(mixed, path, coupled):
    old = mixed["results"]["induction"]
    r = np.exp(float(path["log_radius"][1]))
    v0 = float(coupled["results"]["local"]["v0"])
    c = coefficients(float(old["mR"]), r, v0, 32)
    base, omega = steady(c)
    q, y, v, z, w, scalar, _ = unpack(base)
    energy, angular = budget(c, base)
    dq, dy, dv, dz, dw, ds, drate = unpack(derivative(c, base, omega))
    require(np.linalg.norm(angular) < 1.e-10 and np.linalg.norm(dq) < 1.e-10
            and max(np.linalg.norm(dv), np.linalg.norm(dw), abs(drate)) < 1.e-9
            and max(np.linalg.norm(dy), np.linalg.norm(dz), abs(ds)) < 1.e-14, "rotating state")
    runs = {name: comparison(c, base, omega, value)
            for name, value in old["conserved_energy_excess"].items()}
    # Period-average virial test with unchanged transverse magnetic second moment.
    # This is extra stored energy on a balanced orbit, not a cost paid each cycle.
    capacity = pressure(c, base)[0]/4
    ratio = capacity/max(old["conserved_energy_excess"].values())
    require(ratio > 1200, "axial storage alone exceeds the new energy")
    return dict(
        field_only_periodic_balance=dict(
            fixed_transverse_moment=True, axial_energy_increment=round(float(capacity), 9),
            ratio_to_larger_impulse=round(float(ratio), 4), repeated_work_per_turn=False,
            restorative_source_derived=False),
        scope="two projected neutral connections, both spin states and a shared scalar",
        assumptions=["fixed material and metric at the saved radius", "even reflected caps",
                     "opposite velocity kicks with cos(x)^32 profile and matched excess",
                     "conformal time t/r and energy rE", "32 radial modes per component"],
        angular_frequency=round(float(omega), 11), pressure_gap=round(float(pressure(c, base)[0]), 9),
        projected_potential=round(float(c.g@y[:, 0]), 11),
        projected_neutral=[round(float(b), 14) for b in c.h@z],
        scalar_offset_times_1e15=round(float(scalar), 8),
        neutral_charge_before_scalar=round(float(mi.expect(q, mi.T)/4), 10),
        energies=[round(float(e), 14) for e in energy],
        inner_twist=nonvanishing(c, base, omega), pulses=runs, full_return=False,
        empirical_reference=None, relative_error=None, physical_prediction=False,
        complete_parent_constraints=False, angular_localization_derived=False)
