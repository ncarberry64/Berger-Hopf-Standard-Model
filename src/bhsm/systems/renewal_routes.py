"""A reflecting strip in one source-free Maxwell polarization, on the spacetime side."""
from dataclasses import dataclass

import numpy as np
from scipy.special import jv, roots_chebyu, roots_legendre

from .gap_metric import require

K = np.pi/2


@dataclass
class Trace:
    """Half of the potential jump on the screens, in weighted Chebyshev functions."""
    centers: np.ndarray
    radius: float
    basis: int
    static: np.ndarray
    incident: np.ndarray
    first: np.ndarray
    k: np.ndarray
    modes: np.ndarray

    def solve(self, omega):
        """Single propagating mode, all retained nonconstant modes evanescent."""
        require(0 <= omega < K, "frequency below the first transverse mode")
        delta = -omega**2/(np.sqrt(self.k**2-omega**2)+self.k)
        real = self.static + (self.modes.T*delta)@self.modes
        p = np.linalg.solve(real, self.incident)
        return p/(1-.5j*omega*(self.incident@p))

    def tips(self, q):
        """Leading trace divided by twice the square root of distance, at four ends."""
        n = np.arange(1, self.basis+1)
        edges = np.stack([n*(-1.)**(n-1), n], axis=1)
        return ((q.reshape(*q.shape[:-1], 2, -1)@edges)
                .reshape(*q.shape[:-1], 4)/np.sqrt(2*self.radius))


def trace(a, b, offset, basis=10, count=1024):
    """Separate the full-line singular kernel before integrating the wall correction."""
    require(0 < a < b and b+abs(offset) < 1, "disjoint interior screens")
    l = (b-a)/2
    centers = offset+np.array([-1., 1.])*(a+b)/2
    n = np.arange(1, basis+1)
    u, wt = roots_chebyu(3*basis+3)
    theta = np.arccos(u)
    values = np.sin(theta[:, None]*n)/np.sin(theta[:, None])
    weights = np.kron(np.eye(2), (l*wt)[:, None]*values)
    y = (centers[:, None]+l*u).ravel()
    d = y[:, None]-y
    np.fill_diagonal(d, 1.)
    kernel = -np.pi/16*(1/np.sin(np.pi/4*d)**2 +
                          1/np.sin(np.pi/4*(y[:, None]+y+2))**2)
    same = np.kron(np.eye(2), np.ones((len(u), len(u))))
    kernel += same/(np.pi*d**2)
    np.fill_diagonal(kernel, -np.pi/48-np.pi/16/np.sin(K*(y+1))**2)
    static = np.diag(np.tile(K*n, 2))+weights.T@kernel@weights
    k = K*np.arange(1, count+1)
    z = k[:, None]*l
    coeff = np.pi*l*n*jv(n, z)/z
    modes = np.hstack([coeff*np.cos(k[:, None]*(m+1)+K*(n-1)) for m in centers])
    return Trace(centers, l, basis, static, weights.sum(axis=0), y@weights, k, modes)


def band(order):
    """Angular frequencies and weights on the two halves of the low band."""
    u, w = roots_legendre(order)
    limit = .75*K
    return limit*np.r_[u+1, u+3]/4, limit*np.tile(w, 2)/4


def front(model, order=48):
    """Monotone incident front. Work is measured relative to the empty strip."""
    omega, weights = band(order)
    x = 2*omega/(.75*K)
    h = np.where(x < 1, 1-1.5*x*x+.75*x**3, (2-x)**3/4)
    q = np.array([model.solve(v) for v in omega])
    q0 = model.solve(0.).real
    times = np.array([-32., -8., -4., 0., 4., 8., 32.])
    wave = np.exp(-1j*np.outer(times, omega))*(1j*weights*h/(np.pi*omega))
    formed = q0/2+(wave@q).real
    drop, arm = q@model.incident, q@model.first
    power = weights*h*h/np.pi
    work = model.incident@q0 + 2*power@(drop.imag/omega)
    radiated = power@(abs(drop)**2)
    torque = -model.first@q0-2*power@(arm.imag/omega)
    moment = 4*model.first@q0
    wall = -3*model.first@q0+2*power@(arm.imag/omega)
    require(abs(moment+torque+wall) < 1.e-12, "field, screen and wall angular balance")
    return dict(time=times, drive=.5+wave.real.sum(axis=1),
                trace_fraction=formed@model.incident/(model.incident@q0),
                integrated_interference=work, scattered_energy=radiated,
                deposited_energy=work-radiated,
                left_screen_impulse=work, left_screen_torque_impulse=torque,
                left_wall_torque_impulse=wall, left_angular_momentum=moment,
                right_angular_momentum=-moment, split_angular_momentum=0.)


