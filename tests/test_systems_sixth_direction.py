"""Independent controls for unconstrained ratios, signs and resolution."""
from fractions import Fraction as F

import numpy as np
import pytest

from scripts import bhsm_sixth_base as b, bhsm_sixth_direction as driver
from bhsm.systems import sixth_direction as sd, sixth_contrast as sc


def test_polynomial_minimum_and_failure():
    assert sd.minimum(F(5),F(-4),F(1),None) == 1
    assert sd.minimum(F(5),F(-4),F(1),1) == 2
    assert sd.minimum(F(5),F(-4),F(-1),1) == 0
    assert sd.minimum(F(5),F(-4),F(-1),None) is None
    # Nonpositive only in a narrow interior band of squared strengths.
    forms = [{(2,0,0):F(99,100)}, {(4,0,0):F(-2)}, {(6,0,0):F(1)}]
    assert sd.cover(forms,0,F(1,2))["leaves"] == 1
    with pytest.raises(ArithmeticError):
        sd.cover(forms,0,max_depth=3)
    with pytest.raises(ValueError):
        sd.lower_form([(1,np.triu(np.ones((3,3))))],1,[1,1,1])


def test_exact_phase_minorant():
    # A relative phase can choose the negative sign of the imaginary
    # entry. Real and imaginary uncertainties must also be charged.
    x = np.array([[3,2j,0],[-2j,1,0],[0,0,1]],complex)
    y = np.diag([2,4,1]).astype(complex)
    form = sd.lower_form([(1,x),(-F(1,4),y)],1,[1,2,1],F(1,10))
    assert form[(2,0,0)] == F(43,20)
    assert form[(0,2,0)] == -F(4,5)
    assert form[(1,1,0)] == -F(44,5)
    form = sd.lower_form([(1,x),(-F(1,4),y)],1,[1,2,1])
    u = np.array([1,2j,0])
    assert sum(v for k,v in form.items() if k[2] == 0) == np.vdot(u,(x-y/4)@u).real


def test_exact_archive_and_control():
    data, row, _ = b.read("direction")
    proper = b.read("proper")[0]
    for tag, names, ratio, cap, delta in driver.CASES:
        for name in names:
            check = sd.certify(proper,name,data["reference"],ratio,cap,delta)
            for part in ("average","excess"):
                for i, face in enumerate(check[part]):
                    assert face["face"] == i+1
                    old = row["results"][tag]["certificates"][name][part][i]
                    assert int(face["numerator"]) == int(old["numerator"]) > 0
                    assert int(face["denominator"]) == int(old["denominator"]) > 0
    # Retain the reversal outside the weak range, and the much larger
    # individual terms which make interpreting it as physical unsafe.
    control = row["results"]["second_only"]["27/100"]
    assert control["em"]["change"] > 0 and control["charge"]["change"] > 0
    assert control["shear"]["average"] > 0 > control["shear"]["change"]
    assert abs(control["shear"]["change_terms"][2]) > abs(control["shear"]["change_terms"][0])


def test_refined_cubic_inputs_and_independent_values():
    archive, record, _ = b.read("cutoffs")
    assert not record["diagnostics"]["sixth_order_recomputed_at_24"]
    for n, row in zip((16,24),record["results"],strict=True):
        assert row["order"] == n
        for name in ("charge","em","shear"):
            proper = b.read("proper")[0]
            def total(tag):
                out = 0
                for k in (1,2):
                    key = f"{name}_{tag}_{2*k}"
                    matrix = archive[f"n{n}_"+key]
                    if n == 16:
                        np.testing.assert_allclose(matrix,proper[key],rtol=2.e-11,atol=1.e-32)
                    v = sc.products(archive["launch"]/64,k)
                    out += np.vdot(v,matrix@v).real
                return out
            value = 100*total("change")/total("average")
            np.testing.assert_allclose(value,row["fields"][name]["percent"],rtol=1.e-10)
            assert value > .19
            for tests in row["fields"][name]["allowance"].values():
                assert len(tests) == 3 and min(r["floor"] for r in tests)>0
