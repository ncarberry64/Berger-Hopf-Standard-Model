"""Forward radial Maxwell and charge evolution in the fixed stationary optical geometry."""
from fractions import Fraction as Q
from math import comb

import numpy as np
from numpy.polynomial import Polynomial
from scipy.integrate import solve_ivp
from scipy.linalg import eigh
from scipy.special import roots_legendre

from .circulation_moving import Linked, basis
from .circulation_streams import response as stream_response
from .gap_metric import require
from .selection_twist import bernstein_floor, half_pairing, mirror, pairing, radial_series


def lower_mass_matrix(a):
    """Quadrature on the half interval without applying a sampled step function."""
    x, w = roots_legendre(a.field_order)
    y = (x+1)/4
    u = basis(y, a.n, 0, a.order+1)[0]
    d = basis(y, a.n+1, 1, a.order)[0]
    up = u.T@((w*y**a.n/4)[:, None]*u)
    down = d.T@((w*y**(a.n+1)*(1-y)/4)[:, None]*d)
    one = np.zeros((a.m, a.m))
    one[:len(up), :len(up)] = up
    one[len(up):, len(up):] = down
    return np.kron(np.eye(2), one)


class RadialEquations:
    """Canonical evolution shared by the circulating and locally neutral launches."""
    def __init__(self, a, scale):
        self.a = a
        self.scalar = np.arange(1, a.field_order, 2)
        k = self.scalar
        self.gauss = 4*k*(k+1)
        self.omega2 = 4*np.arange(1, a.field_order+1)**2
        zero = np.zeros_like(a.y)
        self.base = a.matter(zero, zero, scale)
        self.v = np.array([a.matter(g, zero)-a.free for g in a.v[:, k].T])
        self.p = np.array([a.matter(zero, g)-a.free for g in a.p.T])
        self.mass = lower_mass_matrix(a)
        self.size = 2*a.m

    def sources(self, x, y):
        dyad = (np.outer(x, x)+np.outer(y, y)).ravel()
        rho = 2*(self.v.reshape(len(self.v), -1)@dyad)
        j = -(self.p.reshape(len(self.p), -1)@dyad)
        return self.a.lam*rho/self.gauss, j

    def operator(self, v, p):
        return (self.base+np.einsum("k,kij->ij", v, self.v)+np.einsum("k,kij->ij", p, self.p))

    def unpack(self, z):
        n, k = self.size, self.a.field_order
        return z[:n], z[n:2*n], z[2*n:2*n+k], z[2*n+k:]

    def rate(self, time, z):
        x, y, p, w = self.unpack(z)
        v, j = self.sources(x, y)
        mat = self.operator(v, p)
        return np.concatenate((mat@y-self.level*y, self.level*x-mat@x,
                               w, self.a.lam*j-self.omega2*p))

    def run(self, mix, count=1024, tol=1.e-10):
        time = np.linspace(0., 2*np.pi, count+1)
        sol = solve_ivp(self.rate, (0., time[-1]), self.initial(mix), t_eval=time,
                        rtol=tol, atol=tol*1.e-4, method="DOP853")
        require(sol.success, "forward radial charge history")
        return time, self.unpack(sol.y)


class Radial(RadialEquations):
    """Finite canonical equations including both members of the reflected pair."""
    def __init__(self, a, data):
        super().__init__(a, 1+a.lam*data[1][0]/3)
        self.c = data[-1]
        self.start = self.sources(self.c.real, self.c.imag)[1]*a.lam/self.omega2
        frozen = self.operator(self.sources(self.c.real, self.c.imag)[0], self.start)
        energies, vectors = eigh(frozen)
        i = np.argmax(abs(self.c@vectors))
        j = np.argmax(abs(vectors[1])*(energies > energies[i]+.5))
        self.level = energies[i]
        self.gap = energies[j]-energies[i]
        self.excited = vectors[:, j]*np.sign(self.c@self.mass@vectors[:, j])
        require(1.99 < self.gap < 2.01 and abs(self.excited[1]) > .9 and
                np.linalg.norm(frozen@self.c-self.level*self.c) < 1.e-10, "radial preparation")

    def initial(self, mix):
        c = np.sqrt(1-mix**2)*self.c+mix*self.excited
        return np.r_[c, 0*c, self.start, 0*self.start]

    def control(self, mix, time):
        return np.sqrt(1-mix**2)*self.c[:, None]+mix*self.excited[:, None]*np.exp(
            -1j*self.gap*time)


def real_inner(x, y):
    return np.sum((x.conj()*y).real, axis=0)


