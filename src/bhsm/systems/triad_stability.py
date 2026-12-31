"""Slow envelopes of the three growing temporal modes of one spatial harmonic."""
from itertools import combinations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

from .gap_metric import require

CARRIERS = np.array([1., -3., -1.])
WEIGHT = np.array([-1., -1., 2.])
SIGN = np.array([1., 1., -1.])
POWERS = np.array([[-1., 1., 2.], [1., -1., 2.], [1., 1., 0.]])


def rhs(a, linear, c, r):
    """Cubic vector field with carrier rotations removed."""
    b, d, e = a
    return (linear+c@abs(a)**2)*a+r*np.array([e*e*d.conjugate(), e*e*b.conjugate(), b*d*e.conjugate()])


def quotient(p, linear, c, r):
    """Log amplitudes, 2 arg A2 - arg A0 - arg A1, and exact Jacobian."""
    terms = r*np.exp(POWERS@p[:3]+1j*SIGN*p[3])
    i = np.exp(2*p[:3])
    rates = linear+c@i+terms
    jac = np.column_stack((2*c*i+terms[:, None]*POWERS, 1j*SIGN*terms))
    return np.r_[rates.real, WEIGHT@rates.imag], np.vstack((jac.real, WEIGHT@jac.imag))



def _divisors(linear):
    return np.array([2*linear[2]+linear[1].conjugate()-linear[0],
                     2*linear[2]+linear[0].conjugate()-linear[1],
                     linear[0]+linear[1]+linear[2].conjugate()-linear[2]])


def coordinate_change(a, linear, c, r):
    """H3 solving DH3(L a) - L H3(a) = f3(a) at nonzero divisors."""
    d = _divisors(linear)
    require(np.min(abs(d)) > 0, "cubic coordinate divisor")
    return rhs(a, np.zeros(3), c/(2*linear.real), r/d)


def _sensitivity(linear, c, r, averaged, locked):
    """Size of an allowed local cubic reparametrization at formal balances."""
    if min(abs(_divisors(linear))) <= 1.e-12*max(abs(linear)):
        return dict(available=False)
    self_part = c/(2*linear.real)
    for row in averaged:
        if row["positive"]:
            i = row["squares"]
            row["averaged_coordinate_ratios"] = abs(self_part@i)[row["support"]]
    for row in locked:
        a = row["amplitudes"]*np.exp(-1j*np.array([row["phase"], 0., 0.]))
        row["coordinate_ratios"] = abs(coordinate_change(a, linear, c, r)/a)
    return dict(available=True, cross_magnitudes=abs(self_part),
                quartet_magnitudes=abs(r/_divisors(linear)))

def _bounds(linear, c, r):
    """Necessary conditions on peak and mean square amplitude without phase averaging."""
    s, a = linear.real, c.real
    w = abs(r[0]+r[1]+r[2].conjugate())
    # Bound d(sum I)/2 from below by (s.I)(1-k sum I), including the transported phase.
    b = -(a+a.T)
    b[:2, 2] += w/2
    b[2, :2] += w/2
    k = max(0., np.max(b/(s[:, None]+s)))
    # The middle-frequency mode has no quotient singularity in d log |A2|.
    h = -np.diag(a[2])
    h[0, 1] = h[1, 0] = abs(r[2])/2
    largest = np.linalg.eigvalsh(h)[-1]
    # Positive average divergence excludes a stable periodic orbit or torus.
    divergence = a.sum(axis=0)+a.diagonal()
    detuning = WEIGHT@linear.imag
    resonance = _divisors(linear)
    out = dict(detuning=detuning, sum_growth_penalty=k, middle_penalty=largest,
               half_divergence_gradient=divergence, resonance_denominators=abs(resonance),
               resonance_magnitudes=abs(r))
    if k > 0:
        out["minimum_peak_norm"] = 1/np.sqrt(k)
    if largest > 0:
        out["minimum_middle_active_rms_norm"] = np.sqrt(s[2]/largest)
    if min(divergence) < 0:
        out["minimum_stable_rms_norm"] = np.sqrt(-sum(s)/min(divergence))
    return out


