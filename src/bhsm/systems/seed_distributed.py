"""One common around/through response, projected onto the saved scalar modes."""
from fractions import Fraction
from functools import lru_cache

import numpy as np
from scipy.linalg import expm
from scipy.special import eval_jacobi
from sympy import Matrix, Poly, legendre, sqrt

from .gap_metric import require
from .seed_velocity import Y, radial, integral, saved_blocks


def rotations(rows, prior, theta):
    b = {s: np.array(m, float) for s, m in saved_blocks(prior).items()}
    u = {s: expm(1j*theta*m) for s, m in b.items()}
    return b, {s+t: u[s]@u[t].conj().T for s, t in ("UD", "NE")}


def bare(rows, x):
    return {s: np.diag([v["K"]+x*v["slope"] for v in row]) for s, row in rows.items()}


def targets(lam, mixing):
    """One Hermitian completion preserving the excited lower block of the rest average."""
    shifts = {}
    for (u, d), m in mixing.items():
        lower = (lam[u]+lam[d]).astype(complex)/2
        if abs(m[0, 2]) > 0:
            numerator = (m@lower@m.conj().T)[0, 0].real
            lower[0, 2] = -numerator/(2*m[0, 0]*m[0, 2].conj())
            lower[2, 0] = lower[0, 2].conj()
        upper = m@lower@m.conj().T
        require(abs(upper[0, 0]) < 1.e-10, "common origin")
        shifts[u], shifts[d] = upper-lam[u], lower-lam[d]
    return shifts


def measurements(rows):
    groups = {}
    for s in sorted(rows):
        row = rows[s]
        for i in range(3):
            for j in range(i+1):
                if i == 0 and s != "U":
                    continue
                a, b = (i, j) if row[i]["q"] >= row[j]["q"] else (j, i)
                hi, lo = row[a], row[b]
                p = hi["q"]-lo["q"]
                poly = (radial(hi["k"], hi["q"])*radial(lo["k"], lo["q"])
                        *Poly(Y**lo["q"], Y))
                scale = np.sqrt((hi["k"]+1)*(lo["k"]+1))
                groups.setdefault(p, []).append((s, a, b, scale, poly))
    return groups


@lru_cache(None)
def gram(p, polys):
    """Exact inverse for the pressure moments with the second phase integrated out."""
    weight = Poly((1-Y)*Y**p, Y)
    g = Matrix([[integral(a*b*weight) for a in polys] for b in polys])
    require(g.det() > 0, "independent radial products")
    # Convert each dual polynomial to the diagonal Wigner basis for stable evaluation.
    size = max(q.degree() for q in polys)+1
    basis = Matrix(size, size, lambda i, j: radial(2*int(j)+p, p).nth(int(i)))
    power = Matrix([[q.nth(i) for q in polys] for i in range(size)])
    return basis.inv()*power*g.inv()


def coefficients(velocity):
    return {(k, p): float(Fraction(a)) for k, p, a in velocity["tones"]}


