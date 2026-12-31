"""Stationary charged pair, scale junction and reflected streams on a common optical sphere."""
import numpy as np
from numpy.polynomial import Chebyshev as Poly
from scipy.special import roots_legendre

from .circulation_moving import Linked, basis
from .circulation_stress import tensor
from .gap_metric import require


def split_grid(electron, winding, order):
    """Split the mass and stress integrals at the kink in spatial scale."""
    a = Linked(electron, winding, order=order, grid=6*order+56)
    x, w = roots_legendre(len(a.y)//2)
    y = a.y = np.r_[(1+x)/4, (3+x)/4]
    a.w = np.tile(w, 2)/4
    n = a.n
    u, du = basis(y, n, 0, order+1)
    d, dd = basis(y, n+1, 1, order)
    a.u = y[:, None]**(n/2)*u
    a.du = y[:, None]**(n/2)*du+(n/(2*y))[:, None]*a.u
    a.d = (y**(n+1)*(1-y))[:, None]**.5*d
    a.dd = (y**(n+1)*(1-y))[:, None]**.5*dd+(
        (n+1)/(2*y)-.5/(1-y))[:, None]*a.d
    a.v, a.dv = basis(y, 0, 0, a.field_order)
    a.p, a.dp = basis(y, 1, 0, a.field_order)
    return a


def laplace(s, y):
    return 4*y*(1-y)*s.deriv(2)(y)+4*(1-2*y)*s.deriv()(y)


def trace(source, strength, order):
    """Regular axis at y=1, mean S=1, and [S_x]=-w/(2S) at y=1/2."""
    dom = [.5, 1.]
    y = .75+.25*np.cos(np.arange(order)*np.pi/order)
    polys = [Poly.basis(i, domain=dom) for i in range(order+1)]
    values = np.array([p(y) for p in polys]).T
    lap = np.array([laplace(p, y) for p in polys]).T
    mean = [2*(p.integ()(1.)-p.integ()(.5)) for p in polys]
    face = np.array([p(.5) for p in polys])
    slope = np.array([p.deriv()(.5) for p in polys])
    c = np.zeros(order+1)
    c[0], ell = 1., 1.5
    rhs = source(y)
    for _ in range(12):
        s, f = values@c, face@c
        defect = np.r_[6*(s-lap@c)-4*ell*s**3-rhs, mean@c-1, slope@c+strength/(4*f)]
        if max(abs(defect)) < 1.e-12:
            break
        matrix = np.vstack(((6-12*ell*s*s)[:, None]*values-6*lap, mean,
                            slope-strength*face/(4*f*f)))
        step = np.linalg.solve(np.column_stack((matrix, np.r_[-4*s**3, 0., 0.])), defect)
        c -= step[:-1]
        ell -= step[-1]
    require(max(abs(defect)) < 1.e-10 and min(s) > 0, "regular positive geometry with junction")
    return Poly(c, domain=dom), ell


class Static:
    def __init__(self, electron, circulation, load, order=16, degree=20):
        require(load > 0, "positive effective optical load")
        self.load = load
        self.w = 1.5/load
        a = self.a = split_grid(electron, circulation["results"]["moving"]["first_above_95"], order)
        self.gamma = a.lam/3
        self.half = h = a.y > .5
        rhs = Poly([0.], domain=[.5, 1.])
        for _ in range(4):
            s, ell = trace(rhs, self.w, degree)
            value = s(np.maximum(a.y, 1-a.y))
            c, energy, _ = a.solve(value)
            f = tensor(a, c, energy)
            rhs = Poly.fit(a.y[h], self.gamma*a.mu*f["scalar"][h], degree, domain=[.5, 1.])
        self.s, self.ell, self.c, self.eigen, self.fields = s, ell, c, energy, f
        self.scale = value
        self.center = s(.5)
        self.tau = self.w/self.center**3
        self.y = y = a.y[h]
        self.trace_error = max(abs(6*(s(y)-laplace(s, y))-4*ell*s(y)**3
                                   -self.gamma*a.mu*f["scalar"][h]))
        self.strain_error = abs(2*s.deriv()(.5)+self.w/(2*self.center))
        self.norm_error = abs(a.w@value-1.)
        self.angular_error = abs(a.w@(np.sqrt(a.y)*f["flow1"])-a.n)
        self.residual = max(abs(a.matter(*a.fields(c)[:2], value)@c-energy*c))
        self.target = self.stress(y)
        self.flux = Population(self, degree)
        self.charge = a.contrast(c)

    def stress(self, y):
        """Required bulk ray stress, multiplied by gamma, on the inner half."""
        s = self.s(y)
        d = self.s.deriv()(y)
        lap = laplace(self.s, y)
        grad = 4*y*(1-y)*d*d
        common = -s*s+2*s*lap-grad+self.ell*s**4
        total = dict(energy=3*s*s-2*s*lap+grad-self.ell*s**4,
                     pressure=common-2*s*(lap-2*(1-2*y)*d)+4*grad,
                     p11=common-4*s*(1-y)*d, p22=common+4*s*y*d)
        return {k: total.get(k, 0.)-self.gamma*self.fields[k][self.half]
                for k in ("energy", "pressure", "p11", "p22", "flow1", "flow2", "p12")}


def continuation(e, r, d, j, o, power):
    """Match both face moments, intensity and slope before testing any dynamics."""
    t = Poly([.5, .5], domain=[0., .5])
    k = np.array([0, power, power+1, power+2])
    even = np.linalg.solve([1/(2*k+1), 1/(2*k+3), np.ones(4), 2*k],
                           [3*r+d, r+d, e(.5), e.deriv()(.5)])
    b = np.arange(3)
    odd = np.linalg.solve([1/(2*b+3), np.ones(3), 2*b], [j, o(.5), o.deriv()(.5)])
    return sum(c*t**int(i) for c, i in zip(even, k)), sum(c*t**int(i) for c, i in zip(odd, b))


class Population:
    """Complete the stationary pressure separately on the two reflected sides."""
    def __init__(self, model, degree):
        y, f = model.y, model.target
        p = f["pressure"]
        self.normal = Poly.fit(y, p, degree, domain=[.5, 1.])(.5)
        self.even, self.odd = [], []
        self.slopes = []
        for i, x in enumerate((y, 1-y)):
            dom = [.5, 1.] if i == 0 else [0., .5]
            t = Poly([sum(dom)/2, .25], domain=dom)
            suffix = str(i+1)
            slope = Poly.fit(x, (f["p"+suffix*2]-p)/(2*x), degree, domain=dom)
            d = 2*t*slope
            r = slope.integ(lbnd=.5)+.5*self.normal
            j = Poly.fit(x, f["flow"+suffix]/np.sqrt(x), degree, domain=dom)
            e, o = 3*r+4*d+2*t*d.deriv(), 3*j+2*t*j.deriv()
            self.slopes.append(d(.5))
            self.even.append(e)
            self.odd.append(o)
            if i == 0:
                self.family = [continuation(e, r(.5), d(.5), j(.5), o, k) for k in (1, 2, 3, 4)]
                self.low = self.family[2]
        h = Poly.fit(x, f["p12"]/np.sqrt(y*x), degree, domain=dom)
        b = 5*h+2*t*h.deriv()
        self.cross = 3*b+2*t*b.deriv()

    def values(self, x, y):
        u, v = x*x, y*y
        lo, hi = np.minimum(u, .5), np.maximum(u, .5)
        def first(a, b):
            return np.where(u < .5, a(lo), b(hi))
        e, o = self.low
        return (first(e, self.even[0])+self.even[1](v)+x*first(o, self.odd[0])
                +y*self.odd[1](v)+x*y*self.cross(v))

    def derivatives(self, x, y, high=False):
        """Derivatives on paths hitting the central surface, where X² and Y² are at most 1/2."""
        e, o = (self.even[0], self.odd[0]) if high else self.low
        f, p = self.even[1], self.odd[1]
        h = self.cross
        u, v = x*x, y*y
        left = 2*x*e.deriv()(u)+o(u)+2*u*o.deriv()(u)+y*h(v)
        right = 2*y*f.deriv()(v)+p(v)+2*v*p.deriv()(v)+x*(h(v)+2*v*h.deriv()(v))
        return e(u)+f(v)+x*o(u)+y*p(v)+x*y*h(v), left, right

    def integrate(self, lat, order=34):
        """Push the polynomial intensities back to stress by independent angular integration."""
        s, weights = roots_legendre(order)
        t = (s+1)/2
        avg = weights/2
        y = lat[:, None]
        b = 1-y
        m = np.sqrt(.5/y)
        total = np.zeros((len(lat), 7))
        # Condition on the first velocity component for e1 and o1.
        for start, span, e, o in [(0., m, *self.low), (m, 1-m, self.even[0], self.odd[0])]:
            v = start+span*t
            val = span*e(y*v*v)
            rows = [val, .5*(1-v*v)*val, v*v*val, .5*(1-v*v)*val, span*np.sqrt(y)*v*v*o(y*v*v)]
            total[:, :5] += np.stack([r@avg for r in rows], axis=-1)
        val = self.even[1](b*t*t)
        cross = .5*np.sqrt(y*b)*t*t*(1-t*t)*self.cross(b*t*t)
        rows = [val, .5*(1-t*t)*val, .5*(1-t*t)*val, t*t*val, np.zeros_like(val),
                np.sqrt(b)*t*t*self.odd[1](b*t*t), cross]
        total += np.stack([r@avg for r in rows], axis=-1)
        return total

    def lower_bound(self, bins=256):
        """Bound over the full rectangle |X|<=1, |Y|<=1/sqrt(2)."""
        def limits(p, low, high):
            mid = (low+high)/2
            delta = .5*(high-low)*np.sum(abs(p.deriv().coef))
            return p(mid)-delta, abs(p(mid))+delta
        t = np.linspace(0., np.sqrt(.5), bins+1)
        b, v = t[:-1]**2, t[1:]**2
        second = limits(self.even[1], b, v)[0]-t[1:]*limits(self.odd[1], b, v)[1]
        mixed = t[1:]*limits(self.cross, b, v)[1]
        result = []
        for e, o in (self.low, (self.even[0], self.odd[0])):
            x = np.linspace(*np.sqrt(e.domain), bins+1)
            l, r = x[:-1]**2, x[1:]**2
            first = limits(e, l, r)[0]-x[1:]*limits(o, l, r)[1]
            result.append(np.min(first[:, None]+second-x[1:, None]*mixed))
        return min(result)


def measure(model):
    f = model.flux
    target = np.stack(list(model.target.values()), axis=1)
    checks = []
    for k, candidate in enumerate(f.family, 1):
        f.low = candidate
        checks.append(dict(power=k, lower_bound=f.lower_bound(), at_zero=f.values(0., 0.),
                           stress_error=np.max(abs(f.integrate(model.y)-target))))
    return checks


def report(m):
    f, a = m.flux, m.a
    rows = measure(m)
    balance = dict(trace=m.trace_error, scale_jump=m.strain_error, norm=m.norm_error,
                   rotation=m.angular_error, dirac=m.residual, stress=max(x["stress_error"] for x in rows),
                   angular_jump=abs(f.slopes[0]-f.slopes[1]-m.w))
    require(max(balance.values()) < 1.e-8, "stationary stress, charge and junction")
    valid = [row["power"] for row in rows if row["lower_bound"] > 0]
    # Keep the reconstructed solution for reuse at the same resolution.
    parameters = dict(spin_order=a.order, quadrature=len(a.y), charge_coefficients=m.c,
                      half_scale=m.s.coef, first_even=f.even[0].coef, second_even=f.even[1].coef,
                      first_odd=f.odd[0].coef, second_odd=f.odd[1].coef, shear=f.cross.coef)
    for pair, row in zip(f.family, rows, strict=True):
        row.update(low_even=pair[0].coef, low_odd=pair[1].coef)
    return dict(load=m.load, w=m.w, tension=m.tau, gamma=m.gamma, ell=m.ell, center=m.center,
                axis=m.s(1.), derivative_jump=2*m.s.deriv()(.5), normal=f.normal,
                tangential=f.normal+np.array(f.slopes), contrast=m.charge, eigenvalue=m.eigen,
                populations=rows, positive=valid, coefficients=parameters, residuals=balance)


def audit(electron, circulation, prior, checkpoint):
    require(checkpoint["turns"] == 1432 and not checkpoint["encapsulation_proved"],
            "start from the saved contact comparison")
    loads = [row["intensity_per_tension"] for row in prior["results"]["tube"]["isotropic_growth"]]
    require(loads == [1., 4., 16.], "same effective loads")
    results, models = [], []
    for load in loads:
        first = report(Static(electron, circulation, load, 16, 20))
        refined = Static(electron, circulation, load, 22, 24)
        row = report(refined)
        row["refinement"] = {key: abs(row[key]-first[key]) for key in
                             ("ell", "axis", "center", "contrast", "normal", "eigenvalue")}
        require(max(row["refinement"].values()) < 1.e-8 and first["positive"] == row["positive"],
                "stationary refinement")
        if row["positive"]:
            models.append(refined)
        else:
            require(row["normal"] < 0, "distinguish an impossible pressure from a failed ansatz")
        results.append(row)
    return dict(cases=results, orders=[[16, 20], [22, 24]], passing_allowed=False,
                assumptions=["conformal static optical sphere, unit mean scale",
                             "earlier gravitational coupling and degree-five charged pair",
                             "effective loads retained, tension and cosmological coefficient inferred",
                             "perfect reflection with two independent populations",
                             "gamma-weighted optical pressures and intensity, numerical bounds"],
                physical_parameters_selected=False, natural_preparation_proved=False), models
