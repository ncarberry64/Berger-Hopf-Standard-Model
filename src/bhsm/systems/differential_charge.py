"""Gauss flux, local spin and the cost of separating the two signed occupations."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.special import roots_legendre

from . import mixed_induction as mi, return_contact as rc
from .gap_metric import require


def coefficients(sol):
    """Signed spatial readings for one occupied and one subtracted projector."""
    delta = rc.unpack(sol.contact.pose)[0]
    eigen, vec = np.linalg.eigh(delta)
    require(np.max(abs(eigen-[-1, 0, 0, 1])) < 1.e-10, "one signed pair")
    pair = [np.outer(v, v.conj()) for v in (vec[:, -1], vec[:, 0])]
    spin = np.array([mi.expect(p, mi.S)/2 for p in pair])
    current = np.array([mi.expect(p, mi.Q) for p in pair])
    require(spin[0, 2] < 0 < spin[1, 2], "opposite axial readings")
    split = np.array([spin[1, 2], -spin[0, 2]])/(spin[1, 2]-spin[0, 2])
    return spin, current, split


def mass(f):
    return f*(15-10*f*f+3*f**4)/8


def remainder(f):
    """Stable evaluation of 1 - mass(f) at either end of a cap."""
    return (1-f)**3*(8+9*f+3*f*f)/8


def inverse(u):
    if u == 1.:
        return 1.
    return brentq(lambda t: mass(t)-u, 0., 1.)


def integrate(fun, a, b, n):
    x, w = roots_legendre(n)
    return (b-a)/2*(w@fun((a+b)/2+(b-a)/2*x))


def floor(q, alpha, density_max, normalization, n=64):
    """Any symmetric cut, negative enclosed charge of magnitude q and fixed axial reading."""
    require(0 <= q <= 1 and 0 < alpha < 1 and density_max > 2/np.pi, "admissible cut")
    beta = 1-alpha
    mid, end = inverse(beta*q), inverse(q)

    def weight(f):
        return .5/(normalization*density_max*(1-f*f)*np.cos(f/density_max)**3)

    inside = integrate(lambda f: weight(f)*(mass(f)/beta)**2, 0., mid, n)
    outside = integrate(lambda f: weight(f)*((remainder(f)-(1-q))/alpha)**2, mid, end, n)
    return inside+outside


def capacity(sol, alpha, budget, n=64):
    """Test the saved cut, a collar of the same depth, and the best possible cut."""
    pat = sol.contact
    x = pat.caps.x
    N = rc.radial.CAP*pat.r*pat.ratio
    norm = pat.ratio*N
    mat = sol.material
    density_max = float(CubicSpline(x, mat.density)(0.))
    beta = 1-alpha
    label = CubicSpline(np.r_[0., x, np.pi/2], np.r_[0., mat.F, 1.])
    a, b = np.pi/8, np.pi/4

    def kernel(y):
        return .5/(norm*(1-label(y)**2)*np.cos(y)**3)

    unit = integrate(kernel, a, b, n)
    limit = brentq(lambda y: integrate(kernel, a, y, n)-budget, a, b)
    cut = brentq(lambda y: mass(label(y))-beta, 0., np.pi/2)
    # For a unit charge both occupation bounds saturate. Cancel the vanishing
    # 1-F factor before evaluating the outer energy at very small tip distance.
    inside = integrate(lambda y: kernel(y)*(mass(label(y))/beta)**2, 0., cut, n)

    def exterior(y):
        f = label(y)
        return ((1-f)**5*((8+9*f+3*f*f)/(8*alpha))**2
                /(2*norm*(1+f)*np.cos(y)**3))

    actual = inside+integrate(exterior, cut, np.pi/2, n)
    unit_floor = floor(1., alpha, density_max, norm, n)
    limit_q = brentq(lambda q: floor(q, alpha, density_max, norm, n)-budget, 0., 1.)
    return dict(normalization=norm, density_max=density_max, inner_cut=a, outer_cut=b,
                unit_collar_energy=unit, max_collar_charge=np.sqrt(budget/unit),
                farthest_unit_collar_end=limit, unique_unit_cut=cut,
                fixed_axial_cut_bound=min(mass(label(a))/beta, remainder(label(a))/alpha),
                fixed_axial_collar_bound=min(mass(label(a))/beta, remainder(label(b))/alpha),
                fixed_axial_unit_floor=unit_floor, fixed_axial_unit_energy=actual,
                fixed_axial_any_cut_upper=limit_q)


def audit(renewal, sol):
    """Conditional diagnostics. No impulse or history is integrated again."""
    require(abs(sol.contact.ratio-renewal["results"]["joint"]["effective_radius_ratio"]) < 1.e-7,
            "same differential")
    budget = max(row["energy"] for row in renewal["results"]["profile"]["impulses"])
    spin, current, split = coefficients(sol)
    angular, response = -split@spin, split@current
    require(abs(angular[2]) < 1.e-12 and angular[0] < -.026 and response[2] < -.998,
            "loss of local vector balance on separation")
    coarse = capacity(sol, split[0], budget, 48)
    fine = capacity(sol, split[0], budget, 96)
    require(max(abs(fine[k]-coarse[k]) for k in fine) < 1.e-8, "Gauss quadrature")
    require(0 < fine["fixed_axial_collar_bound"] < .08 < fine["max_collar_charge"] < .42
            and budget < fine["fixed_axial_unit_floor"] < fine["fixed_axial_unit_energy"]
            < fine["unit_collar_energy"], "charged collar costs")
    return dict(status="conditional Gauss and local spin constraints",
                assumptions=["one electron-sign generator and one subtracted reference state",
                             "fixed instantaneous cap geometry, common five-dimensional Maxwell coefficient",
                             "additional electrostatic energy alone compared with the larger impulse",
                             "profile bounds also keep the two signed directions and axial density fixed"],
                energy_unit="rH", charge_unit="magnitude of assigned electron generator",
                budget=budget, original_charge_each_depth=0, original_total_charge=0,
                original_current=(current[1]-current[0]).round(10).tolist(),
                occupied_and_subtracted_spins=spin.round(10).tolist(),
                split=split.round(12).tolist(), current_change_per_charge=response.round(10).tolist(),
                spin_change_per_charge=angular.round(10).tolist(),
                negative_charge_bounds={k: round(float(v), 10) for k, v in fine.items()},
                localized_charge_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
