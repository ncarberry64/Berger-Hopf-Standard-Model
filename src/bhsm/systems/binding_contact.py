"""A conditional optical Hopf contact with two linked regions for the return current."""
import numpy as np
from scipy.optimize import brentq
from scipy.special import roots_legendre

from .gap_metric import require

# Optical surface fractions. Trials below also vary the outer cut.
EDGE = 1/32
DURATION = 2*np.pi


def constants(electron):
    old = electron["results"]["hopf"]["local_static"]
    mu = float(old["mR"])
    coupling = 1/(2*np.pi**2*float(old["kinetic_control_Z"]))
    require(abs(6/coupling-float(old["required_current_at_threshold"])) < 1.e-9,
            "local common kinetic convention")
    return mu, coupling


def radial(y):
    return 4*y*(1-y)


def ramp(t):
    return t**3*(10+t*(-15+6*t))


def slope(t):
    return 30*t*t*(1-t)**2


def grid(left, right, n):
    z, w = roots_legendre(n)
    return (left+right+(right-left)*z)/2, (right-left)*w/2


class Tubes:
    """One half of a reflection-symmetric pair. All measures are normalized Haar."""
    def __init__(self, electron, edge=EDGE, order=64):
        self.mu, self.coupling = constants(electron)
        self.beta = self.mu/self.coupling
        self.edge = edge
        self.order = order
        self.nodes, self.weights = grid(0., 1., order)
        self.center = 0.
        y, w = self.points(0.)
        change = self.lapse(y, 0.)
        self.center = brentq(lambda x: w@(change+x)**3-1, -5., 1.)

    def boundary(self, time):
        """Move only the inner edge of each return collar, forward in conformal time."""
        return self.edge*(13-np.cos(time))/16, self.edge*np.sin(time)/16

    def points(self, time):
        b, _ = self.boundary(time)
        pts = [grid(lo, hi, self.order) for lo, hi in ((0., b), (b, self.edge), (self.edge, .5))]
        y, w = [np.concatenate(x) for x in zip(*pts)]
        return y, 2*w

    def current(self, y, time):
        """Outward signed electric flux Q, opposite occupation g and its signed passage rate."""
        a = self.edge
        b, rate = self.boundary(time)
        u = np.clip((y-b)/(a-b), 0., 1.)
        Q = (y-.5)*ramp(u)
        g = 1-ramp(u)+(.5-y)*slope(u)/(a-b)
        dQ = (.5-y)*slope(u)*(1-u)*rate/(a-b)
        return Q, g, dQ

    def lapse(self, y, time):
        """Integrate beta K dN/dy = Q with fixed midpoint N."""
        a = self.edge
        b, _ = self.boundary(time)
        lo = np.clip(y, b, a)
        x = lo[..., None]+(a-lo[..., None])*self.nodes
        val = (.5-x)*ramp((x-b)/(a-b))/radial(x)
        analytic = -np.log(radial(np.maximum(y, a)))/8
        return self.center+(analytic+(a-lo)*(val@self.weights))/self.beta

    def snapshot(self, time):
        y, w = self.points(time)
        Q, g, rate = self.current(y, time)
        N = self.lapse(y, time)
        K = radial(y)
        electric = self.coupling*Q/np.sqrt(K)
        pressure = (electric**2+9)/(2*self.coupling*N**4)
        # The transverse field is along the fibers. Across y the electric stress is tensile.
        normal = (9-electric**2)/(2*self.coupling*N**4)
        power = w@(electric*rate/np.sqrt(K))
        return dict(time_over_pi=round(time/np.pi, 7),
                    jump_rate_max=round(max(abs(rate)), 9),
                    return_normalization=round(w@g, 11),
                    external_density_max=round(max(g), 7), lapse_min=round(self.center, 9),
                    lapse_max=round(N.max(), 9), proper_volume=round(w@N**3, 9),
                    inside_proper_volume=round((w*(y > self.edge))@N**3, 9),
                    enclosed=round(w@((1-g)*(y > self.edge)), 10),
                    energy=round(w@(electric**2)/(2*self.coupling), 11),
                    optical_power=round(power, 11),
                    max_normal_anisotropy=round(max(pressure-normal), 12),
                    normal_stress_outer=round(normal[0], 8))


