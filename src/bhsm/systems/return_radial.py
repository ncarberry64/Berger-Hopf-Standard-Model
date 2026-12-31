"""Distributed electromagnetic comparison for a prepared rotating state.

One common connection in both fixed caps replaces the local Maxwell sector.
Use the old intrinsic radius r as length and clock, parent radius zeta*r.
"""
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eigh
from scipy.special import eval_jacobi, roots_legendre

from . import mixed_induction as mi
from .gap_metric import require

ZETA = 512*(43264-3675*np.pi**2)/(11025*np.pi**5)
CAP = 64*np.pi**2/3


def basis(n, order=160):
    """Free squared frequencies in parent time and projection overlaps.

    The basis cos(x)*P(2*sin(x)^2-1) is complete in the weighted form.
    The Jacobi parameters remove the largest weight variation.
    """
    require(1 <= n <= 40 and order >= 3*n, "radial quadrature size")
    t, w = roots_legendre(order)
    x, dx = (t+1)*np.pi/4, w*np.pi/4
    c, s = np.cos(x), np.sin(x)
    tail = 2*(np.pi/2-x-s*c)/np.pi
    lam = tail*(2-tail)
    p = dx*lam*c
    arg = 2*s*s-1
    poly = np.array([eval_jacobi(i, 2.5, -.5, arg) for i in range(n)])
    dpoly = np.zeros_like(poly)
    for i in range(1, n):
        dpoly[i] = (i+3)/2*eval_jacobi(i-1, 3.5, .5, arg)
    basis = c*poly
    slope = s*(-poly+4*c**2*dpoly)
    mass = (basis*p)@basis.T
    stiff = (slope*p)@slope.T+4*(poly*p)@poly.T
    lam_n, vectors = eigh(stiff, mass)
    b = vectors.T@basis@(15*p*lam/(2*np.pi*ZETA))
    vectors *= np.where(b >= 0, 1., -1.)
    return x, dx, lam_n, np.abs(b), vectors.T@basis, vectors.T@slope


def modes(n, order=160):
    """Parent squared frequencies and positive overlaps."""
    return basis(n, order)[2:4]


@dataclass(frozen=True)
class Orbit:
    mu: float
    d: np.ndarray
    g: np.ndarray
    omega: float
    position: np.ndarray
    delta: np.ndarray


def rotation(mu, d, g):
    """Rotating relative occupation and caps above the first free radial pole."""
    k2 = mi.K**2
    D = k2+mu**2
    r, offset = .05, .01
    for _ in range(20):
        omega2 = d[0]+offset
        F = np.sqrt(k2*r*r+omega2*D/4)
        L = np.sqrt(D+r*r+omega2/4+2*F)
        B = 2*(1+k2/F)/L
        A = (1+D/F)/(2*L)
        tail = g[1:]/(d[1:]-omega2)
        factor = 1+B*(g[1:]@tail)
        offset = B*g[0]**2/factor
        r = np.sqrt(A/((factor/g[0])**2+B**2*(tail@tail)))
    omega = np.sqrt(d[0]+offset)
    profile = -B*r*g/(d-d[0]-offset)
    _, u = np.linalg.eigh(mi.energy_operator([r, 0., 0.], mu)-omega*mi.S[2]/2)
    delta = (u*[-1., 0., 0., 1.])@u.conj().T
    j = -mi.expect(delta, mi.Q)
    require(abs(g@profile-r) < 1.e-13 and abs(j[0]+B*r) < 1.e-13 and
            np.linalg.norm((d-omega**2)*profile-j[0]*g) < 1.e-13 and
            abs(mi.expect(delta, mi.S[2])/2+omega*(profile@profile)) < 1.e-13,
            "radial orbit residual and angular generator")
    return Orbit(mu, d, g, omega, profile, delta)


def launch(orbit, eps):
    """Shape-preserving reciprocal disturbance of all radial modes."""
    n = orbit.g.size
    y = np.zeros((n, 2))
    v = np.zeros_like(y)
    y[:, 0] = orbit.position*(1+eps)
    v[:, 1] = orbit.position*orbit.omega/(1+eps)
    return y, v


