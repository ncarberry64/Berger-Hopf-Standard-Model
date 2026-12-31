"""Nonuniform tangential Maxwell modes driven by the two charged angular columns."""
import numpy as np
from scipy.linalg import eigh
from scipy.sparse import coo_matrix

from . import localization_motion as lm, renewal_profile as pr, renewal_stress as rs
from .gap_metric import require

# Rows are the spin-one polarizations in ascending weight.
CIRC = np.array([[1, -1j, 0], [0, 0, np.sqrt(2)], [-1, -1j, 0]])/np.sqrt(2)


def angular(n, total):
    """Curl in a block with active scalar index plus vector weight equal to total."""
    spin = np.arange(-1, 2)
    spin = spin[(total-spin >= 0) & (total-spin <= n)]
    j = total-spin
    off = np.sqrt(2.*j[:-1]*(n-j[:-1]+1))
    curl = np.diag(2.+spin*(2*j-n))+np.diag(off, 1)+np.diag(off, -1)
    eig, axes = np.linalg.eigh(curl)
    return spin, curl, axes[:, abs(eig) > .5]


def radial(sol, levels):
    """Tangential vector is h^2 times a divergence-free round-frame expansion."""
    pat = sol.contact
    x, w = pat.caps.x, pat.caps.weight
    h = pat.samples()[0][:, [0, 2, 0]]
    slope = sol.shear_slope[:, None]*rs.AXIS[[0, 2, 0]]
    f, df = pr.basis(x, levels)
    pieces = []
    for i in range(3):
        m = (f*(w*h[:, i]**2))@f.T
        d = (df+2*f*slope[:, i])*h[:, i]
        K = (d*w)@d.T
        pieces.append((m, K))
    s = np.cos(x)
    flux = f@(sol.dx[:, None]*sol.material.P[:, None]*h/s[:, None])
    flux /= np.sqrt(rs.CAPS[0]*pat.r)*pat.ratio**2
    return pieces, (w/s**2)[:, None], h*h, f, flux


def radial_block(data, spin, curl, axes, zeta):
    pieces, w, hh, f, flux = data
    count = axes.shape[1]
    mass = np.zeros((count*len(f),)*2)
    stiffness = np.zeros_like(mass)
    for s, a in zip(spin, axes):
        m, K = pieces[s+1]
        mass += np.kron(np.outer(a, a), m)
        stiffness += np.kron(np.outer(a, a), K)
    # Curl is applied before the angular magnetic contraction by h^2.
    h2 = hh[:, spin+1]
    Y = curl@(h2[:, :, None]*axes)
    angular_energy = Y.transpose(0, 2, 1)@((w*h2)[:, :, None]*Y)
    for i in range(count):
        for j in range(count):
            stiffness[i*len(f):(i+1)*len(f), j*len(f):(j+1)*len(f)] += (
                f*angular_energy[:, i, j])@f.T
    val, modes = eigh(stiffness/zeta**2, mass)
    b = (axes[:, :, None]*flux[:, spin+1].T[:, None, :]).reshape(len(spin), -1)
    return np.sqrt(val), b@modes


class Waves:
    """Even depth Galerkin space with no homogeneous angular excitation."""
    def __init__(self, sol, limit, levels=6):
        data = radial(sol, levels)
        self.omega = sol.contact.omega
        offset, column = 1, 0
        row, col, val, freq, azimuth = [], [], [], [], []
        for n in range(1, 2*limit+1):
            d = n+1
            for total in range(-1, n+2):
                spin, curl, axes = angular(n, total)
                if not axes.shape[1]:
                    continue
                f, b = radial_block(data, spin, curl, axes, sol.contact.ratio)
                k = total-spin
                indices = offset+np.arange(d)[:, None]*d+k[None, :]
                shape = (d, len(k), len(f))
                row.append(np.broadcast_to((3*indices+spin+1)[:, :, None], shape).ravel())
                axes_col = np.arange(column, column+d*len(f)).reshape(d, 1, -1)
                col.append(np.broadcast_to(axes_col, shape).ravel())
                val.append(np.tile(b.ravel(), d))
                freq.append(np.tile(f, d))
                azimuth.append(np.repeat(total-np.arange(d), len(f)))
                column += d*len(f)
            offset += d*d
        self.frequency = np.concatenate(freq)
        self.weight = np.concatenate(azimuth)
        self.B = coo_matrix((np.concatenate(val), (np.concatenate(row), np.concatenate(col))),
                            shape=(3*offset, column)).tocsr()

    def zero(self):
        return np.zeros_like(self.frequency, complex), np.zeros_like(self.frequency, complex)

    def linear(self, q, p, dt):
        """Free co-rotating Maxwell evolution."""
        f = self.frequency
        phase = np.exp(1j*self.omega*dt*self.weight)
        c, s = phase*np.cos(f*dt), phase*np.sin(f*dt)
        return c*q+s/f*p, c*p-f*s*q

    def energy(self, q, p):
        storage = .5*(np.vdot(p, p).real+np.sum(abs(self.frequency*q)**2))
        spin = -np.vdot(p, 1j*self.weight*q).real
        return storage, spin

    def potential(self, grid, q):
        vector = (self.B@q).reshape(-1, 3)@CIRC
        return grid.synthesize(vector, True).real

    def drive(self, grid, psi):
        coeff = grid.analyze(current(psi), True)@CIRC.conj().T
        return self.B.T@coeff.ravel()


