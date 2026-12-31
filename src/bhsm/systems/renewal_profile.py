"""Tied material and Maxwell pattern on folded caps. All coordinates are in spacetime."""
from dataclasses import dataclass
import numpy as np
from scipy.special import eval_jacobi, roots_legendre
from scipy.linalg import eigh
from scipy.interpolate import CubicSpline

from . import axial_response as ar, axial_tensor as at, mixed_induction as mi
from . import renewal_stress as rs, return_contact as rc
from .gap_metric import require

K = (np.sqrt(33)-1)/4
A = K+1
B = np.pi/2


def grid(order):
    t, w = roots_legendre(order)
    return (1+t)*B/2, w*B/2


def tails(x, order, power=1+2*K):
    """Integrate a smooth factor times cos(x)**power to the tip, factoring out the zero."""
    t, w = roots_legendre(order)
    z, weight = roots_legendre(len(x))
    bary = (-1.)**np.arange(len(x))*np.sqrt((1-z*z)*weight)
    mat = np.empty((len(x), len(x)))
    for i, u in enumerate(x):
        h = (B-u)/2
        delta = (u+(1+t)*h)[:, None]-x
        coincident = abs(delta) < 1.e-14
        q = bary/np.where(coincident, 1., delta)
        q[coincident.any(axis=1)] = coincident[coincident.any(axis=1)]
        mat[i] = ((h*w*np.cos(u+(1+t)*h)**power)@(q/q.sum(axis=1)[:, None])) / np.cos(x)**power
    return mat


def basis(x, n):
    """Trial functions with the compatible leading power at both ends."""
    s = np.cos(x)
    a = (A+2*K)/2
    h = np.cos(2*x)
    e = np.array([eval_jacobi(i, -.5, a, h) for i in range(n)])
    de = np.zeros_like(e)
    for i in range(1, n):
        de[i] = -(i+.5+a)*np.sin(2*x)*eval_jacobi(i-1, .5, a+1, h)
    return e*s**K, (s*de-K*np.sin(x)*e)*s**(K-1)


@dataclass
class Label:
    F: np.ndarray
    lam: np.ndarray
    density: np.ndarray
    P: np.ndarray


def label(dx, integral, angular):
    """Determine material from the angular density before the common carrier."""
    norm = dx@angular
    require(norm > 0 and min(angular) > 0, "oriented wave motion")
    ratio = integral@angular/norm
    require(min(ratio) > 0 and max(ratio) < 1, "monotone cumulative density")
    # The tail T=1-F is well conditioned even at the shrinking end.
    t = np.sqrt(ratio)
    for _ in range(6):
        t -= (t*t*(3-t)-2*ratio)/(3*t*(2-t))
    lam = t*(2-t)
    density = (2/3)*angular/(norm*lam)
    return Label(1-t, lam, density, 15/8*lam**2*density)


def project(old, r, x, dx, e, de, material):
    s = np.cos(x)
    weight = dx*s*material.lam
    mass = (e*weight)@e.T
    stiff = (de*weight)@de.T+(e*(4*weight/s**2))@e.T
    val, vec = eigh(stiff, mass)
    ratio = dx@(material.P/s)
    coeff = vec.T@e@(dx*material.P/s)/(ratio**2*np.sqrt(r))
    sign = np.where(coeff < 0., -1., 1.)
    vec *= sign
    coeff *= sign
    cap = rc.Caps(old.mu, old.inertia, old.stiffness, val/ratio**2,
                  coeff/np.sqrt(rc.radial.CAP), coeff/np.sqrt(5*np.pi**2),
                  x, weight, vec.T@e, vec.T@de)
    return cap


@dataclass
class Solution:
    contact: rs.Pattern
    material: Label
    dx: np.ndarray
    shear_slope: np.ndarray
    shear_energy: float
    iterations: int


