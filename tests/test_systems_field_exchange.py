"""Whole surface, mean angular constraints and Maxwell torque at moving cuts."""
from hashlib import sha256
import json

import numpy as np
import pytest

from scripts import bhsm_field_exchange as driver
from bhsm.systems import field_exchange as fx

PATH=driver.TARGET


@pytest.fixture(scope="module")
def doc():
    output=json.loads(PATH.read_bytes())
    assert output["checkpoint"].startswith("0717e8fd")
    assert not output["physical_prediction"] and not output["stability_proved"]
    assert output["sha256"]==sha256(PATH.with_suffix(".npz").read_bytes()).hexdigest()
    return output


@pytest.mark.parametrize("style",["power","bernstein"])
def test_weighted_partitions(style):
    x=np.linspace(.0001,.9999,300)
    for eta in (-.49,.49):
        def sample(z,wide):
            v,d,w,g=fx.weight(z,wide,style)
            return v+eta*w,d+eta*g
        h=1.e-6
        narrow=sample(x,False)[0]
        wide,gradient=sample(x,True)
        num=(sample(x+h,True)[0]-sample(x-h,True)[0])/(2*h)
        assert np.min(narrow)>=0 and np.min(wide-narrow)>-1.e-13
        assert np.max(wide+sample(1-x,True)[0])<1+1.e-13
        np.testing.assert_allclose(gradient,num,atol=2.e-8)


@pytest.mark.parametrize("n",["16","24"])
def test_closed_surface_and_edge_sensitivity(doc,n):
    values=doc["results"][n]
    for style in ("sharp","bernstein","power"):
        records=values[style]
        w=np.array(records["regions"]["whole"]["change"])
        assert w[9,0]>7.e-9 and w[2,0]<-7.e-9
        assert np.max(abs(w[10]))<3.e-16
        assert np.max(abs(w[11]))<5.e-20
        for label,p in records["signs"].items():
            if label.startswith(("matter_decrease","sky_increase","one_percent_sky")):
                assert p["positive"] and p["floor"]>0
        assert min(records["signs"]["core_low_sky"]["pure"])<0
        assert max(records["signs"]["core_low_sky"]["pure"])>0
        for row in records["windows"].values():
            assert row["absolute_bound"]<.006
        for side in ("high","low"):
            R=np.array(records["regions"]["core_"+side]["change"])
            if style=="sharp":
                assert np.max(abs(R[10]))>5.e-11
            else:
                assert np.max(abs(R[10]))<2.e-16
        with np.load(PATH.with_suffix(".npz"),allow_pickle=False) as a:
            arr=lambda tag:a[f"{style}_{tag}_{n}"]
            total=sum(arr(i) for i in ("core_high","core_low","band_high","band_low","exterior"))
            np.testing.assert_allclose(total,arr("whole"),atol=2.e-5,rtol=1.e-8)
            ref=records["regions"]["whole"]["stationary"]
            np.testing.assert_allclose(ref[5],[5,-5],atol=1.e-10)
            np.testing.assert_allclose(ref[9],[-5,5],atol=1.e-10)


@pytest.mark.parametrize("n",["16","24"])
def test_match_independent_charged_equations(doc,n):
    r=doc["results"][n]
    other=json.loads(PATH.with_name("charged_exchange.json").read_bytes())
    assert list(fx.EM_NAMES)==doc["maxwell_fields"]
    for tag,report in r["maxwell"].items():
        labels=other["components"]
        matter=other["results"][n]["regions"][tag.removeprefix("core_")]
        c=np.array(matter["change"])
        x=np.array(report["change"])
        y=np.array(r["sharp"]["regions"][tag]["change"])
        np.testing.assert_allclose(x[0],y[1],atol=1.e-20)
        np.testing.assert_allclose(y[5],c[labels.index("canonical")],atol=1.e-18)
        np.testing.assert_allclose(y[5]-y[6],c[labels.index("kinetic")],atol=1.e-18)
        np.testing.assert_allclose(x[4],-c[labels.index("lorentz")],atol=1.e-16)
        assert np.max(abs(x[5]))<5.e-17
        # Angular geometry force is strictly zero on the passive azimuth.
        assert x[3,1]==0
        if tag=="whole":
            assert np.max(abs(x[1:3]))==0
            net=y[0]+y[12]+c[labels.index("frame")]+x[3]+y[9]
            assert np.max(abs(net))<1.e-17


def test_moving_surface_values_are_evaluated_on_the_edge():
    # Synthetic proper-volume change V=1+a(2y-1) moves the low cut b by
    # a*b*(1-b) at first order and -a^2*(2b-1)*b*(1-b) at second.
    p=(-1,1)
    vectors={k:np.zeros((96,21)) for k in fx.tc.MEANS}
    b=.3
    vectors[()][0,0]=vectors[p][1,0]=1
    # J=y and metric-edge=y^2 with d(edge)/dy=2y
    vectors[()][:2,1]=(.5,.5)
    vectors[()][:3,7]=(1/3,.5,1/6)
    raw=fx.region(vectors,b,False)
    u=b*(1-b)
    for k,value in (((),b*b),(p,2*b*u),((-1,-1,1,1),u*u-2*b*(2*b-1)*u)):
        assert abs(raw[k][0,0]-.5*value)<1.e-13
        assert abs(raw[k][3,0]-value)<1.e-13