def current(psi):
    """Signed physical common current per depth density."""
    up = psi[..., [0, 1, 4, 5]]
    down = psi[..., [2, 3, 6, 7]]
    sign = np.array([-1., 1., 1., -1.])
    xy = 2*((up.conj()*down)@sign)
    z = (abs(up)**2-abs(down)**2)@sign
    return np.stack([xy.real, xy.imag, z], axis=-1)


def apply(A, psi):
    """Common spatial Hamiltonian (unprojected, no factor of -i)."""
    xy, z = (A[..., 0]+1j*A[..., 1])[..., None], A[..., 2, None]
    out = np.empty_like(psi)
    for base, sign in [(0, 1.), (4, -1.)]:
        up, down = slice(base, base+2), slice(base+2, base+4)
        out[..., up] = sign*(z*psi[..., up]+xy.conj()*psi[..., down])
        out[..., down] = sign*(xy*psi[..., up]-z*psi[..., down])
    return out


def _reaction(grid, state, A):
    psi, _, _, pot = grid.fields(state)
    phi = grid.synthesize(pot, True).real
    product = apply(A, psi)
    rate = 1j*grid.analyze(phi*psi-product)
    return rate, psi, product


def advance(flow, wave, state, q, p):
    """Split the free rotations about an explicit midpoint source and torque step."""
    step, grid = flow.dt, flow.grid
    a = flow.linear(state)
    q, p = wave.linear(q, p, step/2)
    A = wave.potential(grid, q)
    b = a+.5*step*_reaction(grid, a, A)[0]
    rate, psi, product = _reaction(grid, b, A)
    force = wave.drive(grid, psi)
    work = step*np.vdot(p+.5*step*force, force).real
    torque = -step*np.vdot(force, 1j*wave.weight*q).real
    q, p = wave.linear(q, p+step*force, step/2)
    # Product degree can reach 3L. Project before taking the state norm.
    impulse = step*np.linalg.norm(grid.analyze(product).reshape(-1, 2), axis=0).sum()
    return flow.linear(a+step*rate), q, p, impulse, work, torque


def measure(flow, wave, state, q, p):
    grid = flow.grid
    m = lm.measure(flow, state, grid)
    storage, angular = wave.energy(q, p)
    interaction = -np.vdot(q, wave.drive(grid, grid.synthesize(state))).real
    total = m[6]+storage-wave.omega*angular+interaction
    return np.array([m[0], storage, angular, interaction, total, m[5], m[3], m[7], m[2]])


