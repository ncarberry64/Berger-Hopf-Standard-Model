"""Intrinsic handedness and back reaction in the retained electromagnetic doublet.

All energies are multiplied by R. No fit, no physical electron identification.
See docs/mixed_induction.md for the state preparation and pressure convention.
"""
import numpy as np
from scipy.integrate import solve_ivp

from .gap_metric import require

X = np.array([[0, 1], [1, 0]], complex)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1., -1.])
I = np.eye(2)
S = np.array([np.kron(I, k) for k in (X, Y, Z)])
Q = np.array([np.kron(Z, k) for k in (X, Y, Z)])
M, T = np.kron(X, I), np.kron(Z, I)
TURN = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 0.]])
K = 1.5


def expect(state, operator):
    return np.einsum("ij,...ji->...", state, operator).real


def energy_operator(a, mu, sign=1):
    return mu*M + sign*K*T + np.einsum("i,ijk->jk", a, Q)


def update(r, omega, mu, norm):
    """Stationary equations at zero total momentum, positive handed sector."""
    d, b = K*K + mu*mu, omega/2
    f = np.sqrt(K*K*r*r + b*b*d)
    energy = np.sqrt(d + r*r + b*b + 2*f)
    return np.array([np.sqrt((1+d/f)/(2*norm*energy)),
                     np.sqrt(4+2*(1+K*K/f)/(norm*energy))])


def orbit(mu, norm):
    lo, hi = np.array([.039, 2.]), np.array([.041, 2.002])
    require(np.all(update(*lo, mu, norm) < hi) and np.all(update(*hi, mu, norm) > lo),
            "map on the existence rectangle")
    r, omega = lo
    for _ in range(24):
        r, omega = update(r, omega, mu, norm)
    require(np.linalg.norm(update(r, omega, mu, norm)-[r, omega]) < 2e-14,
            "rotation fixed point")
    a, p = np.array([r, 0., 0.]), np.array([0., omega*r, 0.])
    rotating = energy_operator(a, mu)-omega*S[2]/2
    _, u = np.linalg.eigh(rotating)
    delta = (u*[-1., 0., 0., 1.]) @ u.conj().T
    return delta, a, p, omega


def accounts(delta, a, p, mu, norm, sign=1):
    """Momentum and pressure in units 1/(VR), energy in units 1/R."""
    j = -expect(delta, Q)
    matter = expect(delta, energy_operator(a, mu, sign))
    field = norm*(p@p + 4*(a@a))/2
    pressure = (sign*K/3*expect(delta, T)+field)*np.eye(3)
    pressure -= (np.outer(a, j)+np.outer(j, a))/2
    pressure -= norm*(np.outer(p, p)+4*np.outer(a, a))
    momentum = sign*(expect(delta, S)+2*norm*np.cross(a, p))
    return j, matter, field, momentum, pressure


def _pack(delta, a, p, work):
    return np.concatenate((np.ascontiguousarray(delta).view(float).ravel(), a, p, [work]))


def _unpack(x):
    return np.ascontiguousarray(x[:32]).view(complex).reshape(4, 4), x[32:35], x[35:38], x[38]


def disturb(mu, norm, eps, live=True, tol=1.e-11):
    """Six periods in rotating axes. The control replays the undisturbed source."""
    delta, a, p, omega = orbit(mu, norm)
    initial = _pack(delta, a*(1+eps), p/(1+eps), 0.)
    j0 = -expect(delta, Q)

    def rhs(_, data):
        q, b, c, _work = _unpack(data)
        h = energy_operator(b, mu)-omega*S[2]/2
        j = -expect(q, Q) if live else j0
        return _pack(-1j*(h@q-q@h), c-omega*TURN@b, -4*b-omega*TURN@c+j/norm, c@j)

    times = np.linspace(0., 12*np.pi/omega, 769)
    sol = solve_ivp(rhs, (0., times[-1]), initial, method="DOP853",
                    t_eval=times, rtol=tol, atol=tol/100)
    require(sol.success and sol.t.size == times.size, "six periods")
    records = []
    for x in sol.y.T:
        q, b, c, work = _unpack(x)
        j, hm, hf, mom, _ = accounts(q, b, c, mu, norm)
        records.append([np.linalg.norm(b)/a[0]-1, np.linalg.norm(c)/p[1]-1,
                        np.linalg.norm(j-j0), np.linalg.norm(mom), hm, hf, work,
                        np.linalg.norm(q@q@q-q)])
    da, dp, dj, momentum, matter, field, gain, spectral = np.array(records).T
    require(max(abs(field-field[0]-gain)) < 2e-10 and max(spectral) < 2e-9, "work and state")
    if live:
        require(max(momentum) < 2e-10 and max(abs(matter-matter[0]+gain)) < 2e-10,
                "closed exchange and momentum")
    return dict(final_relative_radius=round(float(da[-1]), 9),
                maximum_sampled_relative_radius_error=round(float(max(abs(da))), 9),
                minimum_sampled_electric_ratio=round(float(1+min(dp)), 9),
                minimum_sampled_magnetic_ratio=round(float(1+min(da)), 9),
                peak_sampled_current_departure=round(float(max(dj)), 9),
                field_work_range=[round(float(f(gain)), 10) for f in (min, max)],
                source_recomputed=live, closed_exchange_checked=live)


