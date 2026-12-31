"""Resonant Maxwell balance and free transition rules for the optical charged pair."""
import numpy as np

from .gap_metric import require
from .organize_flow import environment


def forcing(layer, state, source, a, b, ds):
    """Additive terms in (d/dt - i omega)(speed + i omega potential).

    The strain contribution ds is the raw stress Hamiltonian vector.
    """
    require(np.shape(state) == np.shape(ds) == (layer.size,), "Maxwell state layout")
    r, lam = layer.r, layer.r.a.lam
    rho, current, _ = source
    _, _, dp, dv = r.unpack(ds)
    def angular(field):
        cross = np.einsum("j,jkl->kl", field/layer.unit, layer.cross)
        return -.5*lam*(cross.T@rho)
    return np.stack([lam*current, angular(a), angular(-b), dv+1j*np.sqrt(r.omega2)*dp])


def _free(r):
    """Signed half-integer spectrum used for the interaction picture only."""
    base = r.base.copy()
    m = r.a.m
    base[:m, m:] = base[m:, :m] = 0.
    energies, vectors = np.linalg.eigh(base)
    levels = np.floor(energies)+.5
    require(max(abs(energies-levels)) < 1.e-10, "free comparison levels")
    return base, levels, vectors


def _remove(r, levels, vectors, spectrum):
    """Solve the commutator equation with zero resonant entries."""
    delta = levels[:, None]-levels
    omega = np.sqrt(r.omega2)[:, None, None]
    denominator = spectrum[:, None]-spectrum-omega
    current = vectors.T@(-r.p)@vectors
    resonant = delta == omega
    require(np.max(abs(current[resonant]), initial=0.) < 1.e-10, "free Maxwell resonance")
    margin = 1-r.a.mu**2/(r.a.n+1.5)
    require(margin > .5 and np.min(abs(denominator[~resonant])) > margin-1.e-10,
            "nonresonant current gap")
    d = np.divide(current, denominator, out=np.zeros_like(current), where=~resonant)
    return vectors@d@vectors.T


def correctors(r, *, massive=False):
    """D_l satisfying [H_free,D_l] - omega_l D_l = -r.p[l]."""
    if massive:
        energies, vectors = np.linalg.eigh(r.base)
        return _remove(r, np.floor(energies)+.5, vectors, energies)
    _, levels, vectors = _free(r)
    return _remove(r, levels, vectors, levels)


def _screen(layer):
    """Audit all free transitions at one finite resolution, without a launch."""
    r = layer.r
    base, levels, vectors = _free(r)
    gap = levels[:, None]-levels
    degree = np.arange(1, layer.degree+1)
    same = np.sign(levels[:, None]) == np.sign(levels)
    excluded = same & (abs(gap) > 2*degree[:, None, None])
    spin = vectors.T@layer.spin@vectors
    require(np.max(abs(spin[excluded])) < 1.e-10, "same-band angular support")
    mixed = (abs(gap) < 2*(r.a.n+2)) & ~same
    require(np.max(abs(spin[:, mixed]), initial=0.) < 1.e-10,
            "first opposite-band frequency")
    omega = np.sqrt(r.omega2)
    for free, d in ((base, _remove(r, levels, vectors, levels)),
                    (r.base, correctors(r, massive=True))):
        residual = free@d-d@free-omega[:, None, None]*d+r.p
        require(np.max(abs(residual)) < 1.e-10, "current commutator identity")
        if free is base:
            require(abs(np.linalg.norm(d[0], 2)-1/np.sqrt(2)) < 1.e-11,
                    "first-mode correction norm")
    return dict(winding=r.a.n, radial_order=r.a.order, angular_degree=layer.degree,
                transverse_modes=len(omega),
                first_possible_opposite_band_frequency=2*(r.a.n+2),
                excluded_even_free_matter_frequencies=list(range(2, 2*(r.a.n+2), 2)),
                massive_gap_bound=int(1.e11*(1-r.a.mu**2/(r.a.n+1.5)))/1.e11)


def audit(electron):
    """Matrix identities and conditional recurrence tests. No charged evolution."""
    layer = environment(electron, 5, 7, 10)
    return dict(status="conditional optical selection and resonance identities",
                assumptions=["fixed reflected winding and polynomial radial truncation",
                             "both signed bands retained",
                             "static free-source conclusion uses lossless angular recurrence",
                             "full Maxwell test includes both shifts and strain"],
                matrix_check=_screen(layer), absolute_matrix_errors_below=1.e-10,
                first_massless_corrector_norm=round(1/np.sqrt(2), 11),
                first_correction_bound=round(layer.r.a.lam/np.sqrt(2), 11),
                resonant_free_matter_current=False, coupled_recurrence_established=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
