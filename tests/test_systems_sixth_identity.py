"""Independent mean energy, angular momentum and population controls."""
from types import SimpleNamespace as NS

import numpy as np
import pytest

from bhsm.systems.sixth_identity import Identity


def test_complex_gauss_and_both_population_signs():
    # Non-Hermitian frequency and complex Gauss coupling distinguish
    # transpose for row elimination from the adjoint matter vertex.
    ix=NS(h=slice(1,2),b=slice(2,4),V=slice(4,5),L=slice(5,6),m=4)
    test=NS(ix=ix,keep=np.array([True,False,False,False,True,True]))
    Q=np.array([[3-2j],[1+1j],[4j]])
    D=np.array([[1,1],[-2,2],[-3,-3]],complex)
    L=np.array([[1,1,0,0],[0,0,1,1]],complex)
    A=np.zeros((6,6),complex)
    A[4,5]=3+1j
    A[1:4]=Q@A[4:5]
    S=np.zeros((6,4),complex)
    S[4]=[.3j,.3j,.1,.1]
    S[1:4]=Q@S[4:5]+D@L
    t=NS(test=test,zero=NS(diag=np.zeros(4)),slope=np.array([-1,1,1,-1]),
         left=L,c=S.conj().T,mat=lambda z:A.copy())
    sky=dict(direct=np.zeros((3,3)),k=np.array([0]),blocks=np.zeros((1,3,3)),
             load=np.array([[.5j,1.,2.]]))
    action=dict(loads_0=np.zeros((1,6),complex),charge_0=np.array([0.,1j,2.,1.]))
    action["loads_0"][0,4]=.3+.6j
    obj=Identity(t,sky)
    np.testing.assert_allclose(obj.D,D,atol=1.e-14)
    np.testing.assert_allclose(obj.Q,Q)
    z=.1+.8j
    y=-action["charge_0"]/(z*t.slope)
    x=np.zeros(6,complex)
    x[5]=-(S[4]@y+action["loads_0"][0,4])/A[4,5]
    outside=-L@y
    row=NS(z=z,x=x,y=y,omitted=A[1:4]@x+S[1:4]@y+sky["load"][0])
    p=obj.predict(z,action,sky,0,outside)
    for k in ("predicted_number","predicted_source"):
        np.testing.assert_allclose(p[k],row.omitted,atol=1.e-13)
    check=obj.verify(row,action,sky,0,outside)
    assert max(check["relative_reconstruction"])<1.e-14
    # A wrong lower-order population cannot be silently repaired by the solve.
    other=obj.predict(z,action,sky,0,outside+[0.,1.])
    np.testing.assert_allclose(other["predicted_source"],p["predicted_source"])
    np.testing.assert_allclose(other["predicted_number"]-p["predicted_number"],-D[:,1])
    with pytest.raises(ValueError):
        obj.predict(0.,action,sky,0,outside)


def test_fourth_order_identity_and_stationary_defect():
    from scripts import bhsm_fourth_action as fa, bhsm_fourth_mean as mean
    r,_,sol,_,_,digest=fa.inputs(16)
    t=mean.frame(r,sol)
    action,details,_=mean.load(16,"action",digest)
    sky,_,_=mean.load(16,"optical",digest)
    obj=Identity(t,sky)
    np.testing.assert_allclose(obj.D[0],r.bg.energy,atol=1.e-10,rtol=0)
    np.testing.assert_allclose(obj.D[2],-5.,atol=1.e-10,rtol=0)
    np.testing.assert_allclose(obj.D[1].sum(),0.,atol=1.e-10)
    defects=[]
    for j,key in enumerate(mean.fm.QUARTETS):
        row=mean.solve(r,t,action,sky,j,key)
        cross=np.array(details["terms"][j]["interference"])@[1.,1j]
        check=obj.verify(row,action,sky,j,cross.sum(axis=0))
        assert max(check["field_operator_norm"])<2.e-9
        assert max(check["matter_operator_norm"])<1.e-11
        assert max(check["relative_source"])<5.e-9
        assert max(check["relative_number"])<5.e-9
        assert max(check["relative_reconstruction"])<1.e-12
        assert max(check["relative_roundoff"])<1.e-12
        defects.append(check["stationarity_error"]@[1.,1j])
    # At unit monomial weight the tiny stationary eigenvalue defect matters.
    assert np.max(abs(np.array(defects)))>1.
