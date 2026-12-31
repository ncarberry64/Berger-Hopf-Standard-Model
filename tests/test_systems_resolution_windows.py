"""Order-independent controls and exact checks of the refined time sequence."""
from fractions import Fraction as F

import numpy as np
import pytest

from bhsm.systems import resolution_windows as rw, sixth_contrast as sc
from bhsm.systems import sixth_direction as sd, triad
from scripts import bhsm_resolution_windows as driver


def parts():
    return {triad.reverse(p)+q:0j for basis in sc.BASES.values()
            for i,p in enumerate(basis) for q in basis[i:]}


def test_analytic_proper_endpoints_from_one_origin():
    # Let C=u exp(g t), N=1+c C, u=|a1|^2. If Y=c C(t_end),
    # Y exp(Y)=c u exp(g tau+c u). The primitive is the difference
    # of (Y+Y^2/2)/(g c) at endpoint and origin. Expand through u^3.
    g,c = .03,.5
    zs = np.array([1+.5j*g,-3+.002j,-1+.003j])
    field = parts()
    field[-1,1] = 1.
    M = rw.means(field,zs,{():1.,(-1,1):c},13)
    x = np.exp(g*rw.PERIOD*np.arange(14))
    for k,p in enumerate((x,c*(x-.5*x*x),.5*c*c*x*(1-x)**2),1):
        np.testing.assert_allclose(M[k][:,0,0],np.diff(p)/(g*rw.PERIOD),rtol=2.e-12)
        assert np.all(M[k][:,1:,:]==0) and np.all(M[k][:,:,1:]==0)


def test_translated_signed_products_and_detuned_phase():
    z = np.array([1.014+.004j,-3.006+.002j,-1.001+.007j])
    scale = np.array([1.,2.,.5])
    t = rw.timing(z,scale,{():1.,(-1,1):.1},F(1,64),F(1,16))
    assert t["mode"] == 3 and t["lapse_triangle"] == .1/16**2
    shift = t["first_possible_optical_exit"]
    a = scale*np.exp(1j*np.array([.12,-.3,1.37]))/64
    b = a*np.exp(-1j*z*shift)
    np.testing.assert_allclose(max(abs(b)/scale),1/16)
    def product(u,p):
        return np.prod([u[j-1] if j>0 else u[-j-1].conjugate() for j in p])
    for p in parts():
        np.testing.assert_allclose(product(b,p),
                                   product(a,p)*np.exp(-1j*triad.frequency(z,p)*shift),
                                   rtol=1.e-12,atol=0.)
    ratio = (b[2]/a[2])**2/(b[0]/a[0])/(b[1]/a[1])
    np.testing.assert_allclose(ratio/abs(ratio),np.exp(1j*t["phase_shift_at_exit"]))
    assert abs(t["phase_shift_at_exit"]) > .5


def test_late_decrease_rejected_despite_net_growth():
    forms = {k:np.zeros((4,len(labels),len(labels)),complex) for k,labels in sc.BASES.items()}
    forms[1] = np.array([x*np.eye(3) for x in (1.,1.1,1.2,1.3)])
    a = np.ones(3)
    assert rw.sequence(forms,a,F(1,100),F(1,16))["pairs"] == 3
    quartic = {k:v for k,v in forms.items() if k < 3}
    assert rw.sequence(quartic,a,F(1,100),F(1,16),degree=4)["pairs"] == 3
    forms[1][2,1,1] = 1.05
    with pytest.raises(ArithmeticError):
        rw.sequence(forms,a,F(1,100),F(1,16))


def test_feedback_charges_cancelling_orders_separately():
    # Along the first axis, D4=+1 and D6=-1 cancel at the cap.
    changes = {k:(np.zeros((len(labels),)*2),np.zeros((len(labels),)*2))
               for k,labels in sc.BASES.items()}
    a = np.ones(3)
    changes[1][0][:] = np.eye(3)
    changes[2][0][0,0] = changes[3][1][0,0] = 1.
    assert len(rw.feedback(changes,a,F(21,10),F(1))) == 3
    with pytest.raises(ArithmeticError):
        rw.feedback(changes,a,F(3,2),F(1))


