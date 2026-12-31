"""Which complete passing paths can support the saved smooth charged state?

Work on the probability square p = X+Y, q = X-Y of conserved Hopf projections.
No change to the charged solution, metric, supplied pressure, or total ray energy.
"""
from math import comb
import numpy as np
from numpy.polynomial import legendre as lg
from scipy.special import roots_legendre

from .gap_metric import require
from .selection_rays import intensity, sky


def _grid(order):
    x, w = roots_legendre(order)
    return x, w/2


def _orthogonal(x, degree):
    return lg.legvander(x, degree)*np.sqrt(1+2*np.arange(degree+1))


def _free(c):
    i, j = np.indices(c.shape)
    return np.where((abs(i-j) > 2) & (i % 2 == 0), c, 0.)


class Population:
    """The old exactly symmetric population plus an invisible pressure correction."""

    def __init__(self, base, correction):
        self.base = base
        self.coeff = np.asarray(correction, float)
        require(np.array_equal(_free(self.coeff), self.coeff), "preserve the stress band and exchange symmetry")
        self.dp, self.dq = (lg.legder(self.coeff, axis=j) for j in range(2))

    def directional_intensity(self, bath, x, y):
        f, fx, fy = intensity(self.base, bath, x, y)
        p, q = x+y, x-y
        u, v = lg.legval2d(p, q, self.dp), lg.legval2d(p, q, self.dq)
        return f+lg.legval2d(p, q, self.coeff), fx+u+v, fy+u-v

    def signed(self, x, y):
        return self.base.signed(x, y)-lg.legval2d(x+y, x-y, self.coeff)


def _dual(x, w, field, degree):
    """Positive dual witness for the three-quarter moment with a finite stress band."""
    i, j = np.indices((degree+1, degree+1))
    ix, jx = np.where((abs(i-j) <= 2) & (i % 2 == 0))
    v = _orthogonal(x, degree)
    basis = (v[:, None, ix]*v[None, :, jx]).reshape(-1, len(ix))
    weights = np.outer(w, w).ravel()
    target = basis.T@(weights*field.ravel())
    coef = np.zeros_like(target)
    coef[0] = 1.
    for _ in range(12):
        g = basis@coef
        require(g.min() > 0., "positive test function")
        residual = basis.T@(weights*g**-4)-target
        if max(abs(residual)) < 3.e-14:
            break
        coef += np.linalg.solve(basis.T@((4*weights*g**-5)[:, None]*basis), residual)
    require(max(abs(residual)) < 3.e-14, "stationary dual equations")
    leg = np.zeros(i.shape)
    leg[ix, jx] = coef*np.sqrt((2*ix+1)*(2*jx+1))
    return leg, g.reshape(field.shape)


def _verify(primal, dual, degree=16, order=180):
    """Integral bounds in exact arithmetic, evaluated with floating point coefficients."""
    x, w = _grid(order)
    v = lg.legvander(x, len(primal)-1)
    u = v[:, :len(dual)]
    f, g = v@primal@v.T, u@dual@u.T
    r = abs(dual).sum()-abs(dual[0, 0])+abs(dual[0, 0]-1)
    low = 2*primal[0, 0]-abs(primal).sum()
    require(low > 0 and r < .25, "Legendre coefficient bounds")
    # Polynomial Gauss integral and a uniform remainder for (1+(g-1))^-3.
    require(2*order > max(degree*(len(dual)-1), 2*(len(primal)-1+4*(len(dual)-1))),
            "resolve both polynomials")
    series = np.polynomial.polynomial.polyval(1-g, [comb(i+2, 2) for i in range(degree+1)])
    tail = comb(degree+3, 2)*r**(degree+1)/(1-r*(degree+4)/(degree+2))
    upper = .75*(w@(f*g)@w)+.25*(w@series@w+tail)
    diff2 = w@((f*g**4-1)**2)@w
    gap = (3/32)*min(low, (1+r)**-4)**(-1.25)*diff2/(1-r)**8
    direct = w@f**.75@w
    require(abs(upper-direct) <= gap+.5*tail+1.e-12, "dual and feasible integrals agree")
    return dict(upper=upper, lower=upper-gap-.5*tail, feasible=direct,
                polynomial_remainder=tail, taylor_gap=gap, dual_radius=r, floor=low)


