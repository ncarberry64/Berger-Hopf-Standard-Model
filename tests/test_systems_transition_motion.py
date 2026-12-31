"""Independent checks on the reduced charged-current dynamics."""
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest

from bhsm.systems import transition_motion as motion


def _weak():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/weak.json"
    return json.loads(path.read_bytes())


@pytest.mark.parametrize("sign,k", [(1, -1), (-1, 2)])
def test_daughter_pair_scattering_on_the_created_spin_state(sign, k):
    """Integrate the four-index current operator first, then apply to the decay spinor."""
    identity = np.eye(2, dtype=complex)
    spatial = (np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1]))
    frames = [{1: identity, -1: r*u}
              for u in (identity, *(1j*s for s in spatial)) for r in (-1, 1)]

    def average(a, b, c, d):
        result = np.zeros((2,)*4, dtype=complex)
        for f in frames:
            for weight, matrix in zip((1, -1, -1, -1), (identity, *spatial)):
                left, right = (f[a].conj().T@matrix@f[b], f[c].conj().T@matrix@f[d])
                result += weight*np.einsum("ab,cd->abcd", left, right)/len(frames)
        return result

    # n is the spectator, i the incident parent, uv incoming charged daughter and anti.
    created = average(-1, sign, -sign, 1)
    assert np.any(created)
    for outgoing in (-1, 1):
        kernel = average(1, -sign, outgoing, 1)
        scattered = np.einsum("vujk,niuv->nijk", kernel, created)
        assert np.array_equal(scattered, k*created if outgoing == -sign else 0*created)


def _matrix(a, weights, names, sign):
    """Build the full Hermitian block independently from dimensionless spinors."""
    mass = [weights[key]*a/mp.sqrt(2) for key in names]
    energy = [mp.sqrt(m*m+mp.mpf("2.25")) for m in mass]
    left = [mp.sqrt((1-x*mp.mpf("1.5")/e)/2)
            for x, e in zip([sign]+[-sign]*(len(mass)-1), energy)]
    c = 1/(mp.pi*a)**2
    h = mp.matrix(len(mass))
    daughters = range(1, len(mass))
    for i, j in product(daughters, repeat=2):
        h[i, j] = (-1 if sign == 1 else 2)*c*left[i]*left[j]
    for i in daughters:
        h[i, i] += energy[i]+3-energy[0]
        h[0, i] = h[i, 0] = mp.sqrt(8 if sign == 1 else 2)*c*left[0]*left[i]
    return h


@pytest.mark.parametrize("sign", [1, -1])
@pytest.mark.parametrize("key", ["mu_e", "tau_e", "tau_mu"])
def test_exact_center_evolution_and_wings(key, sign):
    weak = _weak()
    x = weak["results"]
    row = motion.audit(weak)["centers"][key]["+" if sign == 1 else "-"]
    h, j = key.split("_")
    names = [h, j]+([] if not row["spectator"] else [row["spectator"]])
    with mp.workdps(60):
        weights = {k: mp.mpf(Q(v).numerator)/Q(v).denominator for k, v in x["rates"]["inputs_Y"].items()}
        solve = lambda a: _matrix(a, weights, names, sign)
        initial = mp.mpf(x["levels"]["channels"][key]["first_vR"])
        a = mp.findroot(lambda z: solve(z)[1, 1], initial)
        g = solve(a)[0, 1]
        time = mp.pi/(2*g)
        wing = 16*mp.norm(solve(a)[0, :])
        assert float(time) == pytest.approx(float(row["conformal_transfer_duration"]), rel=1e-8)
        exp = lambda length, width: mp.expm(-1j*length*solve(a*mp.exp(width)))
        center = exp(time, 0)
        assert abs(center[1, 0])**2 > mp.mpf(".99997")
        assert abs((center*center)[0, 0])**2 > mp.mpf(".99997")
        for edge in (-wing, wing):
            assert 1-abs(exp(time, edge)[0, 0])**2 < mp.mpf(".002")
        # Unbalanced abrupt intervals on the two sides, reversed explicitly.
        left, right = exp(time/5, -wing), exp(time/8, wing)
        assert mp.norm((right*center*left).T-left*center*right) < mp.mpf("1e-40")


def test_on_saved_path_and_changed_record():
    weak = _weak()
    short = motion.audit(weak)["short_history"]
    assert Q(short["amplitude_remainder_below"]) < Q("3e-18")
    weak["results"]["history"]["channels"]["mu_e"]["single_Born_amplitude_abs_lower_bound"] = "0"
    with pytest.raises(ValueError, match="projected transfer"):
        motion.audit(weak)
    weak["results"]["levels"]["channels"]["mu_e"]["first_MR_squared"] = "25"
    with pytest.raises(ValueError, match="saved contact"):
        motion.audit(weak)
