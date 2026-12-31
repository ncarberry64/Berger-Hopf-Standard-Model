"""Bounds on the relative winding, signed zero and Maxwell flux of an axial bend."""
from types import SimpleNamespace as NS

import numpy as np

from . import deformation_fields as df, electron_knot as knot
from .gap_metric import require
from .selection_modes import radial


def layers(run, sol):
    """Retain the physical conjugates exactly once for a single spatial harmonic."""
    twice = df.add(df.A, df.A)
    require(set(run.fields) == {df.A, df.neg(df.A)} and set(sol) == {df.O, twice},
            "one complete spatial axis and both quadratic sectors")
    return ({df.O: run.bg}, run.fields,
            {df.O: sol[df.O].field, twice: sol[twice].field, df.neg(twice): sol[twice].mirror})


def remove_phase(bg, mean):
    """Separate the infinitesimal global phases, leaving the original rows untouched."""
    phases, columns = [], []
    for base, wave in zip(bg.ket, mean.ket, strict=True):
        require(base.key == wave.key, "mean in the same angular sector")
        u, v = base.rows, wave.rows
        norm = bg.w@np.sum(abs(u)**2, axis=(1, 2))
        phase = (bg.w@np.sum(u.conj()*v, axis=(1, 2))).imag/norm
        phases.append(phase)
        columns.append(NS(key=wave.key, rows=v-1j*phase*u))
    return np.asarray(phases), NS(ket=columns, D=mean.D)


def sampled_upper(values, degree):
    """Bound a vector trigonometric polynomial by a polar midpoint grid.

    Requires a norm invariant under the polar reflections, including derivatives.
    """
    n = len(values)
    factor = 1-.5*(degree*np.pi/(4*n))**2
    require(factor > 0., "resolve the radial trigonometric polynomial")
    return np.linalg.norm(values.reshape(n, -1), axis=1).max()/factor


class Projection(knot._Projection):
    def __init__(self, bg, count, degree_cap, samples=1024):
        super().__init__(bg, count)
        self.nodes = np.sin((np.arange(samples)+.5)*np.pi/(2*samples))**2
        self.sampled = {}
        self.degree_cap = degree_cap

    def spinor(self, column, owner, harmonic, base):
        key = df.add((5, 0) if owner == 0 else (0, 5), harmonic)
        require(column.key == key, "consistent angular indices")
        rows = []
        for spin in (0, 1):
            powers = tuple(map(abs, df.add(key, (spin, spin))))
            c, degree = self.coefficients(powers, column.rows[:, spin, :])
            if base and spin == 0:
                c[0, owner] -= 1.
            if powers not in self.sampled:
                f, dy = radial(self.nodes, *powers, self.count)
                self.sampled[powers] = f, dy*(2*np.sqrt(self.nodes*(1-self.nodes)))[:, None]
            require(degree[-1] <= self.degree_cap, "resolve all polar powers")
            val, slope = (sampled_upper(f@c, self.degree_cap) for f in self.sampled[powers])
            rows.append([val, slope, *(np.abs(harmonic)*val)])
        return np.linalg.norm(rows, axis=0)


def _bounds(waves, projection):
    legs, electric = np.zeros((2, 4)), np.zeros(4)
    for k, wave in waves.items():
        require(np.max(abs(wave.D-waves[df.neg(k)].D.conj())) < 1.e-10,
                "real canonical displacement")
        for j, column in enumerate(wave.ket):
            legs[j] += projection.spinor(column, j, k, wave is projection.bg)
        electric += projection.electric(wave.D, k, wave is projection.bg)
    return np.linalg.norm(legs, axis=0), electric


def _project(fields, reduced, count, cap):
    proj = Projection(fields[0][df.O], count, cap)
    coeffs, residuals = [], []
    for layer in (*fields, reduced):
        proj.residual = 0.
        coeffs.append(_bounds(layer, proj))
        residuals.append(proj.residual)
    return np.array(coeffs), np.array(residuals)


def _assessment(bounds, amplitude, width):
    spinor, electric = bounds[:, 0], bounds[:, 1]

    def margin(a):
        return knot._margin(spinor, electric, a, width)

    def good(m):
        return all(v > 0 for k, v in m.items() if k.endswith("_lower"))

    require(good(margin(0.)), "band must certify the reference field")
    lo, hi = 0., 1.
    for _ in range(42):
        mid = .5*(lo+hi)
        if good(margin(mid)):
            lo = mid
        else:
            hi = mid
    m = margin(amplitude)
    return dict(amplitude_test=amplitude, amplitude_safe=lo,
                all_positive=good(m), hopf_abs=25 if m["texture_norm_lower"] > 0 else None,
                spinor_bounds=spinor, margins=m)


def measure(run, sol, amplitude=1.e-5, width=.06):
    """Both the unaltered quadratic spinors and the representative without mean phase."""
    fields = layers(run, sol)
    phases, mean = remove_phase(run.bg, fields[2][df.O])
    reduced = {**fields[2], df.O: mean}
    count = max(48, run.response.orders[2]+3)
    require(count+8 <= len(run.bg.y)-10, "adequate original quadrature for retained modes")
    cap = 2*(count+7)+9
    b, r = _project(fields, reduced, count, cap)
    c, s = _project(fields, reduced, count+8, cap)
    data = np.maximum(b, c)
    residual = np.maximum(r, s)
    relative_error = max(residual/(1+data[:, 0, 0]))
    change = np.max(abs(b-c)/(1+abs(data)))
    require(relative_error < 1.e-8 and change < 1.e-5, "reconstruct all layers at two orders")
    primary = _assessment(data[:3], amplitude, width)
    stripped = _assessment(data[[0, 1, 3]], amplitude, width)
    checks = dict(reconstruction_by_layer=residual, normalized_error=relative_error,
                  relative_bound_change=change, projection_counts=[count, count+8])
    return dict(**primary, charge_zero_band_y=[.5-width, .5+width], checks=checks,
                electric_bounds=data[:3, 1], phase_coefficients=phases,
                phase_reduced=stripped, complete_orders=[0, 1, 2],
                status="uniform estimates for finite quadratic snapshots, no remainder bound",
                physical_seed_identified=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
