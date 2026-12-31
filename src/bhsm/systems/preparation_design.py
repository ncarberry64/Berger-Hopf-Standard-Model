"""Constrained angular preparation in the same optical chart as the charged pair."""
import numpy as np
from scipy.optimize import brentq

from .gap_metric import require
from .opposing_pair import Pair
from .preparation_skin import Skin


class Layer(Pair):
    """The layer contributes its angular momentum to the same shift it experiences."""
    def __init__(self, electron, loop, order=10, mass=1/48, *, winding=5):
        super().__init__(electron, loop, order, saved=False, winding=winding)
        self.skin = Skin(loop)
        self.mass = mass
        self.inventory = -winding/loop.scale
        self.e0 = np.eye(self.degree+1)[0]
        c = self.skin.c
        inverse = np.diag(1/loop.a+1/3)+mass*c.T@c
        inverse -= mass**2*np.outer(c[0], c[0])/(mass+1/6)
        self.l1 = np.linalg.inv(inverse)
        self.cov = 2*np.diag(loop.a)-self.l1-self.susceptibility
        self.root = np.linalg.cholesky(self.cov)

    def steady_fields(self, moment):
        b = moment/self.unit
        first = self.skin.steady(b, self.mass, self.inventory)[0]
        return first, -self.susceptibility@(self.history+b)

    def shifted(self, angular, left, right, velocity):
        a, b = super().fields(angular, left, right)
        return a+self.loop.a*(self.mass*(self.skin.c.T@velocity)), b

    def prepared(self, state, multiplier=None):
        """Minimum-cost sky and material rates for a specified two-plane difference."""
        m, c = self.loop, self.skin.c
        b = self.sources(state)[2]/self.unit
        first, velocity, speed = self.skin.steady(b, self.mass, self.inventory)
        second = -self.susceptibility@(self.history+b)
        if multiplier is not None:
            z = self.l1@multiplier
            ds = -self.mass*c[0]@z/(self.mass+1/6)
            speed += ds
            velocity += c@z+ds*self.e0
            first -= z
            second += self.susceptibility@multiplier
        left = self.u*speed-m.k@first
        right = -self.start-(~self.mean)*(m.k@second)
        return state, left, right, velocity

    def initial(self, kind):
        if kind == "steady":
            return self.prepared(self.solve()[0])
        require(kind == "neutral", "initial preparation")
        return self.r.initial(-1.), self.start, -self.start, 0*self.e0

    def budget(self, preparation):
        state, left, right, v = preparation
        m = self.loop
        a, b = self.shifted(self.sources(state)[2], m.bulk@left, m.bulk@right, v)
        return self.bare(state)+.5*(left@m.bulk@left+right@m.bulk@right
                                    +self.mass*(v@v)+(a*a+b*b)@(1/m.a))

    def curvature(self, preparation):
        """Second time derivative of the circulating share at a real launch."""
        state, left, right, v = preparation
        target = self.solve()[0][:self.r.size]
        m = self.loop
        source = self.sources(state)
        a, b = self.shifted(source[2], m.bulk@left, m.bulk@right, v)
        x, y, p, _ = self.r.unpack(state)
        require(np.linalg.norm(y) == 0, "real launch")
        h = self.operators(p, *source[:2], (a-b)/self.unit)[0]
        return 2*((target@h@x)**2-(target@x)*(target@h@h@x))

    def design(self):
        """Maximum initial curvature over angular data with no extra work."""
        original = self.initial("neutral")
        x = original[0]
        center = self.prepared(x)
        radius = np.sqrt(2*(self.budget(original)-self.budget(center)))
        _, _, p, _ = self.r.unpack(x)
        source = self.sources(x)
        a, b = self.steady_fields(source[2])
        h = self.operators(p, *source[:2], (a-b)/self.unit)[0]
        c, target = x[:self.r.size], self.solve()[0][:self.r.size]
        # Initial transverse potential and scalar source vanish.
        require(np.linalg.norm(source[0])+np.linalg.norm(p) < 1.e-10, "overlap release")
        ops = np.einsum("jk,jab->kab", self.root/self.unit, self.spin)
        r, t = ops@c, ops@target
        alpha, beta, v = target@c, target@h@c, r@target
        linear = 4*beta*v-2*alpha*(r@h@target+t@h@c)
        square = 2*np.outer(v, v)-alpha*(r@t.T+t@r.T)
        point, dual = maximize(linear, square, radius)
        direction = np.linalg.solve(self.root.T, point)
        best = self.prepared(x, direction)
        require(abs(self.budget(original)-self.budget(best)) < 1.e-10, "equal launch cost")
        optimum = self.curvature(center)+dual
        require(abs(self.curvature(best)-optimum) < 1.e-10, "matching dual value")
        return best, dict(initial=float(self.curvature(original)), optimum=float(optimum),
                          available=float(radius**2/2), center=float(self.curvature(center)))


def maximize(linear, square, radius):
    """Upper bound by completing the square, with the matching maximizer."""
    value, basis = np.linalg.eigh(square)
    y = basis.T@linear/2
    low = max(0., value[-1])+1.e-15
    def residual(z):
        return np.linalg.norm(y/(z-value))-radius
    require(residual(low) > 0 and residual(1.) < 0, "regular boundary optimum")
    mu = brentq(residual, low, 1., xtol=1.e-19)
    vec = y/(mu-value)
    return basis@vec, mu*radius**2+y@vec
