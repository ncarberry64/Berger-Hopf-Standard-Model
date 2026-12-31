"""Linear angular response about the loaded, two-sided stationary contact."""
import numpy as np
from scipy.optimize import root
from scipy.special import roots_legendre

from . import encapsulation_contact as ec
from .gap_metric import require


def coefficients(a, b, number):
    """Include degree one in the lapse constraint."""
    t = 4*(number+1)
    angle = np.arange(t)*2*np.pi/t
    p = []
    for s in angle:
        z = a*np.cos(s)+b*np.sin(s)
        p.append(np.concatenate((np.sqrt(2)*z[..., None], ec.profiles(z, number)), axis=-1))
    return np.fft.fft(np.stack(p), axis=0)/t


def sky_rate(flux, x, y, outer, high=False):
    if outer:
        f, b, a = flux.derivatives(-y, -x, high)
        a, b = -a, -b
    else:
        f, a, b = flux.derivatives(x, y, high)
    return 4*f+x*a+y*b, a


def shell(order):
    """Split both latitude and sky at the face of the unknown label interval."""
    s, w = roots_legendre(order)
    r = (s+1)/2
    # Squaring r resolves the disappearing interval at the central contact.
    lat = .5+.5*r**2
    k = 2*order
    angle = np.arange(k)*2*np.pi/k
    for y, wy in zip(lat, r*w/2, strict=True):
        x0 = np.sqrt(.5/y)
        for high in (False, True):
            low, span = (x0, 1-x0) if high else (0., x0)
            u = np.r_[-(low+span*r), low+span*r][:, None]
            v = np.sqrt(1-u*u)*np.cos(angle)
            mu = np.sqrt(1-u*u)*np.sin(angle)
            weight = np.tile(w, 2)[:, None]*wy*span/(4*k)
            yield y, u, v, mu, weight, high


def volume(flux, number, order):
    """Free particular solution integrated over each half with its own sky."""
    coeff = {k: np.zeros((number+1, number+1)) for k in range(-2*number-1, 2*number+2, 2)}
    for y, u, v, mu, w, high in shell(order):
        for outer in (False, True):
            a, x, z = (1-y, v, u) if outer else (y, u, v)
            c, b = np.sqrt(a), np.sqrt(1-a)
            Z, J = sky_rate(flux, c*x, b*z, outer, high)
            basis = ec.profiles(c, number)
            field = np.r_[np.sqrt(2)*c, basis]
            star = coefficients(c, b*mu+1j*x, number)
            for k, m in coeff.items():
                val = np.einsum("ij,ijl->l", w*(k*Z-J), star[k].real)
                m += np.outer(field, val)
    return coeff


class Returns:
    def __init__(self, model, number, order, body):
        mu, u, v, weight = ec.directions(order)
        x, y = u/np.sqrt(2), v/np.sqrt(2)
        self.bulk = volume(model.flux, number, body)
        self.h0 = np.r_[1., ec.profiles(np.sqrt(.5), number)]
        self.sides = []
        for sign, (t, phase, _) in zip((-1, 1), ec.flight(.5, mu, u, v)[1:], strict=True):
            Z, J = sky_rate(model.flux, x, y, sign == 1)
            self.sides.append((sign, t, phase.conj(), Z, J))
        self.mu, self.w = mu, weight
        field = coefficients(np.sqrt(.5), -mu/np.sqrt(2)+1j*u, number)
        self.fourier = {k: field[k] for k in self.bulk}

    def evaluate(self, z):
        """First row gives pressure, remaining rows give bulk density projections."""
        require(z.real > 0, "retarded solution")
        dim = len(self.h0)+1
        mat = np.zeros((dim, dim), complex)
        mat[1:, 1:] = sum(b/(1j*z-k) for k, b in self.bulk.items())
        pos = sum(f/(z+1j*k) for k, f in self.fourier.items())
        neg = sum(f.conj()/(z+1j*k) for k, f in self.fourier.items())
        mu = self.mu
        for sign, t, phase, Z, J in self.sides:
            own, other = (pos, neg) if sign == 1 else (neg, pos)
            r = np.exp(-z*t)*phase
            src = z*Z+1j*J
            jump = np.concatenate(((2*sign*mu)[..., None], other-own), axis=-1)
            extra = (src/(1-r))[..., None]*jump
            mat[0] += np.einsum("ij,ijk->k", self.w*sign*mu**2*(1+r), extra)
            mat[0, 1:] += np.einsum("ij,ijk->k", self.w*sign*mu**2,
                                     src[..., None]*(own+other)-2*Z[..., None]*self.h0)
            moment = other-r[..., None]*own
            mat[1:] += np.einsum("ij,ijk,ijl->kl", self.w*mu, moment, extra)
        return mat


