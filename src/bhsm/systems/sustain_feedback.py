"""Visibility of transmitted modes through the reciprocal electromagnetic equations."""
import numpy as np

from .equilibrium_memory import parts
from .gap_metric import require
from .pattern_history import LONG
from .recirc_loop import T
from .sustain_limit import gram, sectors


def rank(design):
    """Singular values on a full column trajectory."""
    values = np.linalg.eigvalsh(design.transpose(0, 2, 1)@design)
    require(values.min() > 0, "resolved Maxwell vertices")
    return dict(min_singular=np.sqrt(values.min()), condition=np.sqrt((values[:, -1]/values[:, 0]).max()))


def observation(response, base):
    """Strain in p-dot and the angular correction in v-dot after strain subtraction."""
    l = response.layer
    strain = np.einsum("ijk,tk->tji", response.stress.w[::2], base["momentum"])
    rotation = np.einsum("jkl,tk->tlj", l.cross, base["charge"])
    return dict(diagonal=rank(strain), angular=rank(rotation))


def duality(layer, saved, modes=None):
    """The dual observations are derivatives of the homogeneous response."""
    l = layer
    z = np.asarray(saved["state"])
    m = l.loop
    right = parts(l, z)[1]
    require(np.max(abs(right[l.mean])) < 1.e-11, "matched angular means")
    db = -m.rot@(right+m.bulk@m.k@(m.a*(m.k.T@right)))
    output = dict(diagonal=-np.sqrt(6)/m.scale*parts(l, z)[6][::2],
                  angular=m.a*(m.k.T@db)/l.unit)
    result = {}
    for key, (w, drive, project) in (modes or sectors(l)).items():
        measured = (drive.conj().T@project(z)).real
        result[key] = np.linalg.norm(measured-output[key])
    return result


def feedback(layer, difference):
    """Verify adjoint output and visibility of all homogeneous parent modes."""
    modes = sectors(layer)
    checks = duality(layer, difference, modes)
    result = {}
    for key, (w, drive, _) in modes.items():
        spectrum = np.linalg.eigvalsh(gram(w, drive, LONG*T)/(LONG*T))
        require(checks[key] < 1.e-12 and min(spectrum) > 0, "transmitting modes visible")
        result[key] = dict(least_observation=np.sqrt(spectrum.min()),
                           strongest_observation=np.sqrt(spectrum.max()), dual_error=checks[key])
    return result
