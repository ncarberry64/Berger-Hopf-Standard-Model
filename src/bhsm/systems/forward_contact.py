"""Forward time and oriented flux on the connected BHSM strip."""
import numpy as np
from scipy.special import roots_legendre

from .capture_collision import profile
from .gap_metric import require
from .release_front import inventory, local, primitive, rate


def passage(h, floor=0., scale=1.):
    """Proper time and area per label on the central skin trajectory, -h to +h."""
    require(0 < h <= scale and 0 <= floor < 1, "central interval")
    x, w = roots_legendre(64)
    angle = profile(h*(1+x)/(2*scale))
    speed = np.sqrt(1-floor**2)*np.sin(angle)
    length = np.hypot(floor, np.sqrt(1-floor**2)*np.cos(angle))
    require(np.max(abs(length**2+speed**2-1)) < 2.e-14, "timelike length")
    clock = h*(w@length)
    area = h*(w@(length**2))
    require(0 < area < clock < 2*h, "distinct clock and area measures")
    return dict(half_interval=h, minimum_length=floor, width_scale=scale,
                elapsed_skin_time=clock, elapsed_fraction=clock/(2*h),
                area_per_label_per_width=area, area_fraction=area/(2*h))


def sample(t, h):
    """Forward rates at fixed projected cut. A central label is not a seed clock."""
    xs, xt = local(0., t, "through")
    energy, _, py = inventory(t, h, "through")
    return dict(time=t, center_length=xs[0], center_velocity_y=xt[1],
                window_energy=energy, window_momentum_y=py,
                net_power_into_window=rate(t, h, "through")[0])


def audit(skin, release):
    h = release["front"]["half_length"]
    require(not skin["free_edges_allowed"], "continuous skin")
    old = skin["results"]
    windows = [passage(row["interval"]) for row in release["front"]["charge"]]
    for calc, saved in zip(windows, release["front"]["charge"]):
        require(abs(calc["elapsed_skin_time"]-2*saved["opposing_pre_contact"]) < 2.e-12,
                "same measure as the crossing bound")
    require(abs(windows[0]["elapsed_skin_time"]-old["projected_width"]) < 1.e-12,
            "projected width at the limiting impact")
    controls = [passage(h, r["minimum_length"], r["width_scale"])
                for r in old["regular_controls"]]
    before, after = sample(-h, h), sample(h, h)
    previous = next(r for r in old["trace"] if r["time"] == h)
    require(abs(after["window_energy"]-old["ambient_window_energy"]-
                previous["window_excess"]) < 1.e-10, "same measuring region")
    for k in ["center_length", "center_velocity_y", "window_energy", "window_momentum_y"]:
        require(abs(before[k]-after[k]) < 1.e-12, "same unoriented data")
    power = before["net_power_into_window"]
    require(power > 0 and abs(power+after["net_power_into_window"]) < 1.e-12,
            "opposite oriented flux")
    require(primitive(-h)[0] < primitive(0.)[0] < primitive(h)[0], "forward clock")
    return dict(limiting_windows=windows, regular_controls=controls,
                fixed_cut=[before, after], oriented_power_difference=2*power)
