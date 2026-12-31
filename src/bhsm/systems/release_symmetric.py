"""A symmetric return using only the saved spatial transition pattern."""
import numpy as np
from scipy.special import roots_legendre

from .gap_metric import require
from .release_packet import ledger
from .release_propagation import modes


def audit(energy, lam, stationary):
    """An externally timed source. The amplitudes are fixed by the requested totals."""
    frequency = 12
    projection = next(d["current"] for d in stationary["modes"] if d["curl"] == frequency)
    energies = (energy+np.array([1., -1.])*frequency)/2
    require(energies.min() > 0, "two temporal signs")
    coefficient = np.sqrt(2*energies/lam)/abs(projection)
    multiples = int(np.ceil(2*sum(coefficient)/np.pi))
    duration = multiples*np.pi
    z = -coefficient*np.sign(projection)/duration
    require(np.sum(abs(z)) <= .5, "coherence cap")
    # Both signs act only at |curl|=12. The opposite curl here is reflection odd.
    signs = -2*lam*duration*projection*z
    x, w = roots_legendre(96)
    y = (x+1)/2
    sigma, basis = modes(y, 2)
    require(sigma[1] == frequency and sigma[2] == -frequency, "frequency pair")
    E = basis[:, :, 1]*sum(signs)/2
    B = -1j*basis[:, :, 1]*(signs[0]-signs[1])/2
    result = ledger(y, w/2, E, B, lam)
    require(abs(result["energy"]-energy) < 1.e-10 and abs(result["mean_y"]-.5) < 1.e-12
            and max(abs(np.array(result["angular"])-[5, -5])) < 1.e-10, "symmetric target")
    return dict(curl=frequency, projection=projection, temporal_energies=energies.tolist(),
                prescribed_amplitudes=z.tolist(), duration_over_pi=multiples,
                ledger=result, stationary_pattern_only=True, occupation_evolved=False)
