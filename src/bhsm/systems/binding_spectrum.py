"""Angular spectral tests at the pressure-balanced launch of the two charged columns."""
from math import comb

import numpy as np
from numpy.polynomial import Polynomial
from scipy.optimize import brentq

from . import localization_field as lf, localization_motion as lm
from . import mixed_induction as mi, relaxation_frame as rf, relaxation_material as rm
from . import return_contact as rc, relaxation_motion as motion
from .gap_metric import require


def sector(n, data, y, mass):
    """Spatial generator at fixed common position, without frame or electric terms."""
    d = n+1
    m = np.arange(d)-n/2
    up = np.diag(np.sqrt((n/2-m[:-1])*(n/2+m[:-1]+1)), -1)
    h = np.kron(np.eye(d), data[12]*mi.T+y*data[8]*mi.Q[0]+mass*mi.M)
    for op, Q, v in zip((up+up.T, (up-up.T)/1j, np.diag(2*m)), mi.Q, data[[10, 10, 11]]):
        h += np.kron(op, Q)*v
    return h


def bounds(c, y, mass, available, q=.9):
    """All angular degrees. Ground columns are close in angle to constant density."""
    a, b, k = c[10:13]
    field = abs(c[8]*y)
    low = min(k-field, 2*a+b-k)
    anisotropy = 2*abs(a-1)+abs(b-1)
    high = min(k+b-field, 2.5-abs(k-1.5)-2*anisotropy-field)
    require(a >= b > 0 and anisotropy < 1 and 0 < low < high, "spectral ordering")
    eps = field/(2*(a+b)-field)+abs(mass)/(2*low)
    angle = np.arcsin(eps)
    p = (available-2*low)/(high-low)
    require(0 < p < .5 and 2*angle < np.arcsin(q), "small tail and positive contrast")
    ceiling = np.sin(min(np.pi/2, 2*(np.arcsin(np.sqrt(p/2))+angle)))
    at_q = 2*np.sin(np.arcsin(q)/2-angle)**2
    floor = 2*low+at_q*(high-low)
    volume = np.array([1/3-np.sqrt(3)/(4*np.pi), .5])
    collar = np.sin(np.maximum(0., np.arcsin(np.sqrt(q))-np.arcsin(np.sqrt(volume))-angle))**2
    shell = 2*low+collar.sum()*(high-low)
    return dict(low_floor=round(low, 9), high_floor=round(high, 9), uniform_sine=round(eps, 9),
                available=round(available, 9), tail_sum_ceiling=round(p, 9),
                any_region_ceiling=round(ceiling, 9), target=q, any_region_floor=round(floor, 9),
                collar_floor=round(shell, 9), extra_for_collar=round(shell-available, 9))


