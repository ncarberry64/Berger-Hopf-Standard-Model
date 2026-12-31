"""Integer-frequency angular source and reversible work in zero-loss optical flow."""
from dataclasses import dataclass

import numpy as np

from .binding_contact import constants
from .gap_metric import require
from .preparation_skin import Skin
from .recirc_loop import model


def symbol_modes(loop):
    """Face coordinates of k(a) at exp(i*m*a), including the constant."""
    freq = abs(loop.rot).sum(axis=0)
    rows = {0: (freq == 0)[:, None]*loop.k}
    for m in range(2, 2*len(loop.a)+1, 2):
        rows[m] = .5*(freq == m)[:, None]*(loop.k-1j*(loop.rot@loop.k)/m)
        rows[-m] = rows[m].conj()
    return rows


@dataclass
class Harmonic:
    """All matrices act on the active coordinates of the first angular field."""
    source: np.ndarray
    transparent: np.ndarray
    velocity: np.ndarray
    sky: dict

    @property
    def rank(self):
        return self.source.shape[1]

    @property
    def active(self):
        return self.source[:self.rank]

    def residual(self, b):
        """The zero-loss condition given the full normalized source harmonic."""
        return b-self.source@np.linalg.solve(self.active, b[:self.rank])

    def differential(self):
        """Map active source to the active field sum at this integer frequency."""
        return np.linalg.inv(self.active)-np.linalg.inv(self.transparent)


def harmonic(skin, n, inertia=1/48):
    """Transport, relative layer velocity and source at one positive frequency."""
    require(isinstance(n, int) and n > 0 and 0 < inertia <= 1/48, "frequency and inertia")
    m, c, freq2 = skin.m, skin.c, skin.k2
    j = len(m.a)
    r = j if n % 2 else min(j, n//2-1)
    v = (freq2/(n*n-freq2))[:, None]*c[:, :r]
    k = symbol_modes(m)
    sky = {a: -a/(n+a)*p[:, :r] for a, p in k.items() if a != -n}
    free = skin.u@v-sum(sky.values())
    bare = np.diag(1/m.a)[:, :r]-sum(k[a].conj().T@m.q@h for a, h in sky.items())
    sky[-n] = free
    response = bare-inertia*c.T@v
    if -n in k:
        response -= k[-n].conj().T@m.q@free
    require(np.linalg.norm(response.imag)+np.linalg.norm(bare.imag) < 1.e-10,
            "real angular response")
    return Harmonic(response.real, bare[:r].real, v, sky)


def tail(skin, inertia=1/48):
    """Leading corrections to the first field and the field sum as n tends to infinity."""
    m, c = skin.m, skin.c
    material = inertia*c.T@(skin.k2[:, None]*c)
    x = m.rot@m.k
    ray = x.T@m.bulk@x
    require(np.linalg.norm(ray-.8*np.diag(1/m.a)) < 1.e-10, "angular derivative norm")
    scale = np.outer(m.a, m.a)
    return scale*(ray+material), scale*material


def _frequency_check(skin, n):
    """Dimension, field-sum signature and lossless mean power at one frequency."""
    h = harmonic(skin, n)
    for x in (h.active, h.transparent):
        require(np.linalg.norm(x-x.T) < 1.e-10 and np.all(np.linalg.eigvalsh(x) > 0),
                "positive active response")
    sign = np.linalg.eigvalsh(h.differential())
    count = int(np.sum(sign > 0))
    expected = int(np.sum(skin.k2[1:h.rank+1] < n*n))
    require(count == expected and np.all(abs(sign) > 1.e-10), "field sum signature")
    # Complex phases test both the contact trace and the net work.
    z = np.exp(1j*np.arange(h.rank))
    b = h.source@z
    require(np.linalg.norm(h.residual(b)) < 1.e-10 and
            np.linalg.norm((sum(h.sky.values())-skin.u@h.velocity)@z) < 1.e-10,
            "source and closing trace")
    right = -np.linalg.solve(h.transparent, b[:h.rank])
    require(abs(np.real(1j*n*np.vdot(z, b[:h.rank]))) < 1.e-10 and
            abs(np.real(1j*n*np.vdot(right, b[:h.rank]))) < 1.e-10, "periodic work")
    return h.rank, count


def _high_check(skin, n):
    """Measure the corrections after removing their analytic n^-2 dependence."""
    h = harmonic(skin, n)
    leading = tail(skin)
    scaled = (n*n*(np.linalg.inv(h.active)-np.diag(skin.m.a)), n*n*h.differential())
    changes = [np.linalg.norm(x-y)/np.linalg.norm(y) for x, y in zip(scaled, leading)]
    return dict(frequency=n, first_relative_error=round(float(changes[0]), 9),
                sum_relative_error=round(float(changes[1]), 9))


def audit(electron):
    """Only response matrices. No charged trajectory, reference fit or sky replay."""
    _, lam = constants(electron)
    sky = model(None, lam/3, degree=7, rigid_only=True)
    skin = Skin(sky)
    last = 2*len(sky.a)+2
    rank, positive = zip(*(_frequency_check(skin, n) for n in range(1, last+1)))
    h = harmonic(skin, 4)
    source = h.source[:, 0]
    require(rank[1] == 0 and rank[3] == 1 and
            np.linalg.norm(source[:2]-[89/105, 17*np.sqrt(6)/630]) < 1.e-11 and
            abs(h.transparent[0, 0]-14/15) < 1.e-11, "low frequency selection")
    high = [_high_check(skin, n) for n in (32, 64, 128)]
    require(high[-1]["sum_relative_error"] < .003, "high harmonic limit")
    return dict(status="conditional angular compatibility and reversible work",
                assumptions=["partial reflection and vanishing angular loss",
                             "rigid angular inventories and periodic first sky",
                             "transparent field evaluated only at integer harmonics"],
                angular_degree=len(sky.a), inertia=1/48, frequencies=list(range(1, last+1)),
                allowed_source_dimensions=list(rank), field_sum_positive_counts=list(positive),
                second_harmonic_source_zero=True,
                fourth_unit_first_shift=dict(source=source.round(10).tolist(),
                                             second_shift_degree_one=round(-89/98, 10),
                                             first_energy_swing=round(89/210, 10)),
                large_frequency_checks=high, mean_work_per_harmonic=0,
                charged_cycle_established=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
