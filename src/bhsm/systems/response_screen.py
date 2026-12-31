"""Readout bounds for the two new returns, with one clock and frozen comparison data."""
import numpy as np

from .gap_metric import require
from .recirc_loop import T


def audit(trials, records, op):
    """Allow independent positive time averages, including distinct windows for each family."""
    energies, coefficients, means = {}, {}, {}
    for key in ("e", "mu", "tau"):
        item = records[key]
        row = item["background"]
        x = trials[key]["model"]["mu"]
        for j, launch in enumerate(item["launches"]):
            current = row["occupied"]["at_returns"][j][2]
            slope = launch["uniform"]["initial_slope"][2]
            require(abs(-slope/(4*current)-x-row["rotation_bias_at_returns"][j]) < 1.e-9,
                    "angular identity in the uniform mass probe")
        initial = row["excess"]["at_returns"][0][-1]
        # Live energy decreases by the accumulated mixing on each separate parent.
        energies[key] = [initial-row["occupied"]["at_returns"][-1][-2]-1.e-7,
                         initial+row["empty"]["at_returns"][-1][-2]+1.e-7]
        coefficients[key] = [x+b for b in row["rotation_bias_range"]]
        means[key] = (np.array(row["excess"]["integral"])/(2*T)).tolist()
        require(0 < energies[key][0] <= means[key][-1] <= energies[key][1]
                and 0 < coefficients[key][0] <= coefficients[key][1], "positive signal")
    ref = op["post_comparison"]
    require(not ref["inputs_to_projection"], "held out")
    targets = {k: float(ref[k+"_tau"]) for k in ("e", "mu")}
    targets["mu_e"] = targets["mu"]/targets["e"]

    def compare(bounds):
        results = {}
        for name, i, j in (("e", "e", "tau"), ("mu", "mu", "tau"), ("mu_e", "mu", "e")):
            lo, hi = bounds[i][0]/bounds[j][1], bounds[i][1]/bounds[j][0]
            q = targets[name]
            results[name] = dict(minimum=lo, maximum=hi, reference=q,
                                 relative_error_floor=max(0., lo/q-1, 1-hi/q))
        return results

    return dict(status="conditional finite clock and positive averaging checks",
                assumptions=["separately matched empty parent at 1156, unforced through 1158",
                             "mixing nonnegative on each solution, numerical budget allowance 1e-7",
                             "angular bias extrema on the 769 retained times only",
                             "common multiplicative calibration without a free additive energy"],
                excess_means=means, live_bounds=energies, live_ratios=compare(energies),
                apparent_coefficient_ranges=coefficients, apparent_ratios=compare(coefficients),
                empirical_reference="Operation Muon archived ratios, post-comparison",
                physical_prediction=False, physical_masses_derived=False, relative_error=None)
