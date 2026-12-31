"""Settling of a connected skin after the saved opposing collision."""
import numpy as np
from scipy.integrate import quad

from .capture_collision import profile
from .gap_metric import require
from .release_front import primitive, inventory


def position(s, t):
    """Follow the same two characteristics on the whole label line."""
    return (primitive(s-t)+primitive(s+t)*[1., -1.])/2


def disturbance(s, t):
    """Energy above the local flat projected length, and its signed flux."""
    a = 1-np.cos(profile(s-t))
    b = 1-np.cos(profile(s+t))
    return (a+b)/2, (a-b)/2


def regular(floor, energy):
    """Keep a positive minimum length factor and preserve the two-packet energy."""
    require(0 < floor < 1 and energy > 0, "regular comparison")
    beta = np.sqrt(1-floor**2)

    def compression(r):
        return 1-np.hypot(floor, beta*np.cos(profile(r)))

    value, error = quad(compression, 0, 4, points=[1., 2.], epsabs=1.e-13, epsrel=1.e-12)
    require(value > 0 and error < 1.e-10, "compression integral")
    scale = energy/(2*value)
    return dict(minimum_length=floor, minimum_area=floor**2, width_scale=scale,
                center_settled_by=4*scale)


def audit(capture, release):
    c = capture["collision"]
    f = release["front"]
    h = f["half_length"]
    d = primitive(h)[0]
    require(abs(2*d-c["projected_widths"][0]) < 1.e-13 and
            float(format(2*d, ".10g")) == f["projected_width"], "same projected cut")
    energy = c["energy_per_gamma_width_length"]
    require(abs(4-primitive(4.)[0]-energy/2) < 1.e-12 and
            abs(primitive(4.)[1]) < 1.e-12, "far-field offsets")
    require(abs(f["at_pinch"][0]-2*h) < 1.e-12 and
            abs(f["initial"][0]-2*d) < 1.e-12, "saved window")
    final = inventory(4+d, h, "through")
    require(np.max(abs(final-[2*d, 0., 0.])) < 1.e-12, "returned to ambient")
    times = [0., h, 1., 1.5, 2., 3., 4., 4+d]
    rows = []
    for t in times:
        center = position(0., t)
        local = inventory(t, h, "through")
        rows.append(dict(time=t, center_offset=center[1], center_length=np.cos(profile(t)),
                         window_excess=local[0]-2*d, window_momentum_y=local[2],
                         crossing_bound_per_unit_current=primitive(t)[0]))
    return dict(projected_width=2*d, ambient_window_energy=2*d,
                excess_at_focus=2*(h-d), settled_window_by=4+d,
                total_disturbance=energy, energy_each_direction=energy/2,
                center_recovered_by=4., trace=rows,
                regular_controls=[regular(a, energy) for a in [.2, .05, .01, .001]])
