"""Normalized charged-pole contrasts and conditional local Pauli sensitivities."""

from dataclasses import dataclass
from fractions import Fraction as Q

import numpy as np

from bhsm.interface.charged_lepton_pole_observable import (
    ChargedLeptonPoleInput, FAMILY_ROLES, charged_lepton_pole_observable,
)


@dataclass(frozen=True)
class PoleProbe:
    """One simple branch, with total derivatives along its moving pole."""

    record: ChargedLeptonPoleInput
    state: str
    clock: str
    scheme: str
    variation: str
    scale_multiplier: str
    symbol: np.ndarray
    kinetic: np.ndarray
    fixed_symbol_change: np.ndarray
    kinetic_change: np.ndarray
    charge: np.ndarray
    charge_change: np.ndarray
    transverse: np.ndarray
    transverse_change: np.ndarray


def _project(probe, tolerance):
    """Return log mass and charge-divided soft coefficient variations."""
    pole = probe.record.pole
    r, l = pole.right_mode, pole.left_mode
    matrices = [np.asarray(getattr(probe, name), dtype=complex) for name in (
        "symbol", "kinetic", "fixed_symbol_change", "kinetic_change",
        "charge", "charge_change", "transverse", "transverse_change")]
    if any(m.shape != (len(r), len(r)) or not np.all(np.isfinite(m)) for m in matrices):
        raise ValueError("invalid kernel dimensions or entries")
    d, k, dx, dk, charge, dc, transverse, dt = matrices
    if np.linalg.matrix_rank(d, tol=tolerance) != len(r)-1:
        raise ValueError("need a single reduced null direction")
    if max(np.linalg.norm(d @ r), np.linalg.norm(l.conj() @ d)) > tolerance:
        raise ValueError("supplied legs do not annihilate the symbol")
    norm = np.vdot(l, k @ r)
    if abs(norm) <= tolerance or not np.isclose(
            norm, pole.descriptor_derivative_normalization, rtol=tolerance, atol=0):
        raise ValueError("inconsistent kinetic normalization")
    residue = np.outer(r, l.conj())/norm
    if not np.allclose(residue, pole.residue, atol=0, rtol=tolerance):
        raise ValueError("inconsistent pole residue")

    def contract(matrix):
        return np.trace(residue @ matrix)

    dz = -contract(dx)
    motion = dx + dz*k
    # Only two reduced solves are needed. Null-vector additions drop out
    # against any centered matrix. Use the same rank threshold throughout.
    u, s, vh = np.linalg.svd(d)
    inverse = (vh[:-1].conj().T / s[:-1]) @ u[:, :-1].conj().T
    right = inverse @ motion @ r
    left = l.conj() @ motion @ inverse

    def centered(a, da):
        return contract(da) - (left @ a @ r + np.vdot(l, a @ right))/norm

    c = contract(charge)
    if abs(c-1) > tolerance or abs(centered(charge-k, dc-dk)) > tolerance:
        raise ValueError("charge or its moving Ward normalization failed")
    ratio = contract(transverse)/c
    change = centered(transverse-ratio*charge, dt-ratio*dc)/c
    h = dz.real/(2*pole.pole_mass**2)
    soft = 2*pole.pole_mass*(change+h*ratio)
    if not np.all(np.isfinite([dz, h, ratio, soft])):
        raise ArithmeticError("nonfinite response")
    return float(h), float(soft.real)


def project(probes, *, covariance, tolerance=1e-10):
    """Conditional contraction after the existing consumer's admission checks."""
    probes = tuple(probes)
    records = [p.record for p in probes]
    charged_lepton_pole_observable(records, covariance=covariance,
                                   covariance_coordinates="log_mass", tolerance=tolerance)
    owners = {(p.state, p.clock, p.scheme, p.variation, p.scale_multiplier) for p in probes}
    if len(owners) != 1 or not all(isinstance(s, str) and s.strip() for s in next(iter(owners))):
        raise ValueError("require one state, clock, scheme, variation and scale")
    if Q(probes[0].scale_multiplier) <= 0:
        raise ValueError("require a common positive scale")
    by_role = {p.record.family_role: _project(p, tolerance) for p in probes}
    mass, soft = zip(*(by_role[name] for name in FAMILY_ROLES))
    return {"order": list(FAMILY_ROLES), "relative": [mass[1]-mass[2], mass[1]-mass[0]],
            "dispersive_soft_change": list(soft), "physical_prediction": False}