def test_refined_window_archive():
    data,doc = driver.read()
    meta = doc["diagnostics"]
    assert doc["n"] == 24 and meta["auxiliary"] == [30,38,62,104]
    assert not meta["remainder_bound"] and not meta["finite_evolution"]
    assert not doc["stability_proved"] and not doc["full_nonlinear_solution"]
    old,_,previous = driver.b.read("proper")
    lower,_,cutoffs = driver.b.read("cutoffs")
    fifth = driver.b.f.load(24,"return")[1]
    assert meta["fifth_history"] == fifth
    digest = driver.sha256((fifth+previous+cutoffs).encode()).hexdigest()
    assert doc["inputs_sha256_lf"] == digest
    launch = lower["launch"]
    np.testing.assert_array_equal(data["launch"],launch)
    assert meta["intervals"] == 195
    assert (1+driver.RATIO)**194-1 > F(4452,10000)
    # The retained polynomial's uncapped charge and EM result changes sign.
    # The same launch has negative squared shear and is physically inadmissible.
    control = doc["results"]["second_only_half"]
    for name in ("charge","em"):
        assert control["prior"][name]["change"] > 0 > control["current"][name]["change"]
        assert control["current"][name]["positive_means"]
    assert control["current"]["shear"]["average"] < 0
    assert control["current"]["shear"]["percent"] is None
    assert doc["results"]["second_only"]["27/100"]["shear"]["change"] < 0
    for name in driver.NAMES:
        rows = doc["results"][name]
        matrices = {k:data[f"{name}_windows_{2*k}"] for k in sc.BASES}
        for k,M in matrices.items():
            assert len(M)==195
            np.testing.assert_array_equal(M[0],data[f"{name}_average_{2*k}"])
            np.testing.assert_allclose(M[1]-M[0],data[f"{name}_change_{2*k}"],
                                       rtol=1.e-10,atol=1.e-32)
            if k < 3:
                for tag in ("average","change"):
                    key = f"{name}_{tag}_{2*k}"
                    np.testing.assert_allclose(data[key],lower["n24_"+key],rtol=2.e-11,atol=1.e-32)
        ref = driver.comparison(name,data,old,launch)
        np.testing.assert_allclose(ref["change"],rows["weighted_changes_vs_16"]["change"])
        exact = rw.sequence(matrices,launch,driver.RATIO,driver.START)
        assert exact["excess_leaves"] == rows["sequence"]["excess_leaves"]
        weak = sd.certify(data,name,launch,driver.RATIO,driver.CAP,driver.UNCERTAINTY)
        limit = F(rows["feedback_limit"])
        changes = {k:(data[f"{name}_change_{2*k}"],np.zeros_like(M[0]))
                   for k,M in matrices.items()}
        two = rw.feedback(changes,launch,limit,driver.CAP,driver.UNCERTAINTY)
        def check(j):
            terms = {k:(M[j+1],M[j]) for k,M in matrices.items()}
            return rw.feedback(terms,launch,F(rows["sequence_feedback_limit"]),driver.START)
        series = rw.summarize(195,check)
        assert series["excess_leaves"] == rows["sequence_feedback"]["excess_leaves"]
        for actual,saved in ((exact["smallest_excess"],rows["sequence"]["smallest_excess"]),
                             (series["smallest_excess"],rows["sequence_feedback"]["smallest_excess"]),
                             (two,rows["two_feedback"]),
                             (weak["excess"],rows["two_intervals"]["excess"])):
            for x,y in zip(actual,saved,strict=True):
                assert int(x["numerator"]) == int(y["numerator"]) > 0
                assert int(x["denominator"]) == int(y["denominator"]) > 0
        # A separate complex launch with arbitrary phase differences.
        a = launch/64*np.exp(1j*np.array([.1,-.37,.92]))
        v = rw.evaluate(matrices,a).sum(axis=1)
        assert min(np.diff(v)/v[:-1]) > float(driver.RATIO)
        assert v[-1]/v[0] > 1.4452
