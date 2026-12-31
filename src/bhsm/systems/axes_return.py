"""First mixed correction to the mean on the two moving angular regions."""
from types import SimpleNamespace as NS
import numpy as np
from . import triad as tr, fourth_optical as fo, fourth_mean as fm
from . import charged_exchange as ce, field_exchange as fe, sixth_contrast as sc
from . import mixed_bends as mb, axis_reflection as ar
from .gap_metric import require

tc = ce.tc
AXES = (tr.df.A,)*3 + (tr.df.B,)*3


def both(waves, motion, p, f, m):
    waves[p], motion[p] = f, m
    if tr.reverse(p) != p:
        mirror = tr.df.select(f, None, reverse=True)
        mirror.ket, mirror.bra = f.bra, f.ket
        waves[tr.reverse(p)] = mirror
        motion[tr.reverse(p)] = tuple(x.conj() for x in m)


def odd(grid, column):
    """The primary pencil uses the same metric basis at cubic order."""
    _, h, q, b = tr.kin.first_order(grid, column)
    return {k: (h[k], q[k], b[k]) for k in (tr.df.A,tr.df.B)}


def mean_motion(grid, case):
    """Both mean metrics on one orbit grid before multiplying."""
    ix, w = case.test.ix, case.wave
    def evaluate(t, exchange):
        z, s, v = grid.orbit(t)
        y = abs(s if exchange else z)**2
        h, b, q = case.basis.evaluate(y.ravel())
        h = (h@w[ix.h]).reshape(y.shape)
        b = np.einsum("nki,k->ni", b, w[ix.b]).reshape(v.shape)
        q = np.einsum("nkij,k->nij", q, w[ix.q]).reshape(*v.shape, 3)
        if exchange:
            h, b = h.conj(), -b.conj()[..., [0, 2, 1]]
            q = q.conj()[..., [0, 2, 1], :][..., [0, 2, 1]]
        return h, q, tr.kin.dot(b, v)
    return [tuple(map(np.stack, zip(*(evaluate(t, swap) for t in grid.times))))
            for swap in (False, True)]


def groups(waves, key):
    return [[waves[q] for q in g] for g in fm.groupings(key) if len(g)>1]


def cubic(r, waves, motion, p):
    """Force A B B* with the same constrained primary pencil."""
    bg, d = r.bg, r.response.d
    z = tr.frequency(r.zs, p)
    t = tr.copy(r.first)
    t.z = z
    trans = tr.dm.transitions(bg, tr.df.A, z, 0, r.response.p.mode)
    base = NS(tests=t, trans=trans, matrix=tr.solve.field_matrix(bg,t),
              interaction=tr.dm.vertex(bg,t,trans))
    parts, charge = tr.solve.sources(bg,t,trans,groups(waves,p))
    local = parts.sum(axis=0)
    force, dip = tr.ret.condense(r,base,local,charge)
    raw = fo.source(r.grid,p,motion,r.zs,axes=AXES)
    force += fo.primary_load(r.grid,raw)
    x = tr.timing_series.forced(d,z,force[:,None])[:,0]
    field, wave = tr.ret.recover(r,base,x,local)
    y = x[:d.n]*d.scale[:d.n]
    defect = abs(trans.diag*y+base.interaction@wave+charge)
    return field, x, dict(spin=max(defect), dipole=abs(tr.timing_feedback.dipole(r.response,x,z)+dip),
                          equation=max(abs(z*(d.g@x)-d.h@x-force)), trace=raw[3])


def prepare(r, sol, i, mixed):
    """All nonempty proper subproducts of |A_i|²|B_i|²."""
    mb.extend(r)
    b = i+3
    key = (-b,-i,i,b)
    waves, motion = {}, {}
    f = odd(r.grid,r.ws[i-1])
    for k in (i,b):
        both(waves,motion,(k,),r.fields[k],f[AXES[k-1]])
    case = sol[(-i,i)]
    m1,m2 = mean_motion(r.grid,case)
    both(waves,motion,(-i,i),case.field,m1)
    both(waves,motion,(-b,b),ar.reflect(case.field),m2)
    for sign in (-1,1):
        case = mb.load(r, sign, ((i,i),), mixed, motions=True)[i,i]
        both(waves,motion,tuple(sorted((i,sign*b))),case.field,case.motion)
    p = (-b,i,b)
    field,x,checks = cubic(r,waves,motion,p)
    m = odd(r.grid,x)
    both(waves,motion,p,field,m[tr.df.A])
    both(waves,motion,(-i,i,b),ar.reflect(field),m[tr.df.B])
    require(set(waves)=={a for a,_ in fm.splits(key)}, "mixed product coverage")
    for q,w in waves.items():
        require(tuple(sum(np.sign(k)*np.array(AXES[abs(k)-1]) for k in q))==w.key and
                abs(tr.frequency(r.zs,q)-w.z)<1.e-12,"angular and temporal labels")
    d = r.response.d
    j = np.argmax(abs(r.ws[i-1][:d.n]))
    shift = -1j*(field.z-r.zs[i-1])*x[j]/r.ws[i-1][j]
    checks.update(growth=shift.real,phase=shift.imag)
    return waves, motion, key, checks


