"""Directional stress, differential rotation and ray vertices on the optical parent."""
import numpy as np
from scipy.special import eval_jacobi

from .gap_metric import require
from .radial_induction import Energy
from .selection_rays import intensity


def harmonic(j, y):
    """Jacobi profile, first and second y derivatives for the TT orbit frame."""
    t = 2*y-1
    f = eval_jacobi(j, 1, 1, t)
    d = (j+3)*eval_jacobi(j-1, 2, 2, t) if j else 0*f
    dd = (j+3)*(j+4)*eval_jacobi(j-2, 3, 3, t) if j >= 2 else 0*f
    return f, d, dd


def shape(j, cross, y):
    """Trace-free transverse tensor components (rr,11,22,12) and their derivatives."""
    f, d, dd = harmonic(j, y)
    v = y*(1-y)
    if cross:
        g = np.sqrt(v)*f
        gp = np.sqrt(v)*d+(1-2*y)*f/(2*np.sqrt(v))
        return np.array([0*f, 0*f, 0*f, g]), np.array([0*f, 0*f, 0*f, gp])
    b = (1-3*y)*f+2*v*d
    bp = (3-7*y)*d-3*f+2*v*dd
    return np.array([f, b, -f-b, 0*f]), np.array([d, bp, -d-bp, 0*f])


def frames(a, maximum):
    labels, norms, fields = [], [], []
    for j in range(0, maximum+1, 2):
        for cross in (False, True):
            g = shape(j, cross, a.y)[0]
            norm = np.sqrt(a.w@((g*g).sum(axis=0)+g[3]**2))
            labels.append((j, cross))
            norms.append(norm)
            fields.append(g/norm)
    return labels, np.array(norms), fields


def gram(x, weight, y):
    return x.T@(weight[:, None]*y)


def legs(a, uu, ud, dd, relative):
    m = np.block([[uu, ud], [ud.T, dd]])
    return np.kron(np.diag([1., relative]), m)


class Rotation(Energy):
    """Total canonical shift source including the stress improvement and field momentum."""
    def __init__(self, r, j=1):
        self.r = r
        a, k = r.a, r.scalar
        y, w = a.y, a.w
        z = 1-y
        f, df = a.p[:, j]/np.sqrt(2), a.dp[:, j]/np.sqrt(2)
        g, dg = -f[::-1], df[::-1]
        avg = (a.n+.5)*f+.5*g
        diag = .5*y*z*(df-dg)
        off = .5*np.sqrt(y*z)*(y*df+z*dg)
        self.t = legs(a, gram(a.u, w*(avg+diag), a.u), gram(a.u, w*off, a.d),
                      gram(a.d, w*(avg-diag), a.d), 1.)
        proj = (y*df)[:, None]*a.p+(z*dg)[:, None]*a.p[::-1]
        q = gram(a.dv[:, k], w*4*y*z, proj)/r.gauss[:, None]
        self.mag = -np.einsum("ik,imn->kmn", q, r.v)
        self.G = np.zeros((len(k), len(k)))
        self.B = self.W = np.zeros((a.field_order, a.field_order))


class Strain(Energy):
    """Hamiltonian variation minus the signed pressure contracted with one unit TT mode."""
    def __init__(self, r, field):
        self.r = r
        a = r.a
        y, w = a.y, a.w
        x, z = np.sqrt(y), np.sqrt(1-y)
        rr, b, c, d = field
        # Contractions of the 2x2 angular tensor against the Hopf and orthogonal axes.
        h1, h2 = b*x+d*z, d*x+c*z
        t1, t2 = -b*z+d*x, -d*z+c*x
        uu = -gram(a.u, w*h1*a.n/x, a.u)
        dd = gram(a.d, w*(h1*(a.n+1)/x+h2/z), a.d)
        ud = -.5*gram(a.u, w*(t1*(2*a.n+1)/x+t2/z), a.d)
        ud += gram(a.u, w*rr*x*z, a.dd)-gram(a.du, w*rr*x*z, a.d)
        self.t = legs(a, uu, ud, dd, -1.)
        p1, p2 = x[:, None]*a.p, z[:, None]*a.p[::-1]
        hd = h1[:, None]*p1+h2[:, None]*p2
        td = t1[:, None]*p1+t2[:, None]*p2
        self.mag = np.array([legs(a, gram(a.u, w*diag, a.u), gram(a.u, w*off, a.d),
                                  -gram(a.d, w*diag, a.d), -1.) for diag, off in zip(hd.T, td.T)])
        def transverse(u, v):
            mix = gram(u, w*d, v)
            return gram(u, w*b, u)+gram(v, w*c, v)+mix+mix.T
        self.W = transverse(p1, p2)
        b2 = 2*z[:, None]*(a.p+y[:, None]*a.dp)
        self.B = transverse(b2[::-1], b2)
        dv = a.dv[:, r.scalar]
        self.G = 2*a.lam*gram(dv, w*rr*4*y*(1-y), dv)/np.outer(r.gauss, r.gauss)


def symbols(p, m, angle, labels, norms, rotations=1):
    """Ray Hamiltonian variations for the clock, the shift and all the strains."""
    a, b = (p+m)/2, (p-m)/2
    s = np.sqrt((1-p*p)*(1-m*m))
    y = (1+p*m+s*np.cos(2*angle))/2
    rows = [np.sqrt(5)*(6*y*y-6*y+1)]
    for j in range(1, rotations+1):
        rows.append(np.sqrt(j+1)*(a*eval_jacobi(j, 0, 1, 2*y-1)
                                  -b*eval_jacobi(j, 0, 1, 1-2*y)))
    for (j, cross), norm in zip(labels, norms):
        f, d, _ = harmonic(j, y)
        val = 2*a*b*f if cross else (1-3*(a*a+b*b))*f+2*((1-y)*a*a-y*b*b)*d
        rows.append(-val/norm)
    return np.stack(rows, axis=-1)


def coefficients(p, m, labels, norms, rotations=1):
    count = max(2, rotations, labels[-1][0] if labels else 0)
    angle = np.pi*np.arange(2*count+2)/(2*count+2)
    arr = symbols(p[..., None], m[..., None], angle, labels, norms, rotations)
    return np.fft.rfft(arr, axis=-2).real[..., 1:count+1, :]/len(angle)


def ray_modes(flux, gamma, labels, norms, order, rotations=1):
    x, w = np.polynomial.legendre.leggauss(order)
    p, m = np.meshgrid(x, x)
    a, b = (p+m)/2, (p-m)/2
    f, fa, fb = intensity(flux, 1.5/gamma, a, b)
    weight = ((4*f+a*fa+b*fb)*np.outer(w, w)/4).ravel()
    arr = coefficients(p, m, labels, norms, rotations)
    factors, frequencies, blocks = [], [], {}
    for i in range(arr.shape[-2]):
        k = 2*(i+1)
        y = arr[..., i, :].reshape(len(weight), -1)
        gramian = 2*k*k*(y.T*weight)@y
        eig, v = np.linalg.eigh(gramian)
        require(min(eig) > -1.e-7, "negative ray inertia")
        keep = eig > 1.e-7
        blocks[k] = gramian
        factors.append(v[:, keep]*np.sqrt(eig[keep]))
        frequencies.extend([k]*sum(keep))
    return np.concatenate(factors, axis=1), np.array(frequencies, dtype=float), blocks