def _balances(linear, c, r):
    """All nonempty supports in the auxiliary phase-averaged system, plus exact boundary tests."""
    rows = []
    for length in range(1, 4):
        for indices in combinations(range(3), length):
            active = list(indices)
            sub = c.real[np.ix_(active, active)]
            i = np.zeros(3)
            row = dict(support=active, positive=False)
            rows.append(row)
            if np.linalg.matrix_rank(sub) < length:
                row["singular"] = True
                continue
            i[active] = np.linalg.solve(sub, -linear.real[active])
            row.update(squares=i)
            if min(i[active]) <= 0:
                continue
            rates = linear+c@i
            radial = np.linalg.eigvals(2*i[active, None]*sub).real
            inactive = [j for j in range(3) if j not in active]
            averaged = np.r_[radial, rates.real[inactive]]
            row.update(positive=True, averaged_max_exponent=max(averaged),
                       averaged_detuning=WEIGHT@rates.imag)
            if length == 3:
                row["resonant_log_rate_magnitudes"] = abs(r)*np.sqrt(i[0]*i[1])*i[2]/i
                row["constant_running_amplitudes_possible"] = bool(not np.any(r) and WEIGHT@rates.imag != 0.)
                continue
            if indices == (2,):
                d = rates[:2]-1j*rates[2].imag
                coupling = [[d[0], r[0]*i[2]], [r[1].conjugate()*i[2], d[1].conjugate()]]
                normal = np.linalg.eigvals(coupling).real
            elif indices == (0, 1):
                d = rates[2]-.5j*(rates[0].imag+rates[1].imag)
                f = r[2]*np.sqrt(i[0]*i[1])
                normal = np.linalg.eigvals([[d, f], [f.conjugate(), d.conjugate()]]).real
            elif length == 2 and r[inactive[0]] != 0:
                row["absent_mode_forced"] = True
                continue
            else:
                normal = rates.real[inactive]
            row["retained_max_exponent"] = max(max(radial), max(normal))
    return rows

def _scales(linear, c, r):
    """Numerical scale for the finite launch tests only."""
    rate = max(linear.real)
    column = np.max(abs(c), axis=0)
    penalty = column+np.array([abs(r[2])/2, abs(r[2])/2, abs(r[0])+abs(r[1])])
    return np.sqrt(rate/np.where(penalty > 0, penalty, rate))


def _launch(linear, c, r, scale, theta):
    """Complex trajectories, avoiding quotient singularities on a coordinate face."""
    rate = max(linear.real)
    initial = np.array([np.exp(-1j*theta), 1., 1.])*0.25

    def guard(t, x):
        return 32.-max(abs(x)**2)
    guard.terminal = True

    def vector(t, x):
        return rhs(scale*x, linear, c, r)/(scale*rate)

    result = solve_ivp(vector, (0., 20.), initial, events=guard, method="DOP853",
                       rtol=2.e-8, atol=1.e-10, max_step=.25)
    a = result.y*scale[:, None]
    mag = np.linalg.norm(a, axis=0)
    phase = np.angle(np.exp(1j*(WEIGHT@np.angle(a[:, -1]))))
    return dict(phase=theta, final_phase=phase, end_slowest_units=result.t[-1]*min(linear.real)/rate,
                end_fastest_units=result.t[-1], status=int(result.status),
                first_norm=mag[0], last_norm=mag[-1], final_amplitudes=abs(a[:, -1]),
                minimum_sampled_norm=min(mag), maximum_sampled_norm=max(mag))


def _locked(linear, c, r, scale, full, launches=()):
    """Search both sides of imbalanced locks, using launches and independent seeds."""
    if not np.any(r):
        return []
    guesses = [np.log(scale)]
    if full["positive"]:
        guesses.append(.5*np.log(full["squares"]))
    if np.all(c.diagonal().real < 0):
        base = .5*np.log(-linear.real/c.diagonal().real)
        guesses.append(base)
        for axis in (0, 1, 2):
            for step in (2, 4, 6, 8):
                guess = base.copy()
                guess[axis] -= step*np.log(2.)
                guesses.append(guess)
    seeds = [np.r_[g, theta] for g in guesses for theta in np.arange(8)*np.pi/4]
    seeds.extend(np.r_[np.log(row["final_amplitudes"]), row["final_phase"]]
                 for row in launches if row["status"] == 0 and min(row["final_amplitudes"]) > 0)
    found = []
    normalization = np.r_[linear.real, max(linear.real)]
    for seed in seeds:
        def function(y):
            p = y.copy()
            p[:3] = np.clip(p[:3], seed[:3]-14, seed[:3]+14)
            g, jac = quotient(p, linear, c, r)
            return g/normalization, jac/normalization[:, None]
        sol = root(function, seed, jac=True, options={"maxfev": 120, "factor": 1., "xtol": 1.e-11})
        y = sol.x
        if not np.all(np.isfinite(y)) or max(abs(y[:3]-seed[:3])) >= 14:
            continue
        y[3] = np.angle(np.exp(1j*y[3]))
        if max(abs(function(y)[0])) > 2.e-8:
            continue
        if any(max(abs(y[:3]-v[:3])) < 1.e-6 and
               abs(np.exp(1j*y[3])-np.exp(1j*v[3])) < 1.e-6 for v in found):
            continue
        found.append(y)
    return [dict(amplitudes=np.exp(y[:3]), phase=y[3],
                 maximum_exponent=max(np.linalg.eigvals(quotient(y, linear, c, r)[1]).real),
                 residual=max(abs(quotient(y, linear, c, r)[0]))) for y in found]