def quartic_drive(r,sol,waves,motion,key):
    """Force the common mean at the sum frequency, with no incoming solution."""
    lower = {}
    raw = fo.source(r.grid,key,motion,r.zs,lower=lower,axes=AXES)
    basis = sol[(-1,1)].basis
    load,direct,blocks,k = tr.kernel(r.grid,basis,[raw])
    sky = dict(load=load,direct=(direct+direct.T)/2,blocks=(blocks+blocks.swapaxes(1,2))/2,k=k)
    test = tr.copy(sol[(-1,1)].test)
    test.z = tr.frequency(r.zs,key)
    trans = tr.dm.transitions(r.bg,tr.df.O,test.z,r.orders[1])
    loads,charge = tr.solve.sources(r.bg,test,trans,groups(waves,key))
    return dict(loads_0=loads,charge_0=charge),sky,raw,lower


def measure(bg,zs,waves,keys,cut,count=96):
    """Local kinetic budgets, currents and three moving-volume contrasts."""
    means = ((),*keys)
    V, local = ce.profiles(bg,waves,means)
    current = tc.profiles(bg,waves,means)
    total = {p:bg.w@V[p] for p in means}
    result = {p:[] for p in keys}
    for high,b,j in ((True,cut,0),(False,1-cut,1)):
        _,budget = ce.cap(bg,zs,V,local,b,high,count,means)
        edge = tc.project(bg,current,b,high,count)
        _,_,flow,_,_ = tc.moving(edge,total,zs,high,means)
        for p in keys:
            k = budget[p][:,j]*(1 if high else -1)
            result[p].append([k[1],k[3]+k[5],k[6],k[8],k[10],flow[p][2]])
    w,obs = sc.coframe(bg,waves,True,keys)
    for p in keys:
        def contrast(x):
            def square(q):
                return sum((x[a]*x[b]).reshape(len(bg.w),-1).sum(axis=1)
                           for a,b in fm.splits(q))
            return bg.w@(w[()]*square(p)+sum(w[a]*square(b)
                        for a,b in fm.splits(p) if len(b)>1))
        shape = [contrast(obs[n]) for n in ("charge","em","shear")]
        result[p] = np.r_[np.ravel(result[p]),shape]
    return result


def delta(coef,zs,lapse,start=0):
    """Successive means on the common normal clock, including lapse cross terms."""
    T = 2*np.pi
    a,b,c = [tc.sp.primitive(coef,zs,lapse,T*(start+j)) for j in range(3)]
    return {p:((c[p]-2*b[p]+a[p])/T).real for p in coef}


def whole(bg, fields, key, grid, light):
    """Independent variation in both rigid shifts, including the optical matter."""
    G,M,S = np.einsum("i,ijk->jk",bg.w,fe.components(bg,fields,key)[:,:3])
    P = np.array([grid.average(light*q) for q in (grid.x,grid.y)])
    return np.array([G,M,S,P,G+M+S+P]).real


def matrix(parts,zs,reference,lapse):
    """Hermitian matrix of changes for arbitrary complex relative amplitudes."""
    out = np.zeros((len(parts[(-1,1)]),3,3),complex)
    for p in tr.BEATS:
        i,j = -p[0]-1,p[1]-1
        z = -2j*np.pi*tr.frequency(zs,p)/lapse
        value = parts[p]*reference[i]*reference[j]*(np.expm1(z)**2/z)
        out[:,i,j] = value
        out[:,j,i] = value.conj()
    return (out+out.swapaxes(1,2).conj())/2


def swap(x):
    """Exchange rows of oriented amounts, retaining whole contrasts."""
    return np.concatenate((x[6:12],x[:6],x[12:]),axis=0)


def sample(M,a,b):
    """B labels are the physical positive-psi coefficients."""
    def axis(x):
        return np.einsum("i,kij,j->k",x.conj(),M,x).real
    return axis(a)+swap(axis(b.conj()))


