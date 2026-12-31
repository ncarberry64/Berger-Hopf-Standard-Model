"""Two signed spinors on the stationary angular contact with projected Gauss feedback."""
from math import comb

import numpy as np
from scipy.fft import fft2, ifft2
from scipy.linalg import eigh
from scipy.sparse import csr_matrix
from scipy.special import roots_legendre

from . import localization_field as field, mixed_induction as mi, return_contact as rc
from .gap_metric import require


def modes(limit):
    return np.array([(n, i, j) for n in range(limit+1)
                     for i in range(n+1) for j in range(n+1)])


def polynomial(n, i, j, v):
    """Radial part of normalized SU(2) matrix elements in Hopf coordinates."""
    scale = np.sqrt((n+1)*comb(n, j)/comb(n, i))
    return scale*sum(comb(j, a)*comb(n-j, i-a)*(-1)**(j-a)
                     * v**((n-i-j+2*a)/2)*(1-v)**((i+j-2*a)/2)
                     for a in range(max(0, i+j-n), min(i, j)+1))


class Transform:
    """Integrate all products of four retained spinor components."""
    def __init__(self, limit, table, refine=1):
        self.labels = modes(limit)
        self.freq = (4*limit+1)*refine
        v, w = roots_legendre((2*limit+1)*refine)
        v = (1+v)/2
        f = self.freq
        self.shape = len(v), f, f
        self.w = (w/2)[:, None]
        alpha = 2*np.pi*np.arange(f)/f
        self.z = np.sqrt(v[:, None])*np.exp(1j*alpha)
        self.y = np.sqrt(1-v[:, None])*np.exp(1j*alpha)
        labels = modes(2*limit)
        n, i, j = labels.T
        self.response = table[n, abs(2*j-n)]
        data = np.stack([polynomial(*map(int, row), v) for row in labels])
        row = ((i+j-n) % f)*f+(i-j) % f
        row = row[:, None]+np.arange(len(v))*f*f
        col = np.broadcast_to(np.arange(len(n))[:, None], data.shape)
        full = csr_matrix((data.ravel(), (row.ravel(), col.ravel())),
                          shape=(len(v)*f*f, len(n)))
        self.bases = [full[:, :len(self.labels)], full]

    def synthesize(self, c, scalar=False):
        a = (self.bases[scalar]@c).reshape(*self.shape, -1)
        return ifft2(a, axes=(1, 2), norm="forward", overwrite_x=True)

    def analyze(self, values, scalar=False):
        a = fft2(values, axes=(1, 2), norm="forward")
        a = a.reshape(len(self.w), -1)*self.w
        return self.bases[scalar].T@a.reshape(np.prod(self.shape), -1)

    def fields(self, state):
        psi = self.synthesize(state)
        p = (psi.real**2+psi.imag**2).reshape(*self.shape, 4, 2).sum(axis=-2)
        charge = p[..., 1]-p[..., 0]
        coeff = self.analyze(charge[..., None], True)
        potential = self.response[:, None]*coeff
        return psi, charge, coeff, potential

    def feedback(self, state):
        psi, _, _, potential = self.fields(state)
        phi = self.synthesize(potential, True)
        return 1j*self.analyze(phi.real*psi)


def generator(sol, n):
    """Active right weight and four-spinor, without the row phase."""
    pat = sol.contact
    h, connection, fields = pat.samples()
    q, a, _, b, _, scalar, _ = rc.unpack(pat.pose)
    A, B = [np.sum(g*amp, axis=0) for g, amp in zip(fields, (a, b))]
    zero = rc.hamiltonian(pat.caps, mi.expect(q, mi.T)/2, scalar/rc.SCALE, A, B)
    zero += (connection-mi.K)*mi.T-pat.omega*mi.S[2]/2
    scale = (sol.dx*sol.material.P/(pat.ratio*np.cos(pat.caps.x)))@(1/h)
    m = np.arange(n+1)-n/2
    up = np.diag(np.sqrt((n/2-m[:-1])*(n/2+m[:-1]+1)), -1)
    angular = (up+up.T, (up-up.T)/1j, np.diag(2*m))
    return (np.kron(np.eye(n+1), zero)-pat.omega*np.kron(np.diag(m), np.eye(4))
            + sum(v*np.kron(L, Q) for v, L, Q in zip(scale, angular, mi.Q)))