def fit(flux, bath, degree=16, order=90):
    """Determine two completions with no knowledge of growth or measured electron data."""
    x, w = _grid(order)
    p, q = np.meshgrid(x, x, indexing="ij")
    original = bath-flux.signed((p+q)/2, (p-q)/2)
    energy = w@original@w
    field = original/energy
    n = 34  # maximum polynomial degree of the archived three Chebyshev functions after substitution
    require(max(2*flux.even.degree(), 2*flux.odd.degree()+1, 2*flux.cross.degree()+2) <= n,
            "stationary polynomial degree")
    v = lg.legvander(x, n)*w[:, None]*(1+2*np.arange(n+1))
    i, j = np.indices((n+1, n+1))
    ref = v.T@(field-1)@v
    ref[(i+j > n) | (i % 2 != 0)] = 0.
    ref[0, 0] = 1.
    dual, g = _dual(x, w, field, degree)
    correction = _free(v.T@(g**-4-field)@v)
    stationary = ref+correction
    info = _verify(stationary, dual)
    simple = -_free(ref)
    cases = {}
    for name, step in (("least_variance", simple), ("max_inventory", correction)):
        c = ref+step
        floor = (2*c[0, 0]-abs(c).sum())*energy
        require(floor > 0., "positive on the full orbit square")
        values = field+lg.legvander(x, n)@step@lg.legvander(x, n).T
        cases[name] = dict(polynomial_floor=floor, inventory=w@values**.75@w,
                           relative_rms=np.sqrt(w@(values-1)**2@w),
                           flux_change_rms=energy*np.sqrt(w@(values-field)**2@w))
    return (Population(flux, energy*simple), Population(flux, energy*correction),
            dict(energy=energy, archived_inventory=w@field**.75@w, dual=info, populations=cases))


def _moment_error(pop):
    """Cross-check against direct sky integration at generic latitudes on both hemispheres."""
    (r, v, t), w = sky(38)
    probes = [np.ones_like(v), r, v, t, r*r, r*v, r*t, v*v, v*t, t*t]
    m = np.array(probes)*w
    err = 0.
    for y in (0., .07, .26, .5, .78, .95, 1.):
        x, z = np.sqrt(y)*v, np.sqrt(1-y)*t
        err = max(err, max(abs(m@(pop.signed(x, z)-pop.base.signed(x, z)))))
    return err


def inventory(energy, upper, ambient):
    """Necessary budgets. Complete elastic histories have no source or sink of paths."""
    controls = {}
    # Lower bounds from the earlier binomial estimate, this time for the entire stress band.
    for name, b, d in (("uniform", 0., 0.), ("rigid", 30., 30.), ("matched", 30., 80/3)):
        low = 1.-3/32*(b*b+d*d)/(6*(energy**2-max(b, d)**2))
        controls[name] = dict(initial_lower=low, min_energy_factor=(low/upper)**(4/3),
                              minimum_missing_fraction=1.-upper/low)
    return dict(equal_energy_launch=controls, homogeneous_optical_energy=ambient,
                optical_energy_change=energy-ambient,
                original_surface_inventory_deficit=1.-upper*(energy/ambient)**.75)


def audit(a, state):
    bath = 4.5/a.lam
    low, high, report = fit(state[3], bath)
    _, check, again = fit(state[3], bath, degree=20, order=112)
    delta = state[1][-1]
    ambient = bath/(1+(a.lam/3)*delta/1.5)
    report["budget"] = inventory(report["energy"], report["dual"]["upper"], ambient)
    report["refined_dual"] = again["dual"]
    error = max(_moment_error(low), _moment_error(high))
    require(error < 1.e-9, "direct local stress integration")
    report.update(local_moment_error=error, coefficient_refinement=abs(high.coeff-check.coeff).sum(),
                  energy_error=abs(report["energy"]-(bath-a.w@state[2]["energy"])),
                  assumptions=["complete stationary paths on the smooth optical parent",
                               "intensity depends on both conserved angular momentum ratios",
                               "fixed local charged and electromagnetic fields, metric and required ray stress",
                               "no particle production or absorption in the elastic inventory comparison"],
                  flow_selected=False, comparison_only=True)
    return low, high, report
