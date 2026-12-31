"""Dilation controls, optical solid angles and saved full-field returns."""
import numpy as np
import pytest

from bhsm.systems import parent_frame as pf, parent_audit as pa
from scripts import bhsm_fourth_action as fa, bhsm_parent_summary as summary


def test_scale_is_free_and_proper_rate_is_transformed():
    view=pf.Profiles(fa.inputs(16)[0])
    bg=view.bg
    s,c=view.sector(0)
    q=np.zeros(s.ix.size,complex)
    g,psi=view._reconstruct({0:(q,q,np.zeros_like(c.diag))})
    a,H=1.12,-.28
    g["s"][:]=(a-1)*bg.S
    g["ds"]*=a
    g["st"][:]=H*a*bg.S
    g["f"][:]=.13
    local,m=pf.split(bg,g)
    assert abs(m.a-a)<1.e-14 and abs(m.H-H)<1.e-14
    theta=3*H/(1.13*a*bg.S)
    np.testing.assert_allclose(m.theta[0],theta)
    np.testing.assert_allclose(m.P,(-2/bg.gamma)*bg.w@((a*bg.S)**3*theta))
    assert abs(m.identity)<1.e-14
    for x in view.prepare((local,psi)).signals.values():
        assert np.linalg.norm(x)<1.e-13
    fixed=view.prepare((g,psi)).signals
    assert all(np.linalg.norm(fixed[k])>1.e-6 for k in ("charge","electric","rate"))
    g["f"][:]=-1.1
    with pytest.raises(ValueError):
        pf.split(bg,g)


def test_free_growth_and_clock_section():
    for n in (32,64):
        h=2*np.pi*np.sqrt(2.)/n
        b=1-1/np.sqrt(2)
        stage1=1/(1-b*h)
        stage2=(1+(1-b)*h*stage1)/(1-b*h)
        np.testing.assert_allclose(pf.growth(n),stage2**n,rtol=1.e-13)
    assert pf.growth(32)>pf.growth(64)>np.exp(2*np.pi*np.sqrt(2))
    t=np.linspace(0.,8.,33)
    targets=np.array([0.,1.,2.,6.])
    np.testing.assert_allclose(pf.section_times(t,1+2*t,targets),
                               (np.sqrt(1+4*targets)-1)/2,atol=1.e-12)


def test_tetrad_jacobian():
    # For a diagonal trace-free Q the two transverse lengths at the
    # north pole give the direction Jacobian after renormalization.
    q=np.diag([.11,.07,-.18])
    v,L,j=pa.local_direction(q,np.array([0.,0.,1.]))
    np.testing.assert_allclose(v,[0.,0.,1.])
    np.testing.assert_allclose(L,np.exp(.09))
    np.testing.assert_allclose(j,np.exp(-.27))
    # Axisymmetric full-sphere integral of the solid angle.
    u,w=np.polynomial.legendre.leggauss(32)
    vel=np.column_stack([np.sqrt(1-u*u),np.zeros_like(u),u])
    v,L,j=pa.local_direction(np.diag([.16,.16,-.32]),vel)
    np.testing.assert_allclose(w@j,2.,rtol=1.e-13)


@pytest.mark.parametrize("tag",summary.TAGS)
def test_parent_archive(tag):
    d,marks,col=summary.load(tag)
    n,m=d["parameters"][2:4]
    assert len(marks)==m+1 and d["floor"]>.8
    assert d["max_clock_identity"]<1.e-13
    assert d["steps_error"]<2.e-11
    np.testing.assert_allclose(d["analytic"],pf.growth(n),rtol=1.e-10)
    for j,row in enumerate(marks):
        assert abs(row["audit"]["P_check"])<1.e-12
        assert max(abs(np.array(row["raw_minus_stage"])))<1.e-12
        for name in ("charge","em","shear"):
            value=row["moving"]["lower"][name]
            np.testing.assert_allclose(col[name][n*j],value,rtol=1.e-10)
            assert value<=row["moving"]["residuals"][name]+1.e-12
    assert abs(summary.force_check(d,marks,col))<.004
    assert d["min_score"]>.006
    if tag in ("quartic","angular"):
        for key in ("N1","N2"):
            assert np.max(abs(col[key]-1))<1.e-14
        assert max(d["max_independent"])<2.e-9


def test_history_differences():
    summary.verify_inputs()
    for n,x,y in summary.launch_differences():
        for u in (x,y):
            assert -2.1e-11<u[0]<-1.6e-11
            assert 1.8e-11<u[2]<2.3e-11


def test_physical_controls():
    _,m,_=summary.load("minus")
    _,p,_=summary.load("plus")
    assert m[-1]["scale"]<0<p[-1]["scale"]
    gain=pf.growth(32)**3*2.**-51
    assert abs((p[-1]["scale"]-m[-1]["scale"])/(2*gain)-1)<.001
    old=summary.load("long")
    fine=summary.load("time")
    new=summary.load("quartic")
    assert abs(summary.force_check(*fine))<.3*abs(summary.force_check(*old))
    assert abs(new[1][0]["audit"]["maximum"])<.002*abs(old[1][0]["audit"]["maximum"])
    assert old[1][-1]["fixed"]["lower"]["charge"]>.9
    for run in (old,fine,new):
        assert .0116<run[1][-1]["proper"]["lower"]["charge"]<.0118
        assert .0048<run[1][-1]["pattern"]["charge"]<.0051