def trajectory(sol, limit, levels, steps, separate, end=1.):
    table = lm.field.green(sol, 2*limit)
    grid = lm.Transform(limit, table)
    flow = lm.Transport(sol, grid, end*np.pi/steps)
    wave = Waves(sol, limit, levels=levels)
    q, p = wave.zero()
    state = lm.initial(sol, grid.labels, separate)
    history = []
    integral = 0.
    impulse, work, momentum = 0., 0., 0.
    for i in range(steps+1):
        if i % (steps//16) == 0:
            reading = measure(flow, wave, state, q, p)
            history.append([*reading, impulse, work, momentum, integral])
        if i < steps:
            state, q, p, I, W, T = advance(flow, wave, state, q, p)
            impulse += I
            integral += flow.dt*(work+.5*W)
            work += W
            momentum += T
    return np.array(history)


def bounds(localization, sol):
    """Required mean transverse storage for the two full-spectrum contrast tests."""
    pat = sol.contact
    cap = pat.caps
    s = np.cos(cap.x)
    h = pat.samples()[0]
    ratio = sol.material.lam/s**pr.A
    lo, hi = np.exp(-.013), np.exp(.013)
    require(np.min(h) > lo and np.max(h) < hi and np.min(ratio) > .75 and
            np.max(ratio) < 1.5, "sampled envelopes for transverse energy")
    denom = rs.CAPS[0]*pat.r*pat.ratio**2
    c = 2/(2*(pr.A+3))
    general = np.sqrt(cap.weight@((pat.layer/s)**2)/denom)/lo*max(.5/lo, hi*np.sqrt(c))
    tangent = .5*np.sqrt(cap.weight@(pat.layer**2/np.min(h, axis=1)**4)/denom)
    answer = dict(tangential_factor=round(tangent, 10), general_factor=round(general, 10),
                  sampled_carrier_range=[round(np.min(ratio), 9), round(np.max(ratio), 9)],
                  sampled_length_range=[round(np.min(h), 9), round(np.max(h), 9)])

    def numerator(rec, finite=False):
        duration = np.pi*rec["interval_end_over_pi"]
        scale = rec["rate"]/(2*rec["kernel_l2_bound"])
        x = 2*rec["rate"]*duration
        impulse = rec["extra_impulse_for_90_percent"]
        require(impulse > 0, "contrast exclusion before magnetic feedback")
        if finite:
            # Same projected initial conditions for both finite evolutions.
            impulse += rec["initial_error"]
        return .5*(impulse/(duration*scale))**2*x/(-np.expm1(-x))

    grid = lm.Transform(6, lm.field.green(sol, 12))
    flow = lm.Transport(sol, grid, np.pi/128)
    for name in ("apart", "together"):
        rec = localization["results"]["motion"]["runs"][name]["resolved"]
        factor = numerator(rec)
        state = lm.initial(sol, grid.labels, name == "apart")
        matched = lm.comparison(sol, flow, state, 128, name == "apart")
        same = numerator(matched, finite=True)
        answer[name] = dict(interval_end_over_pi=rec["interval_end_over_pi"],
                            degree_six_tangent_floor=round(same/tangent**2, 9),
                            general_mean_floor=round(factor/general**2, 9),
                            tangent_mean_floor=round(factor/tangent**2, 9))
    return answer


def trial(sol, limit, levels, steps, separate, end=1., save=False):
    h = trajectory(sol, limit, levels, steps, separate, end)
    require(max(abs(h[:, 1]-h[:, 10])) < 1.e-12 and max(abs(h[:, 2]-h[:, 11])) < 1.e-12,
            "Maxwell work and torque")
    comparison = 8 if separate and end == 1. else 16
    duration = np.pi*end*comparison/16
    result = dict(limit=limit, radial_levels=levels, steps=steps, end_over_pi=end,
                  tv_peak=round(max(h[:, 0]), 9), tv_test=round(h[comparison, 0], 9),
                  tv_end=round(h[-1, 0], 9), wave_end=round(h[-1, 1], 11),
                  wave_peak=round(max(h[:, 1]), 11), wave_at_test=round(h[comparison, 1], 11),
                  mean_through_test=round(h[comparison, 12]/duration, 11),
                  impulse_through_test=round(h[comparison, 9], 10),
                  max_energy_error=round(max(abs(h[:, 4]-h[0, 4])), 12),
                  max_gram_error=round(max(h[:, 5]), 13))
    if save:
        names = ["tv", "storage", "wave_angular", "interaction", "rotating_energy", "gram",
                 "added_spin", "added_orbit", "gauss_energy", "impulse", "work", "torque"]
        result["samples"] = {k: h[:, i].round(11).tolist() for i, k in enumerate(names)
                             if k not in ("gram", "work", "torque")}
        result["released_after_peak"] = round(max(h[:, 1])-h[-1, 1], 11)
    return result


def audit(localization, sol):
    necessary = bounds(localization, sol)
    cases = {}
    for name, separate in (("apart", True), ("together", False)):
        high = trial(sol, 6, 6, 128, separate, save=True)
        low = trial(sol, 6, 6, 64, separate)
        old = localization["results"]["motion"]["runs"][name]["refinements"][0]
        require(old["limit"] == 6 and old["steps"] == 64 and
                high["max_energy_error"] < .3*low["max_energy_error"] < 2.e-5 and
                high["max_gram_error"] < 2.e-11 and
                abs(low["tv_test"]-high["tv_test"]) < 2.e-5 and
                high["mean_through_test"] < necessary[name]["general_mean_floor"],
                "coupled angular response")
        cases[name] = dict(refined=high, coarse=low,
                           saved_control_tv_test=old["tv_mid" if separate else "tv_end"])
    extra = [trial(sol, 6, 10, 64, True, .5), trial(sol, 8, 6, 64, True, .5)]
    ref = cases["apart"]["refined"]
    require(abs(extra[0]["wave_at_test"]-ref["wave_at_test"]) < 2.e-6 and
            abs(extra[1]["tv_test"]-ref["tv_test"]) < .006 and
            .44 < ref["tv_test"] < .46 and cases["together"]["refined"]["tv_peak"] < .025,
            "depth and angular checks")
    return dict(status="conditional transverse response on a fixed parent",
                assumptions=["common depth and prescribed homogeneous connections",
                             "new common tangential waves start at zero with no incoming radiation",
                             "even depth, angular divergence-free modes, evolving scalar Gauss response",
                             "general bound assumes continuum envelopes and weighted Coulomb gauge"],
                necessary=necessary, runs=cases, apart_midpoint_checks=extra,
                sample_tau_over_pi=np.linspace(0., 1., 17).tolist(),
                physical_prediction=False, empirical_reference=None, relative_error=None,
                self_sustaining_state_derived=False)
