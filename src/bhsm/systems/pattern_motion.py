"""Spatial signals and energy-neutral response on the new parent crossings."""
import numpy as np
from scipy.linalg import eigh

from .equilibrium_memory import parts
from .gap_metric import require
from .pattern_history import CELLS, TRIPS, LONG, STEP
from .preparation_waves import Waves
from .response_projection import vertex

SIGNALS = ("column", "exchange", "current", "magnetic", "momentum", "pressure", "strain", "charge")


def sample(response, data):
    """Read the same constrained fields in spatial coordinates at every knot."""
    l = response.layer
    r = l.r
    z = data["states"].T
    x = z[:l.size]
    left, right, _, _, v, d, speed, moment, *_ = parts(l, z)
    re, im, p, w = r.unpack(x)
    c = (re+1j*im).T
    dyad = re.T[:, :, None]*re.T[:, None, :]+im.T[:, :, None]*im.T[:, None, :]
    den = dyad.reshape(len(c), -1)
    rho, j, spin = np.split(den@l.flat.T, l.cols, axis=1)
    rho = 2*rho
    spin = 2*spin+np.einsum("jkl,lt,tk->tj", l.cross, p, rho)
    first = l.loop.a*(left.T@l.loop.k+spin/l.unit+l.mass*v.T@l.skin.c)
    second = l.loop.a*(right.T@l.loop.k-spin/l.unit)
    k = np.array([vertex(r.a, h) for h in range(0, 26, 2)])
    scalar = 2*den@k.reshape(len(k), -1).T
    inputs = Waves(l).scale*d.T
    pairs = [response.stress.evaluate(u, a) for u, a in zip(x.T, inputs, strict=True)]
    stresses, fields = zip(*pairs)
    du, dv, dp, dw = r.unpack(np.array(fields).T)
    for i in (0, CELLS+1, -1):
        src = l.sources(x[:, i])
        f, g = l.shifted(src[2], left[:, i], right[:, i], v[:, i])
        require(np.linalg.norm(np.r_[src[0]-rho[i], src[1]+j[i], f-first[i], g-second[i]]) < 1.e-10,
                "actual electromagnetic and angular sources")
    return dict(column=c, current=-j, exchange=scalar, magnetic=p.T*np.sqrt(r.omega2),
                momentum=w.T, pressure=np.array(stresses), strain=d.T, charge=rho,
                rate=speed.T, sky=moment.T, shift=(first-second)/l.unit, potential=p.T,
                shape=inputs, hstrain=du.T+1j*dv.T, coord=dp.T, reciprocal=dw.T)


def window(j):
    return slice(j*CELLS, (j+1)*CELLS+1)


def weights():
    """Simpson mean over a single complete circuit."""
    w = np.ones(CELLS+1)
    w[1:-1:2] = 4
    w[2:-1:2] = 2
    return w/(3*CELLS)


def grams(difference):
    """One real Gram per trip, with a full vector of readings at each time."""
    return np.array([np.einsum('tki,tkj,t->ij', x.conj(), x, weights()).real
                     for x in (difference[window(j)] for j in range(LONG))])


def derivatives(family):
    """Compare the three independent rotations in the same moving frame."""
    outputs = {}
    for key in SIGNALS+("rate", "sky"):
        tangent = []
        for i in range(3):
            def delta(k):
                return (family[i, k][key]-family[i, -k][key])/(2*k*STEP)
            tangent.append((delta(1), delta(2)))
        a, b = np.array(tangent).transpose(1, 2, 3, 0)
        outputs[key] = (4*a-b)/3, a-b
    return outputs


def horizontal(c, y):
    """Remove variation parallel to the complex reference line at every sample."""
    v = np.sum(c.conj()[:, :, None]*y, axis=1)/np.sum(abs(c)**2, axis=1)[:, None]
    return y-c[:, :, None]*v[:, None, :]


def gains(matrix):
    """Use full time windows. An isolated return can conceal unresolved motion."""
    a = matrix[0]
    values, directions = eigh(matrix[-1], a)
    require(min(values) > 0 and np.linalg.cond(a) < 1.e12, "resolved time windows")
    v = directions[:, 0]/np.linalg.norm(directions[:, 0])
    return dict(grams=matrix.tolist(), first_condition=np.linalg.cond(a),
                weakest_direction=v.tolist(), gains=np.sqrt(values).tolist(),
                mean_square_response=np.trace(matrix, axis1=1, axis2=2).tolist())


def analyze(base, family):
    early, late = {}, {}
    derivatives_ = derivatives(family)
    for name in SIGNALS:
        tangent, diff = derivatives_[name]
        if name == "column":
            tangent = horizontal(base[name], tangent)
            diff = horizontal(base[name], diff)
        g = grams(tangent)
        changes = [np.sqrt(eigh(a, b, eigvals_only=True)[-1])
                   for a, b in zip(grams(diff), g, strict=True)]
        early[name] = dict(**gains(g[:TRIPS]), relative_step_change=max(changes[:TRIPS]))
        ends = np.stack([g[:TRIPS].mean(axis=0), g[-TRIPS:].mean(axis=0)])
        late[name] = dict(**gains(ends), relative_step_change=max(changes), all_grams=g.tolist())
    return early, late
