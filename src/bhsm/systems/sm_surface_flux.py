"""Spatial Gauss, stress and scale diagnostics on saved charged columns. No evolution."""
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import eval_legendre, roots_legendre

from .directional_vertices import frames
from .gap_metric import require
from .organize_flow import array, environment, number
from .preparation_force import Stresses


def ball(j, density, angle, center=1.):
    """Net charge in any geodesic ball of the unit reference optical S3."""
    r = np.asarray(angle)[..., None]
    t = 2*np.asarray(center)[..., None]-1
    return ((np.sin(2*j*r)/(2*j)-np.sin((2*j+2)*r)/(2*j+2)) *
            eval_legendre(j, t)*(density/((2*j+1)*np.pi))).sum(axis=-1)


def flux_bound(j, density, cells=2048):
    """Uniform over centers and radii by |P_j|<=1 and a second derivative bound."""
    grid = np.linspace(0., np.pi/2, cells+1)[:, None]
    terms = (np.sin(2*j*grid)/(2*j)-np.sin((2*j+2)*grid)/(2*j+2))
    peaks = np.max(abs(terms)@(abs(density)/((2*j+1)*np.pi)))
    return peaks+sum(abs(density))*(np.pi/(2*cells))**2/(4*np.pi)


def profiles(layer, state):
    """Reconstruct the raw matter and Maxwell spatial stresses before projection."""
    r = layer.r
    a = r.a
    re, im, p, speed = r.unpack(state)
    y = a.y
    x, z = np.sqrt(y), np.sqrt(1-y)
    c = re+1j*im
    up, down = a.spin(c)
    u, d = a.u@up, a.d@down
    f = np.sum(abs(u)**2+abs(d)**2, axis=1)
    rho = layer.sources(state)[0]
    k = r.scalar
    density = np.sqrt(2*k+1)*rho
    charge_error = max(abs(f-f[::-1]-a.v[:, k]@rho))
    dv = a.dv[:, k]@(a.lam*rho/r.gauss)
    potential = a.p@p
    er, e1 = -2*x*z*dv, -x*(a.p@speed)
    b2 = 2*z*(potential+y*(a.dp@p))
    e2, b1 = e1[::-1], b2[::-1]
    energy = (er**2+e1**2+e2**2+b1**2+b2**2)/(2*a.lam)
    em = np.array([energy-er**2/a.lam, energy-(e1**2+b1**2)/a.lam,
                   energy-(e2**2+b2**2)/a.lam, -(e1*e2+b1*b2)/a.lam])

    def t(v, w):
        return (v[:, 0].conj()*w[:, 0]-v[:, 1].conj()*w[:, 1]).real

    lu = [a.n/x-x*potential, -z*potential[::-1]]
    ld = [lu[0]+1/x, lu[1]+1/z]
    iso = .5*(t(u, u)+t(d, d))
    pr = iso+2*x*z*(t(d, a.du@up)-t(u, a.dd@down))

    def stress(i, j):
        return ([x, z][i]*(t(u, u)*lu[j]-t(d, d)*ld[j])
                +[-z, x][i]*t(u, d)*(lu[j]+ld[j]))

    s1, s2 = iso+stress(0, 0), iso+stress(1, 1)
    s12 = .5*(stress(0, 1)+stress(1, 0))
    matter = np.array([pr+pr[::-1], s1+s2[::-1], s2+s1[::-1], s12+s12[::-1]])
    pressure = em+matter
    mass_term = 4*a.mu*np.vdot(c[:a.m], c[a.m:]).real
    integrated_trace = a.w@pressure[:3].sum(axis=0)
    trace_error = abs(integrated_trace+mass_term-layer.bare(state))
    modes = frames(a, 2)[2]
    force = -np.array([a.w@((v*pressure).sum(axis=0)+v[3]*pressure[3]) for v in modes])
    stored = Stresses(layer, subtract_reference=False).evaluate(state, np.zeros(4))[0]
    stress_error = max(abs(force-stored))
    require(max(trace_error, stress_error, charge_error) < 1.e-9, "scalar trace, stresses, Gauss source")
    # Expand on the exact polynomial span, leaving radial square roots outside.
    degrees = np.arange(2*a.field_order+1)
    basis = eval_legendre(degrees[None, :], 2*a.y[:, None]-1)
    coeff = np.vstack((dv, em[:2], matter[:2]))@(a.w[:, None]*basis)*(2*degrees+1)
    half = (np.vdot(c, c)-2*np.vdot(c, r.mass@c)).real
    require(abs(np.polynomial.legendre.legval(0., coeff[0])/a.lam-half) < 1.e-9,
            "solid torus Gauss identity")
    return coeff, density, dict(norm=number(np.vdot(c, c).real), torus=number(half),
                               net=number(a.w@(f-f[::-1])), scalar=number(mass_term),
                               trace=number(integrated_trace), mean_pressure=number(integrated_trace/3),
                               minus_log_size_derivative=number(4*integrated_trace/3),
                               bare=number(layer.bare(state)), max_error=number(max(
                                   trace_error, stress_error, charge_error)))


