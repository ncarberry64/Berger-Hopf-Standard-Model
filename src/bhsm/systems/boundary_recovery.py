"""Open-path response of the saved odd shifts and strains to a weak moving face."""
from math import pi

import numpy as np
from scipy.linalg import expm

from .boundary_stream import reduce_order, source, system
from .gap_metric import require


def compact(x):
    return float(f"{x:.8g}")


def lower_check(model, coefficients):
    """Uniform static sign test for every independent finite-mean forward lifetime."""
    a, h, o, k, read, f = model
    nr = len(k)
    weak = h.copy()
    weak[:nr, :nr] -= np.diag(k*k)/2
    require(np.linalg.eigvalsh(weak)[0] > 1.9, "worst static stiffness")
    direct = read@a@coefficients[:len(a)]
    v = read@o
    scale = np.sqrt(v@np.linalg.solve(weak, v))
    g = f@coefficients
    magnitude = np.sqrt(np.einsum('ij,ij->j', g, np.linalg.solve(weak, g)))
    upper = direct[0]+sum(abs(direct[1:]))+scale*sum(magnitude)
    require(upper < -2.1e-5, "sign for general turnover")
    return upper


def matrices(model, rho):
    """Constant-rate replacement acts on transported degrees only."""
    _, h, _, k, _, _ = model
    n = len(h)
    transport = np.diag(np.r_[np.ones(len(k)), np.zeros(n-len(k))])
    stiffness = h+rho*rho*transport
    generator = np.block([[np.zeros_like(h), np.eye(n)], [-stiffness, -2*rho*transport]])
    return transport, stiffness, generator


def driven(model, direct, stiffness):
    a, _, o, _, read, f = model
    q = -np.linalg.solve(stiffness, f@direct)
    omega = a@direct[:len(a)]+o@q
    return q, read@omega


def controls(model, coefficients):
    """Same speed and source with several mean lifetimes. Uniform ages on a fixed flight."""
    a, h, o, k, read, _ = model
    coupling = np.linalg.svd(h[:len(k), len(k):], compute_uv=False)[-1]
    distance = abs(np.sqrt(np.linalg.eigvalsh(h))/2)
    gap = 2*min(abs(distance-np.rint(distance)))
    require(coupling > 1.32 and gap > .0002, "observable strains and fixed-flight separation")
    result = []
    for multiple in (.5, 1., 2., 4.):
        rho = 1/(multiple*pi)
        _, stiffness, generator = matrices(model, rho)
        direct = coefficients@(rho/(rho*rho+(2*np.arange(coefficients.shape[1]))**2))
        q, d = driven(model, direct, stiffness)
        rate = -np.max(np.linalg.eigvals(generator).real)
        require(rate > 0 and d < 0, "open recovery and retained sign")
        result.append(dict(mean_over_pi=multiple, bare=compact(read@a@direct[:len(a)]),
                           equilibrium=compact(d), slow_rate=compact(rate),
                           strain_norm_scaled=compact(np.linalg.norm(q[len(k):]))))
    # For a deterministic flight lasting pi, uniform ages give triangular survival.
    _, fixed = driven(model, coefficients[:, 0]*pi/2, h)
    return dict(degree=len(a), coordinates=len(h), exponential=result,
                fixed_pi=compact(fixed), minimum_coupling=compact(coupling),
                distance_from_even=compact(gap), upper_per_mean=compact(lower_check(model, coefficients)))


def run_constant(matrix, start, step, intervals):
    """Advance the same constant matrix without time stepping the earlier trajectories."""
    advance = expm(matrix*step)
    states = [start]
    for _ in range(intervals):
        states.append(advance@states[-1])
    return np.asarray(states)


