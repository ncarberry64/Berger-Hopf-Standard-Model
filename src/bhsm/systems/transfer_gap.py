"""Memory at a pair of reflecting slits. Reuse the static period and tip response."""
from math import atanh, cos, pi, sin, sqrt

import numpy as np
from scipy.special import eval_legendre

from .gap_metric import require
from .spike_flow import K, solve
from .spike_period import response


def rounded(x):
    return float(f"{x:.10g}")


def memory(base, n=256):
    """Transient impulse readout. Bound the missing terms with the known harmonic norm."""
    a, b = base["a"], base["b"]
    stiffness = base["dperiod_dthrough"]
    k = np.arange(1, n+1)
    one, two = [eval_legendre(k-1, cos(pi*y)) for y in (a, b)]
    modes = 2*np.convolve(one, two)[:n]/base["side_integral"]
    space = np.sum(2*modes**2/(pi*k))
    low = np.sum(modes**2/(pi*k)**3)
    high = low+(1/stiffness-space)/(2*(pi*(n+1))**2)
    require(0 < low < high and space < 1/stiffness, "positive omitted norm")
    return dict(terms=n, first=rounded(modes[0]), norm_lower=rounded(sqrt(low)),
                norm_upper=rounded(sqrt(high)), coarse_upper=rounded(1/(pi*sqrt(2*stiffness))))


def release(length):
    """Magnitude of the upper period left by a regular split at unit far field."""
    return 2*atanh(sin(K*length))/K


def threshold(a, length, passive):
    """Signed period for zero total translation force at the two inner and outer tips."""
    b = a+length
    s = sqrt(sin(pi*a))
    w = sqrt(sin(pi*b))
    root = (w*sin(K*a)**2+s*sin(K*b)**2)/(s+w)
    return 2*passive["side_integral"]*(root-passive["C"])


def state(a, length, period, order=96):
    """Translation force is the outward Maxwell traction, positive for increasing a."""
    row = response(a, a+length, period=period, points=order)
    force = 2*pi*(row["outer_tip"]-row["inner_tip"])
    q = row["through"]
    return dict(q=q, force=force, field=row["excess_energy"],
                potential=period*q-row["excess_energy"])


def contact(period, target, residual):
    """Fraction of the old mismatch left at separation, not a microscopic contact law."""
    require(0 <= residual <= 1, "nonovershooting contact diagnostic")
    return target+residual*(period-target)


def window(delta, length, order=96):
    """Determine the event conditions directly from the accessible geometry."""
    require(0 < delta < (1-length)/2, "separated release locations")
    base = response(delta, length+delta, period=0, points=order)
    q = base["through"]
    cap = q*base["dperiod_dthrough"]
    minimum = -threshold(delta, length, base)
    require(0 < minimum < cap and 0 < q < 1, "launch interval")
    ratio = minimum/cap
    return dict(delta=delta, length=length, passive=q, equalized=cap,
                minimum=minimum, steady_limit=(1-ratio)/(1+ratio),
                cold_limit=1-sqrt(ratio), variable_limit=(1-ratio)/2)


def cycle(data, residual):
    """Check the signed work integral on both traversals and the contact energy ledger."""
    delta, length, q0 = data["delta"], data["length"], data["passive"]
    end = 1-length-delta
    cap = data["equalized"]
    amplitude = cap*(1-residual)/(1+residual)
    require(amplitude > data["minimum"], "insufficient quasistatic launch force")
    g = contact(amplitude, -cap, residual)
    require(abs(g+amplitude) < 1.e-13 and abs(contact(g, cap, residual)-amplitude) < 1.e-13,
            "two-contact return")
    work = 4*amplitude*(1-q0)
    source = 4*amplitude
    shed = 2*((cap+amplitude)**2-(cap-amplitude)**2)/(2*cap/q0)
    require(abs(source-work-shed) < 1.e-12, "cycle work")
    # Use the two tip forces rather than the endpoint potentials for the integral.
    x, w = np.polynomial.legendre.leggauss(80)
    pos = (end+delta+(end-delta)*x)/2
    pairs = [(state(a, length, g), state(a, length, -g)) for a in pos]
    diff = [left["force"]-right["force"] for left, right in pairs]
    direct = (w@diff)*(end-delta)/2
    require(abs(direct-work) < 1.e-9, "integrated Maxwell traction")
    require(all(l["force"] > 0 > r["force"] for l, r in pairs), "steering on both legs")
    return dict(residual=residual, amplitude=rounded(amplitude), mismatch_factor=residual**2,
                source=rounded(source), mechanical=rounded(work), exported_at_contacts=rounded(shed),
                work_check_below=1.e-9)


def audit(base):
    a, b = base["a"], base["b"]
    length = b-a
    g = release(length)
    launch = {}
    for name, period in (("after_middle", -g), ("after_wall", g)):
        # Use the saved open reference, not a new inversion of throughflow.
        s = state(a, length, period)
        expected = base["through"]+period/base["dperiod_dthrough"]
        require(abs(expected-s["q"]) < 1.e-12, "inherited period")
        launch[name] = {k: rounded(x) for k, x in s.items()}
    require(launch["after_middle"]["force"] > 0 > launch["after_wall"]["force"],
            "opposite directions at the same geometry")
    edge = solve(0, length)["excess_energy"]
    windows = [window(d, length) for d in (1/32, 1/16, 1/8, a)]
    trials = [cycle(windows[0], val) for val in (0., .25, .5)]
    limit = 1-length
    grid = np.linspace(windows[0]["delta"], limit-windows[0]["delta"], 97)
    traces = {}
    for sign, tag in ((-1, "out"), (1, "back")):
        states = [state(t, length, sign*g) for t in grid]
        traces[tag] = {key: [rounded(s[key]) for s in states] for key in ("q", "force")}
    return dict(length=length, incident=1, release=rounded(g), joined_field=rounded(edge),
                ideal_work=rounded(4*g), saved_opening=launch, impulse=memory(base),
                windows=[{k: rounded(x) for k, x in r.items()} for r in windows],
                samples=trials, position=list(map(rounded, grid)), traces=traces,
                finite_contact_law_derived=False, motion_timing_derived=False,
                scattering_geometry="fixed slit lengths and symmetric translation",
                sustained_isolated_cycle=False)