def form(old, r, n=24, order=192, shapes=16, initial=None):
    """Solve the axial inverse, material transport map and mean shear together."""
    x, dx = grid(order)
    s = np.cos(x)
    mat = tails(x, order//2)
    e, de = basis(x, n)
    start = s**(1+2*K)
    material = label(dx, mat, start if initial is None else start*initial(s))
    _, modes, slopes = at.modes(np.sin(x), dx*s, material.lam, 2*shapes, exponent=2*K-2)
    f, df = modes[:, ::2], -slopes[:, ::2]
    coeff = np.zeros(shapes)
    for count in range(1, 40):
        c = project(old, r, x, dx, e, de, material)
        layer = material.P/(material.lam*s)
        pat = rs.Pattern(c, r, layer, f@coeff, np.empty(0), 0.)
        pat.pose, pat.omega = rs.response(pat)
        _, d, ell = rs.pressure(pat)
        cost, grad, stiff = rs.shear(pat, f, df, coeff)
        residual = f.T@(c.weight*(d@rs.AXIS))+grad
        if np.linalg.norm(residual) < 1.e-10 and np.max(abs(ell)) < 1.e-10:
            return Solution(pat, material, dx, df@coeff, cost, count)
        _, y, v, z, w, *_ = rc.unpack(pat.pose)
        angular = s*sum((u[:, 0]@c.basis)*(a[:, 1]@c.basis) for u, a in ((y, v), (z, w)))
        material = label(dx, mat, angular)
        coeff -= np.linalg.solve(stiff, residual)
    raise ValueError("angular / material fixed point")


def summary(sol):
    pat, material = sol.contact, sol.material
    c = pat.caps
    energy, d, ell = rs.pressure(pat)
    s = np.cos(c.x)
    q = pat.strain
    factor = np.pi**2*pat.r
    source = d@rs.AXIS
    total = source+16*factor*(np.exp(8*q)-np.exp(2*q))
    smooth = s*s*total-24*factor*s**3*np.sin(c.x)*sol.shear_slope
    plane = c.weight@(s*s*(d[:, 0]-d[:, 1]))/2
    _, y, v, *_ = rc.unpack(pat.pose)
    _, _, readings = pat.samples()
    require(abs(sol.dx@material.P-1.) < 1.e-10 and abs(sol.dx@material.density-1) < 1.e-8
            and max(np.diff(material.density)) < 0., "material angle and normalization")
    require(max(abs(ell[:, 2])) < 1.e-10 and abs(plane) > .1, "angular average only")
    return dict(waves=len(c.d), quadrature=len(c.x), iterations=sol.iterations,
                projected_energy=round(energy, 10), shear_energy=round(sol.shear_energy, 10),
                sum_energy=round(energy+sol.shear_energy, 10),
                radius_ratio=round(pat.ratio, 10), omega=round(pat.omega, 10),
                integrated_pressure_gap=round(-c.weight@source/2, 10),
                integrated_balance_error=round(c.weight@total/2, 12),
                smooth_balance_error=round(c.weight@smooth/2, 12),
                rotating_pressure_test=round(plane, 9),
                axial_extension=round(np.expm1(2*max(q)), 9),
                transverse_contraction=round(-np.expm1(-max(q)), 9),
                common_contact=round(readings[0][:, 0]@y[:, 0], 10),
                canonical_momentum_reading=round(readings[0][:, 1]@v[:, 1], 10),
                angular_density_residual_below=1.e-10)


def impulse(sol, excess, sign=1):
    """Direction-sensitive transport and direction-even load at launch."""
    pat, material = sol.contact, sol.material
    c, dx, zeta = pat.caps, sol.dx, pat.ratio
    x, p = c.x, c.weight/dx
    s = np.cos(x)
    h = pat.samples()[0]
    q, y, _, z, *_ = rc.unpack(pat.pose)
    J = -mi.expect(q, mi.S)[2]/2
    U = c.basis.T@y
    # Align the canonical kick with U so it adds no angular generator, even locally.
    envelope = s**32
    delta = (envelope/h[:, 0]**2)[:, None]*U
    scale = sign*np.sqrt(2*excess/(c.weight@np.sum((h*delta)**2, axis=1)))
    delta *= scale
    square = np.sum((h*delta)**2, axis=1)
    require(abs(c.weight@square/2-excess) < 1.e-14
            and np.max(abs(np.cross(U, delta))) < 1.e-14, "impulse budget")
    # At launch both first and second changes in wave angular density vanish.
    # Its third derivative includes the radial flux and the two source torques.
    hdot = dx@(material.P[:, None]*h*delta/s[:, None])/(zeta**2*np.sqrt(rs.CAPS[0]*pat.r))
    perturb = np.einsum("i,ijk->jk", hdot, mi.Q)
    q2 = -1j*(perturb@q-q@perturb)
    current = -mi.expect(q, mi.Q)[0]
    j2 = (-mi.expect(q2, mi.Q)[1], mi.expect(q2, rc.NEUTRAL)[1])
    torque = np.zeros_like(p)
    for i, field in enumerate((y, z)):
        shape = c.basis.T@field[:, 0]
        value = j2[i]+(2*scale*envelope*pat.omega*current if i == 0 else 0.)
        torque += material.P*shape*value/(s*h[:, 0]*zeta**2*np.sqrt(rs.CAPS[i]*pat.r))
    normalized = torque-material.P*(dx@torque)
    # Integrate toward the shrinking end to avoid cancellation in the flux ratio.
    integral = tails(x, len(x)//2, power=3*K+2)@normalized
    slope = -32*scale*np.sin(x)*s**31
    transport = 2*pat.omega*p*U[:, 0]**2*slope/(h[:, 0]**2*zeta**2)
    jerk = (transport+integral)/(J*material.P)
    power = -p*np.sum(delta*(c.slope.T@y), axis=1)/zeta**2
    D = -dx@(material.F**2*s*square)
    return jerk, power, D, scale, torque, transport


def signals(sol, excess):
    a, power, D, scale, torque, _ = impulse(sol, excess)
    reverse = impulse(sol, excess, -1)
    x = sol.contact.caps.x
    require(max(abs(a+reverse[0])) < 1.e-12 and max(abs(power+reverse[1])) < 1.e-12
            and D == reverse[2] and D < -1.e-5 and min(a) < -.4, "parity at launch")
    return dict(energy=excess, velocity_scale=round(scale, 9),
                positive_minimum_sampled_jerk=round(min(a), 6),
                positive_rms_jerk=round(np.sqrt(sol.dx@(sol.material.P*a*a)), 10),
                integrated_torque_second_derivative=round(sol.dx@torque, 10),
                positive_outgoing_power_at_cut=round(float(CubicSpline(x, power)(np.pi/8)), 9),
                negative_jerk_and_power_reversed=True,
                either_sign_pole_moment=round(D, 12))


def audit(support, parent, mixed, path, coupled):
    old, r, _, _ = ar.inputs(parent, mixed, path, coupled)
    base = form(old, r)
    fine = form(old, r, n=40, order=288, shapes=28)
    # An alternate starting profile tests the stationary solve, not dynamical attraction.
    other = form(old, r, initial=lambda s: 3-2*s*s)
    require(max(abs(other.material.F-base.material.F)) < 1.e-9, "seed of numerical solve")
    a, b = summary(base), summary(fine)
    require(abs(b["integrated_balance_error"]) < 1.e-8 and abs(b["smooth_balance_error"]) < 1.e-9
            and max(abs(b[k]-a[k]) for k in ("sum_energy", "radius_ratio", "omega",
                                            "integrated_pressure_gap")) < 1.e-8, "refinement")
    energies = support["results"]["joint"]["disturbance_budgets"]
    signs = [signals(fine, e) for e in energies]
    require(abs(signals(base, max(energies))["positive_rms_jerk"]
                -signs[-1]["positive_rms_jerk"]) < 1.e-7, "transport refinement")
    return dict(status="conditional stationary inverse and necessary initial transport",
                assumptions=["one material label for both waves and the signed return",
                             "same angular sector, intrinsic mass and length",
                             "fixed radial metric, stationary axisymmetric strain",
                             "no new source of spin, directed incident velocity in the common field"],
                exponents=dict(wave=round(K, 10), carrier=round(A, 10),
                               bare_input=round(K/2, 10), shear=round(2*K-2, 10),
                               forced_acceleration_norm_integrand=round(2-3*K, 10)),
                base=a, refined=b, impulses=signs, same_alternate_numerical_start=True,
                mean_axial_balance_in_projection=True, zero_trace_input=True, smooth_tip=False,
                full_pressure_balanced=False, restoration_established=False,
                empirical_reference=None, relative_error=None, physical_prediction=False), base, fine
