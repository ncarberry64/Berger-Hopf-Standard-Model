"""Tagged residence in the positive charge half of the stationary smooth comparison."""
import numpy as np
from scipy.special import roots_legendre

from . import contact_population
from .circulation_streams import crossings
from .gap_metric import require


def phase_fractions(p, q, t):
    """Unconditional phase fractions starting inside and staying or ending inside."""
    require(t >= 0, "forward optical time")
    p, q = np.broadcast_arrays(np.asarray(p, float), np.asarray(q, float))
    require(np.all((abs(p) <= 1) & (abs(q) <= 1)), "orbit square")
    d = 1-p*p-q*q
    length = np.arctan2(np.sqrt(np.maximum(d, 0.)), -p*q)
    crossing = (d > 0) | ((d == 0) & (p*q > 0))
    always = ((d < 0) & (p*q > 0)).astype(float)
    u = t % np.pi

    def interval(s):
        return np.maximum(length-s, 0.)/np.pi

    # A positive-side grazing ray touches the strict boundary once per pi.
    return (always+crossing*interval(t), always+crossing*(interval(u)+interval(np.pi-u)))


def _quadrature(order, disk):
    """Fold the orbit square by absolute values, retaining both axis orderings."""
    x, w = roots_legendre(order)
    s, t = np.meshgrid((x+1)/2, (x+1)/2, indexing="ij")
    weight = s*np.outer(w, w)/4
    if disk:
        # The only angle singularity is where both the latitude amplitude and
        # the orbit's radial velocity vanish. Split the corner into triangles.
        angle = np.concatenate((s, s*t))*np.pi/4
        v = np.concatenate((s*t, s))*np.pi/2
        p, q = np.cos(v)*np.cos(angle), np.cos(v)*np.sin(angle)
        weight = np.tile(weight, (2, 1))*(np.pi**2/8)*np.sin(v)*np.cos(v)
    else:
        p, q = s, s*t
    return np.concatenate((p, q)), np.concatenate((q, p)), np.tile(weight, (2, 1))


def _integrals(flux, bath, order, disk):
    p, q, w = _quadrature(order, disk)
    x, y = (p+q)/2, (p-q)/2
    plus, minus = bath-flux.signed(x, y), bath-flux.signed(y, x)
    require(min(plus.min(), minus.min()) > 0, "positive directional intensities")
    energy = (plus+minus)/2
    weights = dict(measure=np.ones_like(p), energy=energy, inventory=(plus**.75+minus**.75)/2)
    mass = {key: float(np.sum(w*f)) for key, f in weights.items()}
    pressure = float(np.sum(w*energy*(1-np.maximum(p, q))))
    momentum = float(np.sum(-w*q*(1+p*p)*(plus-minus)/8))
    if not disk:
        return mass, pressure, momentum
    # At pi/2 the two signs of pq have excess positive duration +/- angle.
    radial = np.sqrt(np.maximum(1-p*p-q*q, 0.))
    angle = np.arctan2(p*q, radial)
    excess = {key: float(np.sum(w*f*angle)/np.pi) for key, f in weights.items()}
    normal = float(2/np.pi*np.sum(w*energy*radial))
    return mass, pressure, momentum, excess, normal


def study(flux, bath, order):
    whole, pressure, moment = _integrals(flux, bath, order, False)
    disk, radial, transit, excess, normal = _integrals(flux, bath, order, True)
    result = {}
    for name, total in whole.items():
        through = disk[name]/total
        kept = 1-through
        add = excess[name]/total
        result[name] = dict(initial=total/2, resident=kept, crossed=through,
                            continuous_half_pi=kept+add, endpoint_half_pi=kept+2*add,
                            initial_exit_rate=2*through/np.pi,
                            continuous_pi=kept, endpoint_pi=1.,
                            continuous_two_pi=kept, endpoint_two_pi=1.)
    result.update(moment=dict(total=moment, crossing=transit, resident=moment-transit),
                  radial_pressure=dict(integrated=pressure, resident_fraction=1-radial/pressure,
                                       at_zero=normal, at_zero_from_residents=0.),
                  one_way_power=disk["energy"]/np.pi)
    return result


def _values(tree):
    for value in tree.values():
        if isinstance(value, dict):
            yield from _values(value)
        else:
            yield value


def audit(a, state):
    """No moving modes, no phase fit and no selection of a physical seed region."""
    require(a.n == 5, "same stationary winding input")
    bath = 4.5/a.lam
    other, fit = contact_population.matched(state[3], bath, 128)
    cases = {}
    checks = {}
    for name, flux in (("saved", state[3]), ("matched", other)):
        coarse = study(flux, bath, 48)
        fine = study(flux, bath, 72)
        cases[name] = fine
        checks[name+"_refinement"] = max(abs(x-y) for x, y in zip(_values(coarse), _values(fine), strict=True))
        power, pressure = crossings(flux, bath)
        checks[name+"_sky"] = max(abs(power-fine["one_way_power"]),
                                 abs(pressure-fine["radial_pressure"]["at_zero"]))
        checks[name+"_uniform"] = abs(fine["measure"]["resident"]-(1-np.pi/4))
    first, second = cases.values()
    checks["same_energy_residence"] = abs(first["energy"]["resident"]-second["energy"]["resident"])
    checks["same_total_moment"] = abs(first["moment"]["total"]-second["moment"]["total"])
    shift = 11*np.pi*fit["coefficient"]/2048
    checks["transit_moment_shift"] = abs(second["moment"]["crossing"]-first["moment"]["crossing"]-shift)
    require(max(checks.values()) < 1.e-8, "residence, cut flux, pressure and angular moment")
    return dict(cases=cases, checks=checks, orders=[48, 72], correction=fit["coefficient"],
                status="Conditional stationary first residence and endpoint return",
                assumptions=["positive signed charge half y>1/2 in the stationary normal frame",
                             "complete smooth optical paths and uniform reference orbital phase",
                             "fractions of initial canonical weights, pressure and moment in optical units"],
                physical_prediction=False, seed_gap_identified=False, empirical_reference=None,
                relative_error=None, moving_response_included=False)
