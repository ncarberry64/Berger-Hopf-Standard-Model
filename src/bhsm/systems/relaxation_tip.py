"""Leading static tip equations with the material factor restored in the weight."""
import numpy as np
from scipy.special import roots_legendre

from .gap_metric import require

U = 5/8
M = 2*U
A = M+1
L = U**2+3
P = 2-M


def residual(values, first_order=False):
    """Metric, label and angle variations per unit positive quartic scale."""
    s, n, w, z = values
    spatial = -6*(M+1)*(M+2)*s
    radial_laplacian = M*(M+2)
    effective = spatial-2*radial_laplacian*n
    if first_order:
        effective -= (8/3)*radial_laplacian*w
    direct = (4-3*z)/L
    label = A*(1-z)/(8*U-4)
    return np.array([
        z-effective,
        spatial-2*radial_laplacian*w-1,
        6*(M+1)*s+3*M*(n+w)+.5-direct*U**2-label/2,
        2*(M+1)**2*s+M*(M+1)*(n+w)+.5-direct,
        direct*(3-U*(9*U-3))-label,
    ])


def system(first_order=False):
    offset = residual(np.zeros(4), first_order)
    matrix = np.stack([residual(e, first_order)-offset for e in np.eye(4)], axis=1)
    return matrix, -offset


def corrections(amplitude, angular, weight, constant=3/4):
    """Realize the two required weight coefficients from the angle at fixed proper depth."""
    b2 = amplitude**2
    def multiplier(j):
        return 2*A/(A+j)+6*(U*(U+j)+3)/L
    early = -(3*constant/(L*b2))/multiplier(P)
    late = (weight+4*b2*A/(3*(A+M))+3*(b2+6*angular)/L)/multiplier(M)
    return early, late


def symbol(z):
    """Quadratic cost on frozen relaxed metric, as B+C y+H/(y+u²), y=k²."""
    c, r, d = 1+U, U/L, 4-3*z
    base = (d*(1-2*c*r+c*c/L)+4*(6-3*z)*(1-c*r)**2
            -4*A*d*r-A*(1-z)/(8*U-4))
    slope = d/L+4*(6-3*z)*r*r
    tail = 4*A*d*((1-c*r)*U+r*U*U)
    least_y = max(0., np.sqrt(tail/slope)-U**2)
    return base, slope, tail, least_y, base+slope*least_y+tail/(least_y+U**2)


def annulus(z, order=48):
    """Perturb the original leading energy on exp(-1) < scaled radius < exp(1)."""
    t, wt = roots_legendre(order)
    q, slope = (1-t*t)**4, -8*t*(1-t*t)**3
    scale = wt*np.exp((M+2)*t)
    y = np.r_[t, 1.][:, None]
    r = (1+y)*(1+t)/2-1
    q_inner = (1-r*r)**4
    kernel = A*(1+y)*np.exp(A*(r-y))/2
    def energy(delta):
        factor = 1+delta*q
        label = (kernel*(2*delta*q_inner+delta**2*q_inner**2))@wt
        x = ((U*factor+delta*slope)**2+3*factor**2)/L
        edge = np.exp(M+2)*label[-1]*(1-z)/(8*U-4)
        return scale@((1+label[:-1])*(x**4-z*x**3)-(1-z))-edge
    # A degree-ten polynomial, so eleven samples recover both coefficients.
    delta = np.linspace(-.2, .2, 11)
    coef = np.polynomial.polynomial.polyfit(delta, [energy(v) for v in delta], 10)
    normalizer = scale@q**2
    return coef[1]/normalizer, coef[2]/normalizer


def audit(localization, sol):
    old = localization["results"]["tip"]
    h = sol.contact.samples()[0]
    gap = 3/np.max(h)**2
    old_u = (old["powers"]["required_primitive"]+4)/8
    require(abs(gap-old["moment"]["angular_gap_sampled_floor"]) < 1.e-8
            and old["saved_quartic_coefficient"] < 0
            and .59 < old_u < .60, "previous fractional cap")
    matrix, rhs = system()
    values = np.linalg.solve(matrix[:4], rhs[:4])
    s, n, w, z = values
    err = np.max(abs(residual(values)))
    alternative, other_rhs = system(True)
    ranks = [int(np.linalg.matrix_rank(a)) for a in
             (alternative, np.column_stack((alternative, other_rhs)))]
    require(err < 1.e-12 and ranks == [3, 4] and s < 0 < w < n and 0 < z < 1,
            "leading compatibility and first-order obstruction")
    base, slope, tail, least_y, floor = symbol(z)
    first, second = annulus(z)
    require(abs(first) < 1.e-10 and second > floor > 12 and min(base, slope, tail) > 0,
            "positive leading material cost")
    return dict(
        status="conditional leading polar pressure balance in a changed weight",
        assumptions=["static regular tangent geometry with fractional material and mild curvature",
                     "Levi-Civita comparison with W = Lambda (1 + X_eta cubed)",
                     "normalized label moment granted zero, no other leading stresses",
                     "material cost at fixed relaxed metric, independent of motion in localization"],
        old_angle_power=round(old_u, 9), old_branch_weight_power_if_restored=round(8*old_u-5, 9),
        angle_power=U, label_power=A, combined_weight_power=8*U-5,
        metric_correction_power=M, curvature_power=-P,
        normalized=dict(angular=round(s, 10), lapse=round(n, 10), weight=round(w, 10),
                        scalar_curvature=round(z, 10), pressure_terms=[round(A*(1-z), 10),
                                                                      round(-A*(1-z), 10)]),
        leading_residual=round(err, 12), first_order_ranks=ranks,
        powers=dict(transverse_wave=2, wave_generator=5, charged_probability=3*M+2,
                    shift_derivative=1, shift_energy=7, bare_amplitude=U),
        material_cost=dict(constant=round(base, 9), slope=round(slope, 9), tail=round(tail, 9),
                           least_frequency_squared=round(least_y, 9), infimum=round(floor, 9),
                           annulus_linear=round(abs(first), 10), annulus_quadratic=round(second, 9)),
        global_moment_solved=False, smooth_curvature=False, dynamic_relaxation_demonstrated=False,
        physical_prediction=False, empirical_reference=None, relative_error=None)
