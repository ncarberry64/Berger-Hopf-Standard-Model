"""Adjoint of the normalized material response on two reflected caps.

Compute the change due to the retained gauge sector only. Background
material and FR terms belong to the parent equations, not an extra charge.
"""
import mpmath as mp

from . import coupled, volume_source
from .phase_bounds import check


def rule(order):
    z, weights = mp.gauss_quadrature(order, "legendre")
    return tuple(((x+1)/2, w/2) for x, w in zip(z, weights))


def integral(fn, points, upper):
    return upper*sum(w*fn(z*upper) for z, w in points)


def material(x):
    tau = 4*mp.cos(x)**2/mp.pi
    F = (2*x+mp.sin(2*x))/mp.pi
    return tau, F, -F/2


def adjoint(x, center, prefix):
    """D H / D log(B sin² eta cos² eta), paired with dx at fixed state."""
    tau, _, _ = material(x)
    value = tau*(prefix-center)/2
    return -value, 4*mp.tan(x)*value


def gauge_profile(state, basis, radius0):
    """Return field energy and the sigma source at fixed canonical momentum."""
    r, s = state[:2]
    _, _, ratio, _, _, _, M, *_ = basis.coefficients(s)
    R = ratio*r
    kf = (R/radius0)**5
    n = basis.count
    spans = []
    for i, z in enumerate((mp.mpf(2), mp.mpf(10)/3)):
        scale = 4*mp.pi**2*R*kf*z
        q = state[17+i*n:17+(i+1)*n]
        pi = state[17+(2+i)*n:17+(3+i)*n]
        v = tuple(mp.lu_solve(mp.matrix(M), mp.matrix(pi))/scale)
        spans.append((q, v, scale))

    def read(x):
        _, _, sigma = material(x)
        f = mp.cos(x)**2
        angular = 4*mp.exp(8*s*f/3)/f
        kinetic, potential = 0, 0
        for q, v, scale in spans:
            bare = scale*mp.cos(x)*mp.exp(-4*s*f/3)
            qx = sum(f**j*a for j, a in enumerate(q, 1))
            dq = -2*mp.tan(x)*sum(j*f**j*a for j, a in enumerate(q, 1))
            speed = sum(f**j*a for j, a in enumerate(v, 1))
            kinetic += bare*speed**2/(2*R)
            potential += bare*(dq**2+angular*qx**2)/(2*R)
        # Differentiate 1/Lambda in the momentum term, Lambda in the others.
        return ((1-4*sigma**2)*(kinetic+potential), 8*sigma*(kinetic-potential))

    return read


def readout(state, end, basis, p):
    """Gauge-induced material pressure, layered with the matter reaction."""
    r, s, R = state[0], state[1], end["parent_radius"]
    field = gauge_profile(state, basis, p.radius*basis.g[0])
    points = rule(40)
    energy = integral(lambda x: field(x)[0], points, mp.pi/2)
    check(abs(energy-end["field"]) < mp.mpf("1e-32"), "cap energy quadrature")
    _, _, _, _, beta, *_ = basis.coefficients(s)
    n = basis.count
    j = sum(beta[k]*state[17+k] for k in range(n))
    b = sum(beta[k]*state[17+n+k] for k in range(n))
    moments = volume_source.carried_moments(reciprocal=basis.reciprocal)[1] if basis.carried else None
    X = volume_source.transform(4*s/3, moments=moments)/R
    Y = volume_source.transform(-2*s/3, moments=moments)/R
    obs = volume_source.Projection(mp.mpf(1), X, Y, j*Y, b*Y)
    m = obs.evaluate(state[4:17], p)
    check(abs(m["matter"]-end["matter"]) < mp.mpf("1e-34") and r > 0,
          "matter projection changed")
    norm = R*basis.norm*(mp.pi/16 if basis.reciprocal else (mp.pi-2)/4)

    def local(x):
        def amplitude(offset):
            return sum(state[17+offset+k]*mp.cos(x)**(2*k) for k in range(n))
        q = volume_source.density_at(x, R, s, amplitude(0), amplitude(n), basis.carried, basis.reciprocal)
        return volume_source.variation(q, norm, obs, m)

    def load(x):
        h = field(x)[1]
        if basis.carried:
            h += 16*material(x)[2]*local(x)["P_x"]/volume_source.localization(x)
        return h

    def prefix(x):
        return integral(load, points, x)

    center = integral(lambda x: load(x)*(1-material(x)[1]), points, mp.pi/2)
    rows = {}
    worst = 0
    for i in range(6):
        x = i*mp.pi/12
        matter = local(x)
        pressure, force = adjoint(x, center, prefix(x))
        dpx = mp.diff(lambda y: adjoint(y, center, prefix(y))[0], x)
        residual = dpx-force/2+material(x)[0]*load(x)/2
        worst = max(worst, abs(residual))
        rows[str(i)] = coupled.report({
            "P_x_matter": matter["P_x"], "P_x_from_sigma": pressure,
            "eta_source_matter": matter["eta_source"], "eta_source_from_sigma": force,
            "eta_source_total": matter["eta_source"]+force, "sigma_source_gauge": field(x)[1],
            "sigma_source_carrier": load(x)-field(x)[1],
            "P_x_total_increment": matter["P_x"]+pressure,
        })
    check(worst < mp.mpf("1e-28"), "material adjoint identity")
    return {
        "profile_at_j_pi_over_12": rows, "max_radial_chain_rule_error": mp.nstr(worst, 6),
        "field_energy_quadrature_error": mp.nstr(abs(energy-end["field"]), 6),
        "scope": "gauge and any carrier variation on identity profile",
        "eta_equation_solved": False,
    }