def distance(c, base):
    """Unit-ray distance after removal of the common phase."""
    phase = base@c if base.ndim == 1 else np.sum(base.conj()*c, axis=0)
    unit = phase/abs(phase)
    vectors = base[:, None] if base.ndim == 1 else base
    return np.linalg.norm(c-vectors*unit, axis=0)


def sample(r, mix, count=1024, tol=1.e-10):
    t, (x, y, p, speed) = r.run(mix, count, tol)
    a, k = r.a, r.scalar
    c = x+1j*y
    frozen = r.control(mix, t)
    v = a.v[:, k]
    u0 = a.u@c[:a.order+1]
    u1 = a.u@c[a.m:a.m+a.order+1]
    d0 = a.d@c[a.order+1:a.m]
    d1 = a.d@c[a.m+a.order+1:]
    density = abs(u0)**2+abs(u1)**2+abs(d0)**2+abs(d1)**2
    rho = density-density[::-1]
    voltage = a.lam*(v.T@(a.w[:, None]*rho))/r.gauss[:, None]
    # Reconstruct the Hamiltonian and its expectation independently at all sample times.
    force = np.einsum("kij,jt->kit", r.p, c, optimize=True)
    j = -np.einsum("it,kit->kt", c.conj(), force).real
    coeff = np.einsum("kt,kit->it", p, force)
    del force
    vc = np.einsum("kt,kij,jt->it", voltage, r.v, c, optimize=True)
    free = r.base@c
    cdot = -1j*(free+coeff+vc-r.level*c)
    scalar_energy = np.sum(r.gauss[:, None]*voltage**2, axis=0)/(2*a.lam)
    magnetic = np.sum(r.omega2[:, None]*p**2, axis=0)/a.lam
    transverse = np.sum(speed**2, axis=0)/a.lam
    energy = 2*real_inner(c, free+coeff)+scalar_energy+magnetic+transverse
    potential = a.p@p
    root = np.sqrt(a.y*(1-a.y))[:, None]
    q = a.w[:, None]*a.y[:, None]
    field_exchange = np.sum(q*potential*rho, axis=0)
    er = -2*root*(a.dv[:, k]@voltage)
    flux = -a.w@(er*2*root*(potential+a.y[:, None]*(a.dp@p)))/a.lam
    angular = a.n*real_inner(c, c)-field_exchange+flux
    # Maxwell transverse work on the field. The full primary constraints also use radial flow.
    rate = 2*np.sum(j*speed, axis=0)
    fv = np.einsum("kij,jt->kit", r.v, c, optimize=True)
    drho = 4*np.einsum("it,kit->kt", cdot.conj(), fv).real
    der = -2*root*(a.dv[:, k]@(a.lam*drho/r.gauss[:, None]))
    jr = 2*(u0.conj()*d0-u1.conj()*d1).imag
    continuity = der/a.lam+jr+jr[::-1]
    e1, de1 = -a.p@speed, -a.dp@speed
    hand = pairing(a.y[:, None], e1, e1[::-1], de1, -de1[::-1])
    face = -np.sqrt(2*np.arange(1, a.field_order+1))@speed
    return dict(time=t, velocity=speed, norm=real_inner(c, c), charge=1-2*real_inner(c, r.mass@c),
                dipole=(a.w*(a.y-.5))@rho, angular=angular, field_angular=flux,
                energy=energy, magnetic=magnetic, transverse=transverse, scalar=scalar_energy,
                power=rate, continuity=np.max(abs(continuity), axis=0), face=face,
                curl=a.w@hand, min_curl=hand.min(axis=0), max_curl=hand.max(axis=0),
                distance=distance(c, r.c), launch_defect=distance(c, c[:, 0].real),
                frozen_defect=distance(frozen, c[:, 0].real),
                frozen_charge=1-2*real_inner(frozen, r.mass@frozen),
                difference=distance(c, frozen),
                projected_current=np.sqrt(2)*j[0],
                wave_disturbance=np.sum(r.omega2[:, None]*(p-r.start[:, None])**2+
                                        speed**2, axis=0)/a.lam)


