"""Normal-frame conversion, both moving regions and independent transport controls."""
import json
from types import SimpleNamespace as NS

import numpy as np
import pytest
from scripts import bhsm_fifth_primary as driver, bhsm_passing_report as report
from bhsm.systems import passing_regions as pr, sixth_local as sl, sixth_optical as so
from bhsm.systems import triad as tr, finite_regions as fr


@pytest.fixture(scope="module")
def history():
    return driver.act.assets(16,1)


def test_drives_against_old_quintic_products(history):
    s=history
    old,_=driver.f.load(16,"action1")
    for i in (0,23):
        u,v=sl.drives(s.r,NS(test=s.t.test,zero=s.t.trans),s.fields,driver.f.FIFTH[i])
        for key,x in (("loads",u),("charge",v)):
            assert np.linalg.norm(x-old[f"{key}_{i}"]) < 5.e-13*np.linalg.norm(x)


def test_shared_and_individual_primary_solves(history):
    s=history
    prior=s.r.grid
    try:
        s.r.grid=tr.kin.Orbits(s.r.response,6,14)
        keys=tuple(driver.f.FIFTH[j] for j in (0,14,22,29,58))
        test,rows=driver.batched(s,keys)
        original,_=driver.calculate(s,keys,1)
        for key,x in test.items():
            n=lambda a:np.linalg.norm(a,axis=1)
            assert max(n(x-original[key])/n(x))<2.e-10
        assert max(row["mean_trace"] for row in rows)<1.e-11
    finally:
        s.r.grid=prior


def test_transport_output_field_is_not_omitted():
    p=(-1,1)
    ix=so.algebra([p])
    v=np.array([[0.,1.,0.]])
    z=np.array([0j])
    q=np.zeros((1,3,3),complex)
    waves={(1,):(z,q,z),p:(z+3,q+np.diag([-2,2,0]),z+1)}
    drive,_=so.geometry(ix,waves,v)
    full,fields=so.geometry(ix,waves,v,include_top=True)
    assert drive[p]==0 and full[p]==1 and fields[0][p]==-1


def test_canonical_dilation_cancels_and_tangent_norm_is_physical():
    p=(-1,1)
    ix=so.algebra([p])
    x,w=np.polynomial.legendre.leggauss(25)
    y=(x+1)/2
    bg=NS(y=y,w=w/2,S=1+.03*y)
    cols={k:NS(u=bg.S*(.12 if k==p else 0.),q=np.zeros((len(y),3,3))) for k in pr.tc.MEANS if k}
    cols[(1,)]=cols[(-1,)]=NS(u=0*bg.S,q=np.zeros((len(y),3,3)))
    cols[p].q+=np.diag([-1.,.4,.6])
    # Unused labels would require their own lower harmonics for the volume.
    only={k:cols[k] for k in ix.nodes}
    from unittest.mock import patch
    with patch.object(pr.tc,"MEANS",((),p)):
        converter=pr.conversion(bg,only,ix,20)
        co=converter(np.sqrt(y)+0j,np.polynomial.legendre.legvander(x,19))
    np.testing.assert_allclose(co[p]*bg.S[:,None],np.tile([0.,-.2,-.3,-.4,-.6],(len(x),1)),atol=1.e-12)


def test_resolved_pair_and_surrounding_band():
    result=json.loads(report.TARGET.read_bytes())
    for n,r in result["results"].items():
        assert r["whole_bound"][2]<1.e-12 and r["whole_bound"][3]<1.e-12
        np.testing.assert_allclose(r["stationary"][:3],[1408.22356096,-5.,5.],atol=1.e-8)
        for case,pattern in (("narrow","+-+-"),("band","-+-+")):
            for probe in ("56","72"):
                terms=r["directions"][probe][case]
                assert "".join(t["sign"] for t in terms)==pattern
                assert min(t["floor"] for t in terms)>0
        for label in ("wide","narrow"):
            for width in r[label].values():
                pair=width["sum"]
                assert pair["required"]["shortfall"]>4.e-4
                assert pair["required"]["extra_energy"]>.0035
                assert pair["required"]["inventory_ceiling"]>r["stationary"][3]
                for tag in ("high","low"):
                    row=width[tag]
                    assert min(np.subtract(row["stationary"],row["bound"]))>0
        profile,doc,_=report.b.read("passing"+{"16":"50","24":"62"}[n],int(n))
        assert doc["diagnostics"]["degree"]==4
        assert abs(profile["inventory"][0]-r["stationary"][3])<1.e-8


def test_proper_time_average_uses_moving_endpoint():
    t=np.linspace(0.,15.,61)
    N=1+.01*t
    tau=t+.005*t*t
    end,mean,change=fr.means(t,N,tau[:,None,None])
    np.testing.assert_allclose(end+.005*end**2,2*np.pi*np.arange(3),atol=1.e-12)
    np.testing.assert_allclose([mean.item(),change.item()],[np.pi,2*np.pi],atol=1.e-12)


def test_finite_normal_charge_and_current_on_unperturbed_parent(history):
    bg=history.r.bg
    g=dict(s=bg.S[None,:]*0,q=np.zeros((1,len(bg.y),3,3)))
    P=fr.local(bg,g,[p.rows[None,...] for p in bg.ket])
    np.testing.assert_allclose(P[:,2:],bg.J[:,1:],atol=1.e-12)
    assert abs(bg.w@P[:,1])<1.e-12
    np.testing.assert_allclose(P[:,0],bg.S**3,atol=1.e-12)
