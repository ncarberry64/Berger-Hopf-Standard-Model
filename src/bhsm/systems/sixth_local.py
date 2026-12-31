"""Mean forces from the local action through sixth order in the three waves.

The formal variables are the signed mode amplitudes. Each submultiset has
one coefficient even when a mode occurs several times. Reverse differentiation
of the degree-seven action supplies all sixth-order field tests. The unknown
sixth-order fields are excluded and belong in the original linear operator.
"""
import numpy as np

from . import triad as tr
from .deformation_gravity import _Series, _mul
from .fourth_optical import _splits
from .gap_metric import require


class _Index:
    """Give the existing square-free convolution a bounded multiset algebra.

    Here i & j means that their sum is outside the target and i | j returns
    the resulting index otherwise. The integer 0 is the empty index.
    """
    def __init__(self):
        self.products = {0:self}

    def __and__(self,other):
        return other not in self.products

    def __or__(self,other):
        return self.products[other]

    __rand__ = __and__
    __ror__ = __or__


def _indices(p):
    indices = {q:_Index() for q,_ in _splits(p)}
    indices[p] = _Index()
    for q,idx in indices.items():
        for a,b in _splits(q):
            indices[a].products[indices[b]] = idx
    return indices


def _constant(x,n):
    return _Series({0:np.broadcast_to(x,(n,*x.shape))})


def _geometry(bg,waves):
    ds = np.zeros((len(bg.y),3))
    ds[:,0] = bg.Sr
    base = dict(s=bg.S,ds=ds,f=np.ones_like(bg.S))
    jets = {i:tr.gravity._jets(bg.y,w,w.key,w.z) for i,w in waves.items()}
    return {k:_Series(({0:base[k]} if k in base else {}) | {i:x[k] for i,x in jets.items()})
            for k in next(iter(jets.values()))}


def _gradient(variables,top):
    return {k:v.grad[top] for k,v in variables.items() if top in v.grad}


def _gravity(bg,waves,top,degree,basis):
    v = _geometry(bg,waves)
    s,ds,st,f,df,b,db,q,dq,qt = v.values()
    eye = _constant(np.eye(3),len(bg.y))
    m,inv,dm,mt = tr.gravity._exp_metric(eye,q,dq,qt,degree)
    space = tr.gravity._space(s,ds,f,df,inv,dm,eye,bg.ell)
    # degree=2 in _kinetic returns the exact numerator. The velocities
    # start at degree one and require inverse lapse up through degree five.
    numerator = tr.gravity._kinetic(s,ds,st,f,b,db,m,inv,dm,mt,eye,2)
    one = _Series({0:f.c[0]})
    inverse = one
    for _ in range(degree-2):
        inverse = one+_mul(one-f,inverse)
    (space+_mul(numerator,inverse)).reverse()
    return tr.gravity._pair(bg,basis,_gradient(v,top),1)[:,0]


def _exp(q,eye,degree):
    power = out = eye
    for j in range(1,degree+1):
        power = (1/j)*_mul(q,power,"ik,kj->ij")
        out = out+power
    return out


def _maxwell(bg,waves,top,degree,tests,eye,eps):
    # The Maxwell time derivative and Gauss pair are linear. Their
    # coefficient vanishes when the output field is left out.
    base = dict(h=np.ones_like(bg.S),D=bg.D,B=bg.B)
    v = {k:_Series(({0:base[k]} if k in base else {}) | {i:getattr(w,k) for i,w in waves.items()})
         for k in ("h","q","b","D","B")}
    f,q,b,d,mag = v.values()
    flux = _mul(_mul(eps,d,"ijk,j->ik"),mag,"ik,k->i")
    quadratic = _mul(d,d,"i,j->ij")+_mul(mag,mag,"i,j->ij")
    metric = _exp(q,eye,degree)
    energy = .5*_mul(f,_mul(metric,quadratic,"ij,ij->"))-_mul(b,flux,"i,i->")
    energy.reverse()
    return tr.maxwell._pair(bg,tests,_gradient(v,top),1)[:,0]


def _comm(q,m,space=False):
    if space:
        return _mul(q,m,"ik,akj->aij")-_mul(m,q,"aik,kj->aij")
    return _mul(q,m,"ik,kj->ij")-_mul(m,q,"ik,kj->ij")


def _rotation(q,derivative,eps,degree,space=False):
    """Axial part of exp(Q/2) d exp(-Q/2), including time derivatives."""
    term = -.5*derivative
    total = _Series({})
    for j in range(2,degree+1):
        term = (.5/j)*_comm(q,term,space)
        if j%2==0:
            total = total+term
    return _mul(eps,total,"ijk,ajk->ai" if space else "ijk,jk->i")


