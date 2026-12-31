"""Two post-contact evolutions of the old strip. No law is imposed on the seed."""
import numpy as np
from scipy.optimize import brentq
from scipy.special import roots_legendre

from .capture_collision import profile, tangents
from .gap_metric import require

_X, _W = roots_legendre(40)


def primitive(r):
    """Odd primitive (U,V) of the incoming unit tangent, split at its shoulders."""
    end = abs(r)
    result = np.array([max(end-4., 0.), 0.])
    for a, b in ((0., 1.), (1., 2.), (2., 4.)):
        if end <= a:
            break
        half = (min(end, b)-a)/2
        angle = profile(a+half*(1+_X))
        result += half*np.array([np.cos(angle), np.sin(angle)])@_W
    return np.sign(r)*result


def local(s, t, branch):
    """Spatial and time derivatives. Reflection implements a free end on each half."""
    require(branch in ("open", "through", "matched"), "continuation")
    left, right = tangents(s, t, opposing=branch != "matched")
    if branch == "open":
        require(s != 0, "use one-sided derivatives at each tip")
        if t > abs(s):
            if s > 0:
                left = -tangents(0., t-s)[1]
            else:
                right = -tangents(0., t+s)[0]
    return (left+right)/2, (right-left)/2


def edge(t, v):
    """Right-edge loss and velocity for material removed from the unchanged exterior."""
    xs, xt = local(t, t, "through")
    return np.r_[v, v*xt+xs], xt+v*xs, float(xs@xs)


def cut(t, h, branch):
    """Label half-length under a fixed projected opening. The edge is a measuring cut."""
    require(branch in ("open", "through", "matched"), "branch")
    d = primitive(h)[0]
    if branch == "open" and t >= h:
        return 0.

    def residual(q):
        left = t-q if branch == "open" and t > q else q-t
        return primitive(left)[0]+primitive(q+t)[0]-2*d

    return brentq(residual, 0., abs(t)+d+4, xtol=1.e-15)


def inventory(t, h, branch):
    """Integrated (energy, x-momentum, y-momentum) at the fixed cut."""
    q = cut(t, h, branch)
    py = 0. if branch == "matched" else -primitive(q-t)[1]-primitive(q+t)[1]
    return np.array([2*q, 0., py])


def rate(t, h, branch):
    """Relative influx at both boundaries, including traction."""
    q = cut(t, h, branch)
    if q == 0:
        return np.zeros(3)
    result = np.zeros(3)
    for sign in (-1, 1):
        xs, xt = local(sign*q, t, branch)
        speed = -sign*xt[0]/xs[0]
        result += np.r_[speed, speed*xt+sign*xs]
    return result


def diamonds(h):
    """Proper area per unit width in 0<t-s<h and 0<t+s<h."""
    u, v = primitive(h)
    return dict(through=(h*h+u*u-v*v)/4, open=(h*h-u*u-v*v)/4,
                matched=(h*h+u*u+v*v)/4)


def charge_cut(h):
    """Unit bound on proper surface density and flux. No bulk injection in this test."""
    require(0 < h <= .5, "local charge interval")
    u = h*(1+_X)/2
    # On the right-going characteristic s-t=u the minimum length factor
    # occurs at s+t=0, earlier than the crossing of the fixed center.
    limiting = np.sin((np.pi/2-profile(u))/2)
    capacity = primitive(h)[0]
    null_charge = h*(_W@limiting)/2
    require(0 < null_charge < capacity < h, "charge throat")
    return dict(interval=h, opposing_pre_contact=capacity, matching_pre_contact=h,
                null_stream_supremum=null_charge, opposing_slice_at_contact=2*capacity,
                free_tip_transfer=0., assumed_unit_bound=True)


def audit(c):
    h = c["characteristic_half_widths"][0]
    width = c["projected_widths"][0]
    ref = c["central_patch_at_tenth"]
    require(h == .1 and abs(2*primitive(h)[0]-width) < 1.e-13, "saved cut")
    before = inventory(-5., h, "through")
    focus = inventory(0., h, "through")
    control = inventory(0., h, "matched")
    require(np.allclose(focus, [ref["energy"], 0., -ref["momentum_magnitude"]],
                        rtol=0., atol=1.e-12), "saved collision")
    require(abs(before[0]-width) < 1.e-12 and abs(before[2]) < 1.e-12, "initial cut")
    switch = brentq(lambda t: primitive(2*t)[0]-2*primitive(h)[0], 0., h)
    for branch in ("open", "through", "matched"):
        for t in (-.21, -.043, .031, .084):
            delta = 1.e-6
            diff = (inventory(t+delta, h, branch)-inventory(t-delta, h, branch))/(2*delta)
            require(np.max(abs(rate(t, h, branch)-diff)) < 1.e-7, "moving cut flux")
    time = np.linspace(0, 1.25*h, 101)
    return dict(half_length=h, projected_width=width, initial=before.tolist(),
                at_pinch=focus.tolist(), matched=control.tolist(), gain=focus[0]-before[0],
                cone_hits_cut=switch, tips_exit=h, cone_at_half=[h, 0., -primitive(h)[1]],
                diamond_areas=diamonds(h),
                charge=[charge_cut(k) for k in c["characteristic_half_widths"]], time=time.tolist(),
                gap=[2*primitive(t)[0] for t in time],
                energy={k: [2*cut(t, h, k) for t in time] for k in ("open", "through")},
                free_edge_work=0., continuation_selected=False)
