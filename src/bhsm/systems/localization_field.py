"""Angular Gauss response of the finite, depth-weighted parent."""
import numpy as np
from scipy.linalg import solve
from scipy.special import roots_legendre

from . import return_contact as rc
from .gap_metric import require


def rule(left, right, nodes=192):
    z, w = roots_legendre(nodes)
    t = (left+right+(right-left)*z)/2
    return t, w*((right-left)/np.pi)*np.sin(t)**2


def coefficients(cutoff, outside=False, power=2):
    """Real unit zonal amplitude and the scalar harmonics of its density."""
    t, w = rule(np.pi/2, np.pi) if outside else rule(0., np.pi/3)
    raw = (-np.cos(t) if outside else np.cos(t)-.5)**power
    amp = raw/np.sqrt(w@(raw*raw))
    basis = np.sin(np.outer(np.arange(1, cutoff+2), t))/np.sin(t)
    return basis@(w*amp), basis@(w*amp**2), w@(amp**4)


def green(sol, cutoff, levels=32):
    """Projected electrostatic inverse for scalar degree n and twice Hopf weight k."""
    pat, mat, dx = sol.contact, sol.material, sol.dx
    x = pat.caps.x
    s, zeta = np.cos(x), pat.ratio
    h = pat.samples()[0]
    w = dx*mat.lam*s
    norm = rc.radial.CAP*pat.r*zeta**2
    idx = 2*np.arange(levels)
    e = np.cos(np.outer(x, idx))
    grad = -np.sin(np.outer(x, idx))*idx
    b = (dx*mat.P)@e
    radial = grad.T@((w*s**2)[:, None]*grad)
    angular = e.T@((w/h[:, 0]**2)[:, None]*e)
    anisotropy = e.T@((w*(1/h[:, 2]**2-1/h[:, 0]**2))[:, None]*e)
    table = np.zeros((cutoff+1, cutoff+1))
    for n in range(1, cutoff+1):
        for k in range(n%2, n+1, 2):
            L = radial+n*(n+2)*angular+k*k*anisotropy
            field = solve(L, b, assume_a="pos")
            table[n, k] = b@field/norm
    return table


def angular_ceiling(sol):
    """Coefficient of 1/[n(n+2)] from dropping the radial gradient."""
    pat = sol.contact
    h = pat.samples()[0]
    norm = rc.radial.CAP*pat.r*pat.ratio**2
    return (pat.caps.weight@(pat.layer**2*np.max(h, axis=1)**2))/norm


def zonal_energies(table, power=2):
    nmax = len(table)-1
    _, a, norm_a = coefficients(nmax, False, power)
    _, b, norm_b = coefficients(nmax, True, power)
    spectrum = np.array([np.mean(table[n, abs(np.arange(-n, n+1, 2))])
                         for n in range(nmax+1)])
    charge = b-a
    return .5*spectrum*charge**2, norm_a+norm_b-charge@charge, spectrum


def collar(sol, inner=np.pi/3, outer=np.pi/2):
    """Energy required by a unit flux across every cut, including nonzonal sources."""
    pat = sol.contact
    h = pat.samples()[0]
    conductance = pat.caps.weight@np.mean(h**-2, axis=1)
    norm = rc.radial.CAP*pat.r*pat.ratio**2
    return np.pi*(1/np.tan(inner)-1/np.tan(outer))/(4*norm*conductance)


def curvatures(table):
    """Second derivative when the compensating cloud translates along a principal axis."""
    cutoff = len(table)-1
    _, a, norm_a = coefficients(cutoff)
    _, b, norm_b = coefficients(cutoff, True)
    sums = np.zeros((2, 2))
    for n in range(1, cutoff+1):
        k = np.arange(-n, n+1, 2)
        weights = np.stack([(n*(n+2)-k*k)/2, k*k])
        sums += np.outer([a[n]*b[n], a[n]**2], weights@table[n, abs(k)]/(n+1))
    return sums, np.array([norm_a-a@a, norm_b-b@b])


def audit(differential, sol):
    previous = differential["results"]["charge"]
    require(previous["original_charge_each_depth"] == 0 and
            differential["results"]["joint"]["possible_local_characters"]["arrival"]["charge"] == -1,
            "neutral launch with signed unit charge")
    budget = previous["budget"]
    cap = collar(sol)
    cost, curve = [], []
    for levels in (16, 32, 48):
        t = green(sol, 32, levels)
        spectrum, tail, _ = zonal_energies(t)
        d2, left = curvatures(t)
        cost.append(float(spectrum.sum()))
        curve.append(d2)
    err = angular_ceiling(sol)
    require(0 < tail < 1.e-6 and min(left) > 0 and budget < cap < min(cost) and
            np.ptp(cost) < 1.e-7 and np.max(np.ptp(curve, axis=0)) < 1.e-6 and
            np.max(d2[0]) < -.002 and np.min(d2[1]) > .038, "angular field scales")
    return dict(status="conditional electrostatic separation on the saved geometry",
                assumptions=["signed unit pair, common folded depth profile for packet examples",
                             "contact metric and material fixed, longitudinal field only",
                             "full-depth angular cut, normalized Haar measure, energy rH"],
                input_unit=-1, inner_charge=-1, total_charge=0, collar_degrees=[60, 90],
                budget=budget, collar_floor=round(cap, 11), collar_to_budget=round(cap/budget, 7),
                budget_charge_ceiling=round(np.sqrt(budget/cap), 9),
                levels=[16, 32, 48], last_degree=32, packet_cost=np.round(cost, 12).tolist(),
                packet_to_budget=round(cost[-1]/budget, 7),
                first_four_contributions=spectrum[1:5].round(11).tolist(),
                curvature_axes=["transverse", "axial"], separated_curvature=d2[0].round(10).tolist(),
                identical_coincident_curvature=d2[1].round(10).tolist(),
                largest_curvature_change=round(float(np.max(np.ptp(curve, axis=0))), 12),
                angular_ceiling_factor=round(err, 10),
                omitted_density_squared=round(tail, 13),
                tail_cost_estimate=round(err*tail/(2*33*35), 16),
                tail_curvature_estimate=round(err*np.sqrt(np.prod(left)), 14),
                physical_prediction=False, empirical_reference=None, relative_error=None)