def projection(sol, c, y, limit):
    """Separate spatial energy signs, then restore the original axial means."""
    labels = lm.modes(limit)
    n, i, j = labels.T
    raw = lm.initial(sol, labels, True)
    projected, action = np.zeros_like(raw), np.zeros_like(raw)
    mass = sol.contact.caps.mu
    for k in range(limit+1):
        ix = n == k
        d = k+1
        H = sector(k, c, y, mass)
        e, V = np.linalg.eigh(H)
        for leg in (0, 1):
            P = V[:, e*(-1)**leg > 0]
            a = raw[ix].reshape(d, 4*d, 2)[:, :, leg]
            b = (P@(P.conj().T@a.T)).T
            projected[ix, leg::2] = b.reshape(-1, 4)
            action[ix, leg::2] = (b@H.T).reshape(-1, 4)
    ret = np.sum(abs(projected.reshape(-1, 2))**2, axis=0)
    G = (j-i)[:, None]+mi.S[2].diagonal().real/2
    target = np.einsum("ijk,ij->k", abs(raw.reshape(-1, 4, 2))**2, G)
    u = projected.reshape(-1, 4, 2)
    H = sector(0, c, y, mass)
    e, V = np.linalg.eigh(H)
    for leg in (0, 1):
        P = V[:, e*(-1)**leg > 0]
        eig, U = np.linalg.eigh(P.conj().T@mi.S[2]@P/2)
        B = P@U
        b = B.conj().T@u[0, :, leg]
        t = (target[leg]-eig[0])/(eig[1]-eig[0])
        require(0 < t < 1 and min(abs(b)) > 0, "constant spin adjustment")
        u[0, :, leg] = B@(b/abs(b)*np.sqrt([1-t, t])*np.linalg.norm(b))
        action[0, leg::2] = H@u[0, :, leg]
        amp = abs(u[1:, :, leg])**2
        ms = (i-n/2)[1:, None]

        def residual(z):
            return np.sum(amp*np.exp(2*z*ms)*(G[1:]-target[leg]))

        scale = np.exp(brentq(residual, -1., 1.)*ms)
        scale *= np.sqrt(amp.sum()/np.sum(amp*scale**2))
        u[1:, :, leg] *= scale
        action[1:, leg::2] *= scale
    projected /= np.tile(np.sqrt(ret), 4)
    action /= np.tile(np.sqrt(ret), 4)
    require(np.max(abs(np.einsum("ijk,ij->k", abs(u)**2, G)-target)) < 1.e-10,
            "both axial means preserved")
    return projected, action, ret


def envelope(state, t):
    v = state.copy()
    v[1:] *= t
    return v/np.tile(np.linalg.norm(v.reshape(-1, 2), axis=0), 4)


def pressure_gradient(state, tangent, model, frame, grid):
    """Material and shape derivatives of spatial, frame and electric work at fixed state."""
    a, da, db = tangent
    x = state.reshape(-1, 4, 2)
    current = np.einsum("ijk,jl,ilk,k", x.conj(), mi.Q[0], x, [1, -1]).real
    n = grid.labels[:, 0]
    op = motion.operators(n[-1])
    u = state.reshape(-1, 2)
    out = (op@u).reshape(3, -1, 2)
    moments = np.einsum("ij,kij,j->k", u.conj(), out, [1, -1]).real
    _, _, charge, _ = grid.fields(state)
    ix = model.table(lm.modes(2*n[-1]))
    density = np.bincount(ix[1:], abs(charge[1:, 0])**2, minlength=len(a)-18)
    reaction = frame.shift(state, a[14:18])[2]
    grad = np.r_[np.zeros(8), model.y0*current, 0., moments, 0., reaction, density/2]
    return np.array([da@grad, db@grad])


