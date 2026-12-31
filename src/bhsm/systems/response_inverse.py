"""Recover a local charged exchange from simultaneous spatial pulse and current slopes."""
import numpy as np

from . import response_flight as f
from .gap_metric import require


def slope(response, state, exchange, current):
    """Exact polynomial polarization of the current rate at fixed other canonical data."""
    c, _ = f.column(response, state)
    dc = -1j*exchange@c
    offset = np.zeros_like(state)
    offset[:2*len(c)] = np.r_[dc.real, dc.imag]

    def rate(h):
        a, b = f.column(response, state+h*offset)
        return 4*np.vdot(a, current@b).real

    # The angular constraint and Gauss solve contribute up to degree four.
    step = .125
    return (8*(rate(step)-rate(-step))-rate(2*step)+rate(-2*step))/(12*step)


def sensitivity(c, exchanges, current):
    """Coefficient of the visible signed scalar profile in each initial current slope."""
    op = np.asarray(exchanges)
    require(np.max(abs(current@op+op@current)) < 1.e-10, "opposite magnetic signs")
    z = op@c
    return 8*(z.conj()@current@z.T).real


def reconstruct(matrix, rhs):
    """Solve only the independent matrix columns, with no comparison masses."""
    s = np.linalg.svd(matrix, compute_uv=False)
    require(s[-1] > 1.e-12*s[0], "unresolved spatial probe")
    estimate = np.linalg.lstsq(matrix, rhs, rcond=None)[0]
    return dict(coefficients=estimate.tolist(), least_singular=s[-1], condition=s[0]/s[-1],
                max_residual=max(abs(matrix@estimate-rhs)))


def audit(electron, family, cuts, responses):
    """Compare 13 instantaneous readings with two actually pulsed modes on the moving cuts."""
    xs = {k: cuts[k]["model"]["mu"] for k in ("e", "mu", "tau")}
    m0 = f.model(electron, 0.)
    a = m0.layer.r.a
    op = np.array([f.vertex(a, k) for k in range(0, 26, 2)])
    current = f.modes(m0.layer)[-1]
    rows, blocks, right, reduced, rates, single = {}, [], [], [], [], []
    for k, t in zip(xs, [float(family["e_tau"]), float(family["mu_tau"]), 1.], strict=True):
        response = f.model(electron, xs[k])
        rows[k] = []
        for j, z in enumerate(cuts[k]["anchors"]):
            state = np.asarray(z)
            c, _ = f.column(response, state)
            design = sensitivity(c, op, current)
            require(abs(design[0, 0]+8*np.vdot(c, current@c).real) < 1.e-11, "uniform coefficient")
            base, value = [np.array([slope(r, state, o, current) for o in op])
                           for r in (m0, response)]
            diff = value-base
            require(np.max(abs(diff-xs[k]*design[:, 0])) < 1.e-10, "mass separation")
            blocks.append(np.hstack((design, t*design)))
            right.append(diff)
            single.append(np.linalg.cond(design))
            row = dict(turn=1156+j, single_condition=single[-1], angular_and_spatial=base.tolist(),
                       full_slopes=value.tolist(), naive_uniform=value[0]/design[0, 0])
            if j < 2:
                pulse = responses[k]["launches"][j]
                observed = np.array([pulse[key]["initial_slope"][2] for key in f.INPUTS[:2]])
                require(max(abs(observed-value[:2])) < 1.e-8, "direct impulse vs polynomial")
                local = reconstruct(design[:2, :2], observed-base[:2])
                reduced.append(np.hstack((design[:2, :2], t*design[:2, :2])))
                rates.append(observed-base[:2])
                row.update(two_modes=local, pulse_difference=max(abs(observed-value[:2])))
            rows[k].append(row)
    all_modes = reconstruct(np.vstack(blocks), np.concatenate(right))
    two = reconstruct(np.vstack(reduced), np.concatenate(rates))
    for n, result in ((13, all_modes), (2, two)):
        expected = np.zeros(2*n)
        expected[n] = xs["tau"]
        err = max(abs(expected-result["coefficients"]))
        require(err < 1.e-7, "known optical input recovered")
        result.update(max_input_error=err)
    return dict(status="instantaneous local optical exchange, finite test space",
                assumptions=["known canonical states and all row-diagonal response equations",
                             "one common pair of scalar profiles across preparations and cuts",
                             "local Hermitian interactions, no retarded mass operator in the readout"],
                rows=rows, profile_order="all auxiliary followed by all normalized intrinsic",
                single_condition_range=[min(single), max(single)], all_modes=all_modes,
                pulse_modes=two, physical_poles_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
