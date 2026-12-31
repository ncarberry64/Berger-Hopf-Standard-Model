"""Angular trace-free shear on frozen weighted Einstein caps in R units."""
import numpy as np
from scipy.linalg import eigh
from scipy.special import eval_jacobi, roots_legendre

from .gap_metric import require
from .return_radial import CAP, ZETA


ALPHA = (np.sqrt(57.)-5.)/2


def inertia(radius_R):
    """Conformal kinetic coefficient, fixed K_F5=1 and R_F=2R, normalized shear."""
    require(radius_R > 0., "positive parent radius")
    return 2*np.pi**2*radius_R


def modes(t, w, weight, count, exponent=ALPHA):
    """Weighted TT modes in dt/2, t=cos(rho). Odd modes occupy [1::2]."""
    require(count >= 2 and len(w) >= 2*count+4 and exponent > 0, "shear resolution")
    s = np.sqrt(1-t*t)
    a = exponent+2.5
    idx = np.arange(count)
    poly = np.array([eval_jacobi(k, a, a, t) for k in idx])
    grad = exponent*t*poly
    for k in range(1, count):
        grad[k] -= s*s*(k+2*a+1)/2*eval_jacobi(k-1, a+1, a+1, t)
    basis = s**exponent*poly
    slope = s**(exponent-1)*grad
    d = np.empty(count)
    f, g = np.empty_like(basis), np.empty_like(slope)
    measure = w*weight*s**2
    for parity in (0, 1):
        sub = idx[parity::2]
        u, v = basis[sub], slope[sub]
        gram = (u*measure)@u.T
        stiff = (v*measure)@v.T+8*(u*(w*weight))@u.T
        values, vectors = eigh(stiff, gram)
        orient = np.where(vectors[0] >= 0, 1., -1.)
        d[sub] = values
        f[sub] = (vectors*orient).T@u
        g[sub] = (vectors*orient).T@v
    require(np.min(d) > 0, "positive angular shear energy")
    return d, f.T, g.T


def contact_profiles(parent):
    """Reconstruct transverse position from stored projections, without evolving the old state."""
    from . import return_radial

    contact = parent["results"]["contact"]
    radius = parent["results"]["radial"]["radius"]
    omega = float(contact["angular_frequency"])
    x, _, d, overlap, basis, _ = return_radial.basis(32, 192)
    transfer = overlap/(d/ZETA**2-omega**2)
    u = transfer/(overlap@transfer)
    yx = u*contact["projected_potential"]*np.sqrt(CAP*radius*ZETA**2)
    zx = u*contact["projected_neutral"][0]*np.sqrt(5*np.pi**2*radius*ZETA**2)
    freq = 2*np.arange(len(d))+1
    design = np.sin(np.outer(np.pi/2-x, freq))
    profiles = basis.T@np.stack([yx, zx], axis=1)
    coeff = np.linalg.lstsq(design, profiles, rcond=None)[0]
    require(np.max(abs(design@coeff-profiles)) < 1.e-11,
            "transverse field reconstruction")
    return freq, coeff, omega, omega*(yx@yx+zx@zx)


def polar(rho):
    """Sine and identity carrier from distance to nearer pole."""
    s = np.sin(rho)
    tail = 2*(rho-s*np.cos(rho))/np.pi
    return s, tail*(2-tail)


def momentum_cost(parent, order=128):
    """Angular shift constraint on the specified projected distribution."""
    freq, coeff, omega, generator = contact_profiles(parent)
    radius = parent["results"]["radial"]["radius"]*ZETA
    x, dx = roots_legendre(order)
    x, dx = (x+1)/2, dx/2
    rho, dr = x*np.pi/2, dx*np.pi/2
    s, weight = polar(rho)
    points = rho[:, None]*x
    b, w = polar(points)
    fields = np.sin(points[:, :, None]*freq)@coeff
    angular = omega*b*w*(fields**2).sum(axis=2)
    total = angular-generator*(15/(2*np.pi))*w*w*b*b
    primitive = rho*(total@dx)
    cost = (4/inertia(radius))*dr@(primitive**2/(s**5*weight))
    norms = (np.sin(np.outer(rho, freq))@coeff)**2
    charge = omega*s*weight*norms.sum(axis=1)-generator*(15/(2*np.pi))*weight**2*s**2
    moment = dr@(charge*np.cos(rho)**2)
    test = dr@(s**5*weight*(2*s*np.cos(rho))**2)
    lower = 4*moment**2/(inertia(radius)*test)
    slopes = freq@coeff
    log_coeff = 8*omega*(slopes@slopes)/(7*inertia(radius))
    require(abs(dr@charge) < 1.e-11 and lower < cost, "shift generator and weak bound")
    return np.array([generator, moment, test, lower, cost, log_coeff])