def _cycle(p, linear, c, r, direction):
    """Integrate a relative-phase turn with the three-dimensional variational equation."""
    cutoff = max(linear.real)*1.e-5

    def ode(phase, loc):
        if max(abs(loc[:3]-p)) > 8 or np.max(abs(loc[3:12])) > 1.e8:
            raise ArithmeticError("excursion")
        g, j = quotient(np.r_[loc[:3], phase], linear, c, r)
        if direction*g[3] < cutoff:
            raise ArithmeticError("slow or reversing phase")
        v = g[:3]/g[3]
        diff = (j[:3, :3]-np.outer(v, j[3, :3]))/g[3]
        return np.r_[v, (diff@loc[3:12].reshape(3, 3)).ravel(), 1/g[3]]

    phase = np.linspace(0., direction*2*np.pi, 65)
    result = solve_ivp(ode, (0., phase[-1]), np.r_[p, np.eye(3).ravel(), 0.], t_eval=phase,
                       rtol=2.e-9, atol=2.e-11, method="DOP853")
    if result.status != 0:
        raise ArithmeticError("incomplete turn")
    last = result.y[:, -1]
    return last[:3]-p, last[3:12].reshape(3, 3), last[12], np.exp(result.y[:3])


def _running(linear, c, r, full):
    """Continuation attempt from the averaged coexistence point to a running cycle."""
    if not full["positive"]:
        return dict(status="no averaged interior seed")
    p = .5*np.log(full["squares"])
    if abs(full["averaged_detuning"]) < 1.e-5*max(linear.real):
        return dict(status="slow averaged phase")
    direction = np.sign(full["averaged_detuning"])
    for strength in (.25, .5, .75, 1.):
        for attempt in range(10):
            try:
                gap, jac, period, amp = _cycle(p, linear, c, strength*r, direction)
            except ArithmeticError as error:
                return dict(status=str(error), strength=strength)
            if max(abs(gap)) < 1.e-8:
                break
            if np.linalg.cond(jac-np.eye(3)) > 1.e10:
                return dict(status="singular return", strength=strength)
            step = np.linalg.solve(jac-np.eye(3), gap)
            p -= step/max(1., 2*max(abs(step)))
        else:
            return dict(status="no convergence", strength=strength)
    return dict(status="formal cycle", period=period, direction=direction, residual=max(abs(gap)),
                multipliers=abs(np.linalg.eigvals(jac)),
                sampled_minimum=amp.min(axis=1), sampled_maximum=amp.max(axis=1))


def _plain(value):
    if isinstance(value, dict):
        return {k:_plain(v) for k,v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [_plain(v) for v in value]
    if isinstance(value, np.generic):
        return value.item()
    return value


def assess(z, coefficients, resonant):
    """Screen the retained cubic equations. No conclusion about uncontrolled orders."""
    z, c, r = [np.asarray(x, complex) for x in (z, coefficients, resonant)]
    require(z.shape == r.shape == (3,) and c.shape == (3, 3) and
            np.all(z.imag > 0) and all(np.all(np.isfinite(x)) for x in (z, c, r)), "three growing modes")
    linear = -1j*(z-CARRIERS)
    averaged = _balances(linear, c, r)
    scale = _scales(linear, c, r)
    launches = [_launch(linear, c, r, scale, theta) for theta in np.arange(4)*np.pi/2]
    locked = _locked(linear, c, r, scale, averaged[-1], launches)
    sensitivity = _sensitivity(linear, c, r, averaged, locked)
    return _plain(dict(bounds=_bounds(linear, c, r), averaged=averaged,
                       locked=locked, sensitivity=sensitivity,
                       running=_running(linear, c, r, averaged[-1]),
                       launch_scale=scale, launches=launches,
                       finite_amplitude_validated=False))
