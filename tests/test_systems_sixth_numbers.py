"""Check population and volume against known series and prior signed data."""
from types import SimpleNamespace as NS

import numpy as np
import pytest

from bhsm.systems import fourth_mean as fm, sixth_numbers as sn
from scripts import bhsm_fourth_action as fa, bhsm_fourth_mean as mean


@pytest.mark.parametrize("key, counts, cubic", [
    ((-1, -1, -1, 1, 1, 1), [2, 3, 4, 3, 2], 100),
    ((-3, -2, -1, 1, 2, 3), [6, 15, 20, 15, 6], 729),
])
def test_geometric_series(key, counts, cubic):
    # All powers of each signed variable have the same scale coefficient.
    # The cube yields a factor binomial(n+2, 2) per distinct exponent n.
    bg = NS(w=np.array([.25, .75]), S=np.array([.97, 1.02]))
    left = np.array([.8+.1j, -.3j])
    right = np.array([.2-.4j, .44])
    fields = {}
    def waves(x, degree):
        return [NS(rows=np.full((2, 2, 2), v**degree)) for v in x]
    for a, b in fm.splits(key):
        fields[a] = NS(u=bg.S, bra=waves(left, len(a)), ket=waves(right, len(a)))
    k = np.arange(1, 6)[:, None]
    expected = 4*np.array(counts)[:, None]*left.conj()**k*right**(6-k)
    np.testing.assert_allclose(sn.interference(bg, fields, key), expected)
    np.testing.assert_allclose(sn.volume(bg, fields, key, bg.S), cubic)
    np.testing.assert_allclose(sn.volume(bg, fields, key, 0.), cubic-3)


def test_archived_quartets():
    r, fields, sol, _, _, digest = fa.inputs(16)
    _, action, _ = mean.load(16, "action", digest)
    waves, saved, _ = mean.load(16, "mean", digest)
    test = sol[(-1, 1)].test
    for j, key in enumerate(fm.QUARTETS):
        record = saved["terms"][j]
        assert tuple(record["key"]) == key
        # The older archive indexes the rows by the degree of the ket.
        expected = np.asarray(action["terms"][j]["interference"])[::-1] @ [1., 1j]
        measured = sn.interference(r.bg, fields, key)
        np.testing.assert_allclose(measured, expected, atol=1.e-10, rtol=1.e-9)
        u = waves[f"wave_{j}"]
        shift = fm.tr.df.synthesize(test, u).u
        v = sn.volume(r.bg, fields, key, shift)
        np.testing.assert_allclose(v, complex(*record["volume"]), atol=1.e-10, rtol=1.e-9)


def test_rejects_non_mean():
    with pytest.raises(ValueError):
        sn.interference(None, {}, (-1, -2, 1, 1, 1, 2))
