"""Response record at the archived projected energy, and with the shift constraint."""
import numpy as np

from . import axial_drive as ad, axial_shift as sh, axial_bounds as bounds
from . import return_contact as rc
from .gap_metric import require


def readings(model, states):
    """Energies divided by the disturbance energy, and field components in frame units."""
    n, m, size = ad.indices(model)
    h = (states[:, 6*n:size].reshape(-1, m, len(model.axes))@model.axes.reshape(len(model.axes), -1))
    hz = (model.F@h).reshape(len(states), -1, 3, 3)[:, :, 2]
    u, v, ux, _ = model.fields[0]
    speed = states[:, size+2:size+3*n:3]@model.E.T
    orthogonal = speed+np.einsum('txi,xi->tx', hz, v)
    target = np.sin(model.c.x)*np.cos(model.c.x)**32*u[:, 0]
    measure = model.c.weight
    target /= np.sqrt(measure@(target*target))
    along = orthogonal@(measure*target)
    # z component in the symmetric orthonormal frame, with common positive scales removed.
    position = states[:, 2:3*n:3]
    curl = (position@model.E.T+np.einsum('txi,xi->tx', hz, u))*2/(ad.Z*np.cos(model.c.x))
    slope = (position@model.Ex.T-np.einsum('txi,xi->tx', hz, ux))/ad.Z
    kine = orthogonal**2@measure
    frame = kine+(curl**2+slope**2)@measure
    result = {k: np.sum((states@mat.T)**2, axis=1) for k, mat in ad.forms(model).items()}
    result.update(frame_signal=frame, electric_signal=kine, odd_overlap=along)
    result["H"] = np.sum(states*(states@model.H), axis=1)
    result["K"] = np.sum(states*(states@model.K), axis=1)
    result["interaction"] = result["H"]-sum(result[k] for k in ("common", "neutral", "geometry"))
    return result


def records(model, steps=512):
    times, states = ad.propagate(model, steps)
    histories = {}
    for name, series in states.items():
        initial = series[0]@model.K@series[0]
        z = readings(model, series/np.sqrt(initial))
        require(np.max(abs(z["K"]-1)) < 1.e-10 and abs(z["H"][0]-1) < 1.e-10,
                "rotating work identity")
        histories[name] = z
    return times/(np.pi*ad.Z), histories


def compact(times, history):
    def rounded(x):
        return float("%.7g" % x)

    result = {}
    for key, z in history.items():
        peaks = {name: rounded(np.max(abs(values))) for name, values in z.items()}
        result[key] = dict(peak_absolute=peaks,
                           geometry_at_peak=round(float(times[np.argmax(z["geometry"])]), 9),
                           final={k: rounded(v[-1]) for k, v in z.items()},
                           traces={k: v[::4].round(11).tolist() for k, v in z.items()
                                   if k in ("geometry", "common_axial", "electric_signal", "odd_overlap")
                                   and key in ("tilt", "planar", "axial")})
    return result


def inputs(parent, mixed, path, coupled, count=32):
    r = np.exp(float(path["log_radius"][1]))
    c = rc.coefficients(float(mixed["results"]["induction"]["mR"]), r,
                        float(coupled["results"]["local"]["v0"]), count)
    # The earlier record stores projections, not the canonical vectors.
    pose, omega = rc.steady(c)
    old = parent["results"]["contact"]
    require(abs(omega-old["angular_frequency"]) < 1.e-9 and
            abs(rc.budget(c, pose)[0].sum()-sum(old["energies"])) < 1.e-8, "same preparation")
    return c, r, pose, omega


def equilibria(parent, mixed, path, coupled, count=32):
    c, r, pose, omega = inputs(parent, mixed, path, coupled, count)
    op = sh.constraint(c, r)
    adjusted, rate, velocity = sh.settle(c, op, pose, omega)
    increase = (sh.extra(c, op, adjusted)+rc.budget(c, adjusted)[0].sum()
                -rc.budget(c, pose)[0].sum())
    return c, r, pose, omega, op, adjusted, rate, velocity, increase


def response(c, r, pose, omega, op, velocity, budget, parent):
    def create(n, m):
        model = ad.assemble(c, pose, omega, r, n, m)
        return model if op is None else sh.complete(model, op, velocity)

    main, comparison = create(16, 12), create(24, 18)
    times, history = records(main)
    _, other = records(comparison)
    error = max(np.max(abs(z-other[key][label])) for key, row in history.items()
                for label, z in row.items())
    require(error < 8.e-6, "resolution of response")
    limits = bounds.comparison(main, budget)
    finer = bounds.comparison(comparison, budget)
    require(.049 < max(history["tilt"]["common_axial"]) < .054 and
            max(history["diagonal"]["common_axial"]) < 1.e-17 and
            1.e-13 < max(history["difference"]["common_axial"]) < 2.e-11 and
            .084 < max(history["axial"]["geometry"]) < .093, "source controls")
    result = dict(launches=compact(times, history), limits=limits,
                  finer_limits=finer, absolute_error_across_grids=float("%.4g" % error))
    if op is None:
        result["inverse"] = bounds.targets(main, parent=parent, budget=budget)
    return result


def audit(parent, mixed, path, coupled):
    old = parent["results"]["contact"]
    smaller, larger = sorted(row["impulse_energy"] for row in old["pulses"].values())
    items = parent, mixed, path, coupled
    c, r, pose, omega, op, adjusted, rate, velocity, increase = equilibria(*items)
    fine = equilibria(*items, count=40)
    floor = sh.launch_floor(c, r, pose)
    require(floor[3] > 2.48*larger and increase > 2.54*larger and
            abs(fine[-1]-increase) < 1.e-11, "preparation cost")
    loaded = dict(shift_at_saved_state=round(sh.extra(c, op, pose), 12),
                  test_moment_gradient_variance_and_bound=floor.round(12).tolist(),
                  frequency=round(rate, 11), price_after_adjustment=round(increase, 12),
                  recheck_at_40=round(fine[-1], 12), ratio_to_larger_pulse=round(increase/larger, 7),
                  background_with_shift=round(sum(old["energies"])+increase, 11),
                  stationary_residual_below=1.e-8, regular_shift_at_tips=False)
    return dict(shift=loaded, time_in_round_trips=np.linspace(0., 2., 129).tolist(),
                projected=response(c, r, pose, omega, None, None, smaller, parent),
                adjusted=response(c, r, adjusted, rate, op, velocity, smaller, parent),
                energy_rH=round(sum(old["energies"]), 12), budget_rH=[smaller, larger],
                free_axial_field_required_at_fixed_transverse=round(old["pressure_gap"]/4, 10),
                approximations=["even projected state and frozen scalar/material background",
                                "odd linear response of five tensor and six gauge components",
                                "weighted metric comparison with or without angular shift completion",
                                "other metric constraints and second-order background evolution omitted"],
                physical_prediction=False, restoration_established=False)
