"""Eliminate stationary lapse and shift from the local AE2 action through S4.

Only audit() needs the full action checkout and JAX. The algebra works on a
pair of real test directions, with no assumption of positive curvature.
"""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np

from .gap_metric import require

ARCHIVE = "artifacts/flagship_integration/BHSM_N12_GATE7_AUGMENTED_FIXED_DESCRIPTOR_NEWTON_ENDPOINT_CANDIDATE.npz"
SHA256 = "3e52e013b473938b6959d5d63054fcc4d5057a13a71d10e2874adb9a53e85b4e"
CHECK_NODES = (0, 185, 370)


@dataclass(frozen=True)
class StationaryPair:
    """The last variables in the ambient action are stationary auxiliaries."""

    lift: np.ndarray
    block: np.ndarray
    second: np.ndarray
    eigenvalues: np.ndarray

    @classmethod
    def build(cls, gradient, hessian, pair):
        """Lift two test directions by differentiating the auxiliary equation."""
        g, h, axes = (np.asarray(x, dtype=float) for x in (gradient, hessian, pair))
        require(axes.ndim == 2 and axes.shape[1] == 2 and g.ndim == 1,
                "expected two columns and a gradient vector")
        n = len(axes)
        require(0 < n < len(g) and h.shape == (len(g), len(g)), "wrong action dimensions")
        require(all(np.isfinite(x).all() for x in (g, h, axes)), "nonfinite action input")
        require(np.linalg.norm(g[n:]) < 1e-10, "auxiliary equation is not stationary")
        require(np.allclose(h, h.T, rtol=1e-10, atol=1e-10), "nonsymmetric Hessian")
        block = h[n:, n:]
        eigen = np.linalg.eigvalsh(block)
        require(np.min(abs(eigen)) > 1e-10*np.max(abs(eigen)), "singular auxiliary block")
        response = -np.linalg.solve(block, h[n:, :n] @ axes)
        lift = np.vstack((axes, response))
        require(np.linalg.norm(h[n:] @ lift) < 1e-9, "stationary tangent failed")
        return cls(lift, block, lift.T @ h @ lift, eigen)

    def vertices(self, third_covector, fourth):
        """Return S3, direct S4 and signed S4 correction in ascending second-axis count."""
        a, b = self.lift.T
        g = np.array([third_covector(a, a), third_covector(a, b), third_covector(b, b)])
        require(g.shape == (3, len(a)) and np.isfinite(g).all(), "bad cubic covectors")
        projected = g @ self.lift
        require(np.allclose(projected[:2, 1], projected[1:, 0], rtol=1e-9, atol=1e-8),
                "nonsymmetric cubic")
        cubic = np.r_[projected[:, 0], projected[2, 1]]
        direct = np.array([float(fourth(*([a]*(4-j)+[b]*j))) for j in range(5)])
        m = g[:, -len(self.block):]
        exchange = -m @ np.linalg.solve(self.block, m.T)
        correction = np.array([3*exchange[0, 0], 3*exchange[0, 1],
                               exchange[0, 2]+2*exchange[1, 1],
                               3*exchange[1, 2], 3*exchange[2, 2]])
        require(np.isfinite(direct+correction).all(), "nonfinite fourth derivative")
        return cubic, direct, correction


@lru_cache(maxsize=1)
def _backend():
    """Compile derivatives once, never cache a state or a result."""
    import jax
    from bhsm.interface.aether_jax_full_local_action import (
        action_value, numpy_value_gradient_hessian,
    )

    def differentiate(function):
        def derivative(x, *directions):
            return jax.jvp(lambda y: function(y, *directions[:-1]), (x,), (directions[-1],))[1]
        return derivative

    second = differentiate(differentiate(action_value))
    return (numpy_value_gradient_hessian, jax.jit(jax.grad(second)),
            jax.jit(differentiate(differentiate(second))))


def _check_jet(state, value, gradient, hessian):
    """Cross-check the original two-jet via the independent analytic expression."""
    from bhsm.interface.aether_n3_exact_full_local_action_jet_v17_60 import (
        exact_full_action_jet_at_state,
    )
    jet = exact_full_action_jet_at_state(12, state[:37], state[37:74], state[74:], points=96)
    for x, reference in ((value, jet.value), (gradient, jet.gradient), (hessian, jet.hessian)):
        require(np.linalg.norm(x-reference) < 2e-12 * max(1., np.linalg.norm(reference)),
                "two-jet mismatch against analytic action")


