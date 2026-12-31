"""Cesàro projection for a partially reflecting meridian at prescribed irrational rate.

The formula is evaluated by continuity in rate. Neither a floating-point rate
nor a zero of a computed moment proves the irrationality hypothesis.
"""
import numpy as np

from .gap_metric import require
from .transfer_band import angular


def shell(omega, order):
    """Uniform dx db / 2 on K=E-omega*p_phi, with b split at zero."""
    require(abs(omega) < 1 and order >= 4, "timelike face and resolved angular moments")
    z, w = np.polynomial.legendre.leggauss(order)
    b = np.r_[-(1+z)/2, (1+z)/2][:, None]
    width = (1-abs(b))/(1-omega**2)
    x = width*(z+omega)
    weight = width*np.tile(w, 2)[:, None]*w/4
    return x, b, weight


def inventory(flux, gamma, order):
    """Initial optical energy, two signed momenta and absolute psi momentum."""
    require(gamma > 0, "positive optical coupling")
    u, v, w = shell(0., order)
    intensity = 1.5/gamma-flux.signed(u, v)
    require(np.min(intensity) > 0, "positive incident intensity")
    return np.array([np.sum(w*intensity*a) for a in (1., u, v, abs(v))])


def project(flux, gamma, omega, order):
    """Return shell coordinates, weights, incident K density and its conditional mean."""
    require(gamma > 0 and omega != 0, "positive coupling and nonstatic projection")
    x, b, w = shell(omega, order)
    factor = 1+omega*x
    h = (1.5/gamma-flux.signed(x/factor, b/factor))/factor**4
    require(np.min(h) > 0, "positive shell density")
    mean = (w*h).sum(axis=1, keepdims=True)/w.sum(axis=1, keepdims=True)
    return x, b, w, h, mean


def currents(x, b, omega, change):
    """Use the saved radial harmonics. Their symbols measure momentum per E."""
    factor = 1+omega*x
    rows = angular((x+b)/factor, (x-b)/factor, 3).mean(axis=-2)
    return np.sum((change*factor)[..., None]*rows, axis=(0, 1))


def moments(flux, gamma, omega, initial, order):
    """Check energy, impulse and conserved shell populations before reading the shift."""
    x, b, w, h, mean = project(flux, gamma, omega, order)
    energy, j_phi, j_psi, absolute = initial
    change = w*(mean-h)
    require(np.abs(change.sum(axis=1)).sum() < 1.e-10, "fixed b inventory")
    after = np.array([np.sum(w*mean*a) for a in (1+omega*x, x, b, abs(b))])
    predicted = omega*(energy-omega*j_phi-absolute)/(1-omega**2)
    expected = [energy+omega*(predicted-j_phi), predicted, j_psi, absolute]
    require(max(abs(after-expected)) < 1.e-9, "mean momentum and work")
    response = currents(x, b, omega, change)
    read = np.array([-8*np.sqrt(2)/15, 8*np.sqrt(3)/35, 16/35])
    j = np.arange(1, 4)
    direct = read@(gamma*response/(2*j*(j+2)))
    return np.r_[after, response, direct]


def audit(flux, gamma, omega):
    """The old zero fresh torque and the zero mean accumulated impulse are distinct."""
    require(gamma > 0 and 1.5/gamma > flux.bath, "saved sky has a positive margin")
    initial = inventory(flux, gamma, 48)
    require(max(abs(initial-inventory(flux, gamma, 32))) < 1.e-9, "inventory refinement")
    energy, j_phi, j_psi, absolute = initial
    balanced = j_phi/(energy-absolute)

    def record(rate):
        values = moments(flux, gamma, rate, initial, 48)
        coarse = moments(flux, gamma, rate, initial, 32)
        require(max(abs(values-coarse)) < 1.e-9, "projected moment refinement")
        return dict(omega=round(float(rate), 14), mean_j_phi=round(float(values[1]), 10),
                    mean_delta_j_phi=round(float(values[1]-j_phi), 10)+0.,
                    mean_delta_energy=round(float(values[0]-energy), 11)+0.,
                    current_change=np.round(values[4:7], 10).tolist(),
                    direct_differential=round(float(values[7]), 13))

    fresh, zero = record(omega), record(balanced)
    require(abs(zero["mean_delta_j_phi"]) < 1.e-9 and abs(fresh["mean_delta_j_phi"]) > .01,
            "separate fresh torque and mean impulse tests")
    require(fresh["direct_differential"] < 0 and zero["direct_differential"] < 0,
            "signed direct current response")
    return dict(initial=dict(energy=round(float(energy), 9), j_phi=round(float(j_phi), 9),
                             j_psi=round(float(j_psi), 9), absolute_j_psi=round(float(absolute), 9)),
                fresh_rate=fresh, zero_mean_impulse_rate=zero, quadrature_orders=[32, 48],
                fixed_b_inventory_error_below=1.e-10, refinement_error_below=1.e-9,
                assumptions=["fixed optical geometry and prescribed constant irrational angular rate",
                             "both transmission and reflection with a constant split at every hit",
                             "axisymmetric initial sky and regular conservative return flow"],
                status="conditional time mean evaluated by continuous extension in angular rate",
                pointwise_convergence_proved=False, free_recoil_solved=False,
                empirical_reference=None, relative_error=None, physical_prediction=False)
