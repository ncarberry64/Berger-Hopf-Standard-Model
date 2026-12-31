"""Check the monotonicity test against direct complex evolution with phase slip."""
from fractions import Fraction as F
import json
import numpy as np
import pytest
from scripts import bhsm_region_norm as drv
from bhsm.systems import region_norm as rn


@pytest.mark.parametrize("n",[16,24])
def test_rate_bounds_live_coefficients(n):
    rng=np.random.default_rng(n)
    d,h=drv.b.f.load(n,"return")
    row=json.loads(drv.TARGET.read_bytes())["results"][str(n)]
    assert h==row["history_sha256_lf"]
    x=rng.uniform(0.,.1,size=(200,3))*np.exp(2j*np.pi*rng.random((200,3)))
    x[0,1:]=0
    x[1,:2]=0
    x[2,::2]=0
    a=d["launch"]
    for key,normalized in (("normalized",True),("original",False)):
        forms=rn.forms(d,normalized)
        test=row["tests"][key]
        scale=a**2 if normalized else np.ones(3)
        for k in range(3):
            proof=rn.sd.cover(forms,k,F(test["cap"]))
            raw=test["faces"][k]
            assert proof["numerator"]==raw["numerator"]
            assert proof["denominator"]==raw["denominator"]
            assert proof["floor"]>0
        for v in x:
            radial=rn.radial(d,v*a)
            observed=np.sum((radial-.0001*abs(v*a)**2)/scale)
            polynomial=sum(float(c)*np.prod(abs(v)**p) for f in forms for p,c in f.items())
            assert 0 < polynomial <= observed


def test_reversal_has_transverse_drive():
    for n in (16,24):
        d,_=drv.b.f.load(n,"return")
        rows=rn.evaluate(d)["isolated_minus_three"]
        assert .43<rows[1]["strength"]<.44
        assert abs(rows[1]["rate"])<1.e-14
        assert min(rows[1]["transverse"])>1.e-7
        assert rows[0]["rate"]>1.e-4 and rows[2]["rate"]<0


def test_both_coordinates_with_a_free_complex_phase():
    d,_=drv.b.f.load(24,"return")
    p=d["launch"]*np.array([.04,-.08,.05j])
    x=np.exp(.421j)
    np.testing.assert_allclose(rn.flow(d,x*p),x*rn.flow(d,p),atol=2.e-18)
