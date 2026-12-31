"""First angular distortion with a responding optical parent and a reflecting contact."""
from math import sqrt

import numpy as np
from scipy.optimize import root
from scipy.special import eval_jacobi

from . import selection_modes as sm
from .circulation_moving import Linked
from .circulation_streams import response
from .forward_tube import flight
from .gap_metric import require
from .selection_joint import vertices
from .selection_rays import intensity


def profiles(z, number):
    """Normalized first-angle scalar harmonics of degrees 3, 5, ... on S3."""
    y = 2*abs(z)**2-1
    return np.stack([sqrt(2*j+2)*z*eval_jacobi(j, 0, 1, y)
                     for j in range(1, number+1)], axis=-1)


def spectrum(a, b, number):
    """Exact finite Fourier interpolation along z1(t) = a cos(t) + b sin(t)."""
    n = 4*(number+1)
    angle = np.arange(n)*(2*np.pi/n)
    cols = np.stack([profiles(a*np.cos(t)+b*np.sin(t), number) for t in angle])
    return np.fft.fft(cols, axis=0)/n


def ray_data(flux, gamma, x, y):
    if flux is None:
        return 6.+np.zeros_like(x), np.zeros_like(x)
    f, dx, dy = intensity(flux, 1.5/gamma, x, y)
    return gamma*(4*f+x*dx+y*dy), gamma*dx


def passing(flux, gamma, number, order):
    """Susceptibility before reflection. Include rays that never hit the tube."""
    nodes, w = np.polynomial.legendre.leggauss(order)
    p, q = np.meshgrid(nodes, nodes, indexing="ij")
    drive, slope = ray_data(flux, gamma, (p+q)/2, (p-q)/2)
    a, b = np.sqrt((1+p)*(1+q))/2, np.sqrt((1-p)*(1-q))/2
    coefficients = spectrum(a+b, 1j*(a-b), number)
    weights = np.outer(w, w)/4
    result = {}
    for k in range(-2*number-1, 2*number+2, 2):
        field = coefficients[k]
        require(np.max(abs(field.imag)) < 1.e-12, "real radial convention")
        arr = field.real.reshape(-1, number)
        result[k] = arr.T@((weights*(k*drive-slope)).reshape(-1, 1)*arr)
    return result


def directions(order):
    # Resolve small first-angle advances using a polar axis along the first velocity.
    t, w = np.polynomial.legendre.leggauss(order)
    h = (t+1)/2
    u = np.r_[-h**3, h**3][:, None]
    angle = np.pi*t/2
    d = np.sqrt(1-u*u)
    weight = np.tile(3*h*h*w, 2)[:, None]*w/16
    return d*np.cos(angle), u, d*np.sin(angle), weight


class Contact:
    """Delay kernel on both sides of the central tube. Time dependence exp(z*t)."""

    def __init__(self, flux, gamma, number, order):
        mu, u, v, w = directions(order)
        c = sqrt(.5)
        _, inner, outer = flight(.5, mu, u, v)
        self.legs = [(t, p.conj()) for t, p, _ in (inner, outer)]
        self.weight = 2*w*mu**3
        self.drive, self.slope = ray_data(flux, gamma, c*u, c*v)
        self.passing = passing(flux, gamma, number, max(24, 18+2*number))
        # Time and tangent reversal relates the two outgoing profiles.
        field = spectrum(c, -c*mu+1j*u, number)
        self.diff = {k: (-1j*field[k].imag)/mu[..., None] for k in self.passing}
        self.number = number

    def evaluate(self, z):
        require(z.real > 0, "causal growing mode")
        delay = 0.
        for t, phase in self.legs:
            r = np.exp(-z*t)*phase
            delay = delay+(1+r)/(1-r)
        dr = self.weight*delay*(self.drive*z+1j*self.slope)
        vertex = sum(v/(z+1j*k) for k, v in self.diff.items())
        mat = np.empty((self.number+1, self.number+1), complex)
        mat[0, 0] = dr.sum()
        mat[1:, 0] = mat[0, 1:] = np.einsum("ij,ijk->k", dr, vertex)
        flat = vertex.reshape(-1, self.number)
        mat[1:, 1:] = flat.T@(dr.ravel()[:, None]*flat)
        mat[1:, 1:] += sum(b/(1j*z-k) for k, b in self.passing.items())
        return mat


