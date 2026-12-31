"""Frame reaction about a localized center with the spin and one-form shift vertices."""
import numpy as np
from scipy.special import roots_legendre
from numpy.polynomial.legendre import legvander, legder, legval

from . import differential_charge as dc, localization_field as field, return_contact as rc
from .gap_metric import require


def quadrature(order):
    """Angular probability Haar measure, split exactly at the two packet edges."""
    z, w = roots_legendre(order)
    ends = [0., np.pi/3, np.pi/2, np.pi]
    theta, weights = [], []
    for a, b in zip(ends, ends[1:]):
        x = a+(z+1)*(b-a)/2
        theta.append(x)
        weights.append(w*(b-a)/np.pi*np.sin(x)**2)
    return np.concatenate(theta), np.concatenate(weights)


def packets(t):
    return np.maximum(np.array([t-.5, -t]), 0.)


def source(t, weights):
    """Effective angular generator per Haar measure for a point-fixing rotation."""
    f = packets(t)
    slopes = np.array([1., -1.])
    return 4*(1-t**2)/3*((weights[0]@f**4-weights[1])+t*((weights[0]*slopes)@f**3))


def flux(theta, weights, order):
    """Integral between t=cos(theta) and the added center, avoiding polar cancellation."""
    z, w = roots_legendre(order)

    def segment(lo, hi):
        x = lo+(hi-lo)*(1+z[:, None])/2
        t = np.cos(x)
        val = source(t.ravel(), weights).reshape(t.shape)
        return (hi-lo)/np.pi*(w@(np.sin(x)**2*val))

    edge = np.pi/3
    first = segment(0., edge)[0]
    return np.where(theta < edge, segment(0., theta),
                    np.where(theta < np.pi/2, first+segment(edge, theta),
                             -segment(theta, np.pi)))


def kinetic(sol, t):
    """Depth and direction average of |K|² |dt|² for the axial Killing field."""
    pat = sol.contact
    w = pat.caps.weight*np.cos(pat.caps.x)**2
    h = pat.samples()[0]
    ratio = (h[:, 2]/h[:, 0])**2
    d = 1/ratio-1
    R = 1-t*t
    return R**2*((w@(2/3+2*d/15))+R*(w@((ratio-1)*(8/15+8*d/105))))


def electric(sol, t):
    """Quadratic velocity relaxation of both canonical one-forms."""
    pat = sol.contact
    _, a, b, c, d, *_ = rc.unpack(pat.pose)
    h = pat.samples()[0]
    p, e = pat.caps.weight, pat.caps.basis
    R = 1-t*t
    uy = p/h[:, 0]**2
    dz = p/h[:, 2]**2-uy
    cost, mixed, constant, grad = 0., 0., 0., np.zeros_like(t)
    for pos, vel in [(a, b), (c, d)]:
        u, _, ell = pos.T@e
        y = vel[:, 1]@e
        eta = h[:, 1]**2*y-pat.omega*u
        cost += uy@eta**2
        mixed += uy@(eta*u)
        constant += uy@u**2
        grad += ((uy@u**2)*(R**3/15+t*t*R**2/3)
                 +(dz@u**2)*(R**3/35+t*t*R**2/15)
                 +(uy@ell**2)*(8*R**3/15)+(dz@ell**2)*(8*R**3/105))
    return cost, mixed, constant, grad


def relaxed(sol, t, w, generator, degree):
    """Minimize over *every* velocity column first, then test polynomial shifts."""
    pat = sol.contact
    inertia = 2*np.pi**2*pat.r*pat.ratio**2
    H = inertia*kinetic(sol, t)/2
    cost, mixed, constant, grad = electric(sol, t)
    basis = legvander(t, degree)
    slope = legval(t, legder(np.eye(degree+1))).T
    mean = basis-(t*(1-t*t)/3)[:, None]*slope
    operator = (basis.T@(w[:, None]*mean)+mean.T@(w[:, None]*basis)
                -basis.T@(w[:, None]*basis))*constant
    operator += slope.T@((w*(H+grad))[:, None]*slope)
    rhs = (generator*w)@basis-mixed*(w@mean)
    optimum = np.linalg.solve(operator, rhs)
    lower = .5*(rhs@optimum-cost)
    field = .5*((w*H)@(slope@optimum)**2)
    return lower, field, optimum


