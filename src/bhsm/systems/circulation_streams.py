"""Recover a time-independent parent flux from stress and momentum on the optical slice."""
import numpy as np
from numpy.polynomial import Chebyshev

from .gap_metric import require


def bound(poly):
    return sum(abs(poly.coef))


class Flux:
    """Inversion using the two conserved phase momenta of each passing null ray."""
    def __init__(self, a, f, degree=16):
        y = self.y = a.y
        self.weights = a.w
        def fit(values):
            return Chebyshev.fit(y, values, degree, domain=[0., 1.])
        # The reflection fixes the second pressure and the opposite momentum.
        t = Chebyshev([.5, .5], domain=[0., 1.])
        difference = fit((f["p11"]-f["pressure"])/y)
        d = t*difference
        r = (difference/2).integ(lbnd=.5)+.5*fit(f["pressure"])(.5)
        self.even = 3*r+4*d+2*t*d.deriv()
        j = fit(f["flow1"]/np.sqrt(y))
        self.odd = 3*j+2*t*j.deriv()
        h = fit(f["p12"]/np.sqrt(y*(1-y)))
        b = 5*h+2*t*h.deriv()
        self.cross = 3*b+2*t*b.deriv()
        self.errors = self.check(f)
        # |l1| + |l2| <= 1 and |l1*l2| <= 1/4.
        small = [bound(p.convert(domain=[0., .25])) for p in (self.even, self.cross)]
        self.bath = bound(self.even)+small[0]+bound(self.odd)+(bound(self.cross)+small[1])/8

    def signed(self, l1, l2):
        u, v = l1*l1, l2*l2
        return (self.even(u)+self.even(v)+l1*self.odd(u)-l2*self.odd(v)
                +.5*l1*l2*(self.cross(u)+self.cross(v)))

    def check(self, f):
        """Forward integration in the conserved directions, without differentiating pressure."""
        y = self.y
        z = 1-y
        x, w = np.polynomial.legendre.leggauss(len(self.cross.coef)+5)
        t, w = (x+1)/2, w/2
        def moments(u):
            v = u[:, None]*t**2
            a, b = self.even(v), self.odd(v)
            return (a@(w*(1-t*t)/2), a@(w*t*t), np.sqrt(u)*(b@(w*t*t)),
                    self.cross(v)@(w*t*t*(1-t*t)/2))
        r1, a1, j1, c1 = moments(y)
        r2, a2, j2, c2 = moments(z)
        return dict(normal=max(abs(r1+r2-f["pressure"])), first=max(abs(a1+r2-f["p11"])),
                    second=max(abs(a2+r1-f["p22"])), shear=max(abs(.5*np.sqrt(y*z)*(c1+c2)-f["p12"])),
                    flow1=max(abs(j1-f["flow1"])), flow2=max(abs(-j2-f["flow2"])))


def metric(a, scalar, gamma, order=16):
    """Solve the stationary trace with mean conformal scale one. Keep small changes scaled."""
    k = np.arange(1, order+1)
    pol = a.v[:, 1:order+1]
    coeff = np.zeros(order)
    spectrum = 4*k*(k+1)
    for i in range(8):
        u = pol@coeff
        s = 1+gamma*u
        h = a.mu*scalar+18*gamma*u*u+6*gamma**2*u**3
        delta = -(a.w@h)/(4*(a.w@s**3))
        trial = pol.T@(a.w*(h+4*delta*s**3))/(6*(spectrum-2))
        if max(abs(trial-coeff)) < 1.e-20:
            break
        coeff = trial
    du = a.dv[:, 1:order+1]@coeff
    lap = -pol@(spectrum*coeff)
    defect = max(abs(6*(-lap-2*u)-h-4*delta*s**3))
    require(defect < 1.e-13, "optical trace")
    return u, du, lap, delta


def corrections(a, state, gamma):
    """Scaled Einstein source with constant density 3/(2 gamma) removed."""
    u, du, lap, delta = state
    s = 1+gamma*u
    y = a.y
    m = 2*u+gamma*u*u
    grad2 = 4*y*(1-y)*du*du
    energy = -1.5*gamma*m*m-2*s*lap+gamma*grad2-delta*s**4
    common = m*(1.5*s*s+.5)+delta*s**4+2*s*lap-gamma*grad2
    return dict(energy=energy, pressure=common-2*s*(lap-2*(1-2*y)*du)+4*gamma*grad2,
                p11=common-4*s*(1-y)*du, p22=common+4*s*y*du)


