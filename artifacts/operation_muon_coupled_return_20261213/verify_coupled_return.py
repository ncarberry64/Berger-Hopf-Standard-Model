"""Covariant angular response and constrained field tests on incoming-hi.

One time-slice Green identity with all twelve angular gauge components.
Temporal, radial, Higgs and moving-source terms stay explicit.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import platform
import sys
import sysconfig

parser = argparse.ArgumentParser()
parser.add_argument("--site-packages", required=True)
parser.add_argument("--output", required=True)
args = parser.parse_args()
assert sys.flags.isolated and sys.flags.no_site and __debug__
runtime = Path(sys.base_prefix).resolve()
site = Path(args.site_packages).resolve()
assert site.is_relative_to(runtime) and site.name == "site-packages"
assert all(Path(f).resolve().is_relative_to(runtime) for f in sys.path)
for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
sys.dont_write_bytecode = True
if sys.platform == "win32":
    win = sys.getwindowsversion()
    arch = {"win-amd64": "AMD64", "win-arm64": "ARM64", "win32": "x86"}[sysconfig.get_platform()]
    platform._uname_cache = platform.uname_result(
        "Windows", "", f"{win.major}.{win.minor}", f"{win.major}.{win.minor}.{win.build}", arch)


def hook(event, _):
    if event in ("subprocess.Popen", "os.system", "socket.connect", "socket.getaddrinfo"):
        raise RuntimeError(event)


sys.addaudithook(hook)
root = Path(__file__).resolve().parents[2]
p = root / "artifacts/operation_muon_incominghi_20261120/evidence"
manifest = (p / "SHA256SUMS").read_bytes()
assert hashlib.sha256(manifest).hexdigest() == "7f527c2a7a507afc078b36b38e2bac54383a96c539cb5d4b1fd6978eefd18c9b"
assert len(manifest.splitlines()) == 57
for line in manifest.decode().splitlines():
    digest, rel = line.split("  ", 1)
    path = (p / rel).resolve()
    assert path.is_relative_to(p) and hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(site), str(p)]
import numpy as np
from numpy.linalg import norm, solve
from source_retained_magnetic import wall_data

from native_n0_action_builder import ns
hist = np.load(p/"incoming_history.npz",allow_pickle=False)
raw = hist["hi_raw_fields"]
wall = ns["wall"]
cc = ns["cf"]
coeff = ns["normalization"]
action = np.load(p/"native_n0_coupled_static.npz",allow_pickle=False)


from numpy.polynomial import legendre as lp
from source_action_magnetic_kernel import bracket, curvature, curvature_first, curvature_second, FieldJet
from scipy.linalg import solve as symmetric_solve

previous = root/"artifacts/operation_muon_central_return_20261213/RESULT.json"
assert hashlib.sha256(previous.read_bytes()).hexdigest()=="8919ebc2164bb7e244527642080e9de4f098c4e8b07c8c5e7106afebbf62ecbf"
prev = json.loads(previous.read_text())
h = prev["material_speeds"]["roots"][1]
length = wall-h
central = np.array([3,7,11])
diagonal = np.array([0,5,10])


def sample(rho):
    vals = cc(raw,rho)
    U,D = ns["radial"](rho)
    base = np.einsum("ri,ijk->rjk",U,raw[100:180].reshape(4,5,4))
    bt = np.einsum("ri,ijk->rjk",U,raw[180:260].reshape(4,5,4))
    br = np.einsum("ri,ijk->rjk",D,raw[100:180].reshape(4,5,4))
    for j,t in enumerate((base,bt,br)):
        t[:,2:] += (vals[:,5+j]-(j==0))[:,None,None]*np.sqrt(8)*np.eye(3,4)
    return vals,base,bt,br


def weights(rho):
    vals,base,bt,br = sample(rho)
    e,r,d,k,s = vals[:,:5].T
    A = coeff*(r-e*s*s)
    T = coeff*e*s
    # Linear map of the twelve angular components into the three curvatures.
    m = len(rho)
    full = FieldJet(*(a[:,None] for a in (base,bt,br)),np.zeros((m,1,3,5,4)))
    I = np.eye(20,dtype=complex)[8:].reshape(12,5,4)
    zero = np.zeros_like(I)
    def form(d):
        z = (I,zero,zero,np.zeros((12,3,5,4)))
        return FieldJet(*(a[None] if d==0 else a[:,None] for a in z))
    u = form(0)
    many = FieldJet(*(np.broadcast_to(getattr(u,k),(m,)+getattr(u,k).shape[1:]) for k in ("value","time","radial","angular")))
    J = curvature_first(full,many)[-1].real.reshape(m,12,12)
    F = curvature(full)[-1].real.reshape(m,12)
    H = curvature_second(form(1),form(0))[-1].real.reshape(12,12,12)
    direct = J @ J.transpose(0,2,1)
    contact = np.einsum("rc,abc->rab",F,H)
    W = (coeff*d)[:,None,None]*(direct+contact)
    def ad(a):
        return bracket(a[:,None,None,:],I[None,:,2:]).real.reshape(m,12,12).transpose(0,2,1)
    return A,T,W,ad(base[:,1]),ad(base[:,0]),F,coeff*d,contact


def trial(n,m,detail=False):
    t,w = lp.leggauss(m)
    rho = h+(1+t)*length/2
    w *= length/2
    A,T,W,G,Gt,F,d,contact = weights(rho)
    J = lp.legvander(t,n-1)
    dJ = lp.legval(t,lp.legder(np.eye(n))).T
    # Column zero is the constant wall lift. Others have zero trace.
    Y = np.column_stack([np.ones(m),(1-t[:,None])*J/2])
    Yp = np.column_stack([np.zeros(m),((1-t[:,None])*dJ-J)/length])
    def block(y,z,B):
        q = (y[:,:,None]*z[:,None,:]).reshape(m,-1)
        M = q.T @ (w[:,None]*B.reshape(m,144))
        return M.reshape(n+1,n+1,12,12).transpose(0,2,1,3).reshape(12*(n+1),-1)
    D = (Yp.T*(w*A)) @ Yp
    S = block(Yp,Y,A[:,None,None]*G)
    M = np.kron(D,np.eye(12))+S+S.T+block(Y,Y,W-A[:,None,None]*(G @ G))
    X = -symmetric_solve(M[12:,12:],M[12:,:12],assume_a="pos")
    P = M[:12,:12]+M[:12,12:] @ X
    c = np.vstack([np.eye(12),X]).reshape(n+1,12,12)
    if detail:
        return c,P
    return dict(n=n,m=m,P=P,symmetric=norm(P-P.T),central_error=norm(P[central,:]-prev["frozen_primal_dual"][-1]["upper"]*np.eye(12)[central]),
          equation_error=norm(M[12:,:12]+M[12:,12:] @ X),condition=np.linalg.cond(M[12:,12:]))



def evaluate(c,rho):
    t = 2*(rho-h)/length-1
    n = len(c)-1
    J = lp.legvander(t,n-1)
    dJ = lp.legval(t,lp.legder(np.eye(n))).T
    Y = np.column_stack([np.ones(len(t)),(1-t[:,None])*J/2])
    Yp = np.column_stack([np.zeros(len(t)),((1-t[:,None])*dJ-J)/length])
    return np.einsum("ij,jab->iab",Y,c),np.einsum("ij,jab->iab",Yp,c)


def ports(P):
    s = np.load(p/"native_patch_first_jet/formed_n0_wall_spin_transfer.npz",allow_pickle=False)
    f = np.load(p/"native_patch_first_jet/formed_n0_equal_local_field_test.npz",allow_pickle=False)
    g = s["spin_gap_covector"]
    ind = np.r_[np.arange(8,20),np.arange(4)]
    K = action["KH20"][np.ix_(ind,ind)]
    D = K.copy()
    D[:12,:12] -= P
    data = wall_data(raw)
    q = data["charge"]/norm(data["charge"])
    aligned = np.r_[np.zeros(8),q,np.zeros(4)]
    central_ax = np.eye(16)[11]
    phase = np.load(p/"native_patch_first_jet/formed_higgs_invariant_companion.npz")["invariant_companion"]
    legs = np.linalg.eigh(P)[1]
    n = np.r_[legs[:,0],np.zeros(4)]
    if n[10]<0:
        n = -n
    trace = np.zeros(16)
    trace[diagonal] = 1/np.sqrt(3)
    B = f["field_covector"]
    left = solve(D.T,g)
    tests = {}
    for label,port in zip(("central","aligned","negative"),(central_ax,aligned,n)):
        u = solve(D,port)
        ratio = g @ u/(port @ u)
        tests[label] = dict(gap_per_force=float(g @ u),held_trace_slope=float(ratio),
          reduced_B3_per_force=float(B[2] @ u),Higgs_current_per_force=float(phase @ u),
          H_amplitude_per_force=float(raw[260:264] @ u[12:]/norm(raw[260:264])),
          held_time_contact=(action["KH20"][4:8,ind] @ u).tolist(),
          right_error=float(norm(D @ u-port)),dual_error=float(abs(g @ u-left @ port)),
          column=u.tolist())
    return dict(condition=float(np.linalg.cond(D)),negative_column=n.tolist(),
        residual_spin_covector=left.tolist(),primal_trace_rotation=float(norm(n-trace)),
        overlap_with_aligned=float(n @ aligned),bare_current_overlap=float(n @ g),
        adjoint_overlap=float(n @ left),sheet_coupling_H=float(norm(K[12:] @ n)),
        eigenvalues=np.linalg.eigvalsh(D).tolist(),tests=tests)


def constraint(c,P):
    ret = ports(P)
    rho = np.linspace(h,wall,129)
    vals,a,at,ar=sample(rho)
    e,r,d,k,s = vals[:,:5].T
    Y,DY = evaluate(c,rho)
    A,T,W,G,Gt,F,_,_=weights(rho)
    field=a[:,2:]
    X = at[:,2:]+bracket(a[:,0,None],field).real
    Z = ar[:,2:]+bracket(a[:,1,None],field).real
    pi = (coeff*e)[:,None,None]*(X-s[:,None,None]*Z)
    ps = T[:,None,None]*X+A[:,None,None]*Z
    dT = Gt @ Y
    dR = DY+G @ Y
    dpi=(coeff*e)[:,None,None]*(dT-s[:,None,None]*dR)
    dps=T[:,None,None]*dT+A[:,None,None]*dR
    def product(u,col):
        y=col.transpose(0,2,1).reshape(len(rho),12,3,4)
        return bracket(u[:,None],y).real.sum(axis=2).transpose(0,2,1)
    gauss = product(field,dpi)-product(pi,Y)
    radial = product(ps,Y)-product(field,dps)
    ans={}
    for name,col in [("negative",ret["negative_column"]),("aligned",ret["tests"]["aligned"]["column"]),
                     ("central",ret["tests"]["central"]["column"])]:
        u=np.array(col)[:12]
        ans[name]=[float(np.max(norm(q @ u,axis=1))) for q in (gauss,radial)]
    return dict(columns=ans,unrestricted_G=float(norm(gauss)),unrestricted_R=float(norm(radial)),
              direct_wall_error=float(norm(A[-1]*dR[-1]-P)))



from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.interpolate import BarycentricInterpolator
from native_n0_action_builder import hg

# Angular gauge variations with temporal and normal variations separated.
# All remaining terms in their equations are checked independently below.
def angular_coeffs(count):
    cheb=np.polynomial.chebyshev
    t=cheb.chebpts2(count+1)
    rho=h+length*(t+1)/2
    A,T,W,G,Gt,_,_,_=weights(rho)
    vals=cc(raw,rho)
    Z=coeff*np.sqrt(vals[:,0]*vals[:,1])
    shape=(len(rho),144)
    packed=np.column_stack([A,T,Z,W.reshape(shape),G.reshape(shape),Gt.reshape(shape)])
    c=cheb.chebfit(t,packed,count)
    c0=c.copy()
    quot,rem=cheb.chebdiv(c[:,0],[length/2,length/2])
    c[:,0]=np.r_[quot,0.]
    # Deterministic Chebyshev-Lobatto interpolation without random weights.
    ww=(-1.)**np.arange(count+1)
    ww[[0,-1]]*=.5
    interp=BarycentricInterpolator(rho-h,cheb.chebval(t,c).T,wi=ww)
    def sample_at(d):
        val=interp(d)
        A,T,Z=val[:3]
        W,G,Gt=val[3:].reshape(3,12,12)
        return A,T,Z,W,G,Gt
    probe=np.linspace(0,length,231)
    Ah,Th,Wh,Gh,th,*_=weights(h+probe)
    C=interp(probe)
    assert np.max(abs(C[:,0]*probe-Ah))<2e-10
    assert np.max(abs(C[:,3:].reshape(-1,3,12,12)-np.stack([Wh,Gh,th],axis=1)))<2e-10
    return sample_at,cheb.chebval(-1,cheb.chebder(c0))*2/length


eye=np.eye(12)
def flow(profile,z,cut=1e-6,tol=3e-12,trajectory=False):
    fn,deriv=profile
    slope,T,Z,W,G,Gt=fn(0.)
    U=z*eye+Gt
    P0=Z*U
    df=deriv[2]*U+Z*deriv[-144:].reshape(12,12)
    P1=(slope*(W+P0 @ G-G @ P0)+2*Z*df @ U) @ solve(slope*eye+2*Z*U,eye)
    def ode(d,flat):
        a,t,zz,w,g,gt=fn(d)
        V=z*eye+gt
        P=flat.reshape(12,12)
        return (w+P @ g-g @ P+(zz*zz*(V @ V)-P @ P+t*(P @ V-V @ P))/(d*a)).ravel()
    res=solve_ivp(ode,(cut,length),(P0+cut*P1).ravel(),method="DOP853",
                  rtol=tol,atol=tol*.1,dense_output=trajectory)
    assert res.success
    P=res.y[:,-1].reshape(12,12)
    if trajectory:
        return P,res.sol
    return P


ind=np.r_[np.arange(8,20),np.arange(4)]
H=hg.higgs_blocks(raw)
assert norm(H["K"]-action["KH20"])<2e-12
def wall_op(P,z):
    allrows=(H["K"]+z*(H["B"]-H["B"].T)-z*z*H["M"])[:,ind]
    val=allrows[ind].copy()
    val[:12,:12]-=P
    return val,allrows[4:8]




def secular(profile,cut=1.e-6,tol=3.e-12):
    def dettest(z):
        P=flow(profile,z,cut,tol)
        D,_=wall_op(P,z)
        # Sign-preserving scalar with no determinant rescaling issue.
        return np.linalg.slogdet(D)[0]*np.linalg.svd(D,compute_uv=False)[-1]
    return brentq(dettest,.5,.8,xtol=4.e-14)

def incident():
    q=wall_data(raw)["charge"]
    return np.r_[np.zeros(8),q/norm(q),np.zeros(4)]

def root_data(profile,z,cut=1e-7,tol=3.e-13):
    P,at=flow(profile,z,cut,tol,True)
    D,tm=wall_op(P,z)
    U,S,Vt=np.linalg.svd(D)
    right=Vt[-1]*np.sign(Vt[-1,10])
    left=U[:,-1]*np.sign(U[10,-1])
    spin=np.load(p/"native_patch_first_jet/formed_n0_wall_spin_transfer.npz")["spin_gap_covector"]
    return at,D,right,left,dict(rate=float(z),next_sigma=float(S[-2]),right=right.tolist(),
        left=left.tolist(),right_error=float(norm(D @ right)),left_error=float(norm(D.T @ left)),
        held_time_contact=(tm @ right).tolist(),held_time_norm=float(norm(tm @ right)),
        central_in=float(left[11]),aligned_in=float(left @ incident()),spin_out=float(spin @ right),
        Hrad=float(right[12:] @ raw[260:264]/norm(raw[260:264])))


def source_constraints(profile,at,z,w0,cut):
    def ode(t,f):
        d=length*np.exp(t)
        a,T,Z,W,G,Gt=profile[0](d)
        V=z*eye+Gt
        P=at(d).reshape(12,12)
        M=(P-T*V)/a-d*G
        return M @ f
    tlim=np.log(cut/length)
    n=169
    sol=solve_ivp(ode,(0,tlim),w0[:12],method='DOP853',rtol=1.e-12,atol=1.e-14,
                  t_eval=np.linspace(0,tlim,n))
    assert sol.success
    x=sol.y.T.reshape(n,3,4)
    d=length*np.exp(sol.t)
    vals,a,atbase,ar=sample(h+d)
    e,r,mag,k,s=vals[:,:5].T
    base=a[:,2:]
    # Reconstruct from the original constitutive law (common normalization).
    U=atbase[:,2:]+bracket(a[:,0,None],base).real
    V=ar[:,2:]+bracket(a[:,1,None],base).real
    pi=(coeff*e)[:,None,None]*(U-s[:,None,None]*V)
    ps=s[:,None,None]*pi+(coeff*r)[:,None,None]*V
    dp=np.einsum("nij,nj->ni",at(d).T.reshape(n,12,12),sol.y.T).reshape(n,3,4)
    dt=z*x+bracket(a[:,0,None],x).real
    A=(coeff*(r-e*s*s))[:,None,None]
    dr=(dp-(coeff*e*s)[:,None,None]*dt)/A
    dpi=(coeff*e)[:,None,None]*(dt-s[:,None,None]*dr)
    G=(bracket(x,pi)+bracket(base,dpi)).real.sum(axis=1)
    R=-(bracket(x,ps)+bracket(base,dp)).real.sum(axis=1)
    return x,G,R,dr,d



def backward_dual(profile,end,tol):
    # Log distance removes the 1/(rho-h) from the conjugate system.
    def ode(u,z):
        d=length*np.exp(u)
        a,_,_,W,G,_=profile[0](d)
        K,F=z.reshape(2,12,12)
        return np.stack([F/a-d*G @ K,d*(W @ K-G @ F)]).ravel()
    sol=solve_ivp(ode,(0.,-end),np.stack([0*eye,-eye]).ravel(),
                  method="DOP853",rtol=tol,atol=tol*.1,dense_output=True)
    assert sol.success
    return sol



def volume_rows(rho,w,K):
    n=len(rho)
    A,T,W,G,Gt,_,_,_=weights(rho)
    e,r,_,_,s=cc(raw,rho+1e-21j)[:,:5].T
    Ap=(coeff*(r-e*s*s)).imag/1.e-21
    # The radial frame and its derivatives are from the archived raw basis.
    U,D=ns["radial"](rho)
    Uj,Dj=ns["radial"](rho+1.e-20j)
    D2=Dj.imag/1.e-20
    assert np.max(abs(Uj.imag/1.e-20-D))<1.e-10
    Gp=bracket((D @ raw[100:180].reshape(4,20)[:,4:8])[:,None,None,:],
               eye.reshape(1,12,3,4)).real.reshape(n,12,12).transpose(0,2,1)
    # Strong angular Euler operator L on all 48 test columns.
    zero=W-Ap[:,None,None]*G-A[:,None,None]*(Gp+G @ G)
    one=-Ap[:,None,None]*eye-2*A[:,None,None]*G
    volume=np.zeros((12,48))
    for k in range(4):
        L=U[:,k,None,None]*zero+D[:,k,None,None]*one-(A*D2[:,k])[:,None,None]*eye
        volume[:,k*12:(k+1)*12]=np.einsum("i,iba,ibc->ac",w,K,L)

    # The saved time jet also moves the coframe part of the connection.
    # This is a fifth radial function, outside the four independent columns.
    cheb=np.polynomial.chebyshev
    lo=prev["material_speeds"]["roots"][0]
    width=wall-lo
    nodes=cheb.chebpts2(65)
    radii=lo+width*(1+nodes)/2
    cp=cheb.chebfit(nodes,cc(raw,radii+1.e-20j)[:,6].imag/1.e-20,64)
    f=cc(raw,rho)[:,6]
    fr=cc(raw,rho+1.e-20j)[:,6].imag/1.e-20
    frr=cheb.chebval((rho-lo)*2/width-1,cheb.chebder(cp))*2/width
    frame=(f[:,None,None]*zero+fr[:,None,None]*one-(A*frr)[:,None,None]*eye)
    jet=np.einsum("i,iba,ib->a",w,K,np.sqrt(8)*frame[:,:,diagonal].sum(axis=2))
    return volume,jet


def source_response(c,profile,order=64,depth=44,m=24,tol=1.e-13):
    out=backward_dual(profile,depth,tol)
    F0=out.y[:,-1].reshape(2,12,12)[1]
    M=-F0.T
    Yh=evaluate(c,np.array([h]))[0][0]
    inverse_error=norm(M @ Yh-eye)
    # On the middle interval, the regular left test gives the right trace.
    ins,Qh,err=middle(order,depth,tol)
    sv=np.linalg.svd(Qh,compute_uv=False)
    assert sv[-1]>.03
    h1=prev["material_speeds"]["roots"][0]
    step=2.
    def points(stop):
        q,w=lp.leggauss(m)
        u=(np.arange(-depth,stop,step)[:,None]+(1+q)*step/2).ravel()
        return u,np.tile(w,len(u)//m)*step/2
    u,wout=points(0.)
    d=length*np.exp(u)
    wout*=d
    K=out.sol(u).T.reshape(-1,2,12,12)[:,0]
    outer,fout=volume_rows(h+d,wout,K)
    yout=evaluate(c,h+d)[0]
    reaction,_=volume_rows(h+d,wout,yout)
    u,win=points(depth)
    rho=h1+(h-h1)*(np.tanh(u/2)+1)/2
    small=np.exp(-abs(u))
    win*=(h-h1)*small/(1+small)**2
    Y=ins.sol(u).T.reshape(-1,2,12,12)[:,0]
    inner,fin=volume_rows(rho,win,Y)
    base,der=ns["radial"](np.array([h,wall]))
    # Coefficients multiplying a source on each interval, computed without
    # the field value at either endpoint. Trace values below are checks.
    from_inside=solve(Qh.T,inner)
    entering=M @ from_inside
    volume=outer
    direct=np.kron(base[-1],eye)
    residual=entering-volume-direct
    # Test the independent spatial conormal as well as the value.
    aw,_,_,Gw,*_=weights(np.array([wall]))
    Hwall,Yp=evaluate(c,np.array([wall]))
    P=aw[0]*(Yp[0]+Gw[0] @ Hwall[0])
    contact=aw[0]*(np.kron(der[-1],eye)+Gw[0] @ direct)
    flux_error=norm(-P @ (entering-volume)+reaction+contact)
    at_h=norm(from_inside-np.kron(base[0],eye))
    wrong_transpose=norm(M @ solve(Qh,inner)-volume-direct)
    # Static sheet equation for the four real scalar components. Collect
    # the rate and source terms in the independent scalar RHS.
    spin=np.load(p/"native_patch_first_jet/formed_n0_wall_spin_transfer.npz")["spin_gap_covector"]
    sheet=H["K"][np.ix_(ind,ind)]
    scalar=solve(sheet[12:,12:].T,spin[12:])
    g=spin[:12]-sheet[12:,:12].T @ scalar

    interior_left=solve(Qh,M.T @ g)
    left_in=Y @ interior_left
    left_out=-K @ g
    J_inner=np.sqrt(win @ np.sum(left_in**2,axis=1))
    J_outer=np.sqrt(wout @ np.sum(left_out**2,axis=1))
    j=np.hypot(J_inner,J_outer)
    w0=M.T @ g
    a=norm(w0)
    left_error=norm(interior_left @ inner-g @ outer-g @ direct)
    split=np.sqrt(win @ (left_in**2)+wout @ (left_out**2))
    pieces=[]
    index=np.arange(80).reshape(4,5,4)[:,2:,:].ravel()
    act=action["lift84x20"][index,4:]
    drive=np.load(p/"native_patch_first_jet/formed_n0_equal_local_field_test.npz")
    for label in ["central","H_aligned"]:
        wv=drive[label+"_wall_response"]
        x=act @ wv
        # These two old controls apply gauge tractions only. Their
        # specified scalar load is zero, independently of the measured
        # wall column. The physical scalar force is left unassigned.
        rhs=np.zeros(4)
        assert norm(sheet[12:] @ wv-rhs)<2.e-10
        ext=g @ entering @ x
        bulk=-g @ volume @ x
        extra=scalar @ rhs
        exact=spin @ wv
        pieces.append(dict(case=label,middle=float(ext),outer=float(bulk),scalar_RHS=float(extra),
            observed=float(exact),difference=float(ext+bulk+extra-exact)))
    rate=hist["hi_raw_coordinate_time_derivative"]
    u=rate[100+index]
    frame_in=M @ solve(Qh.T,fin)
    rate_in=entering @ u+frame_in
    rate_out=-outer @ u-fout
    predicted=rate_in+rate_out
    onwall=wall_data(raw+1j*1e-20*rate)
    measured=onwall["connection"][2:].imag.ravel()/1.e-20
    deltaH=rate[260:264]
    Hload=sheet[12:] @ np.r_[measured,deltaH]
    moving=dict(wall_values=predicted.tolist(),field_error=float(norm(predicted-measured)),
        middle=float(g @ rate_in),outer=float(g @ rate_out),sheet=float(scalar @ Hload),
        coordinate_partial=float(g @ predicted+scalar @ Hload),
        direct_partial=float(spin @ np.r_[measured,deltaH]))
    return dict(saved_moving_jet=moving,spatial_conormal_error=float(flux_error),
        depth=depth,rule=m,fit_error=err,middle_flux=Qh.tolist(),middle_singular_values=sv.tolist(),
        middle_condition=float(sv[0]/sv[-1]),middle_trace_error=float(at_h),
        wrong_transpose_error=float(wrong_transpose),independent_left_error=float(left_error),
        dual_middle_L2=float(J_inner),dual_outer_L2=float(J_outer),
        source_components_L2=split.tolist(),source_only_coefficients=(interior_left @ inner-g @ outer).tolist(),
        middle_initial_dual=interior_left.tolist(),wronskian_error=float(inverse_error),
        recovered_48_error=float(norm(residual)),max_error=float(abs(residual).max()),
        M=M.tolist(),edge_weight=w0.tolist(),scalar_weight=scalar.tolist(),effective_g=g.tolist(),
        trial_bulk_weights=(-g @ volume).tolist(),bulk_dual_L2=float(j),edge_dual_norm=float(a),
        gauge_parts=dict(central=float(norm(w0[central])),weak=float(norm(w0.reshape(3,4)[:,:3]))),
        examples=pieces)



def midpoint_profile(n):
    cheb=np.polynomial.chebyshev
    h1=prev["material_speeds"]["roots"][0]
    L=h-h1
    t=cheb.chebpts2(n+1)
    A,T,W,G,Gt,_,_,_=weights(h1+(t+1)*L/2)
    shape=(n+1,144)
    c=cheb.chebfit(t,np.column_stack([A,W.reshape(shape),G.reshape(shape)]),n)
    quot,rem=cheb.chebdiv(c[:,0],[L/8,0.,-L/8])
    c[:,0]=np.r_[quot,0.,0.]
    ww=(-1.)**np.arange(n+1)
    ww[[0,-1]]*=.5
    interp=BarycentricInterpolator(t,cheb.chebval(t,c).T,wi=ww)
    u=np.linspace(-1,1,257)
    a,b,w,g,*_=weights(h1+(u+1)*L/2)
    pv=interp(u)
    error=max(np.max(abs(a-pv[:,0]*(1-u*u)*L/4)),
        np.max(abs(w-pv[:,1:145].reshape(-1,12,12))),np.max(abs(g-pv[:,145:].reshape(-1,12,12))))
    return interp,float(error)


def middle(n,depth=44,tol=1e-13):
    h1=prev["material_speeds"]["roots"][0]
    L=h-h1
    fn,err=midpoint_profile(n)
    def ode(u,state):
        small=np.exp(-abs(u))
        scale=L*small/(1+small)**2
        val=fn(np.tanh(u/2))
        W,G=val[1:].reshape(2,12,12)
        y,Q=state.reshape(2,12,12)
        return np.stack([Q/val[0]-scale*G @ y,scale*(W @ y-G @ Q)]).ravel()
    sol=solve_ivp(ode,(-depth,depth),np.stack([eye,eye*0]).ravel(),method="DOP853",
                  rtol=tol,atol=tol*.1,dense_output=True)
    assert sol.success
    return sol,sol.y[:,-1].reshape(2,12,12)[1],err


def diagnose(profile,other):
    cut=1.e-7
    z=secular(profile,cut,3.e-13)
    compare=secular(other,2.e-6,3.e-12)
    at,D,right,left,r=root_data(profile,z)
    x,gauss,radial,dr,d=source_constraints(profile,at,z,right,cut)
    a,_,Z,*_=profile[0](0.)
    exponent=2*z*Z/a
    scaled=np.abs(x[:,2,3])/d**exponent
    gaps=[]
    for step in [1.e-4,5.e-5]:
        def eval_row(t):
            return left @ wall_op(flow(profile,t,cut,3.e-13),t)[0] @ right
        deriv=(eval_row(z-2*step)-8*eval_row(z-step)+8*eval_row(z+step)-eval_row(z+2*step))/(12*step)
        gaps.append(float(deriv))
    assert abs(z-compare)<2.e-10
    assert 0<exponent<.5 and min(scaled[-8:])>.001
    assert max(r["left_error"],r["right_error"])<2.e-10 and r["next_sigma"]>.01
    assert abs(r["spin_out"])>.001 and abs(r["aligned_in"])>.01
    assert max(norm(gauss,axis=1))>2.e-10
    return dict(candidate=r,rate_change=abs(z-compare),finite_difference_slopes=gaps,
        central_exponent=float(exponent),central_energy_integral_power=float(2*exponent-1),
        cut=cut,outer_corner_scale=[float(i) for i in scaled[-8:]],
        central_wave_at_cut=float(x[-1,2,3]),central_radial_derivative_at_cut=float(dr[-1,2,3]),
        max_bulk_gauss=float(max(norm(gauss,axis=1))),max_radial=float(max(norm(radial,axis=1))),
        critical_rate_for_radial_L2=float(a/(4*Z)),
        admissible_full_mode=False,
        scope="Omitted independent loads, held temporal trace and zero variation of radial and temporal potentials only for this isolated boundary column.")


def main():
    profile=angular_coeffs(64)
    alternate=angular_coeffs(80)
    c,P=trial(22,128,True)
    steps=[]
    for n,m in [(4,96),(8,96),(14,96),(20,96),(22,192)]:
        r=trial(n,m)
        r["difference"]=float(norm(r.pop("P")-P))
        steps.append(r)
    assert max(row["difference"] for row in steps[-3:])<2e-10
    assert max(row["equation_error"] for row in steps)<2e-10
    assert steps[-1]["central_error"]<2e-10 and norm(P-P.T)<2.e-10
    f0=flow(profile,0.,1e-7,3e-13)
    assert norm(f0-P)<2.e-10
    lam=np.linalg.eigvalsh(P)
    assert lam[0]<-1 and lam[1]>.1
    test=ports(P)
    assert min(abs(test[k]) for k in ("overlap_with_aligned","adjoint_overlap","sheet_coupling_H"))>.001
    for row in test["tests"].values():
        assert max(row["right_error"],row["dual_error"])<2e-10
    mode=diagnose(profile,alternate)
    checks=constraint(c,P)
    assert checks["direct_wall_error"]<2e-10
    result=source_response(c,profile)
    second=source_response(c,alternate,order=80,depth=40,m=20)
    for z in (result,second):
        assert max(z[k] for k in ("middle_trace_error","recovered_48_error","spatial_conormal_error",
            "wronskian_error","independent_left_error","fit_error"))<2.e-10
        assert z["wrong_transpose_error"]>2.e-10 and z["middle_condition"]<30.
        assert abs(z["source_components_L2"][11])>1. and z["dual_middle_L2"]>1.
        assert max(abs(r["difference"]) for r in z["examples"])<2.e-10
        jet=z["saved_moving_jet"]
        assert jet["field_error"]<2.e-10
        assert abs(jet["coordinate_partial"]-jet["direct_partial"])<2.e-10
    compare={k:float(norm(np.array(result[k])-np.array(second[k]))) for k in
        ("middle_flux","M","source_only_coefficients","bulk_dual_L2","source_components_L2")}
    assert max(compare.values())<2.e-10
    out=dict(classification="CONDITIONAL_COVARIANT_SOURCE_READOUT",passed=True,
        source_hash=hashlib.sha256(manifest).hexdigest(),
        previous_sha256=hashlib.sha256(previous.read_bytes()).hexdigest(),
        sample="incoming-hi",h1=prev["material_speeds"]["roots"][0],h2=h,
        reference_angular_return=P.tolist(),reference_spectrum=lam.tolist(),trial_convergence=steps,
        zero_rate_reference_difference=float(norm(f0-P)),reference_ports=test,
        restricted_constraints=checks,frozen_secular_test=mode,regular_source_projection=result,
        refinement_change=compare,physical_probe_normalized=False,physical_anomaly=None,
        physical_g_mu=None,total_uncertainty=None,physical_guard="2e-10",terms_added_to_reference=0,
        scope="The checks include rejection of a candidate. Trial source reconstructions use required loads, not a physical magnetic derivative.")
    for module in tuple(sys.modules.values()):
        loc=getattr(module,"__file__",None)
        if loc:
            path=Path(loc).resolve()
            assert path.is_relative_to(runtime) or path.is_relative_to(p) or path==Path(__file__).resolve()
    target=Path(args.output)
    target.write_bytes((json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
    print(json.dumps(dict(passed=True,middle_condition=result["middle_condition"],
        readout_error=result["recovered_48_error"],response_refinement=compare["bulk_dual_L2"],
        energy_exponent=mode["central_exponent"],gauss_diagnostic=mode["max_bulk_gauss"],
        sha256=hashlib.sha256(target.read_bytes()).hexdigest())))


if __name__=="__main__":
    main()
