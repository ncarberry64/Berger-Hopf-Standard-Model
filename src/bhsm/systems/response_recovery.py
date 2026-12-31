"""Test simultaneous recovery of two scalar sources, current, pressure and magnetic field."""
import numpy as np

from . import response_flight as flight
from .gap_metric import require


def recovery(launches):
    """Two scalar profiles at the later cut, then also allow the current generator."""
    first, second = launches
    y = np.array(first["magnetic"]["at_returns"][-1])
    matrix = np.array([second[name]["at_returns"][1] for name in flight.INPUTS]).T
    change = np.array([second[name]["change_on_halving"] for name in flight.INPUTS]).T
    delta = np.array(first["magnetic"]["change_on_halving"])
    comparisons = []
    for n in (2, 3):
        cut = matrix[:n, :n]
        u = np.linalg.solve(cut, -y[:n])
        remainder = y+matrix[:, :n]@u
        dual = np.linalg.solve(cut.T, matrix[n, :n])
        # Bound the readout change for perturbations of the size of the step check.
        inv = np.linalg.norm(np.linalg.inv(cut), np.inf)
        e = np.linalg.norm(change[:n, :n], np.inf)
        require(inv*e < .01, "resolved control submatrix")
        du = inv*(max(delta[:n])+e*max(abs(u)))/(1-inv*e)
        margin = delta[n]+change[n, :n]@abs(u)+(abs(matrix[n, :n])+change[n, :n]).sum()*du
        require(abs(remainder[n]) > 10*margin and max(abs(remainder[:n])) < 1.e-11,
                "remaining response survives step check")
        comparisons.append(dict(correction=u.tolist(), downstream=remainder.tolist(),
                                condition=np.linalg.cond(cut), dual=dual.tolist(),
                                residual_step_allowance=margin,
                                fraction_left=remainder[n]/y[n],
                                least_max_error=abs(remainder[n])/(1+abs(dual).sum())))
    return dict(scalar_only=comparisons[0], with_magnetic=comparisons[1])


def composed(electron, start, case):
    """Check the causal superposition with two actual impulses and disturbed incoming rays."""
    response = flight.model(electron, start["model"]["mu"])
    obs = flight.modes(response.layer)
    u = case["with_magnetic"]["correction"]
    later = u[0]*obs[0]+u[1]*obs[1]-u[2]*obs[2]
    step = flight.STEP/2
    endpoints = []
    for angle in (step, -step):
        cut = {}
        initial = flight.kick(start, -obs[2], angle)
        flight.propagate(response, initial, 1, obs, save=cut)
        follow = flight.kick(cut, later, angle)
        rows, _ = flight.propagate(response, follow, 1, obs)
        endpoints.append(rows[-1])
    change = (endpoints[0]-endpoints[1])/(2*step)
    err = abs(change-np.asarray(case["with_magnetic"]["downstream"]))
    require(max(err) < 5.e-5 and err[3] < 1.e-9, "direct double impulse")
    return dict(step=step, measured=change.tolist(), error=err.tolist())


def common(family, records):
    """Independent preparations under a hypothetical identical late scalar disturbance."""
    e, m = (float(family[k]) for k in ("e_tau", "mu_tau"))
    w = (m-e)/(1-e)
    require(0 < e < m < 1, "same vertex order")
    order = ("e", "mu", "tau")
    y = np.array([records[k]["recovery"]["scalar_only"]["correction"] for k in order])
    # Two effective impulses are fixed by each preparation's two scalar readings.
    predicted = (1-w)*y[0]+w*y[-1]
    gap = y[1]-predicted
    mu = records["mu"]["launches"][1]
    late = np.array([mu[k]["at_returns"][1] for k in flight.INPUTS[:2]]).T
    mu_row = records["mu"]["recovery"]["scalar_only"]
    held_out = np.array(mu_row["downstream"])-late@gap
    require(max(abs(gap)) > .04 and max(abs(held_out[:2])) > .005, "common pulse exclusion")
    return dict(status="conditional common late correction, two spatial modes",
                assumptions=["same physical impulse areas across all preparations at 1157",
                             "only degree zero and two, common auxiliary and intrinsic inputs",
                             "restore both scalar readings to first order at 1158 after a magnetic impulse"],
                interpolation_weight=w, muon_effective_from_endpoints=predicted.tolist(),
                muon_difference=gap.tolist(), minimum_max_area_error=max(abs(gap))/2,
                held_out_muon=held_out.tolist(), physical_prediction=False, empirical_reference=None,
                relative_error=None)