def gauss_bound(sol, cutoff=16):
    """Upper bounds on the longitudinal storage and its axial shift cross term."""
    _, a, aa = field.coefficients(cutoff)
    _, b, bb = field.coefficients(cutoff, True)
    q = b-a
    n = np.arange(1, cutoff+1)
    tail = max(0., aa+bb-q@q)
    potential = np.sum(q[1:]**2/(n*(n+2)))+tail/((cutoff+1)*(cutoff+3))
    bound = .5*field.angular_ceiling(sol)*potential
    pat = sol.contact
    h = pat.samples()[0]
    p = pat.caps.weight
    inertia = 2*np.pi**2*pat.r*pat.ratio**2
    y = rc.unpack(pat.pose)[1]
    axial = y[:, 2]@pat.caps.basis
    residual = p@(axial**2/np.min(h, axis=1)**2)
    base = kinetic(sol, np.array([0., np.sqrt(.5)]))
    minimum = min(base[0], 8*base[1]-base[0])
    return bound, 2*residual/(inertia*minimum)


def profile(sol, transfer, order=64):
    """Constraint, launch acceleration and cost bounds for an occupation split."""
    pat = sol.contact
    spin, current, _ = dc.coefficients(sol)
    signed = np.array([spin[0, 2]-(1-transfer)*spin[1, 2], -transfer*spin[1, 2]])
    theta, w = quadrature(order)
    t = np.cos(theta)
    raw = packets(t)**4
    norm = raw@w
    density = raw/norm[:, None]
    coeff = (signed/norm, signed.sum())
    generator = source(t, coeff)
    inertia = 2*np.pi**2*pat.r*pat.ratio**2
    G = kinetic(sol, t)
    R = 1-t*t
    B = flux(theta, coeff, order)
    slope = np.pi*B/(inertia*np.sin(theta)*G)
    energy = inertia/4*((w*G)@slope**2)
    wt = sol.dx*sol.material.P
    h = pat.samples()[0]
    ratio = h[:, 2]/h[:, 0]
    v = (wt/(np.cos(pat.caps.x)*pat.ratio))@(1/h)
    shape = (wt@(8*ratio+2/ratio))/15
    density[1] = (1-transfer)*density[0]+transfer*density[1]
    extra = -.5*v[0]*shape*(density@(R**2*slope*w))*current[:, 2]
    free = -(v@v)*(density@(w*t))
    edges = flux(np.array([np.pi/3, np.pi/2]), coeff, order)
    trials = [relaxed(sol, t, w, generator, n)[0] for n in (2, 6, 12, 24)]
    require(abs(w@generator) < 1.e-10 and min(np.diff(trials)) > 0., "angular test spaces")
    return dict(enclosed_generator=edges.round(9).tolist(), shift_energy=round(energy, 10),
                centroid_acceleration_base=free.round(9).tolist(),
                centroid_acceleration_shift=extra.round(9).tolist(),
                test_moments=(np.stack([t, t*t-1/6, t**3])@(w*generator)).round(9).tolist(),
                velocity_relaxed_floors=np.round(trials, 10).tolist())


def audit(localization, sol):
    """Compare fixed, freely relaxed and common Gauss constrained momenta."""
    saved = localization["results"]["field"]
    electric_upper, ratio = gauss_bound(sol)
    electric_cost = saved["packet_cost"][-1]
    require(saved["inner_charge"] == -1 and saved["total_charge"] == 0 and
            electric_cost < electric_upper < .016 and ratio < 1.e-22, "same signed launch")
    trials = {}
    for value, label in [(0., "together"), (.5, "half"), (1., "apart")]:
        trial = profile(sol, value)
        cross = value*np.sqrt(ratio*electric_upper)
        trial["gauss_constrained_upper"] = round(
            (np.sqrt(trial["shift_energy"])+cross)**2+value**2*electric_upper, 10)
        trials[label] = trial
    together, half, apart = trials.values()
    slope = (3*apart["gauss_constrained_upper"]-4*half["velocity_relaxed_floors"][-1]
             +together["gauss_constrained_upper"])
    saving = together["velocity_relaxed_floors"][-1]-apart["gauss_constrained_upper"]
    require(slope < -.03 and saving > .24 and apart["velocity_relaxed_floors"][-1] > .09,
            "cost falls toward a separated return")
    return dict(status="conditional point-fixing angular response on the saved contact",
                assumptions=["held wave positions, shape and depth law, no additional seed spin",
                             "weighted shift for depth-independent axial rotations about the child",
                             "real compact packet split, common electric Gauss constraint only",
                             "angular spinor Lie derivative, no independent normal spin flow"],
                energy_unit="rH", degrees=[2, 6, 12, 24], profiles=trials,
                electric_upper=round(electric_upper, 10), longitudinal_norm_ratio_below=1.e-22,
                endpoint_derivative_upper=round(slope, 8), separation_saving_lower=round(saving, 8),
                fixed_velocity_separated_with_electric=round(apart["shift_energy"]+electric_cost, 9),
                transport_derived=False, stationary_balance=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