def geometry(electron, relaxation):
    tubes = Tubes(electron)
    mu, lam, a = tubes.mu, tubes.coupling, tubes.edge
    require(relaxation["results"]["joint"]["charge_and_spin_assigned"] and
            relaxation["results"]["joint"]["pressure_jump_is_inferred"], "previous scope")
    rows = [tubes.snapshot(t) for t in DURATION*np.arange(33)/32]
    near = Tubes(electron, order=96)
    t, wt = grid(0., np.pi, 40)
    work = wt@np.array([tubes.snapshot(u)["optical_power"] for u in t])
    residual = abs(work-(rows[16]["energy"]-rows[0]["energy"]))
    require(tubes.center > 0. and abs(near.center-tubes.center) < 1.e-9 and
            all(abs(r["return_normalization"]-1.) < 1.e-9 and
                abs(r["enclosed"]-(1-2*a)) < 1.e-9 for r in rows)
            and residual < 1.e-9 and work < 0., "positive causal optical construction")
    cap = tubes.center
    curvature = (3-2/(tubes.beta*cap))/cap**2
    speed = (a/16)/np.sqrt(radial(3*a/4))
    require(speed < 1. and curvature < 0. and 6/lam > 1800, "support checks")
    sweep = []
    for edge in [1/64, 1/48, 1/40, 1/32, 1/24, 1/20, 1/16, 1/12]:
        trial = Tubes(electron, edge)
        item = dict(outer_edge=round(edge, 10), contrast=round(1-2*edge, 8),
                    central_factor=round(trial.center, 9), regular_chart=bool(trial.center > 0.))
        if trial.center > 0.:
            item["proper_share"] = trial.snapshot(0.)["inside_proper_volume"]
        sweep.append(item)
    return dict(status="inverse, externally supported optical contact on a compact comparison",
                assumptions=["held unit Hopf connection times 3/2, massive rest leg",
                             "prescribed conformal spacetime, initially unit spatial volume ratio",
                             "common Maxwell units from the saved spatial zero calculation",
                             "two linked equal return regions, prescribed charge and current",
                             "no constitutive law or energy source assigned to the environment"],
                mu=mu, coupling=round(lam, 14), beta=round(mu/lam, 13),
                outer_edge=a, width_scan=sweep, rate_bound=round(speed, 10), history=rows,
                returned_to_sources_first_half=round(-work, 11), work_error=round(residual, 13),
                required_circulating_current=round(6/lam, 8),
                central_einstein_density=round(curvature, 5),
                static_compensation_floor_at_unit_lapse=round(1-1.5*tubes.beta, 10),
                central_minimum_rate_for_nonnegative_density=round(
                    np.sqrt(2*cap/(3*tubes.beta)-cap**2), 10),
                normalized_cut_limits=cut_limits(tubes.beta),
                proper_density_ratio=round((rows[0]["lapse_max"]/cap)**3, 3),
                child_charge=-1, whole_charge=0,
                causal_one_unit_current_sufficient=False, nonnegative_total_energy_possible=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)


def minimum_volume(a, order=128):
    """Lower bound on beta³ times the volume ratio for a compensation-free band."""
    y, w = grid(a, .5, order)
    x, v = grid(0., a, order)
    core = -np.log(radial(y))/8
    ends = np.maximum(0., -np.log(radial(a))/8+.25*np.log((1-a)/(1-x)))
    return 2*(w@core**3+v@ends**3)


def cut_limits(beta):
    """Initial normalized slice only. The one-cut bounds allow nonsymmetric compensation."""
    cap, tube = [(2*7**(1/3)*beta*k)**(3/7) for k in (4/np.pi**2, 1.)]
    a, fine = [brentq(lambda x: minimum_volume(x, n)-beta**3, .01, .08)
               for n in (128, 192)]
    require(abs(a-fine) < 1.e-10 and 0 < cap < tube < 1-2*EDGE < 1-2*a,
            "contrast limits in normalized volume")
    return dict(round_cap_upper=round(cap, 10), single_tube_upper=round(tube, 10),
                two_tube_min_edge=round(a, 11), clean_band_supremum=round(1-2*a, 11))
