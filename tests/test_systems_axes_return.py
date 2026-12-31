"""Independent checks of the two-axis response at 12c47e78."""
from hashlib import sha256
import json
import numpy as np
import pytest
from scripts import bhsm_two_axes as driver
from bhsm.systems import axes_return as ar
from bhsm.systems import axes_balance as ab
from bhsm.systems import fourth_optical as fo

DOC = json.loads(driver.TARGET.read_bytes())
ORDERS = (16,24)


def get(order,width="narrow"):
    return DOC["results"][str(order)]["quadratic"][width]


def test_common_inputs_and_no_promotion():
    assert DOC["checkpoint"] == driver.BASE
    for name in ("full_nonlinear_solution","physical_prediction","stability_proved",
                 "formation_selected","FULL_BHSM_COMPLETE"):
        assert DOC[name] is False
    for tag,value in DOC["hashes"].items():
        name = "sixth_"+tag+"_"+("16" if tag=="torque50" else "24") if tag.startswith("torque") else tag
        path = driver.ROOT/(name+".json")
        assert sha256(path.read_bytes().replace(b"\r\n",b"\n")).hexdigest()==value


@pytest.mark.parametrize("n",ORDERS)
def test_conditional_signs_and_phase_convention(n):
    a = np.exp(1j*ab.PHASE_A)
    b = ab.RATIO_B*np.exp(1j*ab.PHASE_B)
    for width in ("narrow","wide"):
        q = get(n,width)
        M = np.asarray(q["matrices"])@[1.,1j]
        np.testing.assert_allclose(M,M.swapaxes(1,2).conj(),rtol=1.e-11,atol=1.e-30)
        x = ar.sample(M,a,b)
        np.testing.assert_allclose(q["trials"]["unequal"],x,rtol=1.e-10,atol=1.e-25)
        np.testing.assert_allclose(ar.sample(M,b.conj(),a.conj()),ar.swap(x))
        np.testing.assert_allclose(ar.sample(M,a*1j,-b),x)
        assert max(x[[0,2,5,6,8,11]])<0 and min(x[12:])>0
        assert q["trials"]["single"][8]==0
        for row in q["bounds"].values():
            margin = .99*np.array(row["diagonal"])-1.01*np.array(row["scaled_off_diagonal_sum"])
            assert min(margin)>0
            assert min(margin)==pytest.approx(row["lower"],rel=1.e-9,abs=1.e-30)
            assert min(row["eigenvalues"])>=row["lower"]


@pytest.mark.parametrize("n",ORDERS)
def test_independent_charged_quadrature(n):
    """Verify free phases and simultaneous rate signs without analytic beat integration."""
    from numpy.polynomial.legendre import leggauss
    v = get(n)
    with np.load(driver.ROOT/"charged_exchange.npz",allow_pickle=False) as x:
        a = x[f"launch_{n}"]/16
        z = x[f"zs_{n}"]
        rate = x[f"lapse_{n}"][0].real
        hi = x[f"high_{n}"][:6,1,0]
        lo = -x[f"low_{n}"][:6,1,1]
    A,B = a*np.exp(1j*ab.PHASE_A),a*ab.RATIO_B*np.exp(1j*ab.PHASE_B)
    def value(t,d=0):
        x = np.zeros((len(t),2))
        for k,(i,j) in enumerate(ar.tr.BEATS):
            w = -1j*(z[j-1]-z[-i-1].conj())/rate
            m = 1 if -i==j else 2
            pair = (A[-i-1].conj()*A[j-1]*np.array([hi[k],lo[k]])+
                    B[-i-1]*B[j-1].conj()*np.array([lo[k],hi[k]]))
            x += (m*pair*(w**d*np.exp(w*t))[:,None]).real
        return x
    g,w = leggauss(90)
    change = w@(value((g+3)*np.pi)-value((g+1)*np.pi))/2
    np.testing.assert_allclose(change,np.array(v["trials"]["unequal"])[[0,6]],rtol=1.e-8)
    change = np.diff(value(np.array([0,4*np.pi])),axis=0)[0]
    np.testing.assert_allclose(change,np.array(v["unequal_rates"]["endpoint"])[[0,6]],rtol=1.e-8)
    assert min(change)>0
    both = np.all(value(np.linspace(0,4*np.pi,50000),1)>0,axis=1)
    assert abs(both.mean()-v["unequal_rates"]["rotation"])<1.e-4