def trajectory(model, tangent, limit):
    """One continuous path in the admitted sign spaces, at fixed environmental pressure."""
    c, sol = tangent[0], model.sol
    grid = lm.Transform(limit, np.zeros((2*limit+1,)*2))
    grid.response = c[18:][model.table(lm.modes(2*limit))]
    grid.response[0] = 0.
    frame = rf.Frame(sol, limit, 6)
    state, hstate, ret = projection(sol, c, model.y0, limit)
    x, y = state.reshape(-1, 4, 2), hstate.reshape(-1, 4, 2)
    den = np.sum(abs(x[0])**2, axis=0)
    denom = Polynomial([den.prod(), 0., den.sum()-2*den.prod(), 0., (1-den).prod()])
    numer = np.sum(x.conj()*y, axis=1).real*np.array([1., -1.])

    def evaluate(t):
        a = envelope(state, t)
        _, _, coeff, pot = grid.fields(a)
        electro = .5*np.vdot(coeff, pot).real
        shift = frame.shift(a, c[14:18])[1]
        spatial = np.sum((numer[0]+t*t*numer[1:].sum(axis=0))/(den+t*t*(1-den)))
        return np.array([spatial, electro, shift])

    # E(t)=P(t)/denom(t)^2. Reconstruct P of degree at most eight on symmetric nodes.
    nodes = np.cos(np.pi*np.arange(9)/8)
    vals = np.array([sum(evaluate(t)) for t in nodes])*denom(nodes)**2
    poly = Polynomial(np.polynomial.polynomial.polyfit(nodes, vals, 8))
    grad = poly.deriv()*denom-2*poly*denom.deriv()
    require(abs(grad.coef[0]) < 1.e-11, "zero first variation at uniformity")
    a = grad.coef[1:]
    bernstein = np.array([sum(a[j]*comb(i, j)/comb(len(a)-1, j)
                              for j in range(i+1)) for i in range(len(a))])
    starts = evaluate(1.)
    samples = np.linspace(0., 1., 5)
    vals = np.array([evaluate(t) for t in samples])
    require(np.max(abs(vals.sum(axis=1)-poly(samples)/denom(samples)**2))
            < 1.e-9, "energy interpolation")

    psi = grid.synthesize(state)
    leg = (abs(psi)**2).reshape(*grid.shape, 4, 2).sum(axis=-2)
    coeff = grid.analyze(leg, True)
    n, i, j = lm.modes(2*limit).T
    zonal = np.stack([coeff[(n == k) & (i == j)].sum(axis=0).real/np.sqrt(k+1)
                      for k in range(2*limit+1)])
    cuts = []
    for edge in (np.pi/3, np.pi/2):
        t, w = lf.rule(0., edge)
        basis = np.sin(np.outer(t, np.arange(1, 2*limit+2)))/np.sin(t[:, None])
        cuts.append(w@basis@zonal)

    raw = lm.initial(sol, grid.labels, True)
    extra = pressure_gradient(state, tangent, model, frame, grid)
    extra -= pressure_gradient(raw, tangent, model, frame, grid)
    return dict(limit=limit, retained_norm_squared=ret.round(9).tolist(),
                charge_over_collar_lower=round(cuts[0][0]-cuts[1][1], 9),
                spatial=round(starts[0], 9), electric=round(starts[1], 9),
                shift=round(starts[2], 9), extra_support_gradient=extra.round(9).tolist(),
                path_energy=vals.sum(axis=1).round(9).tolist(), bernstein=bernstein.round(10).tolist(),
                slope_at_launch=round(grad(1.), 9))


def audit(relaxation, sol):
    old = relaxation["results"]
    pressure = old["pressure"]
    center = pressure["balanced_width"], pressure["balanced_shear"]
    model = rm.Material(sol, 8)
    tangent = model.tangent(*center)
    c = tangent[0]
    state = rc.unpack(sol.contact.pose)[0]
    energy = np.trace(state@sector(0, c, model.y0, sol.contact.caps.mu)).real
    prev = old["motion"]["separated"]
    require(abs(model.y0*c[8]-prev["connection"][0]) < 1.e-8 and
            abs(energy-2.0*c[12]) < .01, "same angular launch")
    available = energy+prev["frame"][0]+prev["electric"][0]+pressure["launch_energy_scale"]
    cost = bounds(c, model.y0, sol.contact.caps.mu, available)
    require(cost["any_region_ceiling"] < .68 and cost["collar_floor"] > 3.53,
            "angular sign cost")
    paths = [trajectory(model, tangent, n) for n in (4, 6, 8)]
    require(all(row["charge_over_collar_lower"] > .93 and min(row["bernstein"]) > .002
                and row["path_energy"][0] < energy+.00001 for row in paths),
            "admitted path to uniformity")
    return dict(status="angular sign comparison at the saved launch, fixed environment",
                assumptions=["unit addition and subtraction on opposite spatial energy signs",
                             "mass, strained angular operator and homogeneous common connection",
                             "no neutral, electric, frame or rotating terms in the sign definition",
                             "same folded depth, no additional binding or environmental work",
                             "path energy includes electric inverse and six axial adjustment modes"],
                energy_unit="rH", reference_spatial=round(energy, 9),
                all_degrees=cost, paths=paths, path_samples=[0., .25, .5, .75, 1.],
                spectral_binding_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