def control_bounds(norm, omega, j_over_r):
    """Continuous comparison in trace norm, independent of the sampled histories."""
    k = np.sqrt(2/norm)
    limit = k*12*np.pi/omega
    initial = .01*np.sqrt(4+(omega/.99)**2)
    require(limit < 1.5 and initial < .0285 and omega > 2, "disturbance interval")
    require(.0285*np.cosh(1.5)/2 < .034 and .057*np.sinh(1.5)/k < 1.53,
            "trace norm and field bounds")
    require(1.99 < j_over_r < 2 and .966**2-1.034*3.53/(8*norm) > .93,
            "continuous current and stress")
    return dict(relative_electric_and_magnetic_deviations_below=".034",
                current_magnitude_over_r_above=".46",
                axial_excess_fraction_above=".93", duration_periods=6)


def audit(electron):
    prior = electron["results"]["hopf"]["local_static"]
    mu = float(prior["mR"])
    norm = 2*np.pi**2*float(prior["kinetic_control_Z"])
    require(0 < mu < .001 and float(prior["kinetic_control_Z"]) == 16., "saved scale")
    q, a, p, omega = orbit(mu, norm)
    j, hm, hf, mom, pressure = accounts(q, a, p, mu, norm)
    require(np.linalg.norm((omega**2-4)*a+j/norm) < 1e-13
            and np.linalg.norm(mom) < 1e-13 and abs(j@p) < 1e-13, "rotation")
    require(abs(hm+hf-pressure.trace()-mu*expect(q, M)) < 2e-13, "stress trace")
    mirror = accounts(M@q@M, -a, -p, mu, norm, -1)
    require(np.linalg.norm(mirror[0]+j) < 1e-13 and
            np.linalg.norm(mirror[-1]-pressure) < 1e-13, "reflection")
    excess = pressure[2, 2]-(pressure[0, 0]+pressure[1, 1])/2
    require(abs(excess-4*norm*a[0]**2) < 1e-13 and excess > 0, "mean axial excess")
    excess_energy, curvature = {}, {}
    for name, eps in (("out", .01), ("in", -.01)):
        scale = 1+eps
        increase = norm*a[0]**2/2*eps**2*(4+omega**2*(1+2*scale)/scale**2)
        _, hm1, hf1, _, _ = accounts(q, scale*a, p/scale, mu, norm)
        require(increase > 0 and abs(hm1+hf1-hm-hf-increase) < 1e-13,
                "conserved excess after reciprocal disturbance")
        excess_energy[name] = round(float(increase), 11)
        h = energy_operator(scale*a, mu)
        dj = -expect(-1j*(h@q-q@h), Q)-omega*TURN@j
        shift = (p/scale)@dj
        require(abs(shift+4*norm*omega**2*a[0]**4*eps/scale) < 1.e-13,
                "initial curvature of field work")
        curvature[name] = round(float(shift), 11)
    runs = {label: {mode: disturb(mu, norm, eps, mode == "live")
                    for mode in ("live", "replayed")}
            for label, eps in (("out", .01), ("in", -.01))}
    for case in runs.values():
        live = case["live"]
        require(abs(live["final_relative_radius"]) > .0099 and
                live["peak_sampled_current_departure"] > 1.e-4, "response with retained error")

    def value(x):
        return round(float(x), 11)

    return dict(mR=prior["mR"], stiffness=prior["kinetic_control_Z"],
                amplitude=value(a[0]), angular_frequency=value(omega), free_frequency=2,
                relative_frequency_shift=value(omega/2-1), current_x=value(j[0]),
                matter_energy=value(hm), field_energy=value(hf), charge_density=0,
                pressure_in_rotating_axes=[value(x) for x in pressure.diagonal()],
                mean_axial_excess=value(excess), normalized_electric_twist=[2, -2],
                total_momentum_norm_below="1e-13", periods=6, samples=769,
                weak_charge_component=value(expect(q, T)/4),
                conserved_energy_excess=excess_energy, exact_full_return_possible=False,
                continuous_bounds=control_bounds(norm, omega, -j[0]/a[0]),
                initial_work_curvature_difference=curvature, disturbance=runs, empirical_reference=None, relative_error=None,
                physical_prediction=False, localized=False, attracting_return_shown=False,
                scalar_and_gravity_solved=False, scope="fixed support, prepared relative state")
