"""Necessary cancellation of pressure and angular sources in the transmitting sectors."""
import numpy as np
from scipy.integrate import simpson
from scipy.interpolate import make_interp_spline

from .equilibrium_memory import parts
from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_waves import Waves
from .recirc_loop import T
from .recurrence_pressure import endpoint, matrix


def sectors(layer):
    """Return (frequency, complex source matrix, modal projection) for each sector."""
    eigen, basis = np.linalg.eigh(matrix())
    frequency = np.sqrt(eigen)
    scale = Waves(layer).scale

    def diagonal(state):
        y, dy = endpoint(state)
        return dy@basis+1j*frequency*(y@basis)

    # Mobile right sky in its own positive free energy metric.
    m, mask = layer.loop, ~layer.mean
    g = m.bulk[mask][:, mask]
    k = m.k[mask]
    rot = m.rot[mask][:, mask]
    ka = k*m.a
    s = np.linalg.cholesky(np.linalg.inv(g)+ka@k.T).T
    generator = -s@rot@g@s.T
    require(np.max(abs(generator+generator.T)) < 1.e-10, "transparent rotation")
    w, vectors = np.linalg.eigh(-.5j*(generator-generator.T))
    left = np.sqrt(2)*vectors[:, w > 0].conj().T
    w = w[w > 0]
    projection = left@s
    drive = projection@rot@g@ka/layer.unit
    require(len(w) == 28 and np.min(np.diff(w)) > 1.e-6 and
            min(np.linalg.norm(drive, axis=1)) > 1.e-6, "visible angular modes")

    def angular(state):
        right = parts(layer, state)[1]
        require(np.max(abs(right[~mask])) < 1.e-11, "common angular orbit means")
        return projection@right[mask]

    return dict(diagonal=(frequency, -scale*basis[:2].T, diagonal),
                angular=(w, drive, angular))


def gram(w, drive, interval):
    """Exact real Gram of the complex moments over a continuous window."""
    require(interval > 0, "positive horizon")

    def average(x):
        return np.exp(-.5j*x)*np.sinc(x/(2*np.pi))

    x = interval*w
    m = average(x[:, None]-x)*(drive@drive.conj().T)
    n = average(x[:, None]+x)*(drive@drive.T)
    return (.5*interval)*np.block([[(m+n).real, (n-m).imag], [(n+m).imag, (m-n).real]])


def minimum_rms(g, target, interval):
    """Least root mean square of unrestricted real forcing to supply the target."""
    rhs = np.r_[target.real, target.imag]
    return float(np.sqrt((rhs@np.linalg.solve(g, rhs))/interval))


def requirement(w, drive, z, duration):
    """Residual modal norm, source area floor and finite-window RMS floor."""
    rows = np.linalg.norm(drive, axis=1)
    largest = int(np.argmax(abs(z)/rows))
    area = max(abs(z[largest])/rows[largest], np.linalg.norm(z)/np.linalg.norm(drive, ord=2))
    g = gram(w, drive, duration)
    require(np.min(np.linalg.eigvalsh(g)) > 0., "all real moments reachable")
    return dict(norm=float(np.linalg.norm(z)), amplitudes=abs(z).tolist(),
                dominant_area_frequency=float(w[largest]), future_area_floor=float(area),
                future_rms_floor=minimum_rms(g, z, duration))


def audit(electron, start):
    """Read the residual targets from the retained histories at 1174 only."""
    base = start["trials"]["e"]
    require(base["turns"] == start["turns"] == 1174 and base["model"]["degree"] == 7,
            "trip 1174 parent")
    layer = model(electron, base["model"]["mu"]).layer
    systems = sectors(layer)
    cases = {}
    for name, cut in start["comparisons"].items():
        require(cut["model"] == base["model"] and cut["turns"] == 1174, "matching start")
        state = np.subtract(cut["state"], base["state"])
        cases[name] = {k: requirement(w, c, project(state), 16*T)
                       for k, (w, c, project) in systems.items()}
    return dict(status="conditional cancellation test on the two transmitting sectors",
                assumptions=["same retained angular and diagonal means and no hidden free difference",
                             "full asymptotic criterion assumes recovery of charged and Maxwell state",
                             "compatible compact bounded orbits satisfying the energy and transport laws",
                             "real unrestricted source lower bounds use the retained coefficient norms"],
                frequencies={k: w.tolist() for k, (w, _, _) in systems.items()},
                horizon_trips=16, cases=cases, physical_prediction=False, encapsulation_proved=False,
                empirical_reference=None, relative_error=None)


def source(layer, a):
    """Use the full angular source including its Gauss correction."""
    c = a["column"]
    spin = 2*np.einsum("ti,jik,tk->tj", c.conj(), layer.spin, c, optimize=True).real
    return spin+np.einsum("jkl,tl,tk->tj", layer.cross, a["potential"], a["charge"])


def inspect(w, drive, z0, z1, samples, duration):
    """Compare the observed coherent integral with the rotating endpoint difference."""
    t = np.linspace(0., duration, len(samples))
    integrand = (samples@drive.T)*np.exp(-1j*t[:, None]*w)
    pair = np.stack([integrand.real, integrand.imag], axis=-1)
    real, imag = make_interp_spline(t, pair, k=9).integrate(0., duration).T
    moment = real+1j*imag
    direct = np.exp(-1j*w*duration)*z1-z0
    simple = simpson(integrand, x=t, axis=0)
    norm = np.linalg.norm
    target = requirement(w, drive, z1, duration)
    g = gram(w, drive, duration)
    power = simpson(np.sum(samples**2, axis=1), x=t)/duration
    require(power > 0. and norm(z0) > 0., "observed nonzero differences")
    return dict(**target, start_norm=float(norm(z0)), ratio=float(norm(z1)/norm(z0)),
                coherent_share=float(minimum_rms(g, direct, duration)**2/power),
                observed_rms=float(np.sqrt(power)), start_rms_floor=minimum_rms(g, z0, duration),
                parallel_reduction=float(-np.vdot(z0, direct).real/norm(z0)**2),
                relative_impulse=float(norm(direct)/norm(z0)),
                endpoint_error=float(norm(moment-direct)), simpson_error=float(norm(simple-direct)))


def block(response, base_start, other_start, base_end, other_end, base, other):
    """Measure the actual pressure and current moments over a new block once."""
    steps = base_end["turns"]-base_start["turns"]
    require(steps > 0 and other_start["turns"] == base_start["turns"]
            and other_end["turns"] == base_end["turns"], "matching interval")
    a = np.subtract(other_start["state"], base_start["state"])
    b = np.subtract(other_end["state"], base_end["state"])
    load = (other["pressure"]-base["pressure"])[:, ::2]
    currents = source(response.layer, other)-source(response.layer, base)
    require(len(load) == len(currents) == steps*base_start["model"]["cells"]+1,
            "full time samples")
    data = dict(diagonal=load, angular=currents)
    return {k: inspect(w, c, project(a), project(b), data[k], steps*T)
            for k, (w, c, project) in sectors(response.layer).items()}