def shell(coeff, coupling, angle, order=80):
    """Spherical averages at distance angle from (1,0) in the two complex planes."""
    mu, w = roots_legendre(order)
    s, c = np.sin(angle), np.cos(angle)
    y = c*c+s*s*mu**2
    v, er, e1, mr, m1 = np.polynomial.legendre.legval(2*y-1, coeff.T)
    radial = c*c*(1-mu**2)/y
    tangent = mu**2/y
    field = 2*c*s*(1-mu**2)*v
    g = s*s*(w@field)/(np.pi*coupling)
    em = w@(radial*er+tangent*e1)/2
    matter = w@(radial*mr+tangent*m1)/2
    return np.array([g, em, matter, em+matter])


def measure(layer, case):
    restart = case["restart"]
    require(restart["turns"] == 1152 and case["periods"][-1]["turn"] == 1152, "saved endpoint")
    model = restart["model"]
    require((model["winding"], model["radial_order"], model["degree"], model["mu"])
            == (5, 10, 7, layer.r.a.mu), "optical chart")
    a, j = layer.r.a, layer.r.scalar
    state = np.array(restart["state"][:layer.size])
    coeff, density, summary = profiles(layer, state)
    require(abs(summary["torus"]-case["periods"][-1]["contrast"][-1]) < 1.e-7,
            "recorded half-region contrast")
    trial = minimize_scalar(lambda u: -ball(j, density, u), bounds=(0., np.pi/2), method="bounded",
                            options={"xatol": 1.e-12})
    require(trial.success, "fiber center comparison")
    angles = [np.pi/12, np.pi/6, np.pi/4, np.pi/3, trial.x, np.pi/2]
    rows = np.array([shell(coeff, a.lam, t) for t in angles])
    error = max(abs(ball(j, density, angles)-rows[:, 0]))
    cap = flux_bound(j, density)
    require(max(rows[:, 0]) <= cap < .5 and error < 1.e-9, "geodesic Gauss bound")
    return dict(**summary, all_balls_upper=number(cap), gauss_error=number(error),
                angles=array(angles), ball_charge=array(rows[:, 0]), em_normal=array(rows[:, 1]),
                matter_normal=array(rows[:, 2]), total_normal=array(rows[:, 3]),
                odd_degrees=j.tolist(), source=array(density))


def audit(electron, history):
    layer = environment(electron, 5, 7, 10)
    return dict(status="conditional projections on the unit reference three-sphere",
                assumptions=["unit optical geometry", "reflected torus-invariant pair",
                             "raw charged and Maxwell stress before gravitational response",
                             "uniform dilation at fixed physical mass and canonical data"],
                cases={k: measure(layer, case) for k, case in history["cases"].items()},
                measured_pressure_jump=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
