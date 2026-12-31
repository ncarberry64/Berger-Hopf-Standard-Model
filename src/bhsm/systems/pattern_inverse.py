"""Recover the material history and pressure from transverse data and the sky."""
from math import comb

import numpy as np

from .gap_metric import require
from .pattern_history import CELLS, LONG
from .pattern_motion import window, weights
from .preparation_waves import Waves
from .recirc_loop import T


def relative(error, reference):
    return np.linalg.norm(error)/np.linalg.norm(reference)


def derivative(x, n):
    """Centered polynomial derivative through degree 2n. Discard n knots on either side."""
    require(1 <= n <= 24 and len(x) > 2*n, "stencil size")
    return sum((-1)**(j+1)*comb(2*n, n-j)/comb(2*n, n)/j
               *(x[n+j:len(x)-n+j]-x[n-j:len(x)-n-j]) for j in range(1, n+1))*CELLS/T


def recover(w, p, v, sky, design, n):
    """Use potential, momentum and ray moments only. Save the two derivatives for the check."""
    sub = slice(n, -n)
    rhs = derivative(p, n)-v[sub]
    d = np.einsum("tij,tj->ti", np.linalg.pinv(design[sub]), rhs)
    cut = slice(3*n, -3*n)
    local = -(derivative(derivative(d, n), n)+d[2*n:-2*n]*w.freq2)/w.scale**2
    parent = -(sky[cut]@w.k)/w.scale
    return d, local, parent


def inverse(response, a):
    w = Waves(response.layer)
    p, v = a["potential"], a["momentum"]
    design = np.einsum("ijk,tk->tji", response.stress.w, v)
    sv = np.linalg.svd(design, compute_uv=False)
    require(sv.min() > 1.e-9, "four resolved strains in the Maxwell readout")
    checks = {}
    for n in (8, 12):
        d, local, sky = recover(w, p, v, a["sky"], design, n)
        truth = a["pressure"][3*n:-3*n]
        direct = a["shape"][n:-n]
        checks[str(n)] = dict(relative_shape=relative(d-direct, direct),
                              max_shape_error=np.max(abs(d-direct)),
                              relative_pressure=relative(local+sky-truth, truth),
                              relative_if_sky_omitted=relative(local-truth, truth),
                              max_pressure_error=np.max(abs(local+sky-truth)))
    return dict(min_singular=sv.min(), worst_condition=max(sv[:, 0]/sv[:, -1]), stencils=checks)


def pressure_parts(response, sample):
    """Four terms of the exact moving stress, including momentum and magnetic stress."""
    l = response.layer
    st = response.stress
    c, p, v = sample["column"], sample["potential"], sample["momentum"]
    rho = sample["charge"]
    i, j = st.ij
    u, d = np.split(c, 2, axis=1)
    signed = ((u[:, i].conj()*u[:, j]-d[:, i].conj()*d[:, j]).real)*st.factor
    current = (signed@st.mag.T).reshape(len(c), 4, -1)

    def quadratic(x, h):
        return np.einsum("ij,kjl,il->ik", x, h, x)

    terms = np.stack([2*signed@st.t.T, 2*np.einsum("ijk,ik->ij", current, p),
                      .5*quadratic(rho, st.g),
                      (quadratic(p, st.b)+quadratic(v, st.w))/l.r.a.lam], axis=1)
    require(np.max(abs(terms.sum(axis=1)-sample["pressure"])) < 1.e-10, "pressure components")
    return terms


def blocks(x):
    """Trip means of scalar or vector data at all knots including the shared edges."""
    return np.array([weights()@x[window(i)] for i in range(LONG)])


def pressure_change(response, a, b):
    """Signed share of the mean square difference, including all correlations."""
    delta = a["pressure"]-b["pressure"]
    parts = pressure_parts(response, a)-pressure_parts(response, b)
    modes = blocks(delta**2)
    contributions = blocks(np.einsum("tij,tj->ti", parts, delta))
    total = modes.sum(axis=1)
    require(relative(contributions.sum(axis=1)-total, total) < 1.e-7, "joint pressure ledger")
    scale = total[:4].mean()

    def movement(x):
        return (x[-4:].mean(axis=0)-x[:4].mean(axis=0))/scale
    return dict(channels=["matter", "matter_field", "electric", "transverse"],
                by_channel=movement(contributions).tolist(), by_row=movement(modes).tolist(),
                mean_square_change=movement(total), first_four_scale=scale,
                pressure_rows=modes.tolist(), correlated=contributions.tolist())


def bands(x, mask, offsets, max_mode):
    """Unit-period-normalized optical Fourier readings with zero endpoint weights."""
    packets = np.stack([x[j:j+CELLS] for j in offsets], axis=0)
    return np.fft.fft(packets*mask[None, :, None], axis=1)[:, :max_mode+1]/CELLS


def weak(response, reference, perturbed, n=12, max_mode=64):
    """Reconstruct small differences without differentiating the inferred strain twice."""
    w = Waves(response.layer)
    t = np.arange(CELLS)*T/CELLS
    mask, dw, ddw = .5*(1-np.cos(t)), .5*np.sin(t), .5*np.cos(t)
    # A double zero in 1-cos(t) removes endpoint jumps in the twice integrated test.
    mask, dw, ddw = mask**2, 2*mask*dw, 2*(dw**2+mask*ddw)
    rows = []
    for a in (reference, perturbed):
        p, v = a["potential"], a["momentum"]
        design = np.einsum("ijk,tk->tji", response.stress.w, v)
        cols = np.linalg.pinv(design[n:-n])
        d = np.einsum("tij,tj->ti", cols, derivative(p, n)-v[n:-n])
        rows.append(d)
    delta = rows[1]-rows[0]
    offsets = np.arange(1, LONG-1)*CELLS
    freq = np.arange(max_mode+1)[None, :, None]
    def strain(u):
        return bands(delta, u, offsets-n, max_mode)
    def read(key):
        return bands(perturbed[key]-reference[key], mask, offsets, max_mode)
    A = (w.freq2-freq**2)*strain(mask)-2j*freq*strain(dw)+strain(ddw)
    B = w.scale*read("sky")@w.k
    actual = read("pressure")
    inferred = -(A+B)/w.scale**2
    score = lambda z: np.linalg.norm(z, axis=(1, 2))
    return dict(max_mode=max_mode, trips=[2, LONG-1], derivative_half_width=n,
                relative_pressure=relative(inferred-actual, actual),
                relative_by_trip=(score(inferred-actual)/score(actual)).tolist(),
                relative_if_sky_omitted=relative(-A/w.scale**2-actual, actual),
                pressure_norm=score(actual).tolist(), inferred_norm=score(inferred).tolist())
