"""Reciprocal constrained optical dynamics with angular shift and directional pressure."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.linalg import eigh

from .directional_vertices import Rotation, Strain, frames, ray_modes, shape
from .gap_metric import require
from .loop_launch import energy_phase
from .radial_induction import Induction


class Directional:
    """Keep the saved radial pair and scalar vertex. Add independent angular and wave terms."""
    def __init__(self, parent, maximum=2, ray_order=40, rotations=1):
        self.p = p = parent
        self.labels, self.norms, self.fields = frames(p.r.a, maximum)
        self.vertices = [Rotation(p.r, j+1) for j in range(rotations)]
        self.vertices.extend(Strain(p.r, f) for f in self.fields)
        self.static = np.array([v.jet(p.target)[0] for v in self.vertices])
        self.omega2 = np.array([4*(j+1)*(j+2)+.8 for j, _ in self.labels])
        self.rx = rotations
        j = np.arange(1, rotations+1)
        self.inverse = p.gamma/(2*j*(j+2))
        self.C, self.k, self.blocks = ray_modes(p.flux, p.gamma, self.labels, self.norms,
                                                ray_order, rotations)
        self.c, self.vector, self.tensor = self.C[0], self.C[1:1+rotations], self.C[1+rotations:]
        self.k2 = self.k**2
        self.split = np.cumsum([len(p.target), len(self.k), len(self.k), len(self.labels)])
        self.slices = [slice(l, r) for l, r in zip([0, *self.split], [*self.split, None])]

    def unpack(self, z):
        return tuple(z[s] for s in self.slices)

    def initial(self, energy):
        a = self.p.r.initial(energy_phase(energy))
        return np.r_[a, np.zeros(2*(len(self.k)+len(self.labels)))]

    def balanced(self, direction=1):
        """Vary only the launch phase to match the constrained target energy."""
        require(direction in (-1, 1), "sine sign")
        def trial(energy):
            z = self.initial(energy)
            z[:len(self.p.target)] = self.p.r.initial(energy_phase(energy, direction))
            return z
        def difference(energy):
            return self.evaluate(trial(energy))["total"]-self.p.energy
        energy = brentq(difference, 1., 13., xtol=2.e-13)
        return trial(energy), energy

    def pushed(self, mix=1/32):
        """Rebuild the saved radial eigenvector at the unit-scale reference."""
        p, r = self.p, self.p.r
        x, y, vector, _ = r.unpack(p.target)
        h = r.operator(r.sources(x, y)[0], vector)
        levels, vectors = eigh(h)
        i = np.argmax(abs(x@vectors))
        j = np.argmax(abs(vectors[1])*(levels > levels[i]+.5))
        perturb = vectors[:, j]*np.sign(x@r.mass@vectors[:, j])
        require(1.99 < levels[j]-levels[i] < 2.01 and 0 <= mix <= 1, "excited radial row")
        z = np.r_[p.target, np.zeros(2*(len(self.k)+len(self.labels)))]
        z[:r.size] = np.sqrt(1-mix**2)*x+mix*perturb
        return z

    def evaluate(self, z, full=True):
        """Eliminate each shift. Differentiate the clock constraint twice at fixed scale."""
        p = self.p
        x, r, v, d, speed = self.unpack(z)
        e, ce, he = p.load.jet(x)
        e -= p.e0
        u = (e+self.c@r)/p.D
        mass, cm = p.mass(x)
        mass -= p.m0
        g, cg, hg = p.bare.jet(x, u*p.mu)
        g -= u*p.m0
        triple = [vertex.jet(x) for vertex in self.vertices]
        values = np.array([a[0] for a in triple])-self.static
        rates = np.array([a[1] for a in triple])
        j = values[:self.rx]+self.vector@r
        shift = self.inverse*j
        stresses = values[self.rx:]+self.tensor@r
        weights = np.concatenate((shift, d))
        flow = cg+weights@rates
        rate = (p.bracket(ce, flow)+self.c@v)/p.D
        # Fixed stimulus derivatives. The rank-one shift curvature is counted below.
        diff = he(flow, flow)-hg(ce, flow)
        slope = he(flow, ce)-hg(ce, ce)
        for coeff, (_, _, deriv) in zip(weights, triple):
            diff -= coeff*deriv(ce, flow)
            slope -= coeff*deriv(ce, ce)
        brackets = np.array([p.bracket(ce, y) for y in rates])
        change = np.array([p.bracket(y, flow) for y in rates[:self.rx]])+self.vector@v
        a = self.inverse*brackets[:self.rx]
        diff += p.bracket(ce, cm)*rate+brackets[self.rx:]@speed+a@change
        slope -= a@brackets[:self.rx]
        ray_force = self.k2*r+self.vector.T@shift+self.tensor.T@d
        denom = p.D**2/p.b+slope-self.c@self.c
        require(denom > 0, "singular lapse constraint")
        h = (p.D*(mass-p.K*u)/p.b-diff+self.c@ray_force)/denom
        dz = np.concatenate((flow+h*ce, v, -ray_force-self.c*h,
                             speed, -self.omega2*d-p.gamma*stresses))
        if not full:
            return dz
        c, s, _, _ = p.r.unpack(x)
        norm = c@c+s@s
        charge = norm-2*(c@p.r.mass@c+s@p.r.mass@s)
        re, im = p.stationary@c, p.stationary@s
        def gain(f):
            dx, dy, _, _ = p.r.unpack(f)
            return 2*(re*(p.stationary@dx)+im*(p.stationary@dy))
        direct = np.array([h*gain(ce)+u*gain(cm), gain(shift@rates[:self.rx]),
                           gain(d@rates[self.rx:]), gain(cg-u*cm)])
        waves = .5*(speed**2+self.omega2*d**2)/p.gamma
        rays = .5*(v@v+self.k2@(r*r))
        rotation = .5*(shift@j)
        scale = -.5*(p.K*u*u+p.b*rate*rate)
        total = g+scale+rotation+sum(waves)+rays+stresses@d
        return dict(total=total, norm=norm, charge=charge, weight=re**2+im**2,
                    free=c[0]**2+s[0]**2, rate=direct, rotation=rotation, scale=scale,
                    u=u, du=rate, h=h, denom=denom, shift=shift, load=values, d=d, speed=speed,
                    waves=waves, ray_energy=rays, ray_work=-v@(self.C.T@np.r_[h, weights]),
                    pressure_work=-speed*stresses, ray=r, ray_rate=v, dz=dz)

    def history(self, initial, cycles=8, count=512, tol=1.e-10):
        times = np.linspace(0., 2*np.pi*cycles, cycles*count+1)
        sol = solve_ivp(lambda t, z: self.evaluate(z, False), (0., times[-1]),
                        initial, method="DOP853", t_eval=times, rtol=tol,
                        atol=tol*1.e-4)
        require(sol.success, "directional feedback")
        rows = [self.evaluate(x) for x in sol.y.T]
        return dict(time=times, **{k: np.array([row[k] for row in rows])
                                   for k in rows[0] if k != "dz"})


def wave_crossing(model, history, cut=.75):
    """Canonical tensor energy flowing toward decreasing y on the reference metric."""
    h = np.array([shape(j, cross, np.array([cut])) for j, cross in model.labels])[..., 0]
    h /= model.norms[:, None, None]
    form = (h[:, 0]*[1, 1, 1, 2])@h[:, 1].T
    return 4*cut*(1-cut)*np.sum((history["speed"]@form)*history["d"], axis=1)/model.p.gamma
