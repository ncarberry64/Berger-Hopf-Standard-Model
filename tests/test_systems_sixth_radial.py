"""Independent basis, nested residual and mean balance checks."""
from types import SimpleNamespace as NS

from scripts import bhsm_sixth_radial as rd
import numpy as np
import pytest
from scipy.special import roots_legendre


def test_nested_mean_basis_and_omitted_rows():
    """Every kept field and radial derivative agrees with a fresh smaller basis."""
    y, w = roots_legendre(64)
    bg = NS(y=(1+y)/2, w=w/2)
    tr = rd.b.tr

    def basis(n):
        return tr.df.even_fields(bg, tr.db.basis((0, 0), n), 0.)

    top = basis(24)
    for n in (12, 23):
        cut = basis(n)
        mask = rd.retained(top, n)
        assert not np.any(mask[~top.keep])
        assert mask.sum() == cut.keep.sum()
        for name in tr.df.FIELDS:
            np.testing.assert_allclose(getattr(top, name)[:, mask],
                                       getattr(cut, name)[:, cut.keep], atol=1.e-11)
    assert np.array_equal(rd.retained(top, 24), top.keep)
    with pytest.raises(ValueError):
        rd.retained(top, 25)


def test_nested_recheck_and_independent_launch():
    payload, doc, _ = rd.b.read("radial")
    ref, _, _ = rd.b.read("mean50")
    assert not doc["diagnostics"]["continuum_convergence_established"]
    assert not doc["diagnostics"]["full_history_refined"]
    full = payload["keep_24"]
    weight = payload["weight"]
    assert len(weight) == 55 and np.all(weight > 0)
    assert np.count_nonzero(~full) == 3
    keys = doc["diagnostics"]["keys"]
    freq = np.array([rd.b.tr.frequency(ref["zs"], p) for p in keys])
    last = np.zeros_like(full)
    for row in doc["results"]:
        n = row["count"]
        mask = payload[f"keep_{n}"]
        residual = payload[f"residual_{n}"]
        assert np.all(mask[last]) and np.all(full[mask])
        assert np.count_nonzero(full & ~mask) == row["rechecked"]
        assert np.all(payload[f"wave_{n}"][:, ~mask] == 0.)
        ratio = weight@np.linalg.norm(residual[:, full & ~mask], axis=1)/(weight@payload[f"direct_norm_{n}"])
        np.testing.assert_allclose(ratio, row["added_row_ratio"], rtol=1.e-10)
        err = abs(residual[:, ~full])
        np.testing.assert_allclose(np.max(err/ref["row_scale"], axis=0), row["omitted_max"])
        assert max(row["omitted_max"]) < 3.e-8
        assert max(row["number_max"]) < 4.e-8
        assert row["scaled_equations"] < 1.e-12
        # Differentiate the physical volume contribution after pairing the signed modes.
        def volume(t):
            return np.real(np.sum(payload[f"volume_{n}"]*np.exp(-1j*t*freq)*weight))
        step = 1.e-5
        np.testing.assert_allclose(volume(0.), row["launch_volume"], rtol=1.e-10)
        np.testing.assert_allclose((volume(step)-volume(-step))/(2*step),
                                   row["launch_volume_rate"], rtol=1.e-6, atol=0.)
        last = mask
    near, top = doc["results"][-2:]
    # The second population error is larger at 23 than at both 22 and 24.
    assert near["number_max"][1] > 3.e-8 and max(top["number_max"]) < 2.e-8
    assert near["count"] == 23 and near["added_row_ratio"] > .2
    assert near["fields"]["q"] > .03 and near["fields"]["A"] < .0001
    assert abs(near["launch_volume"]/top["launch_volume"]-1) < 1.e-9
    assert top["added_row_ratio"] == 0. and max(top["fields"].values()) == 0.
    np.testing.assert_array_equal(payload["residual_24"][:, ~full], ref["omitted"])
    np.testing.assert_array_equal(payload["volume_24"], ref["volume"])
