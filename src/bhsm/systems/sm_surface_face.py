"""The unaveraged odd projection available at the recorded parent meridian."""
import numpy as np
from scipy.special import eval_legendre, roots_legendre

from .sm_surface_flux import profiles

from .equilibrium_memory import parts
from .gap_metric import require
from .organize_flow import array, environment, number
from .preparation_skin import basis
from .recirc_loop import T


def probe(layer, state, order, harmonic=1):
    """Moment of the angular impulse distribution against a smooth azimuthal test field."""
    m, skin = layer.loop, layer.skin
    _, _, memory, pos, v, *_ = parts(layer, np.array(state["state"]))
    gap = np.array(state["trace"][0][:layer.n])-memory-skin.u@v
    require(not skin.has_flux and gap[1] == 0., "no inherited sky polynomial")
    projected = skin.u.T@m.q@gap
    coeff = 6*projected
    x, w = roots_legendre(order)
    r = (x+1)/2
    e = basis(r*r, len(m.a))[0]
    phase = e@pos/m.scale
    weighted = w*r*r*(e@coeff)/4
    require(np.max(abs(e.T@weighted-projected)) < 1.e-11 and
            abs(gap@(m.q-skin.residual)@gap-coeff@coeff/6) < 1.e-10,
            "full conditional projection for rigid preparation")
    wave = (r*np.exp(1j*phase))**harmonic
    factor = 2*state["model"]["eps"]/T
    return factor*np.array([weighted@wave, weighted@((2*r*r-1)*wave)])


def record(layer, restart):
    m0 = probe(layer, restart, 64, 0)
    m1 = probe(layer, restart, 64)
    fine = probe(layer, restart, 128)
    error = np.max(abs(m1-fine))
    require(error < 1.e-12 and min(abs(m1)) > 1.e-6, "nonvanishing odd projection")
    st = np.array(restart["state"])
    rigid = parts(layer, st)[3][0]/layer.loop.scale
    relative = m1[1]*np.exp(-1j*rigid)
    _, d, _ = profiles(layer, st[:layer.size])
    x, w = roots_legendre(80)
    y = ((1+x)/2)**2
    rho = eval_legendre(layer.r.scalar[None, :], 2*y[:, None]-1)@d
    slope = w@(rho*y*(2*y-1))/np.pi
    require(slope > 0., "oriented hemispherical susceptibility")
    return dict(zero=array(m0.real), first_real=array(m1.real), first_imag=array(m1.imag),
                magnitude=array(abs(m1)), refinement=number(error),
                rigid_angle=number(rigid), cosine_work=number(relative.real),
                inward_sine_work=number(-relative.imag), hemisphere_slope=number(slope),
                inward_fraction=number(abs(relative.imag)/abs(relative)))


def audit(electron, history):
    layer = environment(electron, 5, 7, 10)
    return dict(status="instantaneous angular work probes at the material cut",
                assumptions=["thin meridian at its stored displacement in the reference chart",
                             "linear incident angular impulse evaluated at the reference cut"],
                endpoints={k: record(layer, v["restart"]) for k, v in history["cases"].items()},
                source_transferred_to_charged_state=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
