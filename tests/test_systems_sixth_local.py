"""Independent controls for the mean action through degree six."""
from types import SimpleNamespace as NS
from math import comb
import numpy as np
import pytest

from bhsm.systems import sixth_local as sl, triad as tr
from scripts import bhsm_fifth_action as fa, bhsm_fifth_third as f, bhsm_fourth_mean as fm


def test_inverse_lapse_degree_five():
    # With h=u and z=i, the sixth term of the uniform lapse row comes
    # entirely from d_f(-6 st^2/f). This needs the fifth inverse power.
    p=(-1,-1,-1,1,1,1)
    indices=sl._indices(p)
    top=indices.pop(p)
    one=np.ones(2)
    bg=NS(y=np.array([.4,.6]),S=one,Sr=0*one,w=one/2,gamma=2.,ell=.2)
    waves={}
    for key,idx in indices.items():
        zero=np.zeros((2,3))
        q=np.zeros((2,3,3))
        v=one if len(key)==1 else 0*one
        waves[idx]=NS(z=1j*len(key),key=(sum(key),0),u=v,ur=0*one,h=v,hr=0*one,
                      b=zero,br=zero,q=q,qr=q)
    jets=tr.gravity._jets(bg.y,waves[indices[(1,)]],(0,0),0.)
    basis={k:np.zeros((2,1,x.size//2)) for k,x in jets.items()}
    basis["f"][:]=1.
    value=sl._gravity(bg,waves,top,7,basis)
    np.testing.assert_allclose(value,-6*5*comb(6,3)/(2*bg.gamma),rtol=1.e-14)


def test_seventh_spin_operator():
    # A single formal amplitude. Compare with the direct ordered
    # Hamiltonian without reverse differentiation.
    p=(1,)*7
    indices=sl._indices(p)
    one=indices[(1,)]
    top=indices[p]
    rng=np.random.default_rng(139)
    n=4
    def draw(*dims):
        return rng.normal(size=(n,*dims))
    def sym():
        x=draw(3,3)
        return x+x.swapaxes(1,2)
    bg=NS(y=np.linspace(.15,.85,n),S=1+draw(),Sr=draw(),A=draw(3),V=draw(),mu=.7)
    w=NS(z=1.2+.06j,key=(1,0),u=draw(),ur=draw(),h=draw(),hr=draw(),A=draw(3),V=draw(),
         b=draw(3),br=draw(3),q=sym(),qr=sym())
    v=sl._geometry(bg,{one:w})
    for key in ("V","A"):
        v[key]=sl._Series({0:getattr(bg,key),one:getattr(w,key)})
    eye=sl._constant(np.eye(3),n)
    eps=sl._constant(np.cross(np.eye(3)[:,None],np.eye(3)),n)
    result=sl._operator(v,bg.mu,7,eye,eps)
    tr.spin._gradients(bg.y,w)
    check=tr.spin._ordered(bg,[w]*7)
    for key in ("stress","chi","spin","current"):
        np.testing.assert_allclose(result[key].c[top],check[key],atol=2.e-13,rtol=2.e-13)


@pytest.fixture(scope="module")
def history():
    a=fa.assets(16,1)
    a.t.key=(1,0)
    a.t.basis=None
    f.attach(a.r,a.fields,a.t,f.FIFTH,f.load(16,"return")[0])
    return a.r,fm.frame(a.r,a.sol),a.fields


def test_mixed_and_repeated_terms_against_fourth_archive(history):
    r,t,fields=history
    with np.load(f.fc.path("action_16.npz"),allow_pickle=False) as pack:
        for j in (0,11,19):
            x,y=sl.drives(r,t,fields,f.fm.QUARTETS[j])
            for out,key in ((x,"loads"),(y,"charge")):
                ref=pack[f"{key}_{j}"]
                assert np.all(np.linalg.norm(out-ref,axis=-1)<2.e-12*np.linalg.norm(ref,axis=-1))


def test_fifth_cross_and_population_balance(history):
    r,t,fields=history
    p=(-1,-1,-1,1,1,1)
    x,y=sl.drives(r,t,fields,p)
    z=tr.frequency(r.zs,p)
    outside=np.zeros(2,complex)
    for q,s in sl._splits(p):
        for j in (0,1):
            outside[j]+=r.bg.w@np.sum(fields[q].bra[j].rows.conj()*fields[s].ket[j].rows,axis=(1,2))
    np.testing.assert_allclose(-(t.left@(t.slope*y))/z,-outside,rtol=1.e-9)
    # Removing the fifth-order fields leaves a difference determined
    # independently by the quadratic action on primary and fifth waves.
    zero=tr.df.synthesize(t.test,np.zeros(t.test.ix.size,complex))
    tr.dm.attach(zero,t.zero,np.zeros_like(t.zero.diag,complex))
    without={k:zero if len(k)==5 else v for k,v in fields.items()}
    u,v=sl.drives(r,t,without,p)
    pairs=[[fields[q],fields[s]] for q,s in sl._splits(p) if len(q)==1]
    test=tr.copy(t.test)
    test.z=z
    dx,dy=tr.solve.sources(r.bg,test,t.zero,pairs)
    for a,b,c in ((x,u,dx),(y,v,dy)):
        assert np.linalg.norm(a-b-c)<2.e-11*np.linalg.norm(a)