def _check_resolved(state, axes, pair, cubic, quartic, jet):
    """Differentiate the reduced Hessian after independent auxiliary Newton solves."""
    def solve(y):
        for _ in range(3):
            _, g, h = jet(y)
            y[74:] -= np.linalg.solve(h[74:, 74:], g[74:])
        _, g, h = jet(y)
        return StationaryPair.build(g, h, axes).second

    step = 1.e-5
    upper = np.triu_indices(2)
    for j, direction in enumerate(pair.lift.T):
        left, right = solve(state-step*direction), solve(state+step*direction)
        d1 = ((right-left)/(2*step))[upper]
        d2 = ((left-2*pair.second+right)/step**2)[upper]
        require(np.allclose(d1, cubic[j:j+3], rtol=1.e-5, atol=0.), "cubic replay")
        require(np.allclose(d2, quartic[2*j:2*j+3], rtol=3.e-4, atol=0.), "quartic replay")


def _rounded(values):
    return [float(format(x, ".7g")) for x in values]


def audit(root: Path) -> dict:
    """Compute numerical local derivatives at every saved node, without propagating."""
    path = root / ARCHIVE
    require(sha256(path.read_bytes()).hexdigest() == SHA256, "saved local states changed")
    with np.load(path, allow_pickle=False) as data:
        states = data["projected_states"]
    require(states.shape == (371, 98) and np.isfinite(states).all(), "wrong state array")
    axes = np.eye(74)[:, [0, 37]]
    jet, third, fourth = _backend()
    samples, values = {}, []
    for i, state in enumerate(states):
        value, gradient, hessian = jet(state)
        pair = StationaryPair.build(gradient, hessian, axes)
        ev = pair.eigenvalues
        require(np.count_nonzero(ev < 0) == 10 and max(abs(ev)) < 6300*min(abs(ev)),
                "unexpected auxiliary inertia or conditioning")
        cubic, direct, correction = pair.vertices(
            lambda a, b: third(state, a, b), lambda *dirs: fourth(state, *dirs))
        reduced = direct+correction
        values.append((direct, correction, reduced))
        if i in CHECK_NODES:
            _check_jet(state, value, gradient, hessian)
            _check_resolved(state, axes, pair, cubic, reduced, jet)
            samples[str(i)] = {
                "S2": _rounded(pair.second[np.triu_indices(2)]), "S3": _rounded(cubic),
                "S4_lifted": _rounded(direct), "S4_correction": _rounded(correction),
                "S4": _rounded(reduced),
            }
    lifted, correction, reduced = np.asarray(values).transpose(1, 0, 2)
    require(np.all(lifted[:, 4] < 0) and np.all(reduced[:, 4] > 0)
            and np.all(reduced[:, 0] < 0), "fourth derivative sign test")
    changes = np.flatnonzero(reduced[:-1, 1]*reduced[1:, 1] < 0)
    require(len(changes) > 0, "missing mixed sign change")
    return {
        "archive": ARCHIVE, "sha256": SHA256,
        "scope": "conditional AE2 local derivatives at 371 stored states, numerical only",
        "axes": ["log_common_scale", "common_scale_coordinate_velocity"],
        "order": "derivatives with increasing number of velocity slots, no factorials",
        "node_count": len(states), "auxiliary_dimension": 24,
        "auxiliary_negative_eigenvalues": 10, "condition_number_below": 6300,
        "auxiliary_gradient_norm_below": 1.e-10,
        "analytic_and_resolved_nodes": samples,
        "resolved_relative_tolerance": {"S3": 1.e-5, "S4": 3.e-4},
        "sampled_extrema": {
            name: {"minimum": _rounded(x.min(axis=0)), "maximum": _rounded(x.max(axis=0))}
            for name, x in (("S4_lifted", lifted), ("S4_correction", correction), ("S4", reduced))
        },
        "q_q_q_v_opposite_sign_neighbors": [[int(i), int(i+1)] for i in changes],
        "velocity_fourth_sign_reversed_at_each_node": True,
        "history_and_seam_assembled": False, "physical_prediction": False,
        "applicable_to_weak_couplings_without_attachment": False,
    }