def recovery(model, coefficients, eta):
    """Restore a sign-reversed state and separately refill an emptied response."""
    a, h, o, k, read, f = model
    n, count = len(h), len(a)
    rho = 1/pi
    transport, stiffness, generator = matrices(model, rho)
    harmonic = 2*np.arange(count+1)
    direct = coefficients@(rho/(rho*rho+harmonic**2))
    _, d = driven(model, direct, stiffness)
    obs = read@o
    dual = np.linalg.solve(stiffness, obs)
    compliance = obs@dual
    threshold = d*d/(2*compliance)
    start = np.r_[-2*d*dual/compliance, np.zeros(n)]
    step, intervals = pi/64, 512
    states = run_constant(generator, start, step, intervals)
    q, v = states[:, :n], states[:, n:]
    measured = d+q@obs
    energy = ((v*v).sum(axis=1)+np.sum(q*(q@stiffness), axis=1))/2
    require(abs(measured[0]+d) < 1.e-13 and abs(energy[0]-4*threshold) < 1.e-12,
            "least cost complete reversal")
    require(np.max(np.diff(energy)) < 1.e-13, "decreasing perturbation energy")
    # Closed control keeps the same static comparison, with loss removed.
    conservative = generator.copy()
    conservative[n:, n:] = 0
    hold = run_constant(conservative, start, step, intervals)
    frozen = ((hold[:, n:]**2).sum(axis=1)+np.sum(hold[:, :n]*(hold[:, :n]@stiffness), axis=1))/2
    require(max(abs(frozen/energy[0]-1)) < 1.e-10, "conservative energy control")
    certify = np.flatnonzero(energy < threshold*.99)[0]
    require(max(measured[certify:]) < 0, "protected after energy exit")

    # Re-establish the directly reflected population from a completely empty perturbation.
    # w_m = integral from zero to t of exp((-rho + 2im)s) ds.
    width = count+1
    m = np.zeros((2*n+2*width+1,)*2)
    real = slice(2*n, 2*n+width)
    imag = slice(2*n+width, -1)
    m[:2*n, :2*n] = generator
    m[n:2*n, real] = -f@coefficients
    m[real, real] = m[imag, imag] = -rho*np.eye(width)
    m[real, imag] = -np.diag(harmonic)
    m[imag, real] = np.diag(harmonic)
    m[real, -1] = 1
    build = run_constant(m, np.eye(len(m))[-1], step, intervals)
    filling = build[:, :n]@obs+build[:, real]@coefficients[:count].T@a@read
    require(abs(filling[-1]/d-1) < .01 and abs(measured[-1]/d-1) < .01,
            "return at final sample")

    def trace(x):
        return np.round(x[::2], 7).tolist()
    return dict(equilibrium=compact(d), minimum_split_pressure=compact(eta*105*d*d/128),
                sign_energy=compact(threshold), reversed_cost=compact(energy[0]),
                permanent_sign_by_over_pi=float(certify/64),
                remaining_energy_fraction=compact(energy[-1]/energy[0]),
                sign_margin_used=.99, trace=dict(time_over_pi=trace(np.arange(intervals+1)/64),
                reversed=trace(measured/d), filling=trace(filling/d),
                undamped=trace(1+hold[:, :n]@obs/d), relative_energy=trace(energy/energy[0])))


def audit(flux, gamma, omega, eta):
    degree = 9
    torque, full = source(flux, gamma, omega, degree, 22)
    check, other = source(flux, gamma, omega, degree, 27)
    require(max(abs(torque), abs(check)) < 1.e-10 and np.max(abs(full-other)) < 1.e-9,
            "independent moving-face quadratures")
    orders = []
    for j in range(3, degree+1, 2):
        model = system(flux, gamma, j)
        rates = reduce_order(full, j, degree)
        orders.append(controls(model, rates))
    result = recovery(model, rates, eta)
    require(abs(orders[-1]["exponential"][1]["equilibrium"]-
                orders[-2]["exponential"][1]["equilibrium"]) < 1.e-10, "degree change")
    return dict(orders=orders, source_cosines=np.round(full, 10).tolist(), recovery=result,
                static_upper_per_mean=-2.1e-5, source_refinement_below=1.e-9,
                level="odd axisymmetric angular and tensor response at first order",
                physical_strength_selected=False, electron_recovery_proved=False)
