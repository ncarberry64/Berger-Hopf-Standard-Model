"""Release a perturbation of the charged phases without supplying an incoming ray disturbance."""
import numpy as np
import scipy.linalg as la

from . import equilibrium_marker as em
from . import formation_shear as shear
from .gap_metric import require

ec = em.ec


def profiles(a, state, gamma):
    """Longitudinal momentum at release, including the spatially dependent stationary scale."""
    y = a.y
    u, d = a.spin(state[-1])
    f, j1, j2, *_ = a.sources(state[-1])
    df = 2*((a.u@u)*(a.du@u)+(a.d@d)*(a.dd@d)).sum(axis=1)
    scale = 1+gamma*state[1][0]
    dscale = gamma*state[1][1]
    b = (df-2*f*dscale/scale)/scale**2
    g = ec.sm.radial(y, 1, 0, 3)[0]
    h1, h2 = -b[::-1, None]*g, b[:, None]*g
    momentum = f[:, None]*h1-f[::-1, None]*h2
    energy = j1[:, None]*h1+j2[::-1, None]*h2
    return h1, h2, momentum, energy


def phase_data(mode, state, profiles):
    """Positive and conjugate harmonics of an imaginary phase increment."""
    a = mode.a
    child = ec.sm.rows(a, state[-1])
    pair = [child, ec.sm.vacancy(child)]
    raw = []
    for t, (sector, vecs) in enumerate(mode.sectors):
        f = profiles[t//2]
        u, d = pair[t//2]
        coef = np.vstack([np.vstack([sector.u.T@((a.w*ui)[:, None]*f),
                                     sector.d.T@((a.w*di)[:, None]*f)])
                          for ui, di in zip(u.T, d.T, strict=True)])
        raw.append((-1)**t*vecs.T@coef)
    return np.vstack(raw)


class Release:
    """Constrained finite initial-value problem in the zero spatial dipole frame."""
    def __init__(self, a, state, orders):
        j, spin, photon, directions = orders
        self.j, self.state = j, state
        p = self.p = ec.Parent(a, state, j, spin, photon)
        self.n, self.k = len(p.mode.D), len(p.mode.omega)
        self.end = self.n+2*self.k
        op, metric, scale, omitted = em.pencil(p, state, directions)
        self.op, self.metric, self.scale, self.omitted = op, metric, scale, omitted
        self.dyn = active = slice(None, -j-1)
        g = metric[active, active]
        require(np.max(abs(g@g-np.eye(len(g)))) < 1.e-12, "normalized time form")
        c = self.c = op[-j-1:, active]
        a0 = self.a0 = g@op[active, active]
        b = self.b = g@c.T
        m = c@a0
        self.constraints = np.vstack((c, m))
        self.lapse = -np.linalg.solve(m@b, m@a0)
        self.generator = a0+b@self.lapse

    def initial(self):
        """Impose the constraints before calculating the dynamical spectrum."""
        j, n, p = self.j, self.n, self.p
        a = p.mode.a
        h, k, mom, en = profiles(a, self.state, p.gamma)
        spin = phase_data(p.mode, self.state, (h, k))
        # Solve the two extra dipole rows in the three-dimensional launch family.
        geom = self.constraints[:, -2*j:]
        rhs = self.constraints[:, :n]@spin
        compatibility = la.null_space(geom.T).T@rhs
        require(compatibility.shape == (2, 3), "two dipole constraints")
        weights = np.r_[np.linalg.solve(compatibility[:, :2], -compatibility[:, 2]), 1.]
        weights /= la.norm(spin@weights)
        x = np.zeros(len(self.a0))
        x[:n] = spin@weights
        x[-2*j:] = np.linalg.lstsq(geom, -rhs@weights, rcond=None)[0]
        # Independent current, density, Hamiltonian source and normal momentum checks.
        f = ec.sm.radial(a.y, 1, 0, j+1)[0]
        speed = x[-j:]*self.scale[-1]
        speed_field = p.gamma/2*(mom@weights)
        err = dict(launch=max(abs(self.constraints@x)), density=la.norm(p.mode.R@x[:n]),
                   transverse_current=la.norm(p.mode.B@x[:n]),
                   energy=max(abs(f.T@(a.w*(en@weights))-self.c[:, :n]@x[:n]/self.scale[-1])),
                   momentum=max(abs(f.T@(a.w*speed_field)-np.r_[0., speed])),
                   speed_profile=max(abs(f[:, 1:]@speed-speed_field)))
        require(max(err.values()) < 1.e-8, "phase, energy and momentum at release")
        return x, weights, err, shear.onset(a, self.state, p.gamma, (h@weights, k@weights))

    def modes(self):
        """Diagonalize only the allowed dynamical subspace. Restore lapse for every column."""
        basis = la.null_space(self.constraints)
        freq, right = la.eig(basis.T@self.generator@basis)
        v = basis@right
        modes = np.vstack((v, self.lapse@v))
        err = dict(equations=np.max(abs(self.op@modes-(self.metric@modes)*freq)),
                   bracket=np.max(abs(self.c@self.b)), constraints=np.max(abs(self.constraints@v)))
        return freq, modes, basis, right, err

    def observe(self, x, marker):
        """First-angle amplitudes. Lapse and scale have no independently supplied data."""
        j, n, k, p = self.j, self.n, self.k, self.p
        actual = self.scale[:, None]*x
        rho = p.mode.R@actual[:n]
        face = ec.sm.radial(np.array([.5]), 1, 0, len(rho))[0][0]
        u, h = actual[-3*j-1:-2*j-1], actual[-j-1:]
        shift = face@rho/marker["charge_y_derivative"]
        circle = shift+p.face@u/p.scale
        rays = slice(self.end, -3*j-1)
        density = self.c[:, self.end:-2*j]@x[rays]/self.scale[-1]
        vertex, stiff, mixed = self.omitted
        missing = p.gamma*vertex@actual[:self.end]-stiff@u-mixed@h
        record = dict(circumference=abs(circle), charge_zero=abs(shift),
                      zero_real=shift.real, zero_imag=shift.imag, charge=la.norm(rho, axis=0),
                      sky_density=la.norm(density, axis=0), lapse=la.norm(h, axis=0),
                      scale=la.norm(u, axis=0), vector_potential=la.norm(actual[n:n+k], axis=0))
        return circle, record, max(abs(missing))


def study(a, state, marker, orders, save=False):
    r = Release(a, state, orders)
    x0, weights, errors, onset = r.initial()
    freq, modes, space, right, checks = r.modes()
    errors.update(checks)
    coef = la.solve(right, space.T@x0)
    start = np.r_[x0, r.lapse@x0]
    idx, = np.flatnonzero(freq.imag > 1.e-8)
    require(abs(freq[idx].imag-marker["selected"]["growth_rate"]) < 1.e-9, "same archived mode")
    # Independent bilinear projection of the launch onto the saved unstable branch.
    v = modes[:, idx]
    residue = (v.T@r.metric@start)/(v.T@r.metric@v)
    circle, _, _ = r.observe(modes, marker)
    projection = circle[idx]*coef[idx]
    turns = np.linspace(0., 1., 129)
    series = modes@(coef[:, None]*np.exp(-2j*np.pi*freq[:, None]*turns))
    _, record, omitted = r.observe(series, marker)
    energy = (series.conj()*(r.op@series)).sum(axis=0).real
    angular = (series.conj()*(r.metric@series)).sum(axis=0).real
    errors.update(reconstruction=max(abs(series[:, 0]-start)), omitted_scale=omitted,
                  energy_drift=np.ptp(energy), angular_drift=np.ptp(angular),
                  overlap=abs((residue-coef[idx])*circle[idx]))
    require(max(errors.values()) < 1.e-8 and errors["overlap"] < 1.e-11, "retarded evolution checks")
    rest = np.delete(freq, idx)
    # A positive gap and a finite remainder suffice in the resolved diagonalization.
    result = dict(orders=orders, weights=weights, errors=errors, tensor_onset=onset,
                  energy=energy[0], angular=angular[0], growth=freq[idx].imag,
                  pole=ec.pair(projection), pole_magnitude=abs(projection),
                  other_max_growth=max(rest.imag), other_envelope=sum(abs(np.delete(circle*coef, idx))),
                  end={k: val[-1] for k, val in record.items()},
                  peak={k: max(val) for k, val in record.items()})
    if save:
        result.update(turns=turns, series=record)
    return result


def audit(electron, circulation, joint):
    """One retarded release at two resolutions, without assigning a new sky."""
    marker = joint["results"]["marker"]
    a, state = ec.build(electron, circulation)
    base = study(a, state, marker, (12, 19, 45, 44))
    fine = study(a, state, marker, (14, 22, 50, 48), True)
    error = dict(pole=la.norm(np.subtract(base["pole"], fine["pole"])),
                 circumference=abs(fine["end"]["circumference"]-base["end"]["circumference"]),
                 sky=abs(fine["end"]["sky_density"]-base["end"]["sky_density"]))
    require(max(error.values()) < 1.e-8 and error["pole"] < 1.e-11, "release sensitivity")
    moment = a.w@(a.y**1.5*state[0]["flow1"])
    require(moment > 4., "momentum witness on unrounded stationary fields")
    return dict(base=base, refined=fine, refinement=error, momentum_moment=moment,
                assumptions=["preexisting smooth stationary population and charged pair",
                             "small charged phase release with unperturbed rays and Maxwell variables",
                             "restricted scalar metric for the time evolution",
                             "independent initial shear equation before truncating the metric"],
                orders=["non-dipole scalar", "spin", "Maxwell per polarization", "orbit quadrature"])