def build(electron, circulation):
    """The archived stationary matter and streams, distinct from the moving records."""
    old = circulation["results"]
    a = Linked(electron, old["moving"]["first_above_95"])
    state = response(a, a.lam/3)
    require(a.n == 5 and abs(4.5/a.lam-old["streams"]["bath_scale"]) < 1.e-7,
            "same stationary density and occupation")
    return a, state


class Parent:
    """Block of the constrained scalar action, both charged columns and Maxwell polarizations."""

    def __init__(self, a, state, number=1, order=15, photon=38):
        self.number = number
        self.gamma = gamma = a.lam/3
        y = a.y
        f, df = [v[:, 1:] for v in sm.radial(y, 1, 0, number+1)]
        self.face, self.grad = [v[0, 1:] for v in sm.radial(np.array([.5]), 1, 0, number+1)]
        self.grad = -self.grad
        u, du, lap, delta = state[1]
        s = 1+gamma*u
        ell = 1.5+gamma*delta
        coeff = np.polynomial.legendre.legfit(2*y-1, u, 16)
        self.scale = 1+gamma*np.polynomial.legendre.legval(0., coeff)
        self.curve = 4*gamma*np.polynomial.legendre.legval(
            0., np.polynomial.legendre.legder(coeff, 2))/self.scale

        def integral(x, g):
            return x.T@((a.w*g)[:, None]*x)

        def grad(g):
            return integral(df, g*4*y*(1-y))+integral(f, g/y)

        self.mixed = integral(f, 4*gamma*lap)+2*grad(s)
        self.mixed += 4*df.T@((a.w*4*y*(1-y)*gamma*du)[:, None]*f)
        self.stiff = 6*grad(1.)+integral(f, 6-12*ell*s*s)
        mode = self.mode = sm.Spectrum(a, state, 1, order, photon)
        h, g, b, d = [np.array(x).T for x in zip(*(vertices(mode, state, row) for row in f.T))]
        n, k = len(mode.D), len(mode.omega)
        self.V = np.zeros((n+2*k, 2*number))
        self.V[:n, :number] = g
        self.V[:, number:] = np.vstack((h, b, d))
        self.A = mode.matrix()
        self.source = self.V.copy()
        self.source[:n] *= mode.sign[:, None]
        self.source[n:] = a.lam*np.roll(self.V[n:], k, axis=0)
        self.reflection_error = max(abs(u-u[::-1]))

    def charged(self, z):
        return np.linalg.solve(1j*z*np.eye(len(self.A))-self.A, self.source)

    def pencil(self, z, load, rays, matter=True):
        """Rows in displacement, scale, lapse order. Include the surface variation in all rows."""
        n, s = self.number, self.scale
        wall = 1.5/load
        f = np.outer(self.face, self.face)
        m = np.zeros((2*n+1, 2*n+1), complex)
        m[0, 0] = wall*(z*z-2+3*self.curve)
        m[0, 1:] = m[1:, 0] = wall*np.r_[3*self.grad/s, self.grad]
        m[1:n+1, 1:n+1] = -self.stiff-6*z*z*np.eye(n)+6*wall*f/s**2
        block = -self.mixed+3*wall*f/s
        m[1:n+1, n+1:] = block
        m[n+1:, 1:n+1] = block.T
        idx = [0]+list(range(1+n, 1+2*n))
        m[np.ix_(idx, idx)] += rays.evaluate(z)
        if matter:
            m[1:, 1:] += self.gamma*self.V.T@self.charged(z)
        return m


def eliminate(m):
    v = np.r_[1., np.linalg.solve(m[1:, 1:], -m[1:, 0])]
    return (m@v)[0], v


def solve(parent, rays, load, start, matter=True):
    def residual(x):
        z = x[0]+1j*x[1]
        d = eliminate(parent.pencil(z, load, rays, matter=matter))[0]
        return [d.real, d.imag]
    result = root(residual, [start.real, start.imag], tol=1.e-10)
    z = result.x[0]+1j*result.x[1]
    error = max(abs(result.fun))
    require(error < 1.e-9 and z.real > 0, "growing displacement with the constraints imposed")
    return z


def pair(z):
    return [float(z.real), float(z.imag)]