def sign_bounds(M):
    """Positive margins certify the expected signs by Hermitian diagonal dominance."""
    p = M[0]+M[6]
    f = M[2]+M[8]
    tests = dict(loss=-p, frame_loss=-f, loss_beyond_90_percent=.9*f-p,
                 current_loss=-M[5]-M[11], charge=M[12], em=M[13], shear=M[14])
    def check(x):
        other = x-np.diag(x.diagonal())
        diag = x.diagonal().real
        require(min(diag)>0,"positive diagonal")
        # Positive diagonal similarity preserves eigenvalues. Use an upper
        # bound on each modulus, also allowing 1% component variation.
        scale = 1/np.sqrt(diag)
        off = ((abs(other.real)+abs(other.imag))@scale)/scale
        bound = .99*diag-1.01*off
        return dict(lower=min(bound),eigenvalues=np.linalg.eigvalsh(x),
                    diagonal=diag,scaled_off_diagonal_sum=off,weights=scale)
    return {k:check(x) for k,x in tests.items()}


def matched(terms,a,b):
    """a,b are ratios to the specified 1/16 magnitudes."""
    x,y = abs(a)**2,abs(b)**2
    A,B,C,D = terms
    return A*x+B*y+C*x*x+swap(C)*y*y+D*x*y


def quarter_bound(terms):
    """Floor for each pair sum divided by x+y, with x,y in [0,1].

    Use x²+y² <= x+y and xy <= (x+y)/2.
    """
    A,B,C,D = terms
    def orient(v):
        return np.r_[-v[0]-v[6],-v[5]-v[11],v[12:]]
    a,b,c,d = map(orient,(A,B,C,D))
    return np.minimum(a,b)+np.minimum(c,0)+np.minimum(d,0)/2


def later(row, width, count=195):
    """One launch at reference/64, no restart, on the clock of the joint mean."""
    i = row["label"]
    p,q,u,k = (-i,i),(-i-3,i+3),(-i,-i,i,i),(-i-3,-i,i,i+3)
    zs = np.asarray(row["frequency"])@[1.,1j]
    n,L = row["lapse"]
    rate = {():n,p:L,q:L}
    scale = row["amplitudes"][i-1]
    coef = dict(zip((p,q,u,k),np.array(row["results"][width]["coefficients"]),strict=True))
    def one(j):
        v = delta(coef,zs,rate,j)
        return np.stack([v[key]*scale**len(key) for key in coef])
    require(np.allclose(one(0),row["results"][width]["terms"],rtol=5e-8,atol=1.e-21),
            "mean clock reconstruction")
    series = np.array([one(j) for j in range(count-1)])
    series *= np.array([1/16,1/16,1/256,1/256])[None,:,None]
    floors = np.array([quarter_bound(s) for s in series])
    return dict(pairs=count-1, minimum=np.min(floors,axis=0),at=np.argmin(floors,axis=0)+1,
                last_equal=matched(series[-1],1,1))


def pulses(parts,zs,reference,lapse,a,b,count=4096):
    """Duration of simultaneous positive rates on the two common intervals."""
    from scipy.optimize import brentq
    exponents,values = [],[]
    for p,v in parts.items():
        z = -1j*tr.frequency(zs,p)/lapse
        mult = 1 if tr.reverse(p)==p else 2
        row = mult*(v*tc._factor(p,a*reference)+swap(v)*tc._factor(p,b.conj()*reference))
        exponents.append(z)
        values.append(row)
    z = np.array(exponents)
    values = np.array(values)
    # Every torque column is its time primitive, differentiated here.
    slopes = values*z[:,None]
    end = 4*np.pi
    t = np.linspace(0,end,count+1)
    y = (np.exp(t[:,None]*z)@slopes).real
    roots = {}
    for j in (0,2,3,5,6,8,9,11):
        def rate(tau):
            return (np.exp(tau*z)@slopes[:,j]).real
        idx = np.flatnonzero(np.diff(np.signbit(y[:,j])))
        roots[j] = [brentq(rate,t[h],t[h+1]) for h in idx]
    edges = np.unique([0.,end,*sum(roots.values(),[])])
    mid = (edges[1:]+edges[:-1])/2
    rates = (np.exp(mid[:,None]*z)@slopes).real
    def fraction(*idx):
        return np.diff(edges)[(rates[:,idx]>0).all(axis=1)].sum()/end
    return dict(rotation=fraction(0,6),frame=fraction(2,8),lorentz=fraction(3,9),
                current=fraction(5,11),both_measures=fraction(0,5,6,11),
                endpoint=(np.expm1(end*z)@values).real,
                rotation_turns=[roots[j] for j in (0,6)])