def packet(model, order=48):
    """A zero-mean packet at half the incident bias. Compare left and split incidence."""
    x, w = roots_legendre(order)
    omega, weights = K*(2+x)/4, K*w/4
    v = (1+x)/2
    spectrum = 30*(v*(1-v))**2/K
    q = np.array([model.solve(z) for z in omega])
    q0 = model.solve(0.).real
    reflection = -.5j*omega*(q@model.incident)
    energy = 2*np.pi*weights*spectrum**2
    transmitted = energy@abs(1-reflection)**2
    reflected = energy@abs(reflection)**2
    split = energy@abs(.5-reflection)**2
    initial = model.tips(q0)
    tip = model.tips(q)
    impulse = np.pi/2*energy@(abs(tip)**2)*np.array([-1., 1., -1., 1.])
    times = np.array([-32., -16., -8., -4., 0., 4., 8., 16., 32.])
    wave = np.exp(-1j*np.outer(times, omega))*(weights*spectrum)
    change = (wave@tip).real/initial
    return dict(time=times, perturbation=wave.real.sum(axis=1),
                max_abs_relative_tip_change=abs(change).max(axis=1),
                tip_traction_impulses=impulse, transverse_impulse=impulse.sum(),
                one_side_incident=energy.sum(), transmitted=transmitted,
                reflected=reflected, reflection_fraction=reflected/energy.sum(),
                longitudinal_impulse=2*energy@reflection.real,
                torque_impulse=energy@(1j*omega*(q@model.first)).real,
                balanced_incident=energy.sum()/2, balanced_each_outgoing=split,
                balanced_longitudinal_impulse=0.,
                intensity_error=max(abs(abs(1-reflection)**2+abs(reflection)**2-1.)))


def audit(support, spikes):
    """New incoming histories, using the saved gap and shifted zero-period state."""
    route = support["results"]["routes"]
    old = route["positive_offset"]
    base = spikes["results"]["flow"]["by_gap"]["quarter"]
    a, b, offset = base["a"], base["b"], old["offset"]
    require(a == route["quarter_gap"] and b == route["outer_end"], "same seed")
    model = trace(a, b, offset)
    start, pulse = front(model), packet(model)
    slope = np.pi*np.array([-1., 1., -1., 1.])@abs(model.tips(model.solve(0.)))**2
    require(abs(start["deposited_energy"]-old["energy"]) < 1.e-9 and
            abs(start["left_angular_momentum"]-old["moment"]) < 1.e-9 and
            abs(slope-old["derivative"]) < 1.e-8, "static readings recovered")
    require(pulse["intensity_error"] < 1.e-12 and
            abs(pulse["reflected"]+pulse["transmitted"]-pulse["one_side_incident"]) < 1.e-11 and
            abs(2*pulse["balanced_each_outgoing"]-pulse["balanced_incident"]) < 1.e-11 and
            abs(pulse["longitudinal_impulse"]-2*pulse["reflected"]) < 1.e-11,
            "wave work and pressure impulse")
    require(pulse["transverse_impulse"] > .01 and .002 < pulse["reflection_fraction"] < .003,
            "residual transverse load")
    refined = trace(a, b, offset, 12, 2048)
    for old_rows, new_rows in [(start, front(refined, 64)), (pulse, packet(refined, 64))]:
        require(all(np.max(np.abs(value-new_rows[key])) < 2.e-8
                    for key, value in old_rows.items()), "strip refinement")

    def clean(rows):
        return {key: np.round(val, 9).tolist() for key, val in rows.items()}

    del pulse["intensity_error"]
    return dict(status="conditional open strip in dimensionless Maxwell units",
                assumptions=["one polarization on the accessible side, reflecting fixed cuts",
                             "prescribed incident fields below the first transverse frequency",
                             "outgoing waves escape the local strip, no parent return imposed"],
                a=a, b=b, offset=offset, basis_per_cut=10, evanescent_modes=1024,
                static_transverse_load=round(float(slope), 9), formation=clean(start),
                pulse=clean(pulse), local_field_returns=True, free_pressure_balance=False,
                physical_prediction=False, physical_electron_derived=False,
                empirical_reference=None, relative_error=None)