def case(parent, rays, load, start, gradient):
    z = solve(parent, rays, load, start)
    comparison = solve(parent, rays, load, z, matter=False)
    m = parent.pencil(z, load, rays)
    _, v = eliminate(m)
    n = parent.number
    metric = v[1:]
    u, h = metric[:n], metric[n:]
    motion = parent.charged(z)@metric
    mode = parent.mode
    count, photons = len(mode.D), len(mode.omega)
    rho = mode.R@motion[:count]
    center = sm.radial(np.array([.5]), 1, 0, len(rho))[0][0]@rho
    neutral = center/gradient
    field = motion[count:count+photons]
    pressure = rays.evaluate(z)[0]@np.r_[1., h]
    metric_load = 1.5/load*(parent.grad@(3*u/parent.scale+h))
    bare = 1.5/load*(z*z-2+3*parent.curve)
    err = max(np.max(abs(m@v)), np.max(abs(m-m.T)), abs(bare+metric_load+pressure),
              np.max(abs(1j*z*motion-parent.A@motion-parent.source@metric)))
    require(err < 1.e-9, "coupled equations, pressure balance and reciprocity")
    return dict(intensity_per_tension=load, profiles=n, exponent=pair(z),
                frozen_charge_exponent=pair(comparison), preexisting_isotropic_growth=start,
                scale=list(map(pair, u)), lapse=list(map(pair, h)),
                bare=pair(bare), pressure=pair(pressure), geometric_reaction=pair(metric_load),
                charge_at_center=pair(center), neutral_displacement=pair(neutral),
                relative_amplitude=abs(1-neutral), charge_norm=np.linalg.norm(rho),
                transverse_potential_norm=np.linalg.norm(field), residual=err)


def audit(electron, circulation, previous, grounding):
    tube = previous["results"]["tube"]
    launches = tube["isotropic_growth"]
    need = grounding["results"]["stability"]
    require(grounding["turns"] == 1432 and need["critical_retained_stiffness"] == 2.
            and all(x["rate"] == y["exponent"] for x, y in zip(need["cases"], launches, strict=True)),
            "use the previous launch comparisons")
    a, state = build(electron, circulation)
    rho = np.polynomial.Legendre.fit(a.y, state[0]["charge"], a.n+2*a.order, domain=[0., 1.])
    gradient = rho.deriv()(.5)
    contrast = rho.integ()(1.)-rho.integ()(.5)
    require(abs(rho(.5)) < 1.e-10 and gradient > 0 and
            abs(contrast-circulation["results"]["streams"]["contrast"]) < 1.e-9,
            "same charge separation")
    rows = []
    for n in (1, 2, 4):
        levels = []
        for spin, photon, order in [(15, 38, 48), (19, 45, 88)]:
            parent = Parent(a, state, n, spin, photon)
            rays = Contact(state[3], parent.gamma, n, order)
            require(parent.reflection_error < 1.e-12, "balanced center")
            # Restrict to the prior loads with bounded uniform size response.
            levels.append([case(parent, rays, row["intensity_per_tension"], row["exponent"], gradient)
                           for row in launches if row["intensity_per_tension"]*tube["controls"][
                               "central"]["uniform"][1] > 4])
        for low, high in zip(*levels, strict=True):
            change = {k: np.max(abs(np.subtract(high[k], low[k]))) for k in
                      ("exponent", "frozen_charge_exponent", "neutral_displacement", "pressure",
                       "charge_norm", "transverse_potential_norm")}
            require(change["exponent"] < 1.e-7 and change["neutral_displacement"] < 1.e-6,
                    "fixed profile refinement")
            rows.append(dict(**high, refinement=change))
    return dict(status="growing angular distortions of the projected contact",
                assumptions=["stationary charged solution and stationary streams",
                             "ideal thin reflecting tube at the central charge zero",
                             "first angle, reflected partner by symmetry, degrees 3 and higher",
                             "surface included in the angular variation only",
                             "no radial background adjustment for the new surface stress",
                             "no independent gravitational shift or tensor variation"],
                orders=[[15, 38, 48], [19, 45, 88]], cases=rows, contrast=contrast,
                signed_charge_y_derivative=gradient, gamma=parent.gamma,
                scale_at_contact=parent.scale, relative_scale_curvature=parent.curve,
                pressure_scale=1.5/parent.gamma, full_instability_proved=False,
                physical_prediction=False, physical_occupation_selected=False,
                stability_proved=False, encapsulation_proved=False)