def response(a, gamma, degree=16):
    """Recover positive streams for the complete stress and momentum after trace adjustment."""
    from .circulation_stress import balance, tensor
    c, eigen, _ = a.solve()
    f = tensor(a, c, eigen)
    for _ in range(3):
        state = metric(a, f["scalar"], gamma, degree)
        s = 1+gamma*state[0]
        c, eigen, _ = a.solve(s)
        f = tensor(a, c, eigen)
    geom = corrections(a, state, gamma)
    target = {key: value-geom.get(key, 0.) for key, value in f.items()}
    flux = Flux(a, target, degree)
    trace = target["energy"]-target["pressure"]-target["p11"]-target["p22"]
    err = max(max(balance(a, f, s, gamma*state[1]).values()), max(flux.errors.values()),
              max(abs(trace)))
    require(err < 1.e-8, "moment inversion")
    return f, state, target, flux, c


def minimum(target):
    """Pointwise lower bound on the required isotropic level from the first phase."""
    h, p, j = (target[k] for k in ("energy", "p11", "flow1"))
    return max((h+3*p+np.sqrt((h-3*p)**2+12*j*j))/2)


def crossings(flux, bath, y=.5, order=48):
    """One-way optical energy across a cut and the normal pressure of both directions."""
    t, w = np.polynomial.legendre.leggauss(order)
    v = (t+1)/2
    phi = np.arange(4*order)*np.pi/(2*order)
    tangent = np.sqrt(1-v[:, None]**2)
    l1 = np.sqrt(y)*tangent*np.cos(phi)
    l2 = np.sqrt(1-y)*tangent*np.sin(phi)
    avg = bath-flux.signed(l1, l2).mean(axis=1)
    return np.sqrt(4*y*(1-y))*((w*v)@avg)/4, (w*v*v)@avg/2


def audit(a, streams):
    from .circulation_moving import Linked
    require("null streams" in streams["results"]["streams"]["assumptions"],
            "saved stream convention")
    gamma = a.lam/3
    bath = 1.5/gamma
    f, state, target, flux, c = response(a, gamma)
    u, du, lap, delta = state
    alt = Linked(a.electron, a.n, order=18, grid=160)
    _, other, _, refined, cc = response(alt, gamma, degree=20)
    require(abs(a.contrast(c)-alt.contrast(cc)) < 1.e-9 and
            abs(other[-1]-delta) < 1.e-16 and abs(flux.bath-refined.bath) < 1.e-5
            and minimum(target) < flux.bath < bath, "positive parent distribution")
    passage, normal = crossings(flux, bath)
    require(passage > 0 and normal > 0 and
            abs(passage-crossings(refined, bath, order=64)[0]) < 1.e-7,
            "balanced forward flux")
    # Display a smaller set of sampled points on equal optical-volume cuts.
    samples = []
    for i in range(0, len(a.y), 2):
        samples.append([round(float(val), 9) for val in
                        (a.y[i], f["charge"][i],
                         a.y[i]*f["current1"][i]+(1-a.y[i])*f["current2"][i],
                         np.sqrt(a.y[i])*f["flow1"][i], f["pressure"][i],
                         f["p11"][i], bath/3-target["p11"][i],
                         (gamma*u[i])*1.e12)])
    return dict(status="inverse stationary source on the conformal optical comparison",
                assumptions=["positive null streams on background great circles",
                             "Einstein gravity with inferred gravitational and cosmological coefficients",
                             "mean spatial scale one and total density scale from the old held field energy",
                             "stationary branch, fixed mass, no action selecting the populated paths"],
                gamma=round(gamma, 14), lambda_radius_squared=round(1.5+gamma*delta, 14),
                lambda_correction=round(gamma*delta, 15), bath_scale=round(bath, 8),
                min_scale_change=round(min(gamma*u), 15), max_scale_change=round(max(gamma*u), 15),
                contrast=round(a.contrast(c), 11), pressure_scale=round(bath/3, 9),
                lower_density_scale_needed_at_these_corrections=round(minimum(target), 7),
                signed_distribution_ceiling=round(flux.bath, 5),
                minimum_population_bound=round(bath-flux.bath, 5),
                equatorial_one_way_power=round(passage, 8), equatorial_net_power=0.,
                equatorial_normal_pressure=round(normal, 8),
                mean_parent_energy=round(bath-a.w@target["energy"], 8),
                max_parent_momentum=round(max(np.hypot(f["flow1"], f["flow2"])), 8),
                energy_and_stress_residuals_below=1.e-8,
                sample_columns=["y", "charge", "hopf_current", "phase_one_momentum_covariant",
                                "charge_field_normal_pressure", "charge_field_phase_one_pressure",
                                "parent_phase_one_pressure", "scale_offset_times_1e12"],
                samples=samples, parent_selection_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