class Transport:
    def __init__(self, sol, grid, dt):
        self.dt = dt
        self.grid = grid
        self.blocks = []
        for n in range(grid.labels[-1, 0]+1):
            d = n+1
            H = generator(sol, n)
            e, vec = eigh(H)
            steps = (vec*np.exp(-.5j*dt*e))@vec.conj().T
            shift = sol.contact.omega*(np.arange(d)-n/2)[:, None, None]
            self.blocks.append((H, shift, steps, np.exp(-.5j*dt*shift)))

    def linear(self, state, energy=False):
        result = np.empty_like(state)
        start = 0
        for H, shift, steps, phase in self.blocks:
            d = len(shift)
            block = slice(start, start+d*d)
            a = state[block].reshape(d, 4*d, 2)
            result[block] = (H@a+shift*a if energy else phase*(steps@a)).reshape(d*d, 8)
            start += d*d
        return result

    def advance(self, state):
        a = self.linear(state)
        mid = a+.5*self.dt*self.grid.feedback(a)
        return self.linear(a+self.dt*self.grid.feedback(mid))


def initial(sol, labels, separate):
    n, i, j = labels.T
    f = field.coefficients(n[-1])[0]
    g = field.coefficients(n[-1], True)[0] if separate else f
    envelope = np.stack([a[n]/np.linalg.norm(a) for a in (f, g)], axis=-1)
    envelope *= ((i == j)/np.sqrt(n+1))[:, None]
    _, vec = np.linalg.eigh(rc.unpack(sol.contact.pose)[0])
    return (envelope[:, None, :]*vec[:, [-1, 0]]).reshape(len(n), 8)


def measure(flow, state, grid):
    _, charge, c, pot = grid.fields(state)
    energy = np.vdot(c, pot).real/2
    norms = state.reshape(-1, 2)
    invariant = np.max(abs(norms.conj().T@norms-np.eye(2)))
    sign = np.array([1, -1])
    work = np.sum((norms.conj()*flow.linear(state, True).reshape(-1, 2)).real@sign)
    spin = state.reshape(-1, 4, 2)
    sz = np.einsum("iaj,ab,ibj->j", spin.conj(), mi.S[2], spin).real*.5
    dz = np.sum(grid.w*grid.z*charge.mean(axis=2))/grid.freq
    dy = np.sum(grid.w*grid.y*charge.mean(axis=1))/grid.freq
    tv = .5*(grid.w[:, 0]@np.abs(charge).mean(axis=(1, 2)))
    orbital = (grid.labels[:, 2]-grid.labels[:, 1])@np.sum(abs(spin)**2, axis=1)
    return np.array([tv, dz.real, energy, *sz, invariant, work+energy,
                     *orbital, np.hypot(abs(dz), abs(dy))])


def lifetime(sol):
    """Angular H1 lifespan from the shifted scalar resolvent and Young's inequality."""
    d = np.arange(1., 101.)
    sum_bound = np.sum(d*d/(d*d+6)**2)+.01
    c = field.angular_ceiling(sol)
    rate = 2*sum_bound**.75*(np.pi**2/6)**.25*np.sqrt(4/3)*c
    initial = 0.
    for outer in (True, False):
        x, w = field.rule(np.pi/2, np.pi) if outer else field.rule(0., np.pi/3)
        f = -np.cos(x) if outer else np.cos(x)-.5
        initial = max(initial, 7+4*(w@(f*f*np.sin(x)**2))/(w@f**4))
    span = 1/(2*rate*initial)
    require(span > np.pi, "angular comparison time")
    return dict(shifted_sum_bound=round(sum_bound, 9), initial_squared_norm=round(initial, 9),
                cubic_rate=round(rate, 10), comparison_blowup_time=round(span, 7))


def comparison(sol, flow, start, steps, separate):
    """Compare to a finite linear solution, allowing every angular degree in the target."""
    grid = flow.grid
    labels = grid.labels
    sigma = field.angular_ceiling(sol)*np.sqrt(np.pi**2/12+1/16)
    limits = [np.linalg.norm(start[labels[:, 0] == n].reshape(-1, 2), axis=0)*(n+1)
              for n in range(labels[-1, 0]+1)]
    rate = 2*sigma*np.sum(limits)
    initial_error = sum(np.sqrt(2-2*np.linalg.norm(field.coefficients(labels[-1, 0], k)[0]))
                        for k in (False, separate))

    def apply(a):
        return flow.linear(a, energy=True).reshape(-1, 2)

    # Scalar phases drop out of each unsigned density. Remove the mean from H.
    columns = start.reshape(-1, 2)
    shift = np.sum(columns.conj()*apply(start), axis=0).real
    first = apply(start)-columns*shift
    second = apply(first.reshape(-1, 8))-first*shift
    chord = (np.linalg.norm(first, axis=0)**2+np.linalg.norm(second, axis=0)).sum()
    count = steps//2 if separate else steps
    charge_bounds = []
    a = start
    for _ in range(count+1):
        charge_bounds.append(np.linalg.norm(grid.fields(a)[2])/2)
        a = flow.linear(flow.linear(a))
    interpolation = flow.dt**2*chord/8
    peak = max(charge_bounds)
    forcing = 4*sigma*peak+rate*interpolation
    growth = np.exp(rate*count*flow.dt)
    error = initial_error*growth+forcing*(growth-1)/rate
    ceiling = error+(charge_bounds[-1] if separate else peak+interpolation)
    key = "midpoint_ceiling" if separate else "whole_interval_ceiling"
    return dict(max_linear_l2_half=round(peak, 8), last_linear_l2_half=round(charge_bounds[-1], 8),
                kernel_l2_bound=round(sigma, 10), rate=round(rate, 8),
                interval_end_over_pi=count/steps, initial_error=round(initial_error, 8),
                interpolation_allowance=round(interpolation, 8),
                state_error_bound=round(error, 8), **{key: round(ceiling, 8)},
                extra_impulse_for_90_percent=round(max(.9-ceiling, 0.)/growth, 8))