def _bubble(interval, n=96):
    """Integer lower/upper sums for the log-ratio derivative, see the note."""
    scale = 10**16
    sums = []
    for upper, ratio in enumerate(interval):
        a, b = ratio.numerator**2, ratio.denominator**2
        total = 0
        for i in range(n):
            z = i + upper
            for j in range(n//2):
                v = j + upper
                num = a*z*z*v*(n-v)
                den = num + b*n**3*(n-z)
                val = (num*scale + (den-1)*upper)//den
                total += val*(2*n-2*i-1)*(3*n*(2*j+1)-2*(3*j*j+3*j+1))
        sums.append(Q(2*total, 3*n**5*scale))
    return tuple(sums)


def audit(baseline):
    """No measurement rows, free clock choice or absolute mass unit enter."""
    family = baseline["family"]
    kernel = family["kernel"]
    order = ["tau", "mu", "e"]
    if kernel["inputs"]["order"] != order or kernel["physical_poles"] is not None:
        raise ValueError("expected ordered conditional charged response")
    bounds = [(Q(1), Q(1))] + [tuple(map(Q, family["tree_ratios"][name]))
                              for name in ("mu_tau", "e_tau")]
    if not (0 < bounds[2][0] <= bounds[2][1] < bounds[1][0] <= bounds[1][1] < 1):
        raise ValueError("unordered local ratios")
    weights = {(i, j): _bubble((a[0]/b[1], a[1]/b[0]))
               for i, a in enumerate(bounds) for j, b in enumerate(bounds) if i != j}
    if any(not (0 < lo <= hi <= Q(1, 3)) for lo, hi in weights.values()):
        raise ArithmeticError("inconclusive bubble enclosure")
    floor = min(w[0]+weights[j, i][0] for (i, j), w in weights.items())
    slope = 8*weights[1, 2][0]-weights[1, 0][1]
    if slope <= 0:
        raise ArithmeticError("unresolved invariant-preserving response")
    # Apply the muon covector to each archived finite-time direction.
    # Do not identify that input with an on-shell shift.
    covector = [-weights[1, 0][1], weights[1, 0][0]+weights[1, 2][0], -weights[1, 2][1]]
    upper = [-weights[1, 0][0], weights[1, 0][1]+weights[1, 2][1], -weights[1, 2][0]]
    directions = kernel["outputs"]
    diag = list(map(Q, directions["scalar_filter_rows"]["family_diagonal"]))
    if (diag != list(map(Q, kernel["inputs"]["Y"])) or not diag[0] > diag[1] > diag[2] > 0
            or list(map(Q, directions["two_mode_rows"]["family_diagonal"])) != [-x for x in diag]):
        raise ValueError("mismatched source directions")
    return {
        "status": "conditional", "order": order,
        "assumptions": "canonical on-shell local lepton bubble, fixed charge and tree ratios",
        "log_ratio_weight_bounds": {order[i]+"_over_"+order[j]: list(map(str, w))
                                    for (i, j), w in weights.items()},
        "relative_rank": 2, "oscillation_gain_lower": str(floor),
        "muon_C2_slope_lower_on_8_minus_1": str(slope),
        "muon_covector_on_scalar_filter_without_scale": [
            [str(d*a), str(d*b)] for d, a, b in zip(diag, covector, upper)],
        "two_mode_sign_relative_to_filter": -1,
        "independent_real_projections_with_unrestricted_soft_vertex": 5,
        "physical_poles": None, "physical_F2": None, "physical_prediction": False,
        "blocked": ["same-state poles, residues, clock and kinetic derivatives",
                    "complete normalized soft current, contacts and limiting error"],
    }
