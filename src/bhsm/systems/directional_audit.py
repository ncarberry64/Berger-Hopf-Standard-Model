"""Formation and persistence tests on the optical comparison with directional feedback."""
import numpy as np
from scipy.integrate import simpson
from scipy.linalg import eigh, null_space
from scipy.special import eval_legendre, eval_jacobi

from .directional_flow import Directional, wave_crossing
from .directional_flux import crossings, free_return, intensity_margin, ray_weight
from .gap_metric import require
from .radial_induction import Induction


CASES = ("base", "fine", "push", "push_fine", "matched", "reverse", "broad")


def model(electron, name):
    require(name in CASES, "directional case")
    fine = name.endswith("fine")
    p = Induction(electron, 16 if fine else 12)
    return Directional(p, 4 if name == "broad" else 2, 48 if fine else 40, 3 if name == "broad" else 1)


def launch(d, energy, name):
    if name.startswith("push"):
        return d.pushed()
    if name in ("matched", "reverse"):
        return d.balanced(1 if name == "matched" else -1)[0]
    return d.initial(energy)


def history(job):
    name, electron, energy = job
    d = model(electron, name)
    return d.history(launch(d, energy, name), tol=4.e-11 if name.endswith("fine") else 1.e-10)


def linear(d):
    """Test persistent motion in the rotating phase frame and identify all active inputs."""
    p, z = d.p, d.pushed(0.)
    n = p.r.size
    level = -p.stationary@d.evaluate(z, False)[n:2*n]
    def frame(x):
        f = d.evaluate(x, False)
        f[:n] -= level*x[n:2*n]
        f[n:2*n] += level*x[:n]
        return f
    require(max(abs(frame(z))) < 1.e-10, "stationary target")
    orth = null_space(np.stack([np.r_[p.stationary, 0*z[n:]],
                                np.r_[0*z[:n], p.stationary, 0*z[2*n:]]]))
    modes = []
    for step in (1.e-5, 2.e-6):
        jac = np.column_stack([(frame(z+step*b)-frame(z-step*b))/(2*step) for b in orth.T])
        wave = np.linalg.eigvals(orth.T@jac)
        require(max(abs(wave.real)) < 1.e-7 and np.count_nonzero(wave.imag > 0) == len(wave)//2,
                "undamped linear spectrum")
        modes.append(np.sort(wave.imag[wave.imag > 0]))
    require(max(abs(modes[0]-modes[1])) < 1.e-6, "linear derivative resolution")
    rates = [p.mass(p.target)[1], p.load.jet(p.target)[1]]
    rates.extend(v.jet(p.target)[1] for v in d.vertices)
    mat = np.stack(rates, axis=1)
    mat[n:2*n] -= np.outer(p.stationary, p.stationary@mat[n:2*n])
    mat[2*n:] /= np.sqrt(p.r.a.lam)
    smallest = np.linalg.svd(mat, compute_uv=False)[-1]
    require(smallest > .0005 and all(np.linalg.matrix_rank(d.C[:, d.k == k]) ==
            sum(d.k == k) for k in d.blocks), "observable parent inputs")
    a = p.r.a
    levels, vec = np.linalg.eigh(a.free[:a.m, :a.m])
    rows = [np.argmin(abs(levels-x)) for x in (8.5, 10.5, 12.5, -7.5)]
    bare = [abs(vec[:, rows].T@v.t[:a.m, 0]).round(7).tolist() for v in d.vertices]
    return dict(dimensions=orth.shape[1], low_frequencies=modes[1][:14].round(7).tolist(),
                growth_magnitude_below=1.e-7, vertex_count=len(rates),
                smallest_vertex_singular_value=round(float(smallest), 9),
                bare_magnitudes=bare, bare_levels=[8.5, 10.5, 12.5, -7.5])


def probes(p, order, angles):
    """Frequency-two orbit coefficients of a wider set of simultaneous geometric probes."""
    x, w = np.polynomial.legendre.leggauss(order)
    a, b = np.meshgrid(x, x)
    _, z = ray_weight(p, a, b)
    cosine = np.cos(2*np.pi*(np.arange(angles)+.5)/angles)
    u = (a*b)[..., None]+np.sqrt((1-a*a)*(1-b*b))[..., None]*cosine
    s = (a*a+b*b)/2
    def first(g):
        return (g*cosine).mean(axis=-1)
    fields, names = [], []
    for j in range(1, 17):
        f = first(eval_legendre(j, u))
        if j % 2 == 0:
            g = eval_jacobi(j, 1, 1, u)
            dg = (j+3)*eval_jacobi(j-1, 2, 2, u)
            fields.extend([f, (1-3*s)*first(g)+2*(a*b*first(dg)-s*first(u*dg)),
                           (a*a-b*b)*first(g)/2])
            names.extend(["clock", "diagonal", "shear"])
        # Polynomial rotation coordinates span the same nonrigid shifts after removing constants.
        fields.append((a if j % 2 else b)*f)
        names.append("rotation")
    weights = np.sqrt(np.outer(w, w)/4)
    return np.array([(weights*r).ravel() for r in fields]).T, z.ravel(), np.array(names)