class Bend:
    """Piecewise scale perturbation, continuous lapse and first harmonic of the charged pair."""

    def __init__(self, model, number, spin=14, photon=36):
        self.model = model
        a = model.a
        y, s, w = a.y, model.center, model.w
        scale = model.scale
        sign = np.sign(.5-y)
        ds = -sign*model.s.deriv()(np.maximum(y, 1-y))
        state = (model.fields, ((scale-1)/model.gamma,), None, None, model.c)
        mode = self.mode = ec.sm.Spectrum(a, state, 1, spin, photon)
        self.number = n = number+1
        self.i = np.r_[0, np.arange(n+1, 2*n+1)]
        # Columns: q, scale degrees 1,3,..., lapse degrees 1,3,...
        f, df = ec.sm.radial(y, 1, 0, n)
        face = ec.sm.radial(np.array([.5]), 1, 0, n)[0][0]
        self.wall = np.r_[0., face]
        # A conformal coordinate displacement of degree one is an exact check on the constraint.
        # Its scale response includes the translation of the background kink.
        lift = -scale+2*(1-y)*ds
        self.projection = a.w@(f[:, 0]**2*lift)
        lift -= self.projection
        self.wall[0] = -s-self.projection
        u = np.column_stack((lift*f[:, 0], f))
        d_lift = -3*ds+2*(1-y)*model.s.deriv(2)(np.maximum(y, 1-y))
        du = np.column_stack((lift*df[:, 0]+d_lift*f[:, 0], df))

        def dot(x, v, z):
            return x.T@((a.w*v)[:, None]*z)

        grad = 4*y*(1-y)
        mass = dot(u, 1., u)
        stiff = 6*dot(du, grad, du)+dot(u, 6/y+6-12*model.ell*scale**2, u)
        mixed = -2*dot(du, grad*scale, df)-2*dot(u, scale/y, f)+4*dot(u, grad*ds, df)
        self.constant = np.zeros((2*n+1, 2*n+1))
        self.inertia = np.zeros_like(self.constant)
        self.inertia[:n+1, :n+1] = -6*mass
        self.inertia[0, 0] += w
        self.constant[:n+1, :n+1] = -stiff+6*w/s**2*np.outer(self.wall, self.wall)
        self.constant[n+1:, :n+1] = mixed.T
        self.constant[:n+1, n+1:] = mixed
        # The ray pressure gradient jump is 2 w. It cancels the first bend's curvature.
        self.sampling = 2*(model.flux.slopes[0]-model.flux.slopes[1])
        self.constant[0, 0] += w*(-2+3*model.s.deriv(2)(.5)/s)+self.sampling
        h, g, b, d = [np.array(x).T for x in zip(*(ec.vertices(mode, state, row) for row in f.T))]
        j, k = len(mode.D), len(mode.omega)
        self.V = np.zeros((j+2*k, 2*n+1))
        self.V[:j, :n+1] = np.column_stack((ec.vertices(mode, state, u[:, 0])[1], g))
        self.V[:, n+1:] = np.vstack((h, b, d))
        self.A = mode.matrix()
        self.source = self.V.copy()
        self.source[:j] *= mode.sign[:, None]
        self.source[j:] = a.lam*np.roll(self.V[j:], k, axis=0)

    def pencil(self, z, rays):
        m = self.constant+z*z*self.inertia
        m[np.ix_(self.i, self.i)] += rays.evaluate(z)
        x = np.linalg.solve(1j*z*np.eye(len(self.A))-self.A, self.source)
        m += self.model.gamma*self.V.T@x
        return m, x

    def direction(self, z, rays):
        m, x = self.pencil(z, rays)
        # Fix the degree-one scale, keeping its lapse constraint.
        ix = np.arange(2, len(m))
        v = np.r_[1., 0., np.linalg.solve(m[np.ix_(ix, ix)], -m[ix, 0])]
        return m@v, v, x@v, m

    def solve(self, seed, rays):
        def fun(v):
            z = np.exp(v[0])+1j*v[1]
            d = self.direction(z, rays)[0][0]
            return d.real, d.imag
        fit = root(fun, [np.log(seed.real), seed.imag], tol=1.e-10)
        require(max(abs(fit.fun)) < 1.e-8, "moving contact root")
        return np.exp(fit.x[0])+1j*fit.x[1]


