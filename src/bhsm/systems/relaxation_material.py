"""Reciprocal material, axial strain and projected wave coefficients for the moving parent."""
import numpy as np
from scipy.interpolate import CubicSpline

from . import renewal_profile as pr, renewal_stress as rs, return_contact as rc
from .gap_metric import require


class Material:
    """All first variations use fixed physical radius, clock and canonical momenta."""
    def __init__(self, sol, limit, levels=12):
        self.sol = sol
        pat = sol.contact
        c = pat.caps
        self.x, self.r, self.zeta = c.x, pat.r, pat.ratio
        x = self.x
        self.s = s = np.cos(x)
        self.R = 2*pat.r*pat.ratio
        self.integral = pr.tails(x, len(x)//2, power=pr.K)
        tau = sol.material.density
        smooth = tau/s**pr.K
        curve = CubicSpline(np.r_[-x[::-1], x, np.pi-x[::-1]],
                            np.r_[smooth[::-1], smooth, smooth[::-1]])
        f0 = np.arcsin(np.sqrt(tau/curve(0)))/2
        self.f = f0
        _, y, v, z, u, *_ = rc.unpack(pat.pose)
        density = slope = 0.
        for a, b in ((y, v), (z, u)):
            pos, vel = a[:, 0]@c.basis, b[:, 1]@c.basis
            density += pos*vel
            slope += (a[:, 0]@c.slope)*vel+pos*(b[:, 1]@c.slope)
        self.df = np.tan(2*f0)*(-np.tan(x)+slope/density+
                               2*sol.material.F*tau/sol.material.lam)/4
        self.y0 = np.linalg.norm(y[:, 0])
        self.p0 = y[:, 0]@v[:, 1]/self.y0
        self.position = c.basis.T@y[:, 0]/self.y0
        self.slope = c.slope.T@y[:, 0]/self.y0
        self.momentum = c.basis.T@v[:, 1]/self.p0
        index = np.arange(levels)*2
        self.e = np.cos(np.outer(x, index))
        self.de = -np.sin(np.outer(x, index))*index
        n, k = np.array([(n, k) for n in range(1, 2*limit+1)
                         for k in range(n % 2, n+1, 2)]).T
        self.lap, self.axis = n*(n+2), k**2
        self.pairs = (n, k)
        self.zero = self.values(0., 0.)

    def material(self, width, second=0., third=0.):
        x, s, dx = self.x, self.s, self.sol.dx
        tangent = s*np.sin(x)
        f = self.f+width*tangent+second*np.sin(4*x)/4+third*np.sin(6*x)/6
        df = self.df+width*np.cos(2*x)+second*np.cos(4*x)+third*np.cos(6*x)
        density = np.sin(2*f)**2
        tau = density/(dx@density)
        t = self.integral@tau
        lam = t*(2-t)
        P = 15/8*lam**2*tau
        return self.join(f, df, lam, P)

    def join(self, f, df, lam, P):
        x, s, dx = self.x, self.s, self.sol.dx
        tangent = s*np.sin(x)
        chi = (np.pi/2-x)/2
        X = (4*df**2+3*((np.cos(f)/np.cos(chi))**2+(np.sin(f)/np.sin(chi))**2))/self.R**2
        dV = np.pi**4*self.R**7/2*dx*s**3*lam
        I = dV@(1+X**3)
        V = self.r*(dV@(X/2+X**4/8)+1/(8*I))
        weight = dV*(1+X**3-.75*X**2/I**2)/self.r
        return lam, P, V, weight@tangent**2, df

    def inverse(self, P, w, h):
        """Depth form after Gauss elimination, including the moving charge readout."""
        s, e, de = self.s, self.e, self.de
        radial = de.T@((w*s**2)[:, None]*de)
        angular, axial = [e.T@((w/v**2)[:, None]*e) for v in h.T]
        L = (radial + self.lap[:, None, None]*angular
             + self.axis[:, None, None]*(axial-angular))
        b = (self.sol.dx*P)@e
        a = np.linalg.solve(L, np.broadcast_to(b, L.shape[:2])[..., None])[..., 0]
        return (a@b)/(rc.radial.CAP*self.r*self.zeta**2)

    def values(self, width, shear, second=0., third=0., data=None):
        """Static energy, inverse masses, common field, angular and scalar responses."""
        s, dx, z = self.s, self.sol.dx, self.zeta
        lam, P, join, mass, _ = self.material(width, second, third) if data is None else data
        w = dx*lam*s
        b = self.sol.contact.strain+shear*s**2
        db = self.sol.shear_slope-shear*np.sin(2*self.x)
        h = np.exp(b[:, None]*np.array([-1., 2.]))
        shape = np.pi**2*self.r*(w@(6*(s*db)**2+2*np.expm1(8*b)-8*np.expm1(2*b)))
        tensor_mass = 12*np.pi**2*self.r*z*z*(w@s**6)
        gradient = (self.slope[:, None]/h)**2
        magnetic = (2*(self.position/s)[:, None]*h)**2
        stiffness = w@(gradient+magnetic)/z**2
        inverse = ((self.sol.contact.caps.weight*self.momentum)**2/w)@h**2
        beta = dx*P/(s*z)
        coupling = (beta*self.position)@(1/h)/(z*np.sqrt(rs.CAPS[0]*self.r))
        velocity = beta@(1/h)
        connection = beta@(h[:, 0]**2+h[:, 1]**2/2)
        volume = self.r*np.pi**4*self.R**7/2*(dx@(s**3*lam))
        ratio = h[:, 1]/h[:, 0]
        d = 1/ratio**2-1
        frame = [dx@(P*ratio), dx@(P/ratio), w@(s*s*(2/3+2*d/15)),
                 w@(s*s*(ratio**2-1)*(8/15+8*d/105))]
        return np.r_[join, shape, 1/mass, 1/tensor_mass, inverse, stiffness,
                     coupling, velocity, connection, volume, frame, self.inverse(P, w, h)]

    def tangent(self, a, b):
        return np.stack([self.values(a, b), self.values(a+1.e-20j, b).imag*1.e20,
                         self.values(a, b+1.e-20j).imag*1.e20])

    def table(self, labels):
        n, _, j = labels.T
        index = np.zeros((self.pairs[0].max()+1,)*2, int)
        index[self.pairs] = np.arange(len(self.lap))
        return index[n, abs(2*j-n)]


class Chart:
    """Chebyshev interpolation of one energy. Differentiate the same polynomial."""
    def __init__(self, model, shape=(14, 8)):
        self.model = model
        self.center = np.array([-.11, 0.])
        self.scale = np.array([.17, .06])
        pts = [np.polynomial.chebyshev.chebpts1(n) for n in shape]
        a, b = [p*d+c for p, d, c in zip(pts, self.scale, self.center)]
        data = np.array([[model.values(x, y) for y in b] for x in a])
        data -= model.zero
        matrices = [np.linalg.inv(np.polynomial.chebyshev.chebvander(p, len(p)-1)) for p in pts]
        self.coeff = np.einsum('ij,kl,jlm->ikm', *matrices, data, optimize=True)
        self.rows = [np.polynomial.chebyshev.chebder(self.coeff, axis=i)/self.scale[i]
                     for i in range(2)]

    def at(self, xy):
        x, y = (xy-self.center)/self.scale
        require(max(abs(x), abs(y)) < 1, "inside moving material chart")
        i, j, _ = self.coeff.shape
        a = np.cos(np.arange(i)*np.arccos(x))
        b = np.cos(np.arange(j)*np.arccos(y))
        return np.stack([self.model.zero+np.einsum("i,j,ijm->m", a, b, self.coeff),
                         np.einsum("i,j,ijm->m", a[:-1], b, self.rows[0]),
                         np.einsum("i,j,ijm->m", a, b[:-1], self.rows[1])])
