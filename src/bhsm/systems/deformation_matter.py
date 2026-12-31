"""Signed charged equations on a moving parent, without truncating the phase of a column."""
from types import SimpleNamespace as NS
from math import prod, factorial
from collections import Counter

import numpy as np
from scipy.linalg import eigh

from . import deformation_spin as spin, deformation_fields as df
from . import selection_modes as sm, coupled_exchange, archive_frame
from .gap_metric import require


def start(bg, response, fields, v):
    """Recover the stationary columns and their four physical sidebands in the original frame."""
    a = bg.a
    for field in fields.values():
        field.ket = [None, None]
    mode = response.p.mode
    for j, (sector, vecs) in enumerate(mode.sectors):
        owner = j//2
        key = (a.n, 0) if not owner else (0, a.n)
        side = (-1)**j
        key = df.add(key, (side, 0))
        u = v[mode.cuts[j]:mode.cuts[j+1]]
        coeff = vecs@(u if side == 1 else u.conj())
        fields[side, 0].ket[owner] = spin.rows(a.y, *key, sector.size, coeff)
        alt = (-1)**owner*coupled_exchange.transformation(sector)@coeff.conj()
        fields[0, side].ket[1-owner] = spin.rows(a.y, *key[::-1], sector.size, alt)
    for wave in fields.values():
        wave.bra = fields[df.neg(wave.key)].ket
    c = bg.state[-1]
    base = spin.rows(a.y, a.n, 0, a.order+1, c)
    size = a.order+1
    u = coupled_exchange.transformation(NS(m=a.m, size=size))
    other = spin.rows(a.y, 0, a.n, size, u@c)
    bg.ket = bg.bra = [base, other]
    bg.energy = c@a.matter(bg.V, a.fields(c)[1], bg.S)@c


def transitions(bg, key, z, count, original=None):
    """Eigenfunctions in all four sidebands. Negative components store bra amplitudes."""
    a = bg.a
    p = a.fields(bg.state[-1])[1]
    pairs, diag, slices, bases = [], [], [], []
    offset = 0
    for owner in (0, 1):
        sign = (-1)**owner
        for side in (1, -1):
            k = df.add(bg.ket[owner].key, key if side == 1 else df.neg(key))
            if original is None:
                sector = sm.Sector(a, *k, count, bg.V, p, bg.S)
                ev, vec = eigh(sector.operator)
                if hasattr(bg, "archive_order") and key in ((0, 0), (2, 0), (3, 0)):
                    frame = archive_frame.frame(bg.archive_order)
                    archive_frame.orient(vec, frame[f"axial_{key[0]}_{len(pairs)}"])
            else:
                sector, vec = original.sectors[len(pairs)]
                ev = np.diag(vec.T@sector.operator@vec)
            rows = spin.rows(a.y, *k, sector.size, vec)
            pairs.append(rows)
            bases.append(vec)
            diag.extend(sign*(ev-sign*bg.energy-side*z))
            slices.append(slice(offset, offset+len(ev)))
            offset += len(ev)
    return NS(rows=pairs, diag=np.array(diag), slices=slices, bases=bases)


def attach(field, trans, solution):
    """Attach the ket and bra waves associated with a positive Fourier coefficient."""
    field.ket, field.bra = [], []
    for i, (direction, slot) in enumerate(zip(trans.rows, trans.slices, strict=True)):
        c = solution[slot] if i % 2 == 0 else solution[slot].conj()
        def value(x):
            return np.einsum("ykij,k->yij", x, c)
        phi = NS(key=direction.key, y=direction.y, rows=value(direction.rows), radial=value(direction.radial))
        (field.ket if i % 2 == 0 else field.bra).append(phi)


def integrate(bg, op, density):
    """Contract all local Pauli, current, mass and stress entries without a second conjugation."""
    if density["rho"].ndim == 1 or op["rho"].ndim == 1:
        return bg.w@spin.contract(op, density)
    # Independent charged test and field column indices.
    answer = 0.
    for name in spin.RANK:
        val = op[name].swapaxes(0, 1).reshape(op[name].shape[1], -1)
        left = np.einsum("i,ij...->ji...", bg.w, density[name]).reshape(density[name].shape[1], -1)
        answer += left@val.T
    return answer


def vertex(bg, tests, trans):
    op = spin.op(bg, [tests])
    result = []
    for j, target in enumerate(trans.rows):
        ref = bg.ket[j//2]
        data = spin.bilinear(ref, target) if j % 2 else spin.bilinear(target, ref)
        result.append((-1)**(j//2)*integrate(bg, op, data))
    return np.vstack(result)


def weight(waves):
    return prod(factorial(n) for n in Counter(map(id, waves)).values())


def subsets(waves):
    """Enumerate one choice for each labeled spinor slot, counting repeated arguments."""
    for j, field in enumerate(waves):
        yield field, waves[:j]+waves[j+1:]



def local_basis(t):
    """Factor a field test through its local values and radial derivatives.

    The spin variation is linear in the test. Its local rank is at most 30
    independently of the harmonic cutoff. Avoid expanding a fourth derivative
    across hundreds of mostly zero columns.
    """
    out = NS(key=t.key, z=t.z)
    names = ("u", "h", "V", "A", "b", "br", "q", "qr")
    cols = [getattr(t, k).reshape(*t.h.shape, -1) for k in names]
    matrix = np.concatenate(cols, axis=2)
    n, _, width = matrix.shape
    eye = np.broadcast_to(np.eye(width, dtype=complex), (n, width, width))
    offset = 0
    for k, part in zip(names, cols, strict=True):
        end = offset+part.shape[-1]
        setattr(out, k, eye[:, :, offset:end].reshape(n, width, *getattr(t, k).shape[2:]))
        offset = end
    return out, matrix


def source(bg, waves, tests, trans):
    """Covariant mixed derivative of both matter equations and conjugate field rows."""
    require(len(waves) in (2, 3, 4, 5), "quadratic to quintic term")
    cache = {}

    def variation(args):
        if len(waves) < 5:
            return spin.op(bg, args)
        key = tuple(map(id, args))
        if key not in cache:
            cache[key] = spin.op(bg, args, grouped=True)
        return cache[key]

    t = df.select(tests, slice(None), reverse=True, test=True)
    operator = variation(waves)
    others = [(w, variation(rest)) for w, rest in subsets(waves)]
    charge = []
    for j, target in enumerate(trans.rows):
        owner, side = divmod(j, 2)
        def density(w):
            return (spin.bilinear(w.bra[owner], target) if side
                    else spin.bilinear(target, w.ket[owner]))
        value = integrate(bg, operator, density(bg))
        for w, op in others:
            value += integrate(bg, op, density(w))
        charge.append((-1)**owner*value)

    def pair(left, right):
        p, q = [spin.bilinear(left.bra[j], right.ket[j]) for j in (0, 1)]
        return {k: p[k]-q[k] for k in p}

    t, projection = local_basis(t)
    force = spin.contract(variation([t, *waves]), pair(bg, bg))
    for w, rest in subsets(waves):
        p, q = pair(w, bg), pair(bg, w)
        force += spin.contract(variation([t, *rest]), {k: p[k]+q[k] for k in p})
        for v, last in subsets(rest):
            force += spin.contract(variation([t, *last]), pair(w, v))
    force = np.einsum("y,yk,ymk->m", bg.w, force, projection)
    div = weight(waves)
    return force/div, np.concatenate(charge)/div
