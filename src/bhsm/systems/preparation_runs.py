"""Build and cross-check the formation trials without a supplied opposing current."""
import numpy as np

from .gap_metric import require
from .preparation_design import Layer
from .preparation_history import errors, history
from .preparation_joint import joint
from .preparation_stress import controls
from .preparation_waves import Waves
from .recirc_loop import T, model


def rounded(row):
    return {key: round(float(value), 10)+0. for key, value in row.items()}


def diagnostics(layer):
    state, left, right, v = layer.initial("steady")
    report = layer.report(state)
    a, _ = layer.steady_fields(layer.sources(state)[2])
    report.update(layer_momentum=layer.mass*v[0]*layer.loop.scale,
                  speed=(v+layer.skin.c@a)[0]/layer.loop.scale)
    return dict(steady=rounded(report), angular=rounded(layer.design()[1]),
                shape=rounded({"optimum": controls(layer)["best_curvature"]}),
                combined=rounded(joint(layer, Waves(layer))[3]))


def trial(layer, case, cycles, fine=False, strains=True):
    cells = 384 if fine else 192
    d = history(layer, case, cycles, cells, 5.e-11 if fine else 3.e-10, strains)
    err = errors(layer, d)
    require(max(err.values()) < 1.e-7 and err["angular"] < 1.e-9, "work and inventory")
    total = d["total"][0]
    loss = d["cut"]+d["shear"]
    margin = total-layer.budget(layer.initial("steady"))
    require(min(np.diff(loss)) > -1.e-10 and min(d["sky"]) >= 0, "nonnegative ray account")
    if case != "push":
        require(abs(total-layer.budget(layer.initial("neutral"))) < 1.e-10, "same release cost")
        require(0 < margin < loss[cells], "formation margin")
    floor = np.trapezoid(d["floor"][:cells+1], dx=T/cells)
    require(0 <= floor < loss[cells], "fixed-history floor")
    stats = rounded(dict(initial_share=d["share"][0], low_share=min(d["share"]),
                         peak_share=max(d["share"]), end_share=d["share"][-1],
                         peak_contrast=max(d["contrast"]), first_share=d["share"][cells],
                         margin=margin, first_loss=loss[cells], first_shear=d["shear"][cells],
                         first_angular_floor=floor, first_angular_work=d["angular_work"][cells],
                         first_pressure_work=d["pressure_work"][cells], peak_strain=max(d["strain"]),
                         peak_relative_flex=max(d["flex"]), low_signal=min(d["signal"]),
                         high_signal=max(d["signal"]), minimum_current=min(d["current"])))
    stats.update(cycles=cycles, intervals=cells, inertia=layer.mass,
                 strains=strains, degree=layer.degree, radial_order=layer.r.a.order)
    if cycles > 1:
        trace = {k: np.round(v[::cells//64], 9).tolist() for k, v in
                 dict(turns=d["turns"], share=d["share"], current=d["current"],
                      signal=d["signal"], loss=loss, strain=d["strain"]).items()}
        stats["trace"] = trace
    return d, stats


def audit(electron, flux, gamma):
    coarse = model(flux, gamma, degree=7)
    layer = Layer(electron, coarse, order=10)
    refined = Layer(electron, model(flux, gamma, degree=9), order=12)
    runs = {}
    for name in ("neutral", "joint"):
        c, _ = trial(layer, name, 2)
        f, runs[name] = trial(refined, name, 2, fine=True)
        for key, band in [("share", 1.e-6), ("contrast", .0001), ("signal", 3.e-8),
                          ("current", .002), ("cut", 1.e-6), ("shear", 1.e-9)]:
            require(max(abs(f[key][::2]-c[key])) < band, "resolution "+key)
    for name in ("shape", "angular", "push"):
        _, runs[name] = trial(layer, name, 8 if name == "push" else 2)
    _, runs["no_strain"] = trial(layer, "neutral", 1, strains=False)
    for label, mass in [("light", 1/192), ("equal", 1/6)]:
        _, runs[label] = trial(Layer(electron, coarse, 10, mass), "neutral", 1)
    require(runs["push"]["low_share"] > .999 and runs["push"]["low_signal"] > 0,
            "prepared circulation trial")
    design = diagnostics(refined)
    require(design["angular"]["optimum"] < 0 < design["shape"]["optimum"]
            < design["combined"]["best"], "direction of initial steering")
    return dict(runs=runs, design=design, reflection_fraction=.25, support_inertia=1/48,
                support_rest_cost_over_sky=.25, normalized_inventory=[-5, 5],
                angular_residual_below=1.e-9, budget_work_and_norm_residual_below=1.e-7,
                share_refinement_below=1.e-6, signal_refinement_below=3.e-8,
                early_curvature_selects_launch=False, physical_capture_derived=False)
