"""Local Dirac stresses, invisible cubic and two-region inventory checks."""
import json

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import formation_gravity as fg, overlap_budget as ob
from scripts import bhsm_overlap_budget as driver


@pytest.mark.parametrize("energy",[13.,12.99947281307])
def test_initial_stress_from_local_hamiltonian(energy):
    # Strip off the lower component's explicit i, differentiating the
    # full polynomials before taking the two spinor bilinears.
    p,w = roots_legendre(40)
    y = (1+p)/2
    x,z = np.sqrt(y),np.sqrt(1-y)
    c = (1-energy)/12
    b = c+1j*np.sqrt(1-c*c)
    U = np.sqrt(2772)*x**5*z**6
    D = b*np.sqrt(2772)*x**6*z**5
    Ur, Dr = (5*z/x-6*x/z)*U,(6*z/x-5*x/z)*D
    h = 6.5*U-Dr+(-6*z/x+x/z)*D
    l = -5.5*D+Ur-5*z/x*U
    dens = (U*h+D.conj()*l).real
    radial = (U*Ur+D.conj()*Dr+U*D).imag+(-1j*U*l+1j*D.conj()*h).real
    np.testing.assert_allclose(radial-radial[::-1],0,atol=2.e-13)
    tangents = []
    for k,t,up,down in ((x,-z,5/x,6/x),(z,x,0.,1/z)):
        orbital = up*U**2+down*abs(D)**2
        spin = k*(U**2-abs(D)**2)+2*t*U*D.real
        dynamic = ((k*U+t*D).conj()*h+(t*U-k*D).conj()*l).real
        tangents.append((orbital+.5*spin+dynamic)/2)
    e,j,r = ob.pair(y,energy)
    np.testing.assert_allclose([e,j,r],[dens+dens[::-1],x*(tangents[0]-tangents[1][::-1]),
                                        z*(tangents[1]-tangents[0][::-1])],atol=2.e-13)
    np.testing.assert_allclose(np.array([e,j,r])@w/2,[energy,5,-5],atol=1.e-12)
    v,weights = fg.sky()
    m = np.column_stack((0*y,j/x,r/z))
    I = 1421.-e[:,None]-3*m@v.T
    np.testing.assert_allclose(I@weights+e,1421.,atol=2.e-12)
    np.testing.assert_allclose(I@(weights[:,None]*v)+m,0,atol=3.e-13)


def test_geodesic_derivative_and_inventory_loss_scale():
    # Exact harmonic average along each sampled ray. Start all
    # rotations with the same sign convention for the flow.
    x,basis = fg.frame(.4,1.2,.74)
    v,w = fg.sky()
    V = v@basis
    saved = ob.directional_check()
    y,wy = roots_legendre(6)
    for key,T in fg.tensors().items():
        def carried(t):
            point = x*np.cos(t)-V*np.sin(t)
            vel = V*np.cos(t)+x*np.sin(t)
            return (-15*np.einsum("ijk,ai,aj,ak->a",T,point,point,vel)
                    -25*np.einsum("ijk,ai,aj,ak->a",T,vel,vel,vel))
        slope = carried(1.e-22j).imag/1.e-22
        np.testing.assert_allclose(v.T@((w*slope)[:,None]*v),saved[key]["stress_slope"],atol=2.e-14)
        value = 0.
        for lat,weight in zip((1+y)/2,wy/2):
            for phi in np.arange(8)*np.pi/4:
                for psi in np.arange(8)*np.pi/4:
                    point,axes = fg.frame(lat,phi,psi)
                    coeff = fg.harmonics(point,v@axes,T)@np.array([0.,0.,-30.,10/3])
                    value += weight*(w@coeff**2)/64
        np.testing.assert_allclose(value,62.5,rtol=1.e-13)


def test_two_caps_and_shifted_volume():
    ref = json.loads(driver.OUTPUT.read_bytes())["results"]
    target = ref["target"]
    u,w = roots_legendre(100)
    avg = w@(1-.016*u+.033*u*u)**(-3)/2
    # Tail bound and quadrature agree to double precision.
    np.testing.assert_allclose(avg,ob.witness(),atol=1.e-13,rtol=0.)
    for trial in ref["runs"].values():
        assert trial["inventory"]["direct"] >= trial["inventory"]["lower"]
        wide = ref["wider_target"]
        assert abs(wide["cut"]-(2*target["cut"]-1))<2.e-12
        lo,hi = trial["doubled_cubic"]["allowance"]
        assert target["total_cost"] < lo < hi < wide["total_cost"]
        # Rescaling the complete target cannot change this inventory ceiling.
        for scale in (.71,1.7):
            value = ((target["energy"]-wide["total_cost"])/scale)**.75
            value *= (target["volume"]*scale**3)**.25
            assert value < trial["inventory"]["lower"]-ref["doubled_loss"][1]
        for row in trial["tests"]:
            assert target["cost"] < row["allowance_upper"] < target["total_cost"]
            assert row["excess_over_ceiling"]>8.e-5
            vol = target["volume"]*(1+row["minimum_volume_fraction"])
            ceiling = (target["energy"]-target["total_cost"])**.75*vol**.25
            np.testing.assert_allclose(row["inventory_lower"],ceiling,rtol=1.e-10)
