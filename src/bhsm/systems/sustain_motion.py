"""Finite differences in shape, timing and the actual direction of surface motion."""
import numpy as np

from .gap_metric import require
from .pattern_history import CELLS, LONG
from .pattern_inverse import blocks
from .pattern_long import response_rms, shape, squared
from .pattern_motion import window
from .preparation_waves import Waves
from .recurrence_live import coordinates
from .sustain_balance import rule


def level_coordinates(layer, c):
    """Free-level frame fixed by the release, with both mass rows."""
    p = coordinates(layer)[1]
    u, v = np.split(c, 2, axis=1)
    return np.column_stack((u@p, v@p))/np.linalg.norm(c, axis=1)[:, None]


def level_split(a, b):
    """Exact decomposition of the ray distance into magnitudes and relative phases."""
    size = .5*squared(abs(a)-abs(b))
    population = size*(2-size)
    distance = squared(shape(b, a))
    phase = distance-population
    require(phase.min() >= -2.e-15, "phase cannot reduce the magnitude discrepancy")
    return np.stack((population, phase), axis=1)


def phase_floor(a, b):
    """Relax one circular time shift to one arbitrary complex phase per temporal frequency."""
    aa, bb = (np.fft.fft(z[:-1].reshape(LONG, CELLS, -1), axis=1)/CELLS for z in (a, b))
    inner = (aa.conj()*bb).sum(axis=-1)
    rot = np.divide(inner, abs(inner), out=np.ones_like(inner), where=abs(inner) > 0)
    raw = squared(aa-bb).sum(axis=1)
    left = squared(aa*rot[:, :, None]-bb).sum(axis=1)
    require(np.all(left <= raw*(1.+1.e-7)+1.e-30), "relaxed time-shift bound")
    return np.column_stack((raw, left))


def wedge(a, b):
    i, j = np.triu_indices(4, k=1)
    return a[:, i]*b[:, j]-a[:, j]*b[:, i]


def dynamics(w, a):
    """Elastic, charged and returning accelerations in material units."""
    terms = np.stack([-w.freq2*a["strain"], -w.scale*a["pressure"], -a["sky"]@w.k], axis=1)
    return a["rate"], terms


def turn(w, base, other):
    """Angular misalignment of the two surface velocities, weighted by their speeds."""
    u, f = dynamics(w, base)
    v, g = dynamics(w, other)
    area = wedge(u, v)
    # Use differences so identical histories give exact zero.
    rate = np.stack([wedge(f[:, i], v-u)+wedge(u, g[:, i]-f[:, i]) for i in range(3)], axis=1)
    power = 2*np.einsum("tk,tik->ti", area, rate)
    num, den = squared(area), squared(u)*squared(v)
    require(den.min() > 0, "nonzero material speeds")
    def pieces(order):
        q = rule(order)
        return np.stack([q@power[window(i)] for i in range(LONG)])
    integrals = pieces(11)
    endpoints = num[::CELLS]
    scale = max(endpoints.max(), num.mean(), 1.e-30)
    residual = np.diff(endpoints)-integrals.sum(axis=1)
    # Fraction of the actual transverse disturbance along the ongoing reference turn.
    force = f.sum(axis=1)
    tang = force-(force*u).sum(axis=1)[:, None]*u/squared(u)[:, None]
    require(squared(tang).min() > 0, "nonzero turn")
    projected = squared(u)*((v-u)*tang).sum(axis=1)**2/squared(tang)
    require(np.max(projected-num) < 1.e-10*scale, "projection bound")
    return dict(angle_square=blocks(num)/blocks(den), weight=blocks(den),
                aligned_share=blocks(projected)/blocks(num), signed_cos_minimum=np.min(
                    (u*v).sum(axis=1)/np.sqrt(den)), squared_area=endpoints, change=integrals,
                relative_error=np.max(abs(residual))/scale,
                relative_quadrature=np.max(abs(integrals-pieces(9)))/scale,
                acceleration_square=blocks(squared(g.sum(axis=1)-force)))


def audit(response, b, a):
    levels = [level_coordinates(response.layer, z["column"]) for z in (a, b)]
    decomposition = blocks(level_split(*levels))
    signals = {k: row["rms"] for k, row in response_rms(b, a).items()}
    err = np.max(abs(np.sqrt(decomposition.sum(axis=1))/signals["column"]-1))
    require(err < 1.e-7, "two representations of the charged difference")
    floors = {k: phase_floor(a[k], b[k]) for k in ("exchange", "pressure", "magnetic")}
    return dict(rms=signals, pressure_rows=blocks((a["pressure"]-b["pressure"])**2),
                levels=decomposition, timing=floors, turn=turn(Waves(response.layer), b, a))
