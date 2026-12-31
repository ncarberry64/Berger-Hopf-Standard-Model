"""Bounds from charge and occupation to a geometric mean, with moving endpoint terms."""
import numpy as np
from scipy.interpolate import make_interp_spline

from .exchange_levels import Levels
from .gap_metric import require
from .organize_flow import array, environment, number
from .recirc_loop import T


CHARGE = np.array([.04257, -.03255, -.00657, .01593, .00262, -.01125, .00031])
OCCUPATION = np.array([.03448, .01378, -.00005, -.00017, .00056, -.00131, .00040])
CAP, WEIGHT_CAP, SIGNAL_CAP = .714, .706, 20.43
LIVE = 9.851


def geometry(layer):
    """Minus the mean response to physical angular-source moments."""
    return (layer.susceptibility-layer.l1)/(layer.unit*layer.loop.scale)


def inequality(levels, w, charge, ground, beta):
    """Upper bound on charge*Q + ground*occupation - w.J, including the Maxwell term."""
    layer = levels.layer
    r = layer.r
    q = np.eye(r.size)-2*levels.p.T@r.mass@levels.p
    p = np.eye(levels.size)[levels.first]
    target = charge*q+ground*np.outer(p, p)-2*np.einsum("j,jab->ab", w, levels.spin)
    f = np.einsum("j,jkl->lk", w, layer.cross)*np.sqrt(r.a.lam/r.omega2)[:, None]
    vertices = 2*np.einsum("lk,kab->lab", f, levels.v)
    bound = target+np.einsum("iab,iac->bc", vertices, vertices)/(4*beta)
    # Bound squared Maxwell radius by (LIVE+.25-F)/.8 on the connected component.
    bound += np.diag((LIVE+.25-2*levels.e)*(beta/.8))
    return float(np.linalg.eigvalsh(bound)[-1])


def certificates(layer):
    levels = Levels(layer)
    d = geometry(layer)
    direction = np.linalg.solve(d.T, CHARGE)
    read = -d.T@layer.loop.read
    weight_dir = np.linalg.solve(d.T, OCCUPATION)
    charge = inequality(levels, CHARGE, 1., 0., .00045)
    weight = inequality(levels, OCCUPATION, 0., 1., .00256)
    signal = inequality(levels, read/read[0], 13., 16., .014)
    low = .024919-.0009-.47**2/2-(.136+.47*.345)**2/(4*(.2-.345**2/2))
    require(low > -.25 and charge < CAP and weight < WEIGHT_CAP and signal < SIGNAL_CAP and read[0] > 0,
            "charge and signal certificates")
    require(np.linalg.norm(direction) < 295000. and np.linalg.norm(weight_dir) < 27000.,
            "finite geometric projections")
    return dict(charge_upper=number(charge), signal_upper=number(signal),
                direction=array(direction), norm=number(np.linalg.norm(direction)),
                weight_upper=number(weight), weight_norm=number(np.linalg.norm(weight_dir)),
                read_scale=number(read[0]), live_cap=LIVE)


def quadrature(count, cells):
    """Composite Gauss rule and its running antiderivative at the interior nodes."""
    x, w = np.polynomial.legendre.leggauss(count)
    t = ((np.arange(cells)[:, None]+(x+1)/2)/cells*T).ravel()
    p = np.polynomial.legendre.legvander(x, count-1)
    d = np.polynomial.legendre.legint(np.eye(count), lbnd=-1)
    integral = np.polynomial.legendre.legvander(x, count)@d@np.linalg.inv(p)
    def primitive(data):
        y = data.reshape(cells, count, -1)
        complete = w@y
        prior = np.cumsum(complete, axis=0)-complete
        ans = (prior[:, None, :]+integral@y)*T/(2*cells)
        return ans.reshape(data.shape)
    return t, np.tile(w/(2*cells), cells), primitive