def sign_profile(data, index, sign):
    """Exact spatial certificate for the rationalized angular field at one numerical time."""
    a = radial_series(-data["velocity"][:, index], 1, 0)
    q = half_pairing(a, mirror(a))*(2*sign)

    def quarter(k):
        return Polynomial([sum(v*Q(comb(i, m)*k**(i-m), 4**i)
                               for i, v in enumerate(q.coef) if i >= m)
                           for m in range(q.degree()+1)])

    # The half-pairing is symmetric. The first two quarters cover the quotient.
    floor = min(bernstein_floor(quarter(k)) for k in (0, 1))
    n = a.degree()
    coefficients = [sum(a.coef[k]*Q(comb(i, k), comb(n, k)) for k in range(i+1))
                    for i in range(n+1)]
    signs = [v > 0 for v in coefficients if v]
    variations = sum(u != v for u, v in zip(signs, signs[1:]))
    values = [a(y) for y in (Q(0), Q(1, 2), Q(1))]
    changes = sum(x*y < 0 for x, y in zip(values, values[1:]))
    require(floor > 0 and all(values) and changes == variations, "whole spatial sign and turns")
    return dict(time_over_pi=round(data["time"][index]/np.pi, 9), sign=sign,
                signed_pairing_floor=round(float(floor), 16), component_roots=int(changes),
                direction_change_over_pi=sign*(changes+.5))


def summary(data, mix, base):
    def span(name):
        return np.round([data[name].min(), data[name].max()], 14).tolist()
    def error(name, reference):
        return round(max(abs(data[name]-reference)), 14)
    energy_error = error("energy", data["energy"][0])
    norm_error = error("norm", 1.)
    angular_error = error("angular", 5.)
    radial_error = error("continuity", 0.)
    transfer = data["magnetic"]+data["transverse"]-data["magnetic"][0]
    require(max(energy_error, norm_error, angular_error, radial_error) < 1.e-9 and
            data["charge"].min() > .95 and data["face"].min() < 0 < data["face"].max() and
            data["curl"].min() < 0 < data["curl"].max(), "radial outcomes")
    keys = ("charge", "dipole", "distance", "launch_defect", "frozen_charge",
            "face", "curl", "wave_disturbance")
    stride = (len(data["time"])-1)//128
    history = {key: data[key][::stride].round(14).tolist() for key in keys}
    history["time_over_pi"] = (data["time"][::stride]/np.pi).round(10).tolist()
    return dict(mix=mix, initial_distance=round(data["distance"][0], 12),
                final_distance=round(data["distance"][-1], 12), distance_range=span("distance"),
                return_error=round(data["launch_defect"][-1], 12),
                frozen_final_distance=round(data["frozen_defect"][-1], 12),
                largest_feedback_difference=round(max(data["difference"]), 12),
                largest_charge_difference=error("frozen_charge", data["charge"]),
                energy_excess=round(data["energy"][0]-base, 12), energy_error=energy_error,
                norm_error=norm_error, angular_error=angular_error, radial_error=radial_error,
                field_angular_range=span("field_angular"), current_range=span("projected_current"),
                charge_min=span("charge")[0], charge_max=span("charge")[1],
                dipole_min=span("dipole")[0], dipole_max=span("dipole")[1],
                transverse_transfer=np.round([transfer.min(), transfer.max(), transfer[-1]], 14).tolist(),
                transverse_electric_peak=round(max(data["transverse"]), 14),
                power_range=span("power"), curl_range=span("curl"), face_range=span("face"),
                final_wave_disturbance=round(data["wave_disturbance"][-1], 16), history=history)


def audit(circulation, a, response):
    r = Radial(a, response)
    old = circulation["results"]["joint"]
    base = a.w@response[0]["energy"]
    require(a.n == 5 and abs(old["charge_contrast"]-a.contrast(r.c)) < 1.e-8 and
            np.linalg.norm(r.rate(0., r.initial(0.))) < 1.e-10, "matched stationary launch")
    first = sample(r, 1/32)
    second = sample(r, 1/64)
    better = Linked(a.electron, 5, order=16, grid=144)
    fine = Radial(better, stream_response(better, better.lam/3))
    check = sample(fine, 1/32, tol=1.e-11)
    names = ("charge", "dipole", "face", "curl", "distance", "difference", "energy")
    change = max(np.max(abs(first[k]-check[k])) for k in names)
    require(change < 1.e-9 and check["min_curl"][128] > 3.e-8 and
            check["max_curl"][184] < -1.e-10, "spatial and time resolution")
    return dict(status="finite forward comparison at fixed optical scale",
                assumptions=["complex torus sector n=5 and reflected vacancy",
                             "fixed stationary metric and unchanged neutral parent distribution",
                             "first up-dominant excited admixture, initial transverse field unchanged",
                             "frozen stationary Hamiltonian for the charged-state control"],
                time_over_pi=2., intervals=1024, order=a.order, check_order=better.order,
                up_weight=round(r.excited[1]**2, 10), frozen_gap=round(r.gap, 11),
                stationary_energy=round(base, 12), maximum_refinement_change=round(change, 14),
                strong=summary(first, 1/32, base), weak=summary(second, 1/64, base),
                contact=[sign_profile(first, 128, 1), sign_profile(first, 184, -1)],
                autonomous_recovery_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