def measure_bend(model, seed, n, spin, photon, order, body):
    system = Bend(model, n, spin, photon)
    rays = Returns(model, n, order, body)
    z = system.solve(seed, rays)
    defect, v, x, m = system.direction(z, rays)
    j = len(system.mode.D)
    gauge = np.r_[1., system.projection, np.zeros(n), 1+z*z, np.zeros(n)]
    circumference = 1+system.wall@v[:n+2]/model.center
    # A time tilt changes the charge density measured on the slice by -J^phi d_phi xi^t.
    a = model.a
    def poly(field):
        return np.polynomial.Legendre.fit(a.y, model.fields[field], a.n+2*a.order+2, domain=[0., 1.])
    gradient, current = poly("charge").deriv()(.5), poly("current1")(.5)
    response = np.linalg.solve(1j*z*np.eye(len(system.A))-system.A, system.source)
    charge = system.mode.R@response[:j]
    face = ec.sm.radial(np.array([.5]), 1, 0, len(charge))[0][0]
    shift = face@charge/gradient
    relative = shift.copy()
    relative[0] -= 1.
    relative[1] += 1j*z*current/(gradient*system.projection)
    err = dict(coordinate_separation=abs(relative@gauge), equation=max(abs(defect)), omitted=abs(defect[1]),
               charged=max(abs(1j*z*x-system.A@x-system.source@v)),
               coordinate=max(abs(m@gauge)), reciprocal=np.max(abs(m-m.T)))
    require(max(err.values()) < 1.e-7 and abs(circumference) > .1, "resolved angular response")
    return dict(orders=[n, spin, photon, order, body], growth=z.real, phase_rate=z.imag,
                doubling=np.log(2.)/z.real, circumference=ec.pair(circumference),
                charge_zero=ec.pair(shift@v), separation=ec.pair(relative@v),
                charge_gradient=gradient, current_at_contact=current,
                charge_norm=np.linalg.norm(system.mode.R@x[:j]), scale=list(map(ec.pair, v[1:n+2])),
                lapse=list(map(ec.pair, v[n+2:])), residuals=err)


def audit(models, stationary):
    # Follow the two local branches found for the intermediate load.
    model, = [m for m in models if m.load == 4.]
    row, = [r for r in stationary["cases"] if r["load"] == model.load]
    cases = []
    for k in row["positive"]:
        model.flux.low = model.flux.family[k-1]
        scan = []
        init = .15+.7j
        for params in [(2, 15, 38, 36, 18), (4, 15, 38, 40, 19),
                       (4, 19, 45, 52, 22), (6, 19, 45, 52, 22)]:
            item = measure_bend(model, init, *params)
            scan.append(item)
            init = complex(item["growth"], item["phase_rate"])
        cases.append(dict(power=k, scan=scan, quadrature_shift=abs(scan[1]["growth"]-scan[2]["growth"]),
                          profile_shift=abs(scan[3]["growth"]-scan[2]["growth"])))
    return dict(load=model.load, cases=cases, order_names=["higher scalar profiles", "spin", "Maxwell",
                                                         "surface", "body"],
                normal_sampling=2*model.w, curvature=-2*model.w,
                normalization="unit bend in the zero spatial dipole frame",
                all_roots_searched=False, full_instability_proved=False)
