"""Initial material response of the real, locally balanced optical launch."""
import numpy as np
from scipy.optimize import brentq

from .directional_vertices import Strain, frames
from .gap_metric import require
from .opposing_pair import Pair
from .recirc_loop import model
from .transfer_rays import stationary


def data(pair, maximum=2, shear=True):
    """Construct the previous neutral generator and stationary reference once."""
    m, r = pair.loop, pair.r
    state, left, right, _ = pair.initial("neutral")
    target = pair.solve()[0]
    c, y, p, v = r.unpack(state)
    require(not (np.any(y) or np.any(p) or np.any(v)), "real, field-free launch")
    source = pair.sources(state)
    first, second = pair.fields(source[2], m.bulk@left, m.bulk@right)
    h = pair.operators(p, *source[:2], (first-second)/pair.unit)[0]
    labels, _, fields = frames(r.a, maximum)
    modes = [Strain(r, f) for f, (_, cross) in zip(fields, labels) if shear or not cross]
    omega = np.sqrt([4*(j+1)*(j+2)+.8 for j, cross in labels if shear or not cross])
    pressure = np.array([s.jet(state)[0]-s.jet(target)[0] for s in modes])
    return c, r.unpack(target)[0], h, np.array([s.t for s in modes]), omega, pressure


def derivatives(c, target, h, strains):
    """Return W'' at rest, the three shape gradients and its displacement quadratic."""
    a, b = target@c, target@h@c
    u, v = strains@c, strains@target
    z = u@target
    curvature = 2*(b*b-a*(target@h@(h@c)))
    change = np.array([2*k*b*z-2*a*((k-1)*v@(h@c)+u@(h@target)) for k in (2, 3, 4)])
    quadratic = 2*np.outer(z, z)-u@v.T*a-v@u.T*a
    return curvature, change, quadratic


def maximize(gradient, quadratic, center, radius):
    """Solve the nondegenerate quadratic maximization on the allowed ellipsoid."""
    matrix = radius[:, None]*quadratic*radius
    eigen, basis = np.linalg.eigh(matrix)
    beta = basis.T@(radius*(gradient/2+quadratic@center))
    lower = max(eigen[-1], 0.)+1.e-14
    upper = lower+2*np.linalg.norm(beta)

    def gap(t):
        return np.linalg.norm(beta/(t-eigen))-1

    require(gap(lower) > 0 and gap(upper) < 0, "regular maximum on the sphere")
    t = brentq(gap, lower, upper, xtol=1.e-16)
    u = basis@(beta/(t-eigen))
    require(abs(u@u-1) < 1.e-10 and t > max(eigen[-1], 0.), "global maximum certificate")
    return center+radius*u, t-eigen[-1]


def controls(pair, maximum=2, shear=True):
    """Pressure release, velocity comparison and no-added-budget displacement."""
    gamma = 6/pair.loop.scale**2
    c, target, h, s, omega, pressure = data(pair, maximum, shear)
    base, (g2, g3, g4), q = derivatives(c, target, h, s)
    center = -gamma*pressure/omega**2
    margin = .5*gamma*np.linalg.norm(pressure/omega)**2
    radius = np.sqrt(2*gamma*margin)/omega
    best, separation = maximize(g2, q, center, radius)
    velocity = np.sqrt(2*gamma*margin)*g3/np.linalg.norm(g3)
    require(abs(best@pressure+np.linalg.norm(best*omega)**2/(2*gamma)) < 1.e-10,
            "same launch budget")
    require(abs(velocity@velocity/(2*gamma)-margin) < 1.e-11, "velocity comparison")
    return dict(pressure=pressure, acceleration=-gamma*pressure, curvature=base,
                pressure_fourth=-gamma*pressure@g4, pressure_fourth_parts=-gamma*pressure*g4,
                relaxation_margin=margin, at_pressure_minimum=base+center@g2+center@q@center,
                best_velocity=velocity, maximum_third_change=g3@velocity,
                best_displacement=best, best_curvature=base+best@g2+best@q@best,
                multiplier_gap=separation)


def audit(electron):
    """Compare shear and diagonal stresses at identical initial charged data."""
    flux, gamma = stationary(electron)
    pair = Pair(electron, model(flux, gamma, degree=9), order=12)
    both = controls(pair)
    diagonal = controls(pair, shear=False)
    wider = controls(pair, maximum=4)
    require(both["pressure_fourth"] < 0 < diagonal["pressure_fourth"],
            "shear reverses the leading pressure contribution")
    require(all(t["at_pressure_minimum"] < 0 and t["curvature"] < 0 < t["best_curvature"]
                for t in [both, diagonal, wider]), "directed displacement versus relaxation")

    def rounded(row):
        return {key: np.round(value, 10).tolist() for key, value in row.items()}

    return dict(status="conditional launch derivatives with reference pressure subtracted",
                assumptions=["rigid parent inventory and reflected n=5 charge sector",
                             "same real neutral release and stationary comparison state",
                             "linear shape vertices with quadratic elastic and kinetic costs",
                             "fixed initial passing data, no independent tensor preloading"],
                row_order="increasing even degree, diagonal then shear if included",
                diagonal_0_2=rounded(diagonal), joint_0_2=rounded(both), joint_0_2_4=rounded(wider),
                budget_residual_below=1.e-10, velocity_requires_added_budget=True,
                displacement_selection_derived=False, capture_derived=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
