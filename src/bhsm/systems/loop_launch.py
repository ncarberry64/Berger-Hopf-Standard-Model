"""Release a locally balanced pair in the previous fixed optical equations."""
import numpy as np

from .circulation_moving import Linked, basis
from .gap_metric import require
from .selection_radial import RadialEquations, real_inner


class Overlap(RadialEquations):
    """Same phase sectors as the circulating trial, zero initial Maxwell data."""
    def __init__(self, electron, order, *, winding=5):
        require(winding > 0 and winding % 2 == 1 and order >= (winding+1)//2,
                "regular polynomial overlap")
        a = Linked(electron, winding, order=order, grid=144)
        super().__init__(a, 1.)
        self.level = 0.
        y = a.y
        from scipy.special import beta
        amplitude = np.sqrt(2772 if winding == 5 else .5/beta(winding+1, winding+2))
        u = amplitude*y**(winding/2)*(1-y)**((winding+1)//2)
        d = amplitude*y**((winding+1)//2)*(1-y)**(winding/2)
        self.upper, self.lower = a.u.T@(a.w*u), a.d.T@(a.w*d)
        require(max(abs(a.u@self.upper-u)) < 1.e-12 and
                max(abs(a.d@self.lower-d)) < 1.e-12, "overlap columns")

    def initial(self, phase):
        require(abs(abs(phase)-1) < 1.e-12, "relative phase")
        a = self.a
        c = np.r_[self.upper, phase*self.lower, np.zeros(a.m)]
        v, j = self.sources(c.real, c.imag)
        require(max(abs(v)) < 1.e-12 and max(abs(j)) < 1.e-12, "neutral launch")
        return np.r_[c.real, c.imag, np.zeros(2*a.field_order)]


def energy_phase(energy, direction=1):
    cosine = (1-energy)/12
    require(abs(cosine) <= 1 and direction in (-1, 1), "launch energy")
    return complex(cosine, direction*np.sqrt(1-cosine**2))


def history(r, phase, count=1024, tol=2.e-11):
    """Independently compare charge in the half, electric flux and current on the cut."""
    t, (x, y, p, speed) = r.run(phase, count, tol)
    c = x+1j*y
    a, k = r.a, r.scalar
    half = real_inner(c, c)-2*real_inner(c, r.mass@c)
    parts = c.reshape(2, a.m, -1)
    point = np.array([.5])
    u = 2.**(-2.5)*basis(point, 5, 0, a.order+1)[0][0]
    d = 2.**(-3.5)*basis(point, 6, 1, a.order)[0][0]
    upper = u@parts[:, :a.order+1]
    lower = d@parts[:, a.order+1:]
    crossing = 4*(upper[0].conj()*lower[0]-upper[1].conj()*lower[1]).imag
    h = r.base@c+np.einsum("kt,kij,jt->it", p, r.p, c, optimize=True)
    vc = np.einsum("kij,jt->kit", r.v, c, optimize=True)
    v = 2*a.lam*np.einsum("it,kit->kt", c.conj(), vc).real/r.gauss[:, None]
    cdot = -1j*(h+np.einsum("kt,kit->it", v, vc))
    rate = 2*real_inner(cdot, c-2*r.mass@c)
    electric = basis(point, 0, 0, a.field_order)[1][0, k]@v/a.lam
    longitudinal = np.sum(r.gauss[:, None]*v**2, axis=0)/(2*a.lam)
    transverse = np.sum(r.omega2[:, None]*p**2+speed**2, axis=0)/a.lam
    energy = 2*real_inner(c, h)+longitudinal+transverse
    return dict(time=t, free_overlap=abs(c[0]), contrast=half, flux=electric, crossing=crossing, derivative=rate,
                norm=real_inner(c, c), energy=energy, longitudinal=longitudinal,
                transverse=transverse)


def summary(data, energy):
    c = data["contrast"]
    k = int(np.argmax(c))
    field = data["longitudinal"]+data["transverse"]
    require(max(abs(data["flux"]-c)) < 1.e-10 and
            max(abs(data["norm"]-1)) < 1.e-9 and
            max(abs(data["energy"]-energy)) < 1.e-8 and
            max(abs(data["crossing"]-data["derivative"])) < 1.e-8,
            "Gauss, norm, energy and crossing")
    require(min(c) < -.34 and max(c) > .98 and abs(c[-1]) < .001 and
            max(data["free_overlap"]) < .618, "separate without capture")
    return dict(energy=energy, initial_contrast_rate=round(float(data["crossing"][0]), 10),
                initial_contrast_acceleration=round(24*2772/1024*(1-energy)/12, 10),
                contrast_range=np.round([min(c), max(c)], 8).tolist(),
                peak_time_over_pi=round(float(data["time"][k]/np.pi), 9),
                final_contrast=round(float(c[-1]), 9),
                maximum_free_overlap=round(float(max(data["free_overlap"])), 8),
                field_energy_at_peak=round(float(field[k]), 10),
                field_energy_at_end=round(float(field[-1]), 12))


def audit(electron, energy):
    """Matched energy versus no initial current. Reverse sources by the exact symmetry."""
    coarse, fine = (Overlap(electron, k) for k in (12, 16))
    trials = {}
    for label, target in (("equal_energy", energy), ("no_current", 13.)):
        phase = energy_phase(target)
        a = history(coarse, phase)
        b = history(fine, phase, tol=2.e-12)
        summary(a, target)
        require(max(max(abs(a[k]-b[k])) for k in b) < 1.e-7, "launch refinement")
        trials[label] = summary(b, target)
        if label == "equal_energy":
            # Report one in four samples for the plot. Detect extrema on the full grid.
            trial = trials[label]
            trial["trace"] = {key: val[::4].round(9).tolist() for key, val in
                              (("time_over_pi", b["time"]/np.pi), ("contrast", b["contrast"]),
                               ("free_overlap", b["free_overlap"]),
                               ("field_energy", b["longitudinal"]+b["transverse"]))}
    return dict(status="new finite releases on unit optical scale", orders=[12, 16],
                sampled_intervals=1024, gauss_error_below=1.e-10, continuity_error_below=1.e-8,
                energy_error_below=1.e-8, absolute_refinement_change_below=1.e-7,
                initial_local_charge=0, initial_electromagnetic_field=0,
                assumptions=["the same signed pair sectors as the stationary example",
                             "matched energy fixes relative phase cosine, positive sine chosen",
                             "unit scale, no perturbed Einstein data or new parent fit"],
                trials=trials, free_overlap_upper=.618, stationary_overlap_upper=.64,
                formation_selected=False, capture_demonstrated=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
