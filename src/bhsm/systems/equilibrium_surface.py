"""Surface observables under changes of averaging length and spatial resolution."""
import numpy as np

from .directional_vertices import frames
from .gap_metric import require
from .organize_flow import array, environment, number
from .recurrence_pressure import MEAN


def rolling(values, width):
    data = np.asarray(values)
    summed = np.cumsum(np.concatenate((np.zeros_like(data[:1]), data)), axis=0)
    return (summed[width:]-summed[:-width])/width


def scale(layer, rows, width):
    def mean(key):
        return rolling([r[key] for r in rows], width)

    def norm(x):
        return np.linalg.norm(x, axis=-1)

    def span(x):
        return array([min(x), max(x)])

    g, q = mean("ground_band")[:, 1], mean("contrast")[:, 1]
    pressure = mean("mean_load")*np.sqrt(6)/layer.loop.scale
    a, field = mean("mean_d"), mean("geometric_mean")
    force = a*MEAN+pressure
    require(np.max(abs(force-mean("static_residual"))) < 2.e-8, "directional impulse")
    relative = norm(force)/norm(pressure)
    # Temporal smoothing can hide slow drift. Keep the largest change between
    # any two consecutive disjoint windows of the same length.
    change = None
    if 2*width <= len(rows):
        def jump(x):
            return number(max(abs(x[width:]-x[:-width])))
        def ratio(x, key, unit=1.):
            scale = unit*norm(np.mean([r[key] for r in rows], axis=0))
            return number(max(norm(x[width:]-x[:-width]))/scale)
        change = dict(charge=jump(q), ground=jump(g), pressure=ratio(pressure, "mean_load", np.sqrt(6)/layer.loop.scale),
                      strain=ratio(a, "mean_d"), field=ratio(field, "geometric_mean"))
    return dict(width=width, samples=len(a), relative_imbalance=span(relative),
                charge=span(q), level=span(g), geometric_norm=span(norm(field)),
                pressure_norm=span(norm(pressure)), strain_norm=span(norm(a)),
                degree_two_strain_fraction=span(norm(a[:, 2:])/norm(a)),
                shear_strain_fraction=span(norm(a[:, 1::2])/norm(a)),
                adjacent=change)


def sphere(degree, feedback=0.):
    """Thin-surface comparison only. Unit of stiffness is tension / radius squared."""
    return degree*(degree+1)-2+feedback


def audit(electron, previous, archive):
    layer = environment(electron, 5, 7, 10)
    _, _, modes = frames(layer.r.a, 2)
    trace = max(np.max(abs(v[0]+v[1]+v[2])) for v in modes)
    require(trace < 1.e-12, "uniform pressure invisible to the four direct probes")
    widths = (1, 3, 6, 12, 24, 36, 72, 144, 288)
    controls = {k: [scale(layer, run["periods"], w) for w in widths]
                for k, run in archive["cases"].items()}
    controls["prior"] = [scale(layer, previous["periods"], w) for w in widths]
    modes = [0, 1, 2, 4, 8, 16]
    return dict(windows=controls, largest_trace=number(trace),
                comparison=[dict(degree=n, stiffness=sphere(n),
                                 compliance=number(1/sphere(n)) if n >= 2 else None) for n in modes],
                direct_uniform_load_visible=False, sphere_assumed_in_release=False,
                pressure_from_time_derived=False, scalar_radius_observed=False)