def first_odd_bounds():
    """Continuum Rayleigh bounds on the first odd eigenvalue in parent time."""
    from fractions import Fraction
    from math import comb, prod

    def moment(p):
        # pi^2 times the half-interval moment of Lambda t^(2p) s.
        return Fraction(32, 2*p+1)*sum(
            (-1)**k*comb(p, k)*Fraction(prod(range(2, 2*k+5, 2)),
                                        (2*k+3)*prod(range(1, 2*k+6, 2)))
            for k in range(p+1))

    a = [moment(i) for i in range(5)]
    stiff = a[0]+6*a[2]-16*a[3]+9*a[4]
    mass = a[1]-3*a[2]+3*a[3]-a[4]
    return 8*(1+ALPHA)*(7+ALPHA)/(3*np.pi), stiff/mass


def spectrum(count, order):
    """Both parities on the doubled cap in the weighted energy domain."""
    t, w = roots_legendre(order)
    s, weight = polar(np.arccos(abs(t)))
    d, f, grad = modes(t, w/2, weight, count)
    area = w*weight*s**2/2
    projection = f.T@(area[:, None]*f)
    stiffness = grad.T@(area[:, None]*grad)+8*f.T@((w*weight/2)[:, None]*f)
    require(np.max(abs(projection-np.eye(count))) < 1.e-9 and
            np.max(abs(stiffness-np.diag(d))) < 1.e-8, "shear form")
    return d[:4]


def audit(depth, parent, coupled):
    """Test the weighted Einstein tensor and the shift on the saved contact."""
    require(float(coupled["results"]["local"]["v0"]) > 0, "saved contact sector")
    record = depth["results"]["transport"]
    radius = parent["results"]["radial"]["radius"]*ZETA
    omega = parent["results"]["contact"]["angular_frequency"]*ZETA
    budget = max(record["budgets_RH"].values())
    low, high = first_odd_bounds()
    next_low = 8*(3+ALPHA)*(9+ALPHA)/(3*np.pi)
    d = spectrum(24, 161)
    require(np.max(abs(d-spectrum(16, 129))) < 2.e-9, "shear refinement")
    require(omega**2 < low < d[1] < float(high) < 4*omega**2 < next_low,
            "free odd detuning")
    values = momentum_cost(parent)
    require(np.max(abs(values-momentum_cost(parent, 96))) < 1.e-10, "shift refinement")
    angular, moment, test, bound, cost, log_coeff = values
    require(bound > 2.5*budget and log_coeff > .11, "polar and momentum cost")

    def num(x):
        return round(float(x), 11)

    return dict(
        scope="frozen weighted Einstein tensor sector and separate angular shift test",
        assumptions=["K_F5=1, R_F=2R, W=Lambda on both caps", "fixed round spatial background",
                     "opposite projected generator follows the probability of the doublet"],
        inertia=num(inertia(radius)), shear_exponent=num(ALPHA),
        squared_frequencies=list(map(num, d)), initial_rotation=num(omega),
        first_odd_lower=num(low), trial_odd_upper=str(high), next_odd_lower=num(next_low),
        free_odd_resonance_at_first_or_second_harmonic=False,
        shift=dict(transverse_generator=num(angular), test_moment=num(moment),
                   test_stiffness=num(test), lower_bound_RH=num(bound), cost_RH=num(cost),
                   larger_impulse_RH=num(budget), cost_over_larger_impulse=num(cost/budget),
                   log_coefficient_eta=num(log_coeff), log_coefficient_tau=num(log_coeff/ZETA),
                   smooth_tip=False, incremental_cost=False),
        torsion_completion=False, full_constraints_solved=False, recovery_proved=False,
        physical_prediction=False, empirical_reference=None, relative_error=None)