def trajectory(sol, table, limit, steps, separate, controls=False):
    grid = Transform(limit, table)
    flow = Transport(sol, grid, np.pi/steps)
    state = initial(sol, grid.labels, separate)
    record = {}
    if controls:
        record.update(comparison(sol, flow, state, steps, separate))
    samples = []
    for i in range(steps+1):
        if i % (steps//32) == 0:
            samples.append(measure(flow, state, grid))
        if i == steps//2 and controls:
            dense = Transform(limit, table, refine=2)
            record["midpoint_fine_tv"] = round(measure(flow, state, dense)[0], 9)
            psi, _, _, pot = dense.fields(state)
            product = dense.synthesize(pot, True).real*psi
            remainder = product-dense.synthesize(dense.analyze(product))
            leak = (abs(remainder)**2).sum(axis=-1).mean(axis=(1, 2))
            record["midpoint_projection_residual"] = round(np.sqrt(dense.w[:, 0]@leak), 9)
        if i < steps:
            state = flow.advance(state)
    data = np.array(samples)
    record.update(limit=limit, steps=steps, tv_peak=round(max(data[:, 0]), 9),
                  tv_mid=round(data[16, 0], 9), tv_end=round(data[-1, 0], 9),
                  max_gram_error=round(max(data[:, 5]), 13),
                  max_energy_error=round(max(abs(data[:, 6]-data[0, 6])), 11))
    if controls:
        record["series"] = {key: data[:, col].round(9).tolist() for col, key in enumerate(
            ("tv", "charge_cosine", "field_energy", "added_spin", "removed_spin",
             "gram", "energy", "added_orbit", "removed_orbit", "dipole")) if col != 5}
    return record


def audit(differential, sol):
    saved = differential["results"]["joint"]["possible_local_characters"]
    require(saved["arrival"]["rotation_2pi"] == -1 and saved["inside"]["charge"] == 0,
            "one signed pair")
    table = field.green(sol, 20)
    runs = {}
    for separate, key in enumerate(["together", "apart"]):
        cases = [trajectory(sol, table, n, k, separate, n == 10)
                 for n, k in [(6, 64), (8, 64), (8, 128), (10, 128)]]
        hi = cases[-1]
        require(max(row["max_gram_error"] for row in cases) < 1.e-8 and
                max(row["max_energy_error"] for row in cases) < 2.e-5 and
                abs(hi["tv_mid"]-hi["midpoint_fine_tv"]) < .002 and
                abs(cases[1]["tv_mid"]-cases[2]["tv_mid"]) < .0001,
                "transport refinement")
        runs[key] = dict(refinements=cases[:-1], resolved=hi)
    a, b = (run["resolved"] for run in runs.values())
    require(a["whole_interval_ceiling"] < .2 and a["tv_peak"] < .04
            and b["midpoint_ceiling"] < .86 and .44 < b["tv_mid"] < .48
            and b["tv_end"] > .99 and b["series"]["charge_cosine"][-1] > 1.6,
            "common motion, incomplete separation and antipodal return")
    return dict(status="conditional angular transport, evolving Gauss field",
                assumptions=["common fixed depth, prescribed rotating homogeneous contact",
                             "projected spinors of degree at most ten, scalar through twice that",
                             "independent signed legs without a spectral sign restriction"],
                angular_lifetime=lifetime(sol), runs=runs,
                sample_tau_over_pi=np.linspace(0., 1., 33).tolist(),
                charge_selected=False, stable_localization=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