def evaluate(tones, y, phi):
    """A real function from nonnegative-weight coefficients."""
    result = 0
    for (k, p), a in tones.items():
        f = eval_jacobi((k-p)//2, 0, p, 2*y-1)*y**(p/2)
        result = result+f*((2 if p else 1)*np.real(a*np.exp(1j*p*phi)))
    return result


def split_coefficients(rows, velocity):
    """Full projected energy of the minimum speed at unit rate and gain."""
    tones = coefficients(velocity)
    yy, weights = np.polynomial.legendre.leggauss(32)
    y, phi = (1+yy[:, None])/2, 2*np.pi*np.arange(48)/48
    f = evaluate(tones, y, phi)
    return project(rows, f*f, y, phi, weights[:, None]/96)


def project(rows, values, y, phi, weights):
    result = {}
    for s, row in rows.items():
        modes = []
        for v in row:
            k, q = v["k"], v["q"]
            modes.append(np.sqrt(k+1)*y**(q/2)*eval_jacobi(v["j"], 0, q, 2*y-1)*np.exp(1j*q*phi))
        result[s] = np.array([[np.sum(weights*a.conj()*values*b) for b in modes] for a in modes])
    return result


def inverse(groups, shifts, floor):
    """Match the 32 observable real moments, with a sufficient positive common offset."""
    tones = {}
    for p, group in groups.items():
        dual = np.array(gram(p, tuple(r[-1] for r in group)), float)
        rhs = [(shifts[s][i, j]-floor[s][i, j])/a for s, i, j, a, _ in group]
        for j, val in enumerate(dual@rhs):
            if p == 0:
                require(abs(val.imag) < 1.e-7, "real zero weight")
                val = val.real
            tones[2*j+p, p] = val
    # Each Wigner element is bounded by 1. Smooth upper bound for both signs.
    bound = np.sqrt(len(tones)*sum((2 if p else 1)**2*abs(a)**2
                                  for (k, p), a in tones.items())+1.)
    return tones, 4*bound


def offset_polynomial():
    quotient, rem = divmod(Poly(1-legendre(11, 2*Y-1), Y), Poly(1-Y, Y))
    gap = 4*quotient-1
    require(rem.is_zero and gap.eval(0) > 0 and gap.count_roots(0, 1) == 0, "positive offset")
    return quotient


def hidden(tones, c, eta, y, phi, other):
    """Additional real speed. A mean over 'other' is invisible to linear advection."""
    # (1-P_11)/(1-y) = 2 times the Jacobi polynomial sum by telescoping.
    w = sum(2*eval_jacobi(j, 1, 0, 2*y-1) for j in range(11))
    field = evaluate(tones, y, phi)+c*w
    require(np.min(field) >= 0 and eta > 0, "real response")
    return np.sqrt(2*field/eta)*np.sqrt(1-y)*np.cos(other)


def sample(rows, prior, velocity, theta, rate, x, eta, n=36):
    b, mix = rotations(rows, prior, theta)
    lam = bare(rows, x)
    shifts = targets(lam, mix)
    floor = {k: eta*rate**2*a for k, a in split_coefficients(rows, velocity).items()}
    extra, offset = inverse(measurements(rows), shifts, floor)
    nodes, weights = np.polynomial.legendre.leggauss(n)
    y = (nodes[:, None]+1)/2
    phi = 2*np.pi*np.arange(2*n)/(2*n)
    v = -rate*evaluate(coefficients(velocity), y, phi)
    h = hidden(extra, offset, eta, y, phi, 0.)
    # Exact average over the unseen phase of the linear and quadratic terms.
    w = weights[:, None]/(4*n)
    speed = project(rows, v, y, phi, w)
    energy = project(rows, eta*(v*v+h*h/2)-offset, y, phi, w)
    errors = []
    total = {}
    for s, row in rows.items():
        q = np.diag([m["q"] for m in row])
        drift = (q@speed[s]+speed[s]@q)/2
        total[s] = lam[s]+energy[s]+drift
        errors += [np.linalg.norm(drift+rate*b[s]), np.linalg.norm(energy[s]-shifts[s])]
    for (u, d), m in mix.items():
        idot = -rate*(b[u]@m-m@b[d])
        errors.append(np.linalg.norm(total[u]@m-m@total[d]-idot))
    return max(errors), offset


def audit(rows, prior, route, velocity, shape):
    q, k = route["through"], route["dperiod_dthrough"]
    require(0 < q < 2 and k > 0 and abs(q+route["around"]-2) < 1.e-12, "saved split")
    eta = k/2
    cap = eta*max(q, 2-q)**2
    groups = measurements(rows)
    sizes = {p: len(group) for p, group in groups.items()}
    require(sum(n*(1 if p == 0 else 2) for p, n in sizes.items()) == 32, "moment count")
    offset_polynomial()
    # Bound the inverse completion denominator throughout 0 < theta <= 1/2.
    blocks = saved_blocks(prior)
    for u, d in ("UD", "NE"):
        norm = sum(sqrt((blocks[s]**2).trace()/2)
                   for s in (u, d))
        require(norm**2/4 < abs((blocks[u]-blocks[d])[0, 2]) and norm**2/8 < 1, "path")
    screens = {}
    for name, x in [("round", 0.), ("archived", float(shape)**2-1)]:
        checks = []
        for n in (36, 48):
            checks.extend(sample(rows, prior, velocity, t, r, x, eta, n)
                          for t, r in [(0., 0.), (.25, .25), (.5, 0.), (.25, -.25)])
        require(max(z[0] for z in checks) < 5.e-7, "full exchange identity")
        screens[name] = dict(correction_offsets=[float(format(c, ".8g")) for err, c in checks[:4]],
                             absolute_defect_below=5.e-7)
    return dict(through=q, around=2-q, stiffness=k, forward_cap=cap,
                radial_dimensions=sizes, real_moments=32, checks=screens,
                sample_order=["start", "outward", "turn", "return"],
                assumed_split_gain=1, pulse="theta=(1-cos(t))/4", selected_by_action=False)
