"""Non-axisymmetric Jacobi sectors with a moving particle, vacancy and Maxwell modes."""
import numpy as np
from scipy.linalg import block_diag, eigh
from scipy.special import eval_jacobi, gammaln

from . import archive_frame
from .circulation_moving import dot, tdot, basis
from .gap_metric import require


def radial(y, r, s, count):
    """Normalized spin row including its regular endpoint powers, plus its gradient."""
    i, j = abs(r), abs(s)
    k = np.arange(count)
    lognorm = (np.log(2*k+i+j+1)+gammaln(k+1)+gammaln(k+i+j+1)
               -gammaln(k+i+1)-gammaln(k+j+1))
    factor = (y**(i/2)*(1-y)**(j/2))[:, None]*np.exp(.5*lognorm)
    b = factor*eval_jacobi(k, j, i, 2*y[:, None]-1)
    d = factor*eval_jacobi(np.maximum(k-1, 0), j+1, i+1, 2*y[:, None]-1)*(k+i+j+1)
    d[:, 0] = 0.
    d += (i/(2*y)-j/(2*(1-y)))[:, None]*b
    return b, d


def rows(a, c):
    u, d = a.spin(c)
    return a.u@u, a.d@d


def vacancy(pair):
    def rotate(u):
        return u[::-1, ::-1]*[-1., 1.]
    return rotate(pair[0]), -rotate(pair[1])


def products(x, z, left, right):
    u, d = left
    v, w = right
    dens = dot(u, v)+dot(d, w)
    k = tdot(u, v)-tdot(d, w)
    cross = tdot(u, w)+tdot(d, v)
    return dens, tdot(d, v)-tdot(u, w), x*k-z*cross, z*k+x*cross


class Sector:
    """Upper angles (r,s), lower (r+1,s+1). Cut both at the same scalar degree."""
    def __init__(self, a, r, s, count, potential, p, scale):
        y, weights = a.y, a.w
        x, z = np.sqrt(y), np.sqrt(1-y)
        self.size = count
        below = count-1+(r < 0)+(s < 0)
        u, du = radial(y, r, s, count)
        d, _ = radial(y, r+1, s+1, below)
        self.u, self.d = u, d
        self.m = count+below
        mag = y*p+(1-y)*p[::-1]
        cross = x*z*(p[::-1]-p)
        def diag(u, g, d):
            return u.T@((weights*g)[:, None]*d)
        k = r+s
        lower = diag(d, 2*x*z, du)-diag(d, r*z/x-s*x/z+cross, u)
        h = np.block([[diag(u, 1.5+k-mag, u), lower.T],
                      [lower, diag(d, mag-k-.5, d)]])
        mass = a.mu*block_diag(diag(u, scale, u), diag(d, scale, d))
        v = block_diag(diag(u, potential, u), diag(d, potential, d))
        self.operator = np.block([[h+v, mass], [mass, v-h]])

    def rows(self, c):
        pair = c.reshape(2, self.m).T
        return self.u@pair[:self.size], self.d@pair[self.size:]


def toroidal(y, m, count):
    """Coefficient of (1-y) dphi2 before converting to the orthonormal frame."""
    b, d = basis(y, m, 1, count)
    power = y[:, None]**(m/2)
    return power*b, power*(d+(m/2/y[:, None])*b)


def projection(a, m, count):
    """Project a positive Fourier harmonic onto scalar, toroidal and poloidal rows."""
    y, w = a.y, a.w
    x, z = np.sqrt(y), np.sqrt(1-y)
    f, df = toroidal(y, m, count)
    g, _ = radial(y, m, 0, count)
    k = m+2*np.arange(count)
    def project(values):
        rho, jr, j1, j2 = values
        # The radial coefficient of current is i times jr.
        tor = f.T@(w*z*j2)
        pol = (m*f.T@(w*z/x*jr)-2*((1-y[:, None])*df-f).T@(w*x*j1))/(k+2)
        return g.T@(w*rho), np.r_[tor, pol]
    return project, k*(k+2), np.tile(k+2, 2)


class Spectrum:
    def __init__(self, a, response, m, order=9, photon=24):
        c, u = response[-1], response[1][0]
        self.a, self.m = a, m
        v, p, _, _ = a.fields(c)
        scale = 1+a.lam/3*u
        E = c@a.matter(v, p, scale)@c
        x, z = np.sqrt(a.y), np.sqrt(1-a.y)
        project, self.L, self.omega = projection(a, m, photon)
        child = rows(a, c)
        cuts, diag, signs, charge, current = [0], [], [], [], []
        self.vertices = []
        self.sectors = []
        for weight, bg, r, s in [(1, child, a.n, 0), (-1, vacancy(child), 0, a.n)]:
            for side in (1, -1):
                h = Sector(a, r+side*m, s, order+1, v, p, scale)
                values, vecs = eigh(h.operator)
                archive_frame.primary(vecs, len(self.sectors))
                diag.extend(side*(values-weight*E))
                signs.extend(np.full(len(values), weight*side))
                cuts.append(cuts[-1]+len(values))
                self.sectors.append((h, vecs))
                for ev, col in zip(values, vecs.T):
                    pair = h.rows(col)
                    data = (bg, pair) if side == 1 else (pair, bg)
                    pr = products(x, z, *data)
                    g, b = project(pr)
                    scalar = sum(dot(t, r[:, ::-1]) for t, r in zip(*data))
                    self.vertices.append(weight*np.array([(.5*(ev+weight*E)-v)*pr[0], a.mu*scalar]))
                    charge.append(weight*g)
                    current.append(weight*b)
        self.cuts = cuts
        self.D, self.sign = np.array(diag), np.array(signs)
        self.R, self.B = np.array(charge).T, np.array(current).T

    def matrix(self):
        lam, om, b = self.a.lam, self.omega, self.B
        n, k = len(self.D), len(om)
        h = np.diag(self.D)+lam*self.sign[:, None]*(self.R.T@(self.R/self.L[:, None]))
        return np.block([[h, -self.sign[:, None]*b.T, np.zeros((n, k))],
                         [np.zeros((k, n+k)), np.eye(k)],
                         [-lam*b, np.diag(om**2), np.zeros((k, k))]])

    def roots(self):
        eq = self.matrix()
        val, vec = np.linalg.eig(eq)
        return val, vec


