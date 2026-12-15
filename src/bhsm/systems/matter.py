"""Exact conditional transfers from structural charges to matter balances.

Use one declared observer, clock, reference, boundary and system of units per
frame token. The energy and momentum controls below use c = 1. They take
supplied physical quantities and do not select a spectrum or an equation of state.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as Q


def _exact(value):
    if type(value) not in (Q, int, str):
        raise TypeError("use a Fraction, integer or rational string")
    return Q(value)


def _triple(values):
    if isinstance(values, (str, bytes)):
        raise TypeError("supply a three-component vector")
    vector = tuple(map(_exact, values))
    if len(vector) != 3:
        raise ValueError("expected three spatial components")
    return vector


def bridge(up, down, electron, neutrino=0):
    """Compose admitted quark and lepton charges in a common positive unit."""
    u, d, e, nu = map(_exact, (up, down, electron, neutrino))
    p, n = 2*u + d, u + 2*d
    capture = p + e - n - nu
    if not (p > 0 and n == 0 and p + e == 0 and nu == 0 and capture == 0):
        raise ValueError("incompatible signs, charge ratios or neutral sector")
    charges = dict(up=u, down=d, electron=e, neutrino=nu, proton=p, neutron=n)
    return {
        "status": "conditional",
        "physical_prediction": False,
        "assumptions": [
            "Common electric generator on the admitted matter representations",
            "uud and udd net valence counts with charge-neutral additional pairs",
            "Additive generator on the constituent product",
        ],
        "empirical_reference": None,
        "relative_error": None,
        "charges": {name: str(x) for name, x in charges.items()},
        "atom_coefficients": {"protons": str(p), "neutrons": str(n), "electrons": str(e)},
        "capture_residual": str(capture),
        "hydrogen": str(p + e),
        "hydrogen_molecule": str(2*(p + e)),
        "singly_ionized_helium_4": str(2*p + 2*n + e),
        "open": [
            "Hadron states and normalized current matrix elements",
            "Atomic and molecular binding, reaction rates and material stress",
            "Physical inertia, stellar support and surface-to-core matching",
        ],
    }


def material_charge(record, *, protons, neutrons, electrons):
    """Charge of an inventory with no other charged species."""
    counts = (protons, neutrons, electrons)
    if not all(type(n) is int and n >= 0 for n in counts):
        raise ValueError("particle counts must be nonnegative integers")
    z = record["charges"]
    # Recompute from the upstream generators rather than trusting derived fields.
    coeff = bridge(z["up"], z["down"], z["electron"], z["neutrino"])["atom_coefficients"]
    return sum(n * Q(coeff[k]) for n, k in zip(counts, ("protons", "neutrons", "electrons")))


def current(streams):
    """Return (total charge, integrated convective current) in one frame.

    Each stream is (signed charge, three-velocity). This omits internal
    polarization and magnetization currents. No velocity is assigned by charge.
    """
    q = Q(0)
    j = [Q(0)] * 3
    for charge, velocity in streams:
        v = _triple(velocity)
        if sum(x*x for x in v) >= 1:
            raise ValueError("timelike material streams required")
        w = _exact(charge)
        q += w
        for i in range(3):
            j[i] += w*v[i]
    return q, tuple(j)


@dataclass(frozen=True)
class Balance:
    """A signed charge and four-momentum in one declared common frame."""

    frame: str
    charge: Q
    energy: Q
    momentum: tuple = (0, 0, 0)

    def __post_init__(self):
        if not isinstance(self.frame, str) or not self.frame.strip():
            raise ValueError("declare the shared frame and units")
        object.__setattr__(self, "charge", _exact(self.charge))
        object.__setattr__(self, "energy", _exact(self.energy))
        object.__setattr__(self, "momentum", _triple(self.momentum))

    def __add__(self, other):
        if not isinstance(other, Balance):
            return NotImplemented
        if self.frame != other.frame:
            raise ValueError("convert the observer, units and reference before addition")
        return Balance(self.frame, self.charge + other.charge, self.energy + other.energy,
                       tuple(x + y for x, y in zip(self.momentum, other.momentum)))

    def __neg__(self):
        return Balance(self.frame, -self.charge, -self.energy, tuple(-x for x in self.momentum))

    def __sub__(self, other):
        return self + (-other)

    @property
    def invariant_squared(self):
        """Minkowski square, meaningful as mass squared only on physical states."""
        return self.energy**2 - sum(x*x for x in self.momentum)

    @property
    def balanced(self):
        """Check every component of a residual, including the outgoing momentum."""
        return not (self.charge or self.energy or any(self.momentum))


def radiative_capture(initial, released):
    """One massless outgoing quantum along +x, in the initial rest frame.

    'released' is the specified rest-energy difference, including binding
    and environmental changes once. Returns the recoiling remnant and radiation.
    """
    defect = _exact(released)
    if any(initial.momentum) or not 0 < defect < initial.energy:
        raise ValueError("positive rest mass and positive submass defect required")
    energy = defect * (1 - defect/(2*initial.energy))
    photon = Balance(initial.frame, 0, energy, (energy, 0, 0))
    return initial - photon, photon


def static_boost(energy, integrated_stress):
    """Infinitesimal active boost response of a stationary stressed region.

    integrated_stress[i][j] is the spatial integral of T^ij on the same slice.
    An open region may have support terms from walls or its surroundings.
    """
    energy = _exact(energy)
    stress = tuple(_triple(row) for row in integrated_stress)
    if len(stress) != 3 or stress != tuple(zip(*stress)):
        raise ValueError("symmetric 3 by 3 spatial stress required")
    return tuple(tuple(x + (energy if i == j else 0) for j, x in enumerate(row))
                 for i, row in enumerate(stress))


def transverse_stress(wavevector, profile):
    """Real Fourier control (k² I - k k^T) times a scalar profile coefficient.

    A conserved stress perturbation can be visible at nonzero wave number
    while contributing nothing to the integrated static stress.
    """
    k = _triple(wavevector)
    a = _exact(profile)
    k2 = sum(x*x for x in k)
    return tuple(tuple(a*((k2 if i == j else 0) - x*y) for j, y in enumerate(k))
                 for i, x in enumerate(k))


def energy_residual(before, after, pressure_work, net_in):
    """Signed local energy mismatch with pressure work positive for expansion.

    In a homogeneous comoving cell pressure_work = integral p dV. net_in
    includes the remaining signed transfers and sources, counted once.
    All entries must use the same clock and volume convention.
    """
    a, b, w, f = map(_exact, (before, after, pressure_work, net_in))
    return b - a + w - f
