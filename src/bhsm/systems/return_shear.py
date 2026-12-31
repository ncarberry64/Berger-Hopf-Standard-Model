"""Leading trace-free metric response to a reciprocal field disturbance."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from . import mixed_induction as m
from .gap_metric import require

# P_TF = A*(zz-I/3) + B*(xx-yy) + C*(xy+yx).
BASIS = np.array([np.diag([-1., -1., 2.])/3, np.diag([1., -1., 0.]),
                  [[0., 1., 0.], [1., 0., 0.], [0., 0., 0.]]])
GRAM = np.array([2/3, 2., 2.])
W = np.sqrt(8.)


def tensor(v):
    return np.einsum("i,ijk->jk", v, BASIS)


def inner(x, y):
    return (x*GRAM)@y


def energy(x, v):
    return (inner(v, v)+8*inner(x, x))/2


def driving(a, p, j, norm):
    pressure = -np.outer(a, j)-norm*(np.outer(p, p)+4*np.outer(a, a))
    return np.einsum("ijk,jk->i", BASIS, pressure)/GRAM


def baseline(t, omega, amplitude, norm):
    """Periodic response divided by gamma, excluding freely oscillating shear."""
    axial = 4*norm*amplitude**2
    transverse = norm*amplitude**2*(omega**2-4)
    f = 2*omega
    c, s = np.cos(f*t), np.sin(f*t)
    k = transverse/(8-f**2)
    return (np.array([axial, transverse*c, transverse*s]),
            np.array([axial/8, k*c, k*s]), np.array([0., -f*k*s, f*k*c]))


def source(delta, a, p, mu, norm):
    h = m.energy_operator(a, mu)
    j = -m.expect(delta, m.Q)
    return h, j, driving(a, p, j, norm)


def unpack(y):
    q = np.ascontiguousarray(y[:32]).view(complex).reshape(4, 4)
    return q, y[32:35], y[35:38]


def pack(q, a, p):
    return np.concatenate((np.ascontiguousarray(q).view(float).ravel(), a, p))


def solve(mu, norm, eps, tol=2.e-11):
    """Squeezed current, change in shear and live-minus-replayed first variation."""
    q0, a0, p0, omega = m.orbit(mu, norm)
    r = a0[0]
    initial = np.r_[pack(q0, (1+eps)*a0, p0/(1+eps)), np.zeros(38+6+2)]
    horizon = 12*np.pi/omega

    def rhs(t, y):
        q, a, p = unpack(y)
        dq, da, dp = unpack(y[38:])
        x, v = y[76:79], y[79:82]
        h, j, press = source(q, a, p, mu, norm)
        press0, _, v0 = baseline(t, omega, r, norm)
        diff = press-press0
        b = tensor(x)
        dj = -m.expect(dq, m.Q)
        dh = np.einsum("i,ijk->jk", da-b@a, m.Q)
        raw = pack(-1j*(h@q-q@h), p, -4*a+j/norm)
        tangent = pack(-1j*(h@dq-dq@h+dh@q-q@dh), dp+2*b@p,
                       -4*da-8*b@a+(dj-b@j)/norm)
        return np.concatenate((raw, tangent, v, diff-8*x,
                               [inner(press, v), inner(diff, v0)]))

    sol = solve_ivp(rhs, (0., horizon), initial, method="DOP853",
                    dense_output=True, rtol=tol, atol=tol*1.e-3)
    require(sol.success, "shear response integration")
    return sol.sol, r, omega, horizon


def readout(t, y, mu, norm, r, omega):
    q, a, p = unpack(y)
    dq, da, dp = unpack(y[38:])
    x, v = y[76:79], y[79:82]
    h, j, press = source(q, a, p, mu, norm)
    press0, x0, v0 = baseline(t, omega, r, norm)
    differential = energy(x, v)
    cross = inner(v0, v)+8*inner(x0, x)
    total = differential+cross
    local = m.expect(dq, h)-j@da+norm*(4*a@da+p@dp)-inner(press, x)
    work = y[82]+y[83]
    # Physical field lengths and orientations in an orthonormal frame.
    dmag, delec = da+tensor(x)@a, dp+tensor(x)@p
    psi = np.arctan2(a@p, np.cross(a, p)[2])
    dpsi = np.cross(a, dmag)[2]/(a@a)-np.cross(p, delec)[2]/(p@p)
    return dict(differential=differential, cross=cross, total=total,
                differential_power=inner(v, press-press0),
                total_power=inner(v, press)+inner(v0, press-press0),
                live_minus_replayed_work=y[82], moving_baseline_work=y[83],
                local_energy_variation=local, work_error=abs(total-work),
                feedback_error=abs(local+y[82]), field_error=np.linalg.norm(a)/r-1,
                electric_error=np.linalg.norm(p)/(omega*r)-1,
                magnetic_slope=a@dmag/(np.linalg.norm(a)*r),
                electric_slope=p@delec/(np.linalg.norm(p)*omega*r),
                angle_error=psi, angle_slope=dpsi,
                axial=(v[0]**2+8*x[0]**2)/3)


def trial(mu, norm, eps, prior):
    y, r, omega, horizon = solve(mu, norm, eps)
    label = "out" if eps > 0 else "in"
    energy0 = float(prior["conserved_energy_excess"][label])
    require(abs(r-prior["amplitude"]) < 1e-11
            and abs(omega-prior["angular_frequency"]) < 1e-11, "reference rotation")

    def record(t):
        return readout(t, y(t), mu, norm, r, omega)

    def at_turn(n):
        left, right = (n-.2)*np.pi/W, (n+.2)*np.pi/W
        t = brentq(lambda u: record(u)["differential_power"], left, right)
        return t, record(t)

    t1, peak = at_turn(1)
    t2, low = at_turn(2)
    last = record(horizon)
    target = prior["disturbance"][label]["live"]["final_relative_radius"]
    require(abs(last["field_error"]-target) < 1e-9, "same squeezed current")
    for turn in (peak, low, last):
        require(max(turn["feedback_error"], turn["work_error"]) < 1e-11,
                "charge and shear work")
    require(low["differential"] < .00003*peak["differential"]
            and peak["axial"] < .00004*peak["differential"], "transverse return")
    require(last["field_error"]*last["magnetic_slope"] < 0
            and last["electric_error"]*last["electric_slope"] < 0
            and last["angle_error"]*last["angle_slope"] > 0, "six-period feedback signs")

    def number(x):
        return round(float(x), 8)

    def energies(t, row):
        return dict(time=number(t), differential=number(row["differential"]/energy0),
                    net=number(row["total"]/energy0),
                    live_minus_replayed=number(row["live_minus_replayed_work"]/energy0),
                    moving_baseline=number(row["moving_baseline_work"]/energy0))

    final = energies(horizon, last)
    final.update(magnetic_error=number(last["field_error"]),
                 electric_error=number(last["electric_error"]),
                 angle_error=number(last["angle_error"]),
                 magnetic_slope=number(last["magnetic_slope"]),
                 electric_slope=number(last["electric_slope"]),
                 angle_slope=number(last["angle_slope"]))
    return dict(first_peak=energies(t1, peak), first_low=energies(t2, low),
                first_peak_axial_share=number(peak["axial"]/peak["differential"]),
                six_turns=final)


def audit(mixed):
    prior = mixed["results"]["induction"]
    mu, norm = float(prior["mR"]), 2*np.pi**2*float(prior["stiffness"])
    require(prior["periods"] == 6 and prior["continuous_bounds"]["duration_periods"] == 6
            and prior["normalized_electric_twist"] == [2, -2] and not prior["localized"]
            and not prior["scalar_and_gravity_solved"], "prepared extended state")
    r, omega = prior["amplitude"], prior["angular_frequency"]
    pressure, h, _ = baseline(0., omega, r, norm)
    require(abs(pressure[0]-prior["mean_axial_excess"]) < 1.e-9
            and 8-4*omega**2 < 0, "static and rotating loads")
    return dict(
        scope="linear invariant tensor channel of the four-dimensional comparison",
        assumptions=["fixed radius and scalar, saved charged doublet",
                     "periodic base shear, no additional incoming tensor wave",
                     "derivative at zero positive coupling, no fitted coefficient"],
        energy_units="per gamma times the saved conformal disturbance energy",
        slope_units="live shape minus replayed shape per gamma at zero coupling",
        baseline=dict(static_per_gamma=round(float(h[0]), 8),
                      rotating_per_gamma=round(float(h[1]), 8),
                      pressure_power=0),
        out=trial(mu, norm, .01, prior), **{"in": trial(mu, norm, -.01, prior)},
        field_alignment_restored=False, permanent_absorption_demonstrated=False,
        physical_prediction=False, empirical_reference=None, relative_error=None)