def mixed(p):
    """A second-order crossed-channel work test, independent of the forward history."""
    mat, z, names = probes(p, 48, 64)
    def solve(a):
        u, s, v = np.linalg.svd(a, full_matrices=False)
        require(s[-1] > .001, "independent probe coordinates")
        e, w = np.linalg.eigh(u.T@(z[:, None]*u))
        return round(float(e[0]), 5), v.T@(w[:, 0]/s)
    minima = {str(j): solve(mat[:, :5*j//2])[0] for j in (2, 4, 8, 10, 12, 14, 16)}
    excluded = {key: solve(mat[:, names != key])[0] for key in sorted(set(names.tolist()))}
    value, coeff = solve(mat)
    coeff *= np.sign(coeff[np.argmax(abs(coeff))])
    other, zz, _ = probes(p, 60, 80)
    w = other@coeff
    check = eigh(other.T@(zz[:, None]*other), other.T@other, eigvals_only=True)[0]
    require(abs(check-value) < 1.e-5 and abs(w@w-1) < 1.e-8 and abs((w*w)@zz-value) < 1.e-5,
            "mixed direction quadrature")
    require(minima["12"] > 0 > minima["14"] and excluded["rotation"] > 0 and
            excluded["clock"] > 0 and excluded["diagonal"] > 0, "wider work signs")
    return dict(frequency=2, minimum_by_order=minima, omit_one_kind=excluded,
                normalized_example=coeff.round(9).tolist(),
                status="prescribed infinitesimal perturbations only, no constrained drive established")


def measure(d, name, t):
    """Integrate the contributions along one trajectory. Never sum powers across distinct sectors."""
    time = t["time"]
    def integral(x):
        return simpson(x, x=time, axis=0)
    gains = integral(t["rate"])
    require(np.ptp(t["total"]) < 1.e-7 and max(abs(t["norm"]-1)) < 1.e-8 and
            min(t["denom"]) > 3.e5 and max(abs(t["h"]))*np.sqrt(5.) < .01 and
            max(t["ray_energy"]) < .55, "constraint, ray domain or charge drift")
    require(abs(sum(gains)-np.diff(t["weight"][[0, -1]])[0]) < 1.e-7 and
            abs(integral(t["ray_work"])-t["ray_energy"][-1]) < 1.e-7 and
            max(abs(integral(t["pressure_work"])-t["waves"][-1])) < 1.e-7, "transfer mismatch")
    flux = crossings(d, t)
    tt = wave_crossing(d, t)
    middle = crossings(d, t, .5)
    free = free_return(d, t["ray"][-1], t["ray_rate"][-1])
    require(max(abs(middle[0]-middle[1])) < 1.e-9 and
            max(abs(wave_crossing(d, t, .5))) < 1.e-10 and
            abs(free[0]-free[1]) < 1.e-9, "middle balance or free return")
    def num(v):
        return round(float(v), 10)
    def span(v):
        return [num(np.min(v)), num(np.max(v))]
    target = float(d.p.energy)
    result = dict(order=d.p.r.a.order, shape_degree=d.labels[-1][0], shifts=d.rx,
                  total=num(t["total"][0]), target_difference=num(t["total"][0]-target),
                  initial_shift_energy=num(t["rotation"][0]), initial_scale_energy=num(t["scale"][0]),
                  shift_range=span(t["shift"]), strain_range=span(t["d"]),
                  initial_source_changes=t["load"][0].round(8).tolist(),
                  weight_range=span(t["weight"]), charge_range=span(t["charge"]),
                  cycle_weight=t["weight"][::512].round(9).tolist(),
                  cycle_charge=t["charge"][::512].round(9).tolist(),
                  transfer=gains.round(9).tolist(), maximum_ray_work=num(max(t["ray_energy"])),
                  wave_energy_maximum=t["waves"].max(axis=0).round(10).tolist(),
                  tensor_out_and_in=[num(integral(np.maximum(x, 0.))) for x in (tt, -tt)],
                  ray_out_and_in=[num(integral(x)) for x in flux],
                  free_half_cycle_out_and_in=free.round(10).tolist())
    if name in ("base", "push"):
        result["trace"] = {k: t[k][::8].round(9).tolist() for k in ("weight", "charge", "ray_energy")}
        result["trace"]["tensor_flux"] = tt[::8].round(9).tolist()
    return result
