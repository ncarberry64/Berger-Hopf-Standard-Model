"""Formation limits on energy and directional pressure from closed optical transport."""
from math import atanh, sqrt

import numpy as np
from numpy.polynomial import Chebyshev
from scipy.optimize import brentq
from scipy.special import roots_legendre

from .gap_metric import require


def launch_floor(bath, first, second):
    """Lower bound on the mean three-quarter power relative to the launch energy."""
    require(bath > max(abs(first), abs(second)), "positive finite launch control")
    r = max(abs(first), abs(second))/bath
    variance = (first**2+second**2)/(6*bath**2)
    return 1-3*variance/(32*(1-r*r))


def moments(row, trial, order):
    """Integrate the saved even intensity, averaging the two halves by symmetry."""
    coeff = row["coefficients"]
    low = Chebyshev(trial["low_even"], domain=[0., .5])
    high = Chebyshev(coeff["first_even"], domain=[.5, 1.])
    second = Chebyshev(coeff["second_even"], domain=[0., .5])
    nodes, w = roots_legendre(order)
    y = (.75+.25*nodes)[:, None]
    v = (1+nodes)/2
    weights = np.outer(w, w)/4
    # Each velocity component has uniform absolute value. Condition on the second.
    rest = second((1-y)*v**2)
    energy = np.sum(weights*rest)
    pressure = np.sum(weights*rest*(1-v**2)/2)
    # Condition on the first component and split where X^2 = 1/2.
    edge = np.sqrt(.5/y)
    for left, span, poly in ((0., edge, low), (edge, 1-edge, high)):
        u = left+span*v
        part = weights*span*poly(y*u**2)
        energy += np.sum(part)
        pressure += np.sum(part*u**2)
    return float(energy), float(pressure)


def directional_ceiling(p):
    """Sharp Holder bound for fixed mean energy and a single pressure fraction p."""
    require(1/3 < p < .5, "positive directional bias in the loaded comparisons")
    x, w = roots_legendre(48)

    def equation(t):
        return w@((x*x-p)/(1-t*x*x)**4)

    # Any 0 < t < 1 is a valid witness. Evaluate its bound analytically.
    t = brentq(equation, 0., .75)
    integral = 1/(4*(1-t)**2)+3/(8*(1-t))+3*atanh(sqrt(t))/(8*sqrt(t))
    return t, (1-t*p)**.75*integral**.25


def endpoint(row):
    """Read every positive completion without choosing one by its response."""
    values = []
    powers = row["positive"]
    for k in powers:
        trial, = [v for v in row["populations"] if v["power"] == k]
        require(trial["lower_bound"] > 0, "positive reconstructed paths")
        for order in (32, 48):
            values.append(moments(row, trial, order))
    energy, pressure = values[-1]
    error = float(np.max(abs(np.array(values)-values[-1])))
    require(error < 1.e-10, "agreement of energy and longitudinal pressure")
    t, ceiling = directional_ceiling(pressure/energy)
    return dict(load=row["load"], powers=powers, weighted_energy=energy,
                weighted_longitudinal_pressure=pressure, pressure_fraction=pressure/energy,
                moment_spread=error, witness=t, normalized_ceiling=ceiling)


def smooth_witness(streams):
    """Test the directional momentum of the smooth endpoint using its saved samples."""
    columns = streams["sample_columns"]
    samples = np.array(streams["samples"])
    # The original 112-node grid was saved at every second node, rounded to 9 places.
    y = (1+roots_legendre(112)[0][::2])/2
    require(max(abs(y-samples[:, columns.index("y")])) < 6.e-10, "saved optical positions")
    values = samples[:, columns.index("phase_one_momentum_covariant")]
    coord = Chebyshev([.5, .5], domain=[0., 1.])
    estimates = []
    for n in (8, 12, 24):
        poly = Chebyshev.fit(y, values, n, domain=[0., 1.])
        total = poly.integ(lbnd=0.)(1.)
        moment = (coord*poly).integ(lbnd=0.)(1.)
        require(abs(total-5.) < 1.e-7 and max(abs(poly(y)-values)) < 2.e-7, "angular reconstruction")
        estimates.append(float(moment))
    cut = 4.
    require(np.ptp(estimates) < 1.e-8 and min(estimates) > cut, "smooth directional moment")
    energy = streams["mean_parent_energy"]
    t = .01
    chord = (1+(1-t*t)**-2)/2

    def upper(m):
        return (1-2*t*m/energy)**.75*chord**.25

    return dict(degrees=[8, 12, 24], weighted_moment_estimates=estimates, witness=t,
                moment_cut=cut, conditional_ceiling=upper(cut), estimated_ceiling=upper(estimates[-1]),
                certified_moment=False)


def audit(joint, circulation, formation):
    """Test two archived launch controls, their equal-energy variants and the smooth endpoint."""
    streams = circulation["results"]["streams"]
    contact = formation["results"]["contact"]
    rows = joint["results"]["stationary"]["cases"]
    gamma = streams["gamma"]
    require(all(abs(row["gamma"]-gamma) < 1.e-12 for row in rows), "common optical coupling")
    cases = [endpoint(row) for row in rows if row["positive"]]
    require([r["load"] for r in cases] == [4., 16.], "two loaded backgrounds")
    smooth = gamma*streams["mean_parent_energy"]
    direction = smooth_witness(streams)
    launches = {}
    for key in ("rigid", "matched"):
        c = contact[key]
        bath, first, second = c["bath"], c["first"], c["second"]
        start = gamma*bath
        require(abs(start-1.5) < 1.e-10, "shared reference intensity")
        floor = launch_floor(bath, first, second)
        minimum = start*floor**(4/3)
        require(minimum > smooth, "smooth ray inventory deficit")
        adjusted = launch_floor(smooth/gamma, first, second)
        require(min(floor, adjusted) > direction["conditional_ceiling"], "smooth direction test")
        launches[key] = dict(smooth_equal_energy_floor=adjusted, weighted_start=start, normalized_floor=floor,
                             weighted_energy_floor=minimum,
                             smooth_inventory_ceiling=(smooth/start)**.75)
        for row in cases:
            energy = row["weighted_energy"]
            cap = row["normalized_ceiling"]
            adjusted = launch_floor(energy/gamma, first, second)
            require(minimum > energy and min(floor, adjusted) > cap, "both formation inequalities")
            row[key] = dict(inventory_ceiling=cap*(energy/start)**.75,
                            matched_energy_launch_floor=adjusted,
                            minimum_energy_ratio=(floor/cap)**(4/3))
    return dict(status="conditional exclusion for two closed finite launch controls",
                assumptions=["complete homogeneous Hamiltonian paths, same endpoint optical measure",
                             "elastic reflection or reciprocal scale-independent mixing",
                             "finite optical launch controls, no additional even population",
                             "no ray loss, absorption, supply or conversion into a different sector"],
                gamma=gamma, smooth_weighted_energy=smooth, smooth_momentum=direction,
                launches=launches, cases=cases,
                full_launch_measured=False, general_formation_excluded=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