def disturb(orbit, eps, tol=1.e-11):
    """Six periods in co-rotating axes. Live matter and independent work ledgers."""
    mu, d, g, w, q0 = orbit.mu, orbit.d, orbit.g, orbit.omega, orbit.delta
    turn = mi.TURN[:2, :2]
    n = d.size
    u0, v0 = launch(orbit, eps)
    r = g@orbit.position

    def pack(q, u, v, work):
        return np.concatenate((np.ascontiguousarray(q).view(float).ravel(),
                               u.ravel(), v.ravel(), work))

    def unpack(z):
        return (np.ascontiguousarray(z[:32]).view(complex).reshape(4, 4),
                z[32:32+2*n].reshape(n, 2), z[32+2*n:-2].reshape(n, 2), z[-2:])

    def rhs(time, z):
        q, u, v, _ = unpack(z)
        a = g@u
        h = mu*mi.M+mi.K*mi.T+a[0]*mi.Q[0]+a[1]*mi.Q[1]-w*mi.S[2]/2
        j = -mi.expect(q, mi.Q[:2])
        force = g[:, None]*j
        gain = (force*v).sum(axis=1)
        return pack(-1j*(h@q-q@h), v+w*u@turn, -d[:, None]*u+w*v@turn+force,
                    [gain[0], gain[1:].sum()])

    times = np.linspace(0., 12*np.pi/w, 769)
    sol = solve_ivp(rhs, (0, times[-1]), pack(q0, u0, v0, [0., 0.]), method="DOP853",
                    t_eval=times, rtol=tol, atol=tol/100)
    require(sol.success and sol.t.size == times.size, "disturbance trajectory")
    records = []
    for z in sol.y.T:
        q, u, v, work = unpack(z)
        a = g@u
        hm = mi.expect(q, mi.energy_operator([a[0], a[1], 0.], mu))
        hf = .5*(d*np.sum(u*u, axis=1)+np.sum(v*v, axis=1))
        axis = mi.expect(q, mi.S[2])/2+np.sum(u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0])
        records.append([np.linalg.norm(a)/r-1, np.linalg.norm(g@v)/(w*r)-1, axis,
                        hm, hf[0], hf[1:].sum(), *work, np.linalg.norm(q@q@q-q),
                        np.linalg.norm(mi.expect(q, mi.Q[:2]))])
    da, dp, momentum, matter, low, high, w1, w2, spectral, current = np.array(records).T
    require(max(abs(momentum)) < 2.e-10 and max(spectral) < 2.e-9,
            "angular generator and relative occupation")
    require(max(abs(low-low[0]-w1)) < 2.e-10 and max(abs(high-high[0]-w2)) < 2.e-12
            and max(abs(matter-matter[0]+w1+w2)) < 2.e-10, "energy and work")
    excess = eps**2/2*((d+w*w*(3+2*eps)/(1+eps)**2)@orbit.position**2)
    hm0 = mi.expect(q0, mi.energy_operator([r, 0., 0.], mu))
    hf0 = .5*((d+w*w)@orbit.position**2)
    require(abs(matter[0]+low[0]+high[0]-hm0-hf0-excess) < 1.e-13, "disturbance energy")
    return dict(energy_excess=round(float(excess), 11),
                final_relative_amplitude=round(float(da[-1]), 9),
                minimum_sampled_electric_ratio=round(float(1+min(dp)), 9),
                minimum_sampled_magnetic_ratio=round(float(1+min(da)), 9),
                minimum_sampled_current=round(float(min(current)), 9),
                higher_mode_work_range=[round(float(f(w2)), 13) for f in (min, max)],
                higher_mode_final_work=round(float(w2[-1]), 13),
                higher_mode_peak_gain_over_excess=round(float(max(w2)/excess), 9),
                first_mode_work_range=[round(float(f(w1)), 11) for f in (min, max)])