def reciprocal_launch(initial):
    """Independent material-label derivation of the matter load at formation.

    The probability is uniform in F before amplitude transport. Integration
    by parts gives the reaction directly from the gradient of the local
    Hamiltonian, without a delta at the median.
    """
    nodes = rule(44)
    norm, moments = volume_source.carried_moments(reciprocal=True)
    check(mp.almosteq(norm, mp.mpf(8)/15), "reciprocal normalization")
    Pi = 2*mp.mpf(initial["Pt"])+mp.mpf(initial["Pl"])
    zeta = moments[0]

    def q(x):
        return (Pi/zeta*volume_source.localization(x)**2/norm
                *mp.sin(x)/mp.cos(x)**2)

    def bare(x):
        tau, _, sigma = material(x)
        return (tau*volume_source.localization(x)**2/norm*Pi
                *(1-1/(zeta*mp.cos(x))))

    def source(x):
        return 16*material(x)[2]*bare(x)/volume_source.localization(x)

    half = mp.pi/2
    tail = integral(lambda x: material(x)[1]*q(x), nodes, half)
    center = integral(lambda x: (1-material(x)[1])*source(x), nodes, half)
    zero = integral(q, nodes, half)
    worst = 0
    values = {}
    for j in range(6):
        x = j*mp.pi/12
        direct = material(x)[0]*(zero-integral(q, nodes, x)-tail)
        pressure, reaction = adjoint(x, center, integral(source, nodes, x))
        worst = max(worst, abs(pressure+bare(x)-direct),
                    abs(reaction-4*mp.tan(x)*bare(x)+4*mp.tan(x)*direct))
        values[str(j)] = mp.nstr(direct, 18)
    check(0 < tail < zero and worst < mp.mpf("1e-32"), "residual material reaction")
    layers = {}
    for j in range(7):
        x = j*mp.pi/12
        F = material(x)[1]
        amount = F*(15-10*F**2+3*F**4)/8
        current = integral(lambda y: 15*mp.cos(y)*volume_source.localization(y)**2/
                           (2*mp.pi*zeta), nodes, x)
        check(amount+mp.mpf("1e-36") >= current, "current cumulative weight")
        layers[str(j)] = coupled.report({"occupation": amount, "angular_force": current})
    return {
        "scope": "response increment at fixed formation state on normalized material labels",
        "cumulative_to_j_pi_over_12": layers,
        "tail_moment": mp.nstr(tail, 20), "required_other_moment_for_bounded_stress": mp.nstr(-tail, 20),
        "P_x_over_rho_squared_limit": mp.nstr(-4*tail/mp.pi, 20),
        "eta_source_over_rho_limit": mp.nstr(16*tail/mp.pi, 20),
        "P_x_at_j_pi_over_12": values, "direct_vs_adjoint": mp.nstr(worst, 6),
        "source_alone_has_bounded_physical_radial_stress": False,
        "median_sheet_required": False,
    }
