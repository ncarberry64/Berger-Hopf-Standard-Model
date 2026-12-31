"""Inverse environmental pressure for the normalized moving material."""
import numpy as np
from numpy.polynomial import Polynomial
from scipy.optimize import brentq

from .gap_metric import require


def mean(model, width, span=.045):
    """Interior solvability condition. Subtract the median flux before integration by parts."""
    x, s, R = model.x, model.s, model.R
    dx = model.sol.dx
    lam, _, _, _, df = model.material(width)
    f = model.f+width*s*np.sin(x)
    chi = (np.pi/2-x)/2
    a, b = 1/np.cos(chi)**2, 1/np.sin(chi)**2
    X = (4*df**2+3*(np.cos(f)**2*a+np.sin(f)**2*b))/R**2
    dV = np.pi**4*R**7/2*s**3*lam
    K = 1+X**3-.75*X**2/(dx@(dV*(1+X**3)))**2
    q = K*dV*model.r/(2*R**2)
    direct = 3*np.sin(2*f)*(b-a)*q
    flux = 8*df*q
    use = (x>.0004) & (x<span)
    coef = np.polynomial.polynomial.polyfit((x[use]/span)**2, flux[use], 5)
    flux = np.where(x<.002, np.polynomial.polynomial.polyval((x/span)**2, coef), flux)
    return dx@(direct*np.tan(2*f)/4+(flux-coef[0])*.5*df/np.cos(2*f)**2)


class Profile:
    """Affine perturbations of F squared. A fixed pressure then has no quadratic term."""
    def __init__(self, model, width, count):
        self.model = model
        lam, _, _, _, self.df = model.material(width)
        self.f = model.f+width*model.s*np.sin(model.x)
        self.F = np.sqrt(1-lam)
        self.tau = np.sin(2*self.f)**2
        self.tau /= model.sol.dx@self.tau
        p = Polynomial([0., 1.])
        probes = [(1-p**2)*np.polynomial.Legendre.basis(i).convert(kind=Polynomial)(2*p**2-1)
                  for i in range(count)]
        self.v = np.array([a(self.F) for a in probes])
        self.d = np.array([a.deriv()(self.F) for a in probes])
        self.dd = np.array([a.deriv(2)(self.F) for a in probes])
        self.middle = np.array([a(0.) for a in probes])
        self.lam = lam

    def deform(self, a):
        m = self.model
        z, dz, ddz = a@self.v, a@self.d, a@self.dd
        u = 1+2*z
        L = (u+self.F*dz)/np.sqrt(u)
        dlog = ((3*dz+self.F*ddz)/(u+self.F*dz)-dz/u)*self.tau
        f = np.arcsin(np.sin(2*self.f)*np.sqrt(L/np.sqrt(1+2*a@self.middle)))/2
        df = np.tan(2*f)*(self.df/np.tan(2*self.f)+dlog/4)
        lam = self.lam-2*z*self.F**2
        return m.join(f, df, lam, 15/8*lam**2*self.tau*L)


def launch_energy(flow, launch):
    """Evaluate the initial stationary columns or the prepared contrast at any carrier."""
    state, _, *_ = flow.initial(launch)
    moments, current, *_ = flow.state_terms(state)
    _, _, c, _ = flow.grid.fields(state)
    amp = np.bincount(flow.index[1:], weights=abs(c[1:, 0])**2, minlength=len(flow.base)-18)
    model = flow.chart.model
    y, v = model.y0, model.p0
    weights = np.r_[1., 1., 0., 0., v*v/2, 0., y*y/2, 0., y*current[0], 0.,
                    moments, 0., np.zeros(4), amp/2]
    frame = flow.frame
    x = state.reshape(-1, 2)
    actions = (frame.op@x).reshape(frame.count, 3, -1, 2)
    sources = np.einsum("ij,klij,j->kl", x.conj(), actions, [1, -1]).real

    def energy(a):
        src = sources@np.r_[1., a[14:16]]
        metric = np.einsum("k,kij->ij", a[16:18], frame.gram)
        return a@weights+src@np.linalg.solve(metric, src)/2
    return energy


def stiffness(flow, profile, launch, step, shear=0.):
    energy = launch_energy(flow, launch)
    model = profile.model

    def gradient(a):
        rows = []
        for v in np.eye(len(a)):
            b = a+1.e-18j*v
            values = model.values(0., shear+b[-1], data=profile.deform(b[:-1]))
            rows.append(energy(values).imag*1.e18)
        return np.array(rows)

    probes = np.eye(len(profile.v)+1)
    g = gradient(probes[0]*0)
    H = np.stack([(gradient(step*v)-gradient(-step*v))/(2*step) for v in probes])
    return g, (H+H.T)/2, np.max(abs(H-H.T))