def endpoint(layer, saved, count=6, *, discrepancy=False):
    """Reconstruct bulk generator moments from the preceding departing trace."""
    m, skin = layer.loop, layer.skin
    cells = saved["model"]["cells"]
    eps = saved["model"]["eps"]
    grid = np.linspace(0., T, cells+1)
    t, weights, integrate = quadrature(count, cells)
    trace = make_interp_spline(grid, saved["trace"], k=5)(T-t)
    freq = abs(m.rot).sum(axis=0)
    cos = np.cos(t[:, None]*freq)
    sin = np.sinc(t[:, None]*freq/np.pi)*t[:, None]
    def rotate(data, sign=1):
        return cos*data+sign*sin*(data@m.rot.T)
    out = trace[:, :layer.n]
    driver = trace[:, -layer.degree-4:-4]
    force = driver@(m.rot@m.k).T
    bulk = out-rotate(integrate(rotate(force, -1)))
    qh = bulk@m.q
    z = np.asarray(saved["state"])[layer.size:]
    left, right, memory, pos_start = np.split(z, np.arange(1, 4)*layer.n)
    moment = weights@rotate(qh, -1)
    memory_check = T*weights@rotate(force, -1)
    if discrepancy:
        return moment-left, memory_check-memory
    n = layer.degree
    displacement = np.r_[0., pos_start[1:n+1]]
    moving = (freq > 0)
    zero = m.k*(~moving[:, None])
    integral = -m.rot@m.k/np.maximum(1., freq[:, None]**2)
    avg = weights@qh
    t1 = (weights*(t-T/(2*eps)))@qh
    p0 = t1[0]
    p1 = zero.T@t1+integral.T@(moment-avg)
    p2 = integral.T@right
    h = zero.T@m.q@skin.u+layer.mass*skin.c.T
    d = layer.mass*skin.c[0]/(layer.mass+1/6)
    first = layer.l1@(p1+h@displacement-d*p0)
    second = layer.susceptibility@p2
    return ((first+second)/m.scale,
            dict(turn=saved["turns"], sky_mismatch=number(max(abs(moment-left))),
                 memory_mismatch=number(max(abs(memory_check-memory)))))


def measure(electron, rows, start=None, end=None):
    """Use consecutive flights and, if present, both end traces and observed fields."""
    layer = environment(electron, 5, 7, 10)
    control = certificates(layer)
    contrast = np.array([r["contrast"][1] for r in rows])
    j = np.array([r["mean_source"] for r in rows])
    d = geometry(layer)
    source = -d@j.mean(axis=0)
    direction = np.linalg.solve(d.T, CHARGE)
    margin = contrast.mean()-CAP
    slack = j@CHARGE-contrast+CAP
    require(min(slack) > -1.e-6 and max(r["live"] for r in rows) < LIVE, "measured charge certificate")
    result = dict(first=rows[0]["turn"], last=rows[-1]["turn"], certificates=control,
                  mean_contrast=number(contrast.mean()), min_trip_mean=number(min(contrast)),
                  source_geometry=array(source), min_trip_slack=number(min(slack)),
                  long_window_term=number(max(0., margin)/295000.))
    if end is not None:
        y, info = endpoint(layer, end)
        result["end"] = info
    if start is not None:
        require(end is not None and start["turns"]+len(rows) == end["turns"]
                and [r["turn"] for r in rows] == list(range(start["turns"]+1, end["turns"]+1)),
                "moment endpoints")
        x, info = endpoint(layer, start)
        jumps = (y-x)/(len(rows)*T)
        observed = np.mean([r["geometric_mean"] for r in rows], axis=0)
        residual = observed-source-jumps
        maximum = np.linalg.norm(residual)
        read = layer.loop.read
        factor = -(d.T@read)[0]
        ground = np.array([r["ground_band"][1] for r in rows])
        weight_dir = np.linalg.solve(d.T, OCCUPATION)
        protected = (ground.mean()-WEIGHT_CAP-weight_dir@jumps)/np.linalg.norm(weight_dir)
        weight_slack = j@OCCUPATION-ground+WEIGHT_CAP
        target = 13*contrast+16*ground-SIGNAL_CAP
        read_slack = (-j@d.T@read)/factor-target
        require(min(read_slack) > -1.e-5 and min(weight_slack) > -1.e-6, "measured occupation certificate")
        projected = (margin-direction@jumps)/np.linalg.norm(direction)
        signal = factor*target.mean()+read@jumps
        result.update(start=info, mean_ground=number(ground.mean()), observed=array(observed),
                      end_term=array(jumps), measured_norm=number(np.linalg.norm(observed)),
                      end_error=number(maximum), min_read_slack=number(min(read_slack)),
                      charge_estimate=number(projected-maximum), weight_estimate=number(protected-maximum),
                      min_weight_slack=number(min(weight_slack)),
                      signal_estimate=number(signal-maximum*np.linalg.norm(read)),
                      observed_signal=number(read@observed))
    return result


def audit(electron, record):
    require(record["restart"]["turns"] == 432, "charge comparison origin")
    return measure(electron, record["periods"], end=record["restart"])