def bounds(radius, old_frequency):
    """Arithmetic checks for the continuum estimates in docs/return_radial.md."""
    require(1.061 < ZETA < 1.062 and .994 < radius < .996, "fixed cap chart")
    d1 = 4.878/ZETA**2
    d2 = 20.878/ZETA**2
    norm = CAP*radius*ZETA**2
    require(1.89/norm > .008 and 1.90/norm < .0081, "coupling norm")
    require(d1 > 2.079**2 > old_frequency**2 and d2 > 18.5, "old frequency below gap")
    require(6.3/ZETA**2+.017 < 5.62, "branch frequency range")
    # Free form of f divided by its squared norm.
    nu = (35*np.pi/256)*(4+1024/(10*np.pi**4))*(15/(2*np.pi*ZETA))**2/1.89
    require(nu < 5.82 and (5.82-4.878)/16 < .06, "first mode overlap")
    gap = 18.5-5.62
    tail = .06*.0081
    ratio = (1+2*tail/gap)**2/(.94*.008)+4*tail/gap**2
    require(ratio < 135 and .5*.0081 < .10**2, "orbit bounds")
    require(.01*np.sqrt(135*(1+1/.99**2)) < .166
            and .01*np.sqrt(2.079**2/.0081*(1+1/1.01**2)-2) > .324, "squeeze")
    require(24*np.pi*.09/2.079**1.5 < 2.27 and np.cosh(2.27) < 4.90,
            "trace comparison")
    require(.09*.166*4.90*np.sqrt(1+.017/2.079**2) < .075, "field continuity")
    require(2*np.sqrt(tail*(18.5+5.62/.99**2))/gap < .017,
            "higher mode initial energy")
    require(np.sqrt(.06)*3.9+.00018/.324 < .957 and .017/.324 < .053,
            "higher mode amplitudes")
    require(.5+.99/(1+.99**2) > .9999 and .5+1.01/(1+1.01**2) > .9999
            and (.957**2+2*.053*.957)/(2*.9999) < .52, "higher mode work")
    # Even after allowing an arbitrary orbital phase the higher modes cannot
    # hide enough rotating-frame energy to let both projected readings recover.
    speed_ratio = np.sqrt(1+.017/2.079**2)
    require(.075+.28*.09*.166*speed_ratio < .08 and .957+.08*.053 < .962,
            "phase displacement and tail")
    low = .28+np.sqrt(.06/.94)*.962
    ceiling = .5*(1+speed_ratio)*low**2+.5*(1+np.sqrt(5.62/18.5))*.962**2
    require(ceiling+.28**2*.0081/2.079**2 < .992 and
            .28*np.sqrt(.94*.008)*.324/np.sqrt(2*5.62) > .0023,
            "projected return obstruction at every phase")
    return dict(first_free_frequency_above="2.079", first_overlap_fraction_above=".94",
                duration_periods=6, projected_electric_and_magnetic_deviations_below=".075",
                higher_mode_energy_gain_over_excess_below=".52",
                joint_field_error_at_best_phase_above=".0023")


def audit(mixed, path):
    old = mixed["results"]["induction"]
    mu = float(old["mR"])
    radius = np.exp(float(path["log_radius"][1]))
    control = bounds(radius, old["angular_frequency"])
    require(old["current_x"] < 0 < old["amplitude"] and old["periods"] == 6,
            "same local preparation class")
    eig, b = modes(12)
    o = rotation(mu, eig/ZETA**2, b/np.sqrt(radius*CAP*ZETA**2))
    gain = np.sum(o.g**2/(o.d-old["angular_frequency"]**2))
    runs = {label: disturb(o, eps) for label, eps in (("out", .01), ("in", -.01))}
    for run in runs.values():
        low, high = run["higher_mode_work_range"]
        require(low < 0 < high and run["higher_mode_peak_gain_over_excess"] < .000023
                and abs(run["final_relative_amplitude"]) > .0099, "transient redistribution")

    def number(v):
        return round(float(v), 10)

    return dict(scope="distributed common connection in fixed reflected caps",
                assumptions=["weighted finite-energy domain, frozen material and scalar",
                             "same doublet, common radial field replaces local Maxwell term",
                             "reciprocal scaling of every mode at fixed angular generator"],
                radius=number(radius), parent_over_intrinsic_radius=number(ZETA),
                mR_intrinsic=old["mR"], kinetic_control_KF5=1, modes=12, samples=769,
                gain_at_prior_frequency=number(gain), prior_rotation_matches=False,
                first_free_frequency=number(np.sqrt(o.d[0])), angular_frequency=number(o.omega),
                projected_amplitude=number(o.g@o.position),
                current_x=number(-mi.expect(o.delta, mi.Q[0])),
                first_overlap_fraction=number(o.g[0]**2/(o.g@o.g)),
                continuum=control, disturbance=runs, permanent_loss_derived=False,
                pointwise_gravity_solved=False, localized_electron_derived=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