@pytest.mark.parametrize("n",ORDERS)
@pytest.mark.parametrize("label",(1,2,3))
def test_every_matched_family(n,label):
    row = json.loads((driver.ROOT/f"axes_return_{n}_{label}.json").read_bytes())
    q = DOC["results"][str(n)]["matched"][str(label)]
    assert max(abs(np.array(q["weighted_angular"])))<3.e-15
    assert max(q["weighted_norms"])<2.e-15
    for name in ("narrow","wide"):
        t = np.array(row["results"][name]["terms"])
        np.testing.assert_allclose(t[0],ar.swap(t[1]),rtol=1.e-6,atol=1.e-20)
        np.testing.assert_allclose(ar.matched(t,1,1),q[name]["equal"],rtol=1.e-7,atol=1.e-20)
        assert q[name]["later"]["pairs"]==194 and min(q[name]["later"]["minimum"])>0
        assert min(ar.quarter_bound(t))>0
        for a,b in ((1,0),(0,1),(.2,.9j),(.01j,1),(1,1j)):
            v = ar.matched(t,a,b)
            test = np.r_[-v[0]-v[6],-v[5]-v[11],v[12:]]/(abs(a)**2+abs(b)**2)
            assert np.all(test>=ar.quarter_bound(t)*(1-1.e-10))
            for j in (0,6):
                assert abs(v[j]-v[j+1:j+5].sum())<1.e-18


def test_contrary_individual_signs_and_resolution():
    a,b = [DOC["results"][str(n)]["matched"] for n in ORDERS]
    assert b["1"]["narrow"]["single"][0]>0
    assert b["3"]["narrow"]["single"][6]>0
    assert b["1"]["narrow"]["fractional_extra_loss"]==pytest.approx(.1731,abs=.0001)
    assert a["2"]["wide"]["mixed"][0]<0<b["2"]["wide"]["mixed"][0]
    assert all(r["3"]["narrow"]["mixed"][0]<0 for r in (a,b))


def test_transport_uses_both_integer_wave_numbers():
    seen = []
    class Grid:
        def jet(self,h,k):
            seen.append(k)
            return h
        def direct(self,h,k):
            return h
        def invert(self,h,k,z):
            return h
        def advect(self,*args):
            return 0.
    key = (-2,1)
    nodes = [(-2,),(1,),key]
    parts = {q:list(fo._splits(q)) for q in nodes}
    H = {q:np.ones(2) for q in nodes}
    fo._transport(Grid(),nodes,parts,H,(1j,1j),((1,0),(0,1)))
    assert set(seen)=={(0,-1),(1,0),(1,-1)}


def test_positive_sampled_brightness_on_same_inputs():
    d = json.loads((driver.ROOT/"axes_brightness.json").read_bytes())
    assert d["hashes"]["mixed_bends"]==DOC["hashes"]["mixed_bends"]
    for row in d["results"].values():
        assert row["base_min"]>0 and row["nodes"]==row["orders"][2]**2*row["orders"][3]
        assert .89<row["floor16"]<row["floor32"]<row["floor64"]<1
        # A looser, independent floor using three separately maximized terms.
        for div in (1,2,4):
            L,A,B = row["maxima"]
            assert 0 < 1-L/div-(A+B)/div**2 <= row[f"floor{16*div}"]


def test_exact_scaled_disks_on_released_coefficients():
    """Reconstruct all seven margins with rational arithmetic on the published decimals."""
    from fractions import Fraction as F
    d = json.loads(driver.TARGET.read_bytes(),parse_float=F)
    forms = dict(loss={0:-1,6:-1}, frame_loss={2:-1,8:-1},
                 loss_beyond_90_percent={0:-1,6:-1,2:F(9,10),8:F(9,10)},
                 current_loss={5:-1,11:-1},charge={12:1},em={13:1},shear={14:1})
    for block in d["results"].values():
        for q in block["quadratic"].values():
            for name,terms in forms.items():
                w = q["bounds"][name]["weights"]
                def coeff(i,j,k):
                    return sum(c*q["matrices"][h][i][j][k] for h,c in terms.items())
                for i in range(3):
                    diag = coeff(i,i,0)*w[i]
                    other = sum(w[j]*abs(coeff(i,j,k)) for j in range(3)
                                if i!=j for k in (0,1))
                    assert 99*diag > 101*other


def test_cubic_limit_and_radial_warning():
    def data(n,i):
        return json.loads((driver.ROOT/f"axes_return_{n}_{i}.json").read_bytes())["checks"]["cubic"]
    for n in ORDERS:
        assert abs(data(n,3)["growth"]-.00189656)<1.e-8
        assert data(n,3)["dipole"]<1.e-9
    assert data(16,2)["growth"]<0<data(24,2)["growth"]
    assert data(16,2)["dipole"]>100*data(24,2)["dipole"]