def _operator(v,mu,degree,eye,eps):
    s,f,b,db,q,dq,qt,V,A = (v[k] for k in ("s","f","b","db","q","dq","qt","V","A"))
    triad = _mul(f,_exp(-.5*q,eye,degree),",ij->ij")
    shift = term = db.permute(1,0)
    for j in range(1,degree):
        term = (.5/j)*_comm(q,term)
        shift = shift+term
    space = _rotation(q,dq,eps,degree,True)
    time = _rotation(q,qt,eps,degree)
    omega = -.5*b+.25*(_mul(eps,shift,"ijk,jk->i")+time-_mul(b,space,"i,ij->j"))
    chi = .5*_mul(eye,triad,"ij,ij->")+.25*_mul(space,triad,"ij,ij->")
    return dict(rho=V+_mul(b,A,"i,i->"),mass=mu*_mul(f,s),chi=chi,
                spin=omega,orbit=-1*b,current=-1*_mul(triad,A,"ij,j->i"),stress=triad)


def _charged(bg,t,waves,top,op):
    """Signed ket and bra sources, with each nonempty operator split once."""
    out = []
    for j,target in enumerate(t.zero.rows):
        owner,side = divmod(j,2)
        value = 0.
        for idx,w in [(0,bg),*waves.items()]:
            if idx==0:
                rem = top
            else:
                rem = next(other for other,prod in idx.products.items() if prod is top)
            data = tr.spin.bilinear(w.bra[owner],target) if side else tr.spin.bilinear(target,w.ket[owner])
            values = {k:part.c[rem] for k,part in op.items() if rem in part.c}
            value += bg.w@tr.spin.contract({k:values.get(k,np.zeros_like(next(iter(part.c.values()))))
                                           for k,part in op.items()},data)
        out.append((-1)**owner*value)
    return np.concatenate(out)


def _pairs(bg,waves):
    """Physical bilinears of the two columns with opposite action signs."""
    all_waves = [(0,bg),*waves.items()]
    out = {k:{} for k in tr.spin.RANK}
    for i,left in all_waves:
        for j,right in all_waves:
            if i&j:
                continue
            key = i|j
            plus,minus = [tr.spin.bilinear(left.bra[a],right.ket[a]) for a in (0,1)]
            for k,row in out.items():
                row[key] = row.get(key,0)+(plus[k]-minus[k])
    return {k:_Series(row) for k,row in out.items()}


def _spin(bg,t,waves,top,degree,basis,eye,eps):
    v = _geometry(bg,waves)
    for key in ("V","A"):
        v[key] = _Series({0:getattr(bg,key)} | {i:getattr(w,key) for i,w in waves.items()})
    op = _operator(v,bg.mu,degree,eye,eps)
    charge = _charged(bg,t,waves,top,op)
    pairs = _pairs(bg,waves)
    energy = _Series({})
    for k,rank in tr.spin.RANK.items():
        energy = energy+_mul(op[k],pairs[k],(",->","i,i->","ij,ij->")[rank])
    energy.reverse()
    basis = dict(basis)
    for k in ("V","A"):
        basis[k] = getattr(t.test,k).reshape(len(bg.w),t.test.ix.size,-1).conj()
    out = sum(np.einsum("nic,nc,n->i",basis[k],x.reshape(len(bg.w),-1),bg.w,optimize=True)
              for k,x in _gradient(v,top).items())
    return out,charge


def drives(r,t,fields,p):
    """Return gravity, Maxwell and spin field rows plus the four matter rows."""
    key = (int(sum(np.sign(p))),0)
    require(tuple(sorted(p))==p and key==t.test.key and
            ((len(p) in (2,4,6) and key==tr.df.O) or (len(p)==5 and key==tr.df.A)),
            "mean through degree six or fifth primary")
    indices = _indices(p)
    top = indices.pop(p)
    waves = {idx:fields[q] for q,idx in indices.items()}
    bg = r.bg
    degree = len(p)+1
    z = tr.frequency(r.zs,p)
    basis = tr.gravity._tests(bg,t.test,key,z)
    eye = _constant(np.eye(3),len(bg.y))
    eps = _constant(np.cross(np.eye(3)[:,None],np.eye(3)),len(bg.y))
    loads = np.zeros((3,t.test.ix.size),complex)
    loads[0] = _gravity(bg,waves,top,degree,basis)
    loads[1] = _maxwell(bg,waves,top,degree,t.test,eye,eps)
    loads[2],charge = _spin(bg,t,waves,top,degree,basis,eye,eps)
    return loads,charge
