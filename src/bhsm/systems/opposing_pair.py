"""Charged pair, Maxwell field and both angular constraints on a finite optical parent."""
import numpy as np
from scipy.linalg import eigh

from .directional_vertices import Rotation
from .gap_metric import require
from .loop_launch import Overlap


class Pair:
    """The reflected pair restricted to the saved radial basis, with two ray sectors."""
    def __init__(self, electron, loop, order=10, saved=False, *, winding=5):
        require(not saved or winding == 5, "fitted sky belongs to winding five")
        self.loop = m = loop
        self.r = r = Overlap(electron, order, winding=winding)
        self.n = len(m.q)
        self.degree = len(m.a)
        self.unit = np.sqrt(2.)*m.scale
        self.mass = 1/6  # support inertia / Z, equal to the ray inertia in these units
        self.u, sky = np.eye(self.n)[:2]
        self.start = sky if saved else -6*winding*self.u/m.scale
        self.mean = (abs(m.rot).sum(axis=0) == 0)
        self.history = m.k.T@m.bulk@self.start
        self.response = m.k.T@m.bulk@(m.k*(~self.mean)[:, None])
        self.susceptibility = np.linalg.inv(np.diag(1/m.a)+self.response)
        self.static = m.a/(1+m.a/3)
        self.speed = (m.bulk[0]@self.start)/(self.mass+m.bulk[0, 0])
        self.spin = np.stack([Rotation(r, j).t for j in range(1, self.degree+1)])
        # Factor the same Gauss-improved magnetic vertex through scalar charge.
        a = r.a
        y, z = a.y, 1-a.y
        df = a.dp[:, 1:self.degree+1]/np.sqrt(2)
        legs = ((y[:, None]*df)[:, :, None]*a.p[:, None, :]
                +(z[:, None]*df[::-1])[:, :, None]*a.p[::-1, None, :])
        g = (4*a.w*y*z)[:, None]*a.dv[:, r.scalar]/r.gauss
        self.cross = -np.einsum("ik,ijl->jkl", g, legs)
        self.matrices = np.concatenate((r.v, r.p, self.spin))
        self.flat = self.matrices.reshape(len(self.matrices), -1)
        self.cols = [len(r.scalar), len(r.scalar)+a.field_order]
        self.size = 2*(r.size+a.field_order)
        require(abs(a.lam*m.scale**2-18) < 1.e-11, "common optical scale")

    def sources(self, state):
        """Gauss charge, bare magnetic source, and total angular moment of the pair."""
        x, y, p, _ = self.r.unpack(state)
        rows = self.flat@(np.outer(x, x)+np.outer(y, y)).ravel()
        l, k = self.cols
        rho = 2*rows[:l]
        moment = 2*rows[k:]+(self.cross@p)@rho
        return rho, -rows[l:k], moment

    def fields(self, moment, left, right):
        m = self.loop
        return (m.a*(m.k.T@left+moment/self.unit),
                m.a*(m.k.T@right-moment/self.unit))

    def steady_fields(self, moment):
        """First plane mixes at the face, second plane preserves every orbit mean."""
        return (self.static*(moment/self.unit),
                -self.susceptibility@(self.history+moment/self.unit))

    def operators(self, p, rho, j, shift):
        """Matter operator and Maxwell drive, at fixed field and constrained shift."""
        r = self.r
        vertex = np.einsum("j,jkl->kl", shift, self.cross)
        v = r.a.lam*rho/r.gauss+vertex@p
        weights = np.concatenate((v, p, shift))
        h = r.base+(weights@self.flat).reshape(r.base.shape)
        return h, r.a.lam*(j-vertex.T@rho/2)

    def rate(self, state, sources, shift, level=0.):
        r = self.r
        x, y, p, v = r.unpack(state)
        h, drive = self.operators(p, *sources[:2], shift)
        return np.concatenate((h@y-level*y, level*x-h@x, v, drive-r.omega2*p))

    def bare(self, state):
        x, y, p, v = self.r.unpack(state)
        rho, j, _ = self.sources(state)
        r = self.r
        return (2*(x@r.base@x+y@r.base@y-p@j)+.5*r.a.lam*(rho@(rho/r.gauss))
                +(p@(r.omega2*p)+v@v)/r.a.lam)

    def solve(self):
        """Choose the same bare eigenbranch each iteration. No measured current is imposed."""
        r = self.r
        c = r.a.seed.copy()
        p = np.zeros(r.a.field_order)
        for iteration in range(1, 41):
            state = np.r_[c, 0*c, p, 0*p]
            rho, j, moment = self.sources(state)
            first, second = self.steady_fields(moment)
            shift = (first-second)/self.unit
            h, drive = self.operators(p, rho, j, shift)
            values, vectors = eigh(h)
            i = np.argmin(abs(values-r.a.energy))
            trial = vectors[:, i]*np.sign(vectors[0, i])
            new_p = drive/r.omega2
            if max(np.linalg.norm(trial-c), np.linalg.norm(new_p-p)) < 2.e-13:
                defect = self.rate(state, (rho, j, moment), shift, values[i])
                require(max(abs(defect)) < 1.e-10, "joint relative equilibrium")
                return state, values[i], iteration
            c, p = trial, new_p
        raise ValueError("charged branch iteration did not settle")

    def report(self, state):
        r, m = self.r, self.loop
        x, y, p, v = r.unpack(state)
        rho, j, angular = self.sources(state)
        first, second = self.steady_fields(angular)
        return dict(signal=m.read@(first+second)/m.scale,
                    one_plane=m.read@first/m.scale,
                    second_plane=m.read@second/m.scale,
                    moment=angular[0], contrast=x@x+y@y-2*(x@r.mass@x+y@r.mass@y),
                    longitudinal=.5*r.a.lam*(rho@(rho/r.gauss)),
                    transverse=(p@(r.omega2*p)+v@v)/r.a.lam, bare=self.bare(state))

    def initial(self, kind):
        """Actual full sky polynomials at t=0, including the transparent plane."""
        m = self.loop
        if kind == "bare":
            c = self.r.a.seed
            state = np.zeros(self.size)
            state[:len(c)] = c
            return state, self.start, -self.start, 0.
        if kind == "neutral":
            return self.r.initial(-1.), self.start, -self.start, 0.
        state, _, _ = self.solve()
        first, second = self.steady_fields(self.sources(state)[2])
        left = self.u*self.speed-m.k@first
        right = -self.start-(~self.mean)*(m.k@second)
        if kind == "push":
            # Nearest higher radial positive branch used by the earlier directional test.
            source = self.sources(state)
            h, _ = self.operators(self.r.unpack(state)[2], *source[:2], (first-second)/self.unit)
            energy, rows = eigh(h)
            index = np.argmax(abs(state[:self.r.size]@rows))
            j = np.argmax(abs(rows[1])*(energy > energy[index]+.5))
            x = state[:self.r.size]
            require(1.95 < energy[j]-energy[index] < 2.05, "adjacent radial branch")
            x[:] = np.sqrt(1-1/1024)*x+np.sign(x@self.r.mass@rows[:, j])*rows[:, j]/32
        elif kind == "reverse":
            # Least-cost change on the first plane for the *total* instantaneous reading.
            dual = m.k@(m.a*m.read/(1+m.a/3))
            gain = m.read@(m.a*(m.k.T@m.bulk@dual))
            left -= 2*(m.read@(first+second))/gain*dual
        else:
            require(kind == "steady", "preparation")
        return state, left, right, self.speed


def saddle(pair):
    """A normalized imaginary admixture from below, at fixed field, rays and speed."""
    r, m = pair.r, pair.loop
    state, level, _ = pair.solve()
    x, _, p, _ = r.unpack(state)
    rho, j, angular = pair.sources(state)
    first, second = pair.steady_fields(angular)
    h, _ = pair.operators(p, rho, j, (first-second)/pair.unit)
    levels, vec = eigh(h)
    index = np.flatnonzero(levels < 0)[-1]
    trial = state.copy()
    trial[:len(x)] = vec[:, index]
    dr, _, da = (v-w for v, w in zip(pair.sources(trial), (rho, j, angular)))
    # H(t)-H(0) at t = squared admixture, all matrices real.
    quadratic = .5*r.a.lam*dr@(dr/r.gauss)+(da*m.a)@da/pair.unit**2
    return 2*(levels[index]-level), quadratic, vec[:, index]
