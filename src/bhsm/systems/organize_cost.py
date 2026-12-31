"""Limits of minimizing the signed optical energy at fixed angular inventory."""
import numpy as np

from .binding_contact import constants
from .directional_vertices import Strain, frames
from .gap_metric import require
from .preparation_design import Layer
from .preparation_waves import Waves
from .recirc_loop import model


def _round(x):
    return round(float(x), 10)


def cutoff_trial(layer):
    """One feasible unrestricted signed trial, keeping sky, material and shapes rigid."""
    r, m = layer.r, layer.loop
    values, vectors = np.linalg.eigh(r.base)
    c = vectors[:, 0]
    energy = -np.hypot(r.a.n+1.5+2*r.a.order, r.a.mu)
    require(abs(values[0]-energy) < 1.e-10 and abs(c@c-1) < 1.e-12, "signed column")
    state = np.r_[c, 0*c, np.zeros(2*r.a.field_order)]
    rho, _, moment = layer.sources(state)
    b = moment/layer.unit
    electric = .5*r.a.lam*(rho@(rho/r.gauss))
    angular = 6*r.a.n**2/m.scale**2+b@(m.a*b)
    cost = layer.budget((state, layer.start, -layer.start, 0*layer.e0))
    require(abs(m.bulk[0]@layer.start*m.scale+r.a.n) < 1.e-11 and
            np.linalg.norm(layer.history) < 1.e-11 and
            abs(cost-(2*energy+electric+angular)) < 1.e-10, "rigid trial inventory and cost")
    require(np.max(abs(rho)/(2*np.sqrt(2*r.scalar+1))) <= 1+1.e-12, "charge bound")
    return dict(radial_order=r.a.order, pair_free=_round(2*energy),
                gauss=_round(electric), angular=_round(angular), total=_round(cost))


class Reduced:
    """Independent check using the raw tensor vertices and the full prepared budget."""
    def __init__(self, layer):
        self.layer = layer
        self.stress = [Strain(layer.r, field) for field in frames(layer.r.a, 2)[2]]
        waves = Waves(layer)
        mobile = (abs(waves.rot).sum(axis=0) > 0) | (waves.split > 0)
        free = waves.k*mobile[:, None]
        stiffness = np.diag(waves.freq2)-free.T@waves.bulk@free
        require(np.linalg.eigvalsh(stiffness)[0] > 0, "positive shape stiffness")
        self.response = waves.scale**2*np.linalg.inv(stiffness)

    def pressure(self, state):
        return np.array([s.jet(state)[0] for s in self.stress])

    def cost(self, state):
        p = self.pressure(state)
        return self.layer.budget(self.layer.prepared(state))-.5*p@self.response@p

    def path(self, start, end):
        """Exact coefficients for sqrt(1-t)c+i sqrt(t)z at zero transverse potential."""
        layer = self.layer
        r = layer.r
        x, y, p, speed = r.unpack(start)
        require(np.linalg.norm(y)+np.linalg.norm(p)+np.linalg.norm(speed) == 0
                and abs(x@x-1) < 1.e-11 and abs(end@end-1) < 1.e-11, "real trial")
        other = np.r_[end, 0*y, p, speed]
        rho, j, moment = layer.sources(start)
        rho1, _, moment1 = layer.sources(other)
        a, b = layer.steady_fields(moment)
        h = layer.operators(p, rho, j, (a-b)/layer.unit)[0]
        d = -self.response@self.pressure(start)
        for weight, s in zip(d, self.stress):
            h += weight*(s.t+np.einsum("k,kij->ij", s.G@rho, r.v))
        dr, db = rho1-rho, (moment1-moment)/layer.unit
        beta = np.array([.5*dr@s.G@dr for s in self.stress])
        alpha = self.pressure(other)-self.pressure(start)-beta
        q = .5*(r.a.lam*(dr@(dr/r.gauss))+db@(layer.l1+layer.susceptibility)@db)
        return np.array([2*(end@h@end-x@h@x), q+d@beta-.5*alpha@self.response@alpha,
                         -alpha@self.response@beta, -.5*beta@self.response@beta])

    def speed_path(self, state):
        """Quadratic and quartic coefficients for the first transverse speed."""
        r = self.layer.r
        require(np.linalg.norm(r.unpack(state)[-1]) == 0, "initial speed")
        b = np.array([s.W[0, 0] for s in self.stress])/r.a.lam
        require(abs(r.a.lam*b[1]-2/np.sqrt(3)) < 1.e-11, "unit shear response")
        return 1/r.a.lam-b@self.response@self.pressure(state), -.5*b@self.response@b


def paths(layer):
    """Check both path formulas against independent evaluations at finite steps."""
    reduced = Reduced(layer)
    r = layer.r
    state = r.initial(-1.)
    state[:r.size] /= np.linalg.norm(state[:r.size])
    end = np.linalg.eigh(r.base)[1][:, 0]
    coeff = reduced.path(state, end)
    second, fourth = reduced.speed_path(state)
    cost = reduced.cost(state)
    require(coeff[0] < 0 and fourth < 0, "downhill controls")
    for t in (.01, .25, .6, 1.):
        trial = np.sqrt(1-t)*state
        trial[r.size:2*r.size] = np.sqrt(t)*end
        change = np.polyval(coeff[::-1], t)*t
        require(abs(reduced.cost(trial)-cost-change) < 1.e-10, "normalized path")
        trial = state.copy()
        trial[-r.a.field_order] = t
        change = second*t*t+fourth*t**4
        require(abs(reduced.cost(trial)-cost-change) < 1.e-10, "transverse speed path")
    return dict(radial_order=r.a.order, reference="nonstationary neutral release",
                normalized_path_slope=_round(coeff[0]), speed_quadratic=_round(second),
                speed_quartic=_round(fourth), absolute_identity_errors_below=1.e-10)


def audit(electron):
    """No stationary target, stress subtraction or fitted incident profile."""
    _, lam = constants(electron)
    sky = model(None, lam/3, degree=5, rigid_only=True)
    trials = []
    for order in (4, 8, 12, 16):
        layer = Layer(electron, sky, order)
        trials.append(cutoff_trial(layer))
        if order == 8:
            check = paths(layer)
    require(np.max(np.diff([row["total"] for row in trials])) < 0, "signed descent")
    return dict(status="conditional energy obstruction in the projected optical model",
                assumptions=["normalized reflected n=5 pair with both signs of the free spectrum",
                             "fixed angular inventory and rigid second orbit means",
                             "four linear tensor couplings to unsubtracted pressure"],
                angular_degree=len(sky.a), rigid_sky_momenta=[-5, 5], cutoff_trials=trials,
                raw_pressure_controls=check, higher_real_stationary_minimum=False,
                cutoff_independent_signed_global_minimum=False, dynamical_stability="open",
                physical_prediction=False, empirical_reference=None, relative_error=None)
