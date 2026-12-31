"""Local closure of fixed (k,q) triplets in a complex response space."""
from itertools import combinations_with_replacement

import numpy as np
from scipy.linalg import block_diag, expm
from sympy import Rational, simplify
from sympy.physics.wigner import clebsch_gordan

from .gap_metric import require


def blind(a, b):
    """Return twice each missing total spin in conjugate(a) times b."""
    k, q, l, p = a["k"], a["q"], b["k"], b["q"]
    return [r for r in range(abs(k-l), k+l+1, 2)
            if not clebsch_gordan(*(Rational(n, 2) for n in (k, l, r, -q, p, p-q)))]


def frequencies(left, right):
    result = {}
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result.setdefault(b["q"]-a["q"], []).append((i, j))
    return result


def audit(rows):
    data = {s+str(i): r for s in "UDNE" for i, r in enumerate(rows[s])}
    def missing(keys):
        result = {}
        for a, b in combinations_with_replacement(keys, 2):
            lost = blind(data[a], data[b])
            if lost:
                result[a+b] = lost
        return result
    upper = ["U0", "U1", "U2"]
    lower = ["D0", "D1", "D2", "E0", "E1", "E2"]
    require(not missing(upper), "upper isometries")
    loss = missing(lower)
    require(loss == {"D1D1": [2, 6, 10], "D1D2": [2]}, "lower exceptions")
    spectra = {a+b: frequencies(rows[a], rows[b])
               for a, b in ("UU", "DD", "NN", "EE", "UN", "DE")}
    require(set(spectra["UU"]) & set(spectra["DD"]) == {0}, "quark frequencies")
    for key in ("UU", "EE", "NN"):
        require(all(len(v) == 1 for p, v in spectra[key].items() if p), "simple frequencies")
    require(all(len({j for i, j in v}) == 1 for v in spectra["DE"].values()), "one column")
    require(all(len({j for i, j in v}) < 3 for v in spectra["UN"].values()), "missing column")
    for m in range(-3, 4):
        cg = clebsch_gordan(3, 1, 4, m, 0, m)
        require(simplify(cg**2-Rational(16-m*m, 28)) == 0, "vector coupling")
    dims = {s: sum(v["k"]+1 for v in row) for s, row in rows.items()}
    shared = dims["E"]+1+data["D2"]["k"]+1+3
    require(max(dims.values()) == dims["U"] == 19 and dims["U"]+dims["N"] <= shared == 30,
            "local dimensions")
    return dict(dimensions=dims, shared_minimum=shared, separate_minimum=dims["U"],
                missing_twice_spin=loss, support={k: dict(sorted(v.items())) for k, v in spectra.items()},
                additional_D1_complex_rows=3, physical_modes_selected=False)


def rotation(k, angles):
    """Spin k/2, ascending magnetic order, Euler z-y-z coordinates."""
    j = k/2
    a, b, c = angles
    m = np.arange(k+1)-j
    z = np.sqrt((j-m[:-1])*(j+m[:-1]+1))/2
    mid = expm(b*(np.diag(z, 1)-np.diag(z, -1)))
    return np.exp(-1j*a*m[:, None])*mid*np.exp(-1j*c*m[None, :])


def regular(rows, angles):
    n = sum(row["k"]+1 for row in rows)
    frame = np.zeros((n, 3), complex)
    offset = 0
    for i, r in enumerate(rows):
        k = r["k"]
        frame[offset:offset+k+1, i] = rotation(k, angles)[:, (k+r["q"])//2]
        offset += k+1
    return frame


def compressed_down(angles):
    """D0, D1, D2. The real spin-3 orbit permits three complex correction rows."""
    h = np.zeros((13, 3), complex)
    h[0, 0] = 1
    x = rotation(6, angles)[:, 3]
    h[1:10, 2] = rotation(8, angles)[:, 6]
    h[2:9, 1] = np.sqrt(1-(np.arange(-3, 4)/4)**2)*x
    h[10:, 1] = np.sqrt(2)*np.arange(1, 4)*x[4:]/4
    return h


def channels(rows, angles, mix, shared):
    """Build the exact on-frame isometries. No choice of action on unused states."""
    r = {s: regular(v, angles) for s, v in rows.items()}
    if shared:
        r["D"] = compressed_down(angles)
    size = 30 if shared else 19
    offsets = {"N": len(r["U"]), "E": len(r["D"])}
    for s, frame in r.items():
        offset = offsets.get(s, 0) if shared else 0
        r[s] = np.pad(frame, ((offset, size-offset-len(frame)), (0, 0)))
    maps = {a+b: r[a]@mix[a+b]@r[b].conj().T for a, b in ("UD", "NE")}
    if shared:
        common = sum(maps.values())
        maps = {pair: common for pair in maps}
    return r, maps


def complete(rows, angles, compress=False):
    """First three columns are the frame. Other columns make a smooth unitary lift."""
    if compress:
        u = block_diag(1., rotation(8, angles), np.eye(3))
        y = u.conj().T@compressed_down(angles)[:, 1]
        e = np.eye(13)[:, 8]
        # Only m=-1,0,1 occur in the rotated spin-four part of y.
        require(abs(e@y) < 1.e-10 and abs(y[7]) < 1.e-10, "fixed orthogonal column")
        u = u@(np.eye(13)-np.outer(e-y, (e-y).conj()))
        front = [0, 8, 7]
    else:
        u = block_diag(*(rotation(v["k"], angles) for v in rows))
        offset, front = 0, []
        for v in rows:
            front.append(offset+(v["k"]+v["q"])//2)
            offset += v["k"]+1
    return u[:, front+[j for j in range(len(u)) if j not in front]]


def unitary(rows, angles, mix, shared):
    """Extend the two on-frame maps to the stated minimal ambient dimensions."""
    u = {s: complete(v, angles, shared and s == "D") for s, v in rows.items()}
    def pad(w, size):
        return w if len(w) == size else block_diag(w, np.eye(size-len(w)))
    if not shared:
        return {a+b: pad(u[a], 19)@pad(mix[a+b], 19)@pad(u[b], 19).conj().T
                for a, b in ("UD", "NE")}

    def joint(a, b):
        w = pad(block_diag(u[a], u[b]), 30)
        front = [0, 1, 2]+[len(u[a])+j for j in range(3)]
        return w[:, front+[j for j in range(30) if j not in front]]
    common = joint("U", "N")@pad(block_diag(mix["UD"], mix["NE"]), 30)@joint("D", "E").conj().T
    return dict(UD=common, NE=common)
