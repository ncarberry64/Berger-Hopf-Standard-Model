"""One shared moving-parent preparation, followed for two new optical returns."""
import numpy as np
from scipy.integrate import simpson

from .cycle_beat import matched
from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_history import errors, history
from .recirc_loop import T


def dot(x, y):
    return np.sum(x.conj()*y, axis=-1)


def rows(layer, state):
    re, im, _, _ = layer.r.unpack(state[:layer.size])
    return np.split(re+1j*im, 2)


def summary(u, d):
    """Coherence of normalized spatial rows. No scalar pole assumption."""
    p, q, z = dot(u, u).real, dot(d, d).real, dot(u, d)
    require(np.min(p*q) > 0 and np.max(abs(z)**2-p*q) < 1.e-13, "two occupied rows")
    return p, q, z


def point(layer, restart):
    """Instantaneous transfer between rows of the original electron column."""
    require(restart["model"]["mu"] == layer.r.a.mu, "original electron history")
    p, q, z = summary(*rows(layer, np.asarray(restart["state"])))
    return dict(turn=restart["turns"], second=q, alignment=abs(z)/np.sqrt(p*q),
                real_overlap=z.real, population_rate=2*layer.r.a.mu*z.imag)


def prepare(layer, old, electron_x):
    """New Cauchy problem at the contact, retaining every incoming field and momentum."""
    saved = old["model"]
    require(old["turns"] == 1152 and saved["mu"] == electron_x and saved["eps"] == .25
            and saved["winding"] == 5 and saved["strains"], "unmodified incoming state")
    # The only Hamiltonian change is the mass block. The history routine separately
    # validates the full receiving geometry, controls, trace and state sizes.
    return dict(old, model=dict(saved, mu=layer.r.a.mu))


def propagate(response, restart, electron_x, *, tol=3.e-10):
    """Return the pressure signal, charge column and restart without changing the input."""
    layer = response.layer
    x = layer.r.a.mu
    trial = prepare(layer, restart, electron_x)
    readings, out = [], {}

    def observe(state, sources, first, second, strain, gap, shear):
        u, d = rows(layer, state)
        load, force = response.stress.evaluate(state, strain)
        dx = layer.rate(state, sources, (first-second)/layer.unit)+force
        du, dd = rows(layer, dx)
        transfer = 2*x*np.vdot(u, d).imag
        require(abs(2*np.vdot(u, du).real-transfer) < 1.e-11 and
                abs(2*np.vdot(d, dd).real+transfer) < 1.e-11, "mass-row exchange")
        readings.append((u, d, load, strain, sources[2]))

    cells = trial["model"]["cells"]
    h = history(layer, cycles=2, cells=cells, tol=tol, free_launch=matched(layer),
                measure=observe, resume=trial, save=out)
    checks = errors(layer, h)
    require(max(checks.values()) < 2.e-7 and out["turns"] == 1154, "two-return work")
    u, d, load, strain, angular = (np.asarray(a) for a in zip(*readings))
    p, q, z = summary(u, d)
    h.update(first_row=p, second_row=q, overlap=z, load=load, strain_vector=strain,
             angular_vector=angular, x=x, checks=checks, jump=4*(x-electron_x)*z[0].real)
    return h, out


def report(h, baseline):
    """Use one optical flight time for each transfer integral."""
    require(abs(h["total"][0]-baseline["total"][0]-h["jump"]) < 1.e-10, "insertion work")
    steps = (len(h["turns"])-1)//2
    result = []
    for k in (0, 1):
        cut = slice(k*steps, (k+1)*steps+1)

        def avg(a):
            return simpson(a[cut], dx=1/steps, axis=0)

        def change(key):
            return np.diff(h[key][cut][[0, -1]])[0]

        def rms(key):
            return np.sqrt(avg(np.sum((h[key]-baseline[key])**2, axis=1)))

        overlap = avg(h["overlap"])
        alignment = abs(overlap)/np.sqrt(avg(h["first_row"])*avg(h["second_row"]))
        require(alignment <= 1+1.e-10, "normalized window")
        result.append(dict(turn=1153+k, pressure_rms_change=rms("load"),
                           strain_rms_change=rms("strain_vector"),
                           angular_rms_change=rms("angular_vector"),
                           alignment=alignment, mean_second=avg(h["second_row"]),
                           mean_contrast=avg(h["contrast"]), minimum_contrast=h["contrast"][cut].min(),
                           pressure_work=change("pressure_work"), angular_work=change("angular_work"),
                           mixing=change("cut")+change("shear"),
                           first_row_change=change("first_row"),
                           transfer_error=abs(change("first_row")-2*h["x"]*T*overlap.imag)))
    return dict(preparation_work=h["jump"], checks=h["checks"], flights=result)


def trials(electron, xs, restart, *, tol=3.e-10):
    x0 = xs["e"]
    base = None
    outputs, final = {}, {}
    for family in dict.fromkeys(["e", *xs]):
        response = model(electron, xs[family])
        h, new = propagate(response, restart, x0, tol=tol)
        if family == "e":
            base = h
        outputs[family] = report(h, base)
        final[family] = new
    return outputs, final
