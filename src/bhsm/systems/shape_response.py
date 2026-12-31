"""Compare the mass derivative, spatial feedback and independent internal shape requirements."""
from math import exp

from . import deformation, shape_border, shape_field, shape_geometry, shape_history
from . import shape_stretch, shape_trace
from .gap_metric import require


def forward(previous):
    """Use only the earlier calculated state and fixed parameters in the response test."""
    saved = previous["berger_hopf"]["results"]
    family = previous["baseline"]["results"]["family"]
    shape = float(family["shape"])
    fine = previous["deformation"]["results"]["scan"][-1]
    run, sol, third = deformation.resume(previous, fine)
    require(float(format(shape, ".13g")) == saved["internal"]["shape"] and abs(run.bg.mu-saved["internal"]["mass"]) < 1.e-16,
            "use the attached internal mass at the original geometry")
    trace = shape_trace.audit(run, sol, third, shape)
    disk = shape_border.border(run)
    field = shape_field.audit(run, sol, third, family, disk["disk"])
    stretch = shape_stretch.audit(run, sol, fine, saved)
    require(trace["dlog_shape_H0"] < 0. < trace["dlog_shape_H2"], "uniform force sign")
    return dict(geometry=shape_geometry.audit(), trace=trace, stability=disk, scalar=field, stretch=stretch,
                assumptions=["same retained charged pair and optical state", "no added shape evolution",
                             "existing scalar normalization with a single radial exchange",
                             "finite constrained pencil, specified feedback coordinates",
                             "comparison to local length ratios through quadratic order only"],
                promotes_shared_shape=False, stable_excitation_derived=False, physical_prediction=False)


def audit(previous):
    """Perform historical comparisons only after all the forward calculations."""
    result = forward(previous)
    family = previous["baseline"]["results"]["family"]
    history = shape_history.audit(previous["operation_muon_family_pauli_20261215"], family["shape"])
    peak = float(history["fixed_width"]["two_sided"]["minimum_peak_abs_log_shape"][0])
    alternative = float(history["fixed_volume"]["minimum_peak_abs_log_shape"][0])
    ceiling = result["stretch"]["samples"][-1]["max_absolute_log_ratio"]
    require(ceiling < min(peak, alternative), "comparison against a direct spatial identification")
    result.update(history=history, comparison=dict(
        amplitude=.010, two_sided_log_scale_gap=peak/ceiling, fixed_volume_log_scale_gap=alternative/ceiling,
        two_sided_endpoint_ratios=[exp(-peak), exp(peak)], local_copy_sufficient_in_truncation=False,
        physical_history_selected=False, inputs_to_forward=False))
    return result