def growing(mode):
    values, vectors = mode.roots()
    local = np.flatnonzero(abs(values-mode.m) < .003)
    require(len(local) >= 2, "resolved resonance")
    j = local[np.argmax(values[local].imag)]
    return values[j], vectors[:, j]


def reduction(mode, frequency):
    """Eliminate all retained photons away from the poles."""
    d = mode.omega**2-frequency**2
    source = mode.R.T@(mode.R/mode.L[:, None])-mode.B.T@(mode.B/d[:, None])
    return np.diag(mode.D)+mode.a.lam*mode.sign[:, None]*source


def contour(electron):
    """Finite quantities entering the unlimited-tail comparison on the fixed optical slice."""
    from .circulation_moving import Linked
    a = Linked(electron, 5, order=10, grid=144)
    c, e, _ = a.solve()
    v, p, _, _ = a.fields(c)
    require(a.residual(c, e) < 1.e-9 and np.linalg.norm(c-a.seed) < .0002,
            "small stationary error")
    bg = (None, (np.zeros_like(a.y),), None, None, c)
    count = 40
    mode = Spectrum(a, bg, 4, count, 46)
    # Project on the three free states within the resonant cluster.
    blocks = []
    for (weight, side, r, s), (_, vecs) in zip(
            [(1, 1, 9, 0), (1, -1, 1, 0), (-1, 1, 4, 5), (-1, -1, -4, 5)],
            mode.sectors):
        free = Sector(a, r, s, count+1, v*0, p*0, np.ones_like(a.y))
        values, base = eigh(free.operator)
        gap = abs(side*(values-weight*a.energy)-4.)
        require(min(gap[gap >= .1]) > .999, "exterior spectrum")
        blocks.append(vecs.T@base[:, gap < .1])
    proj = block_diag(*blocks)
    h = reduction(mode, 4.)
    core = proj.T@h@proj
    vals, vecs = np.linalg.eig(core)
    center = vals[np.argmax(vals.imag)]
    norm = np.linalg.norm
    leakage = max(norm(h@proj-proj@core, 2), norm(proj.T@h-core@proj.T, 2))
    condition = np.linalg.cond(vecs)
    # Bound sup(f) by the Chebyshev sum. Extra nodes monitor polynomial fitting errors.
    density = np.polynomial.Chebyshev.fit(a.y, a.sources(c)[0], 26, domain=[0., 1.])
    require(len(vals) == 3 and abs(center-(4.0003625+.00017307j)) < 1.e-7
            and leakage < .0016 and condition < 2 and sum(abs(density.coef)) < 6.25,
            "isolated three-state block")
    radius = .000080
    shift_bound = .00050*9*.003167*75/19**2+1.e-7
    correction = shift_bound+(.0016+shift_bound)**2/.90
    require(abs(center-4)+radius < .00050 and correction*2 < radius and
            min(abs(z-center) for z in vals if z != center) > 2*radius, "contour margin")
    return dict(center=[round(float(center.real), 10), round(float(center.imag), 10)],
                radius=radius, leakage=round(leakage, 10), eigenbasis_condition=round(condition, 8),
                correction_bound=round(correction, 10), boundary_singular_floor=radius/2,
                conditional_growth_floor=.000093, finite_inputs_interval_certified=False)


def audit(a, response):
    scan = []
    for m in range(1, 6):
        mid = Spectrum(a, response, m, 9, 23)
        value, _ = growing(mid)
        fine = Spectrum(a, response, m, 16, 37)
        other, _ = growing(fine)
        require(abs(value.imag-other.imag) < 1.e-9, "resolved low resonance")
        scan.append(dict(azimuthal_number=m, growth_rate=round(value.imag, 10),
                         resolved_near_frequency=bool(value.imag > 1.e-8)))
    mode = Spectrum(a, response, 4, 12, 32)
    value, vector = growing(mode)
    n, k = len(mode.D), len(mode.omega)
    z, w, p = vector[:n], vector[n:n+k], vector[n+k:]
    signature = np.vdot(z, mode.sign*z).real+2*np.vdot(w, p).real/a.lam
    require(abs(signature) < 1.e-8 and abs(value.imag-.00017304) < 1.e-8 and
            np.linalg.norm(reduction(mode, value)@z-value*z) < 1.e-9, "fourfold response")
    return dict(status="linear electromagnetic response with the stationary metric held",
                assumptions=["angular Fourier number m along first phase, second phase unchanged",
                             "both signed columns evolve, Coulomb constraint and transverse waves",
                             "scan covers only the resonance near positive frequency m",
                             "separate continuum comparison at unit scale, numerical finite inputs"],
                scan=scan, fourfold_frequency=[round(float(x), 9) for x in (value.real, value.imag)],
                canonical_balance_error_below=1.e-8, fixed_unit_contour=contour(a.electron),
                physical_prediction=False, empirical_reference=None, relative_error=None)