def balance(flow, count=6, step=2.e-5):
    """Reconstruct differential pressure moments from the loaded, instantaneously held child."""
    model = flow.chart.model
    width = brentq(lambda a: mean(model, a), -.01, 0.)
    profile = Profile(model, width, count)
    energy = launch_energy(flow, "apart")
    shear = brentq(lambda b: energy(model.values(width, b+1.e-18j)).imag*1.e18, -.01, .01)
    g, H, skew = stiffness(flow, profile, "apart", step, shear)
    g[-1] = energy(model.values(width+1.e-18j, shear)).imag*1.e18
    lam, F = profile.lam, profile.F
    tangent = model.material(width+1.e-18j)[0].imag*1.e18
    basis = np.vstack([profile.v/lam, -tangent/(2*lam*F**2)])
    measure = model.r*np.pi**4*model.R**7/2*model.sol.dx*model.s**3
    weight = -2*measure*lam*F**2
    matrix = (basis*weight)@basis.T
    coeff = np.linalg.solve(matrix, g)
    pressure = coeff@basis
    return width, shear, pressure, g, H, skew, np.max(abs(matrix@coeff-g))

class Environment:
    """Conservative work of an always-present, fixed-in-space pressure difference."""
    def __init__(self, model, pressure, center):
        grid = np.polynomial.chebyshev.chebpts1(18)
        x = .17*grid-.11
        weight = pressure*model.r*np.pi**4*model.R**7/2*model.sol.dx*model.s**3
        base = model.material(center)[0]
        work = np.array([weight@(model.material(a)[0]-base) for a in x])
        self.poly = np.polynomial.Chebyshev.fit(x, work, 17, domain=[-.28, .06])
        self.force = self.poly.deriv()
        self.stiffness = self.poly.deriv(2)


def audit(localization, flow):
    model = flow.chart.model
    w, b, pressure, g, H, skew, err = balance(flow)
    bath = Environment(model, pressure, w)
    profile = Profile(model, w, 6)
    energy = launch_energy(flow, "apart")
    # A second grid of perturbation amplitudes checks the finite Hessian.
    _, fine, skew2 = stiffness(flow, profile, "apart", 1.e-5, b)
    eig = np.linalg.eigvalsh(fine)
    residual = np.max(abs(fine-H).sum(axis=1))
    a0 = model.tangent(w, b)
    primary = energy(a0[0])
    def total(dw):
        return energy(model.values(w+dw, b))-primary-bath.poly(w+dw)
    h = .0002
    k = (total(h)+total(-h)-2*total(0.))/h**2
    increment = localization["results"]["field"]["budget"]
    impulse = np.sqrt(2*increment/k)
    # Time-independent pressure cannot supply the force at all other shapes for free.
    estimates = []
    weight = model.r*np.pi**4*model.R**7/2*model.sol.dx*model.s**3
    larger = Profile(model, w, 7)
    trial = np.zeros(7, complex)
    trial[-1] = 1.e-18j
    geometry = larger.deform(trial)
    next_term = energy(model.values(w, b, data=geometry)).imag*1.e18
    for count in (3, 4, 5, 6):
        if count == 6:
            val = pressure
        else:
            val = balance(flow, count)[2]
        unmatched = next_term-(weight*val)@geometry[0].imag*1.e18
        estimates.append(dict(labels=count, minimum=round(val.min(), 7), maximum=round(val.max(), 7),
                              seventh_force_residual=round(unmatched, 7)))
    direct = [mean(model, 0., span) for span in (.035, .045, .055)]
    upper = [mean(model, w, span) for span in (.035, .045, .055)]
    require(min(direct) > 560 and max(abs(np.array(upper))) < .1 and
            min(eig) > 400 and residual+skew+skew2 < 200 and k > 30000 and
            max(abs(err), abs(bath.force(w)-g[-1])) < 1.e-6 and
            min(pressure) > 0. and max(pressure) > 50., "conditional pressure projections")
    body = dict(status="inverse pressure requirements, fixed charged launch",
                assumptions=["pressure jump is inside minus outside at fixed depth",
                             "reflected folded join in unit linear stiffness and saved radius",
                             "relative pressure acts on the nested labels at every time",
                             "frame, scalar field, join, angular readings and projected common wave",
                             "no pressure law inferred from an observed electron"],
                old_direct_mean=np.round(direct, 6).tolist(),
                shifted_mean=np.round(upper, 6).tolist(), balanced_width=round(w, 11),
                balanced_shear=round(b, 11), required_slopes=g.round(8).tolist(),
                projected_pressures=estimates, projected_residual=round(err, 12),
                stiffness_eigenvalues=eig.round(5).tolist(), hessian_row_change=round(residual, 6),
                max_hessian_asymmetry=round(max(skew, skew2), 6),
                width_stiffness=round(k, 6), inverse_width_mass=round(a0[0, 2], 12),
                width_frequency=round(np.sqrt(k*a0[0, 2]), 8),
                launch_energy_scale=increment, disturbed_width_increment=round(impulse, 12),
                actual_width_energy=round(total(impulse)-total(0.), 12),
                continuous_pressure_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
    return body, bath, (w, b), impulse
