"""Central angular Maxwell return on the pinned incoming-hi material domain.

A causal boundary column on the frozen geometry, a same-slice force projection
on the moving data, and a partial replacement in the old response chart.
The independent exterior and interacting quantum terms are not assigned.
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


from scipy.optimize import brentq
from numpy.polynomial import legendre as lp


def geometry(data,rho):
    e,r,d,_,s=cc(data,np.atleast_1d(rho))[:,:5].T
    c=np.sqrt(r/e)
    return coeff*(r-e*s**2),4*coeff*d,coeff*np.sqrt(e*r),-s+c,-s-c


def edge(data, bracket=(1.1,1.24)):
    return brentq(lambda x: geometry(data,x)[4][0],*bracket,xtol=1e-15)


def trial(data,h,n,m,detail=False):
    u,w=lp.leggauss(m)
    length=wall-h
    rho=h+(u+1)*length/2
    w=w*length/2
    A,V,Z,_,_=geometry(data,rho)
    assert A.min()>0 and V.min()>0
    J=lp.legvander(u,n-1)
    dJ=lp.legval(u,lp.legder(np.eye(n))).T
    # Independent primal (stationary field) and dual (momentum flux).
    Y=(1-u[:,None])*J/2
    Yp=((1-u[:,None])*dJ-J)/length
    D=(1+u[:,None])*J/2
    Dp=((1+u[:,None])*dJ+J)/length
    M=(Yp.T*(w*A)) @ Yp+(Y.T*(w*V)) @ Y
    Q=(D.T*(w/A)) @ D+(Dp.T*(w/V)) @ Dp
    alpha=solve(M,-Y.T @ (w*V))
    beta=solve(Q,np.ones(n))
    y,dy=1+Y @ alpha,Yp @ alpha
    q,dq=D @ beta,Dp @ beta
    upper=w @ (A*dy**2+V*y**2)
    lower=2*beta.sum()-w @ (q*q/A+dq*dq/V)
    defect=w @ ((A*dy-q)**2/A+(V*y-dq)**2/V)
    y_edge=1+(-1.)**np.arange(n) @ alpha
    derivative=geometry(data,h)[2][0]*y_edge**2
    if detail:
        return (rho,w,y,dy,y_edge)
    return dict(dimension=n,quadrature=m,upper=float(upper),lower=float(lower),
        dual_gap_norm_squared=float(defect),primal_at_edge=float(y_edge),admittance_derivative=float(derivative),
        primal_condition=float(np.linalg.cond(M)),dual_condition=float(np.linalg.cond(Q)))


def kinematic(data, rho):
    # Separate the anchored normalization and its implicit shape derivative.
    # cc constructs the real chart. Continue its first derivative only.
    rho = np.atleast_1d(rho)
    idx = np.arange(1,13)
    cs = (343./5.)**(1./6.)*np.exp(data[0]+data[1:13] @ (-1.)**idx+
                                   data[13:25] @ (-1.)**(idx-1))
    delta = data[98]/cs
    chi = rho*(np.pi/4+delta)/wall
    chart = ns["ns"]["ns"]["anchored_join_coefficients"](float(delta.real))
    aa = chart["coefficients"]+1j*delta.imag*chart["derivatives"][:,0]
    norm0 = chart["normalization"]+1j*delta.imag*chart["normalization_derivatives"][0]
    x,w = ns["ns"]["ns"]["_rule"](96)
    c = chi[:,None]*x
    prob = chi*(.25*np.sin(2*(c+aa[0]*np.sin(2*c)+aa[1]*np.sin(6*c)))**2 @ w)/norm0
    f = ns["ns"]["factors"]["coeff"](data,rho)
    e,r,d = f[:,:3].T*(4*coeff*prob*(1-prob))
    s = f[:,4]
    speed = np.sqrt(r/e)
    return np.array([r-e*s*s,4*d,np.sqrt(e*r),-s+speed,-s-speed])


def signproof(data):
    # Test both speeds on x=rho/wall. The ratio N/C cancels the vanishing
    # common material weight. Bound the trigonometric derivatives by l1 sums.
    j = np.arange(12)
    rh = (343./5.)**(1./6.)*np.exp(data[0])
    cs = rh*np.exp(data[1:13] @ (-1.)**(j+1)+data[13:25] @ (-1.)**j)
    lc = data[37]+data[38:50] @ (-1.)**(j+1)+data[50:62] @ (-1.)**j
    th = np.pi/4+data[98]/cs
    rate = (data[99]-lc*data[98])/cs
    f,g = 4*th*(j+1),4*th*j
    a,b,m = data[74:86]-data[1:13],data[13:25],data[86:98]
    f1 = abs(a) @ f+abs(b) @ (g+2*th)
    f2 = abs(a) @ (f*f)+abs(b) @ (g*g+4*th*g+8*th**2)
    M = (np.exp(norm(a,1)+norm(b,1))/rh*(f2+f1*f1)+abs(m) @ (g+4*th)**2)
    # Each interval lies between the secant and its +/- M dx^2/8 bounds.
    n = 4096
    x = np.arange(n+1)/n
    J = np.cos(x[:,None]*g)
    U = np.exp(np.cos(x[:,None]*f) @ a-np.sin(2*th*x)**2*(J @ b))/rh
    shift = np.sin(4*th*x)*(J @ m)+x*rate
    eps = M/(8*n*n)+1e-11
    assert min(U-shift)>eps
    minus = U+shift
    touched = np.where((np.minimum(minus[:-1],minus[1:])<=eps) &
                       (np.maximum(minus[:-1],minus[1:])>=-eps))[0]
    assert len(touched)==2
    slope_margin = np.min(abs(np.diff(minus)[touched])*n)-M/n
    assert slope_margin>.1
    brackets = [[x[j]*wall,x[j+1]*wall] for j in touched]
    roots = [edge(data,span) for span in brackets]
    assert minus[0]>eps and minus[-1]>eps
    return dict(roots=roots, brackets=brackets, second_derivative_bound=float(M),
                interpolation_allowance=float(eps), derivative_margin=float(slope_margin),
                positive_speed_lower=float((min(U-shift)-eps)*wall/th),
                grid_subintervals=n)


def motion(data,rate,h):
    rho,w,y,dy,at_edge = trial(data,h,22,128,detail=True)
    eps=1e-22
    x = np.r_[rho,h,wall]
    check = np.max(abs(kinematic(data,x)-geometry(data,x)))
    assert check<1e-12
    gt = kinematic(data+1j*eps*rate,x).imag/eps
    gr = kinematic(data,x+1j*eps).imag/eps
    A,V,Z,plus,minus = geometry(data,x)
    dh = -gt[4,-2]/gr[4,-2]
    # Stationarity removes dy/d(data) in the derivative. Keep the moving
    # degenerate endpoint where A=0 but V*y^2 remains nonzero.
    body = w @ (gt[0,:-2]*dy**2+gt[1,:-2]*y**2)
    end = -dh*V[-2]*at_edge**2
    material = body+end
    b,m = plus[-1], -minus[-1]
    Zrad = -b*m*gr[2,-1]/(b+m)
    Ztime = b*gt[2,-1]/(b+m)
    def check_value(dt):
        state=data+dt*rate
        v=edge(state)
        return np.array([v,trial(state,v,22,96)["upper"]])
    diff=[]
    for delta in [2e-4,1e-4]:
        deriv = (check_value(-2*delta)-8*check_value(-delta)+
                 8*check_value(delta)-check_value(2*delta))/(12*delta)
        diff.append(abs(deriv-[dh,material]).tolist())
    return dict(kinematic_check=float(check),root_speed=float(dh),root_null_speeds=[float(plus[-2]),float(minus[-2])],
                frozen_jet_bulk=float(body),frozen_jet_limit_motion=float(end),
                frozen_admittance_time_derivative=float(material),shape_check_errors=diff,
                wall_impedance=float(Z[-1]),wall_Z_t=float(gt[2,-1]),wall_Z_rho=float(gr[2,-1]),
                wall_instantaneous_memory_radial=float(Zrad),wall_instantaneous_memory_time=float(Ztime),
                wall_instantaneous_memory_total=float(Zrad+Ztime),wall_speeds=[float(b),float(-m)])


def laplace_check(data,h,base,aps):
    """Two independent returns for positive real Laplace variables."""
    from scipy.integrate import solve_ivp
    from numpy.polynomial import chebyshev as cheb
    # Interpolate A' via A with the zero subtracted. Factoring (rho-h)
    # avoids dividing an interpolation error by the distance to the root.
    n=64
    x=cheb.chebpts2(n+1)
    length=wall-h
    r=h+length*(1+x)/2
    A,V,Z=geometry(data,r)[:3]
    co=cheb.chebfit(x,np.stack([A,V,Z],axis=1),n)
    slope=cheb.chebder(co,axis=0)*2/length
    a1,_,z1=cheb.chebval(-1.,slope)
    assert a1>0
    quotient,rest=cheb.chebdiv(co[:,0],[length/2,length/2])
    qr=np.zeros_like(co)
    qr[:len(quotient),0]=quotient
    qr[:,1:]=co[:,1:]
    test=np.linspace(h,wall,174)
    pred=cheb.chebval(2*(test-h)/length-1,qr)
    pred[0]*=(test-h)
    err=float(np.max(abs(pred-geometry(data,test)[:3])))
    assert err<2e-10
    def local(t):
        return cheb.chebval(t*2/length-1,qr)
    def run(s,cut,tol):
        k=s*Z[0]/a1
        p0=s*Z[0]
        first=(V[0]+2*s*s*Z[0]*z1/a1)/(1+2*k)
        def fun(t,state):
            a,v,z=local(t)
            b=state[0]
            return [(v+(s*z-b)*(s*z+b)/(a*t))]
        start=p0+first*cut
        out=solve_ivp(fun,(cut,length),[start],method="DOP853",rtol=tol,atol=tol*.1)
        assert out.success
        def sys(t,state):
            a,v,z=local(t)
            y,f=state
            return [(f/a-k*y)/t,v*y+(s*s*z*z*y/a-k*f)/t]
        sol=solve_ivp(sys,(cut,length),[1.,start],method="DOP853",rtol=tol,atol=tol*.1)
        assert sol.success
        return out.y[0,-1],sol.y[1,-1]/sol.y[0,-1]
    checks=[]
    for s in [0.,.002,.004,.006,.008,.010,.2,1.]:
        v,w=run(s,2.e-6,1.e-11)
        u,t=run(s,1.e-7,3.e-13)
        checks.append(dict(laplace=s,exponent_b=float(2*s*Z[0]/a1),wall_P=float(u),
            direct_ratio_error=float(abs(u-t)),cut_and_step_change=float(max(abs(u-v),abs(u-w))),
            linear_remainder=float(u-base-s*aps)))
    dd=sum(a*(c["wall_P"]-checks[0]["wall_P"])
           for a,c in zip([300,-300,200,-75,12],checks[1:]))/.12
    # Differentiate the Riccati equation itself to avoid a subtraction
    # of several nearly equal wall values in the zero-rate check.
    def tangent(t,state):
        a,v,z=local(t)
        value,jet=state
        return [v-value**2/(a*t),-2*value*jet/(a*t)]
    dt=1.e-7
    start=[V[0]*dt,Z[0]*(1-2*V[0]*dt/a1)]
    tangent_solution=solve_ivp(tangent,(dt,length),start,method="DOP853",
                               rtol=3.e-13,atol=3.e-14)
    assert tangent_solution.success
    end=tangent_solution.y[:,-1]
    assert norm(end-[base,aps])<2e-10
    return dict(rows=checks,radial_fit_error=err,radial_fit_degree=n,
        edge_slope=float(a1),edge_Z=float(Z[0]),one_sided_slope=float(dd),
        riccati_tangent=float(end[1]),tangent_error=float(abs(end[1]-aps)),
        slope_difference=float(dd-aps))


def front_check(data,rate):
    # Differentiate the original momentum equation and the incident wavefront
    # separately at the initial corner of a unit ramp on the wall.
    eps=1e-22
    def weights(arr):
        A,_,Z,b,negm=arr
        c=(b-negm)/2
        s=-(b+negm)/2
        return np.array([Z/c,Z*s/c,A,-negm])
    f=weights(kinematic(data,[wall]))[:,0].real
    ft=weights(kinematic(data+1j*eps*rate,[wall]))[:,0].imag/eps
    fr=weights(kinematic(data,np.array([wall+1j*eps])))[:,0].imag/eps
    P,T,A,m=f
    M=np.array([[2*T,A],[-2*m,m*m]])
    rhs=[ft[0]-fr[1]-(ft[1]+fr[2])/m,(ft[3]-m*fr[3])/m]
    mixed,second=solve(M,rhs)
    return dict(impedance=float(T+A/m),mixed=float(mixed),second_rho=float(second),
                interior_flux_slope=float(ft[1]+ft[2]/m+A*mixed))


def project_current(data,rate,h,n,m):
    rho,w,y,dy,at_edge=trial(data,h,n,m,detail=True)
    eps=1e-20
    x=np.r_[rho,h,wall]
    A,V,Z,b,mn=geometry(data,x)
    c=(b-mn)/2
    T=-Z*(b+mn)/(2*c)
    gt=kinematic(data+1j*eps*rate,x).imag/eps
    Pdot=gt[2]/c-Z*(gt[3]-gt[4])/(2*c*c)
    Tdot=-Pdot*(b+mn)/2-Z*(gt[3]+gt[4])/(2*c)
    gc=kinematic(data,x+1j*eps)
    Ar=gc[0].imag/eps
    Tr=(-gc[2]*(gc[3]+gc[4])/(gc[3]-gc[4])).imag/eps
    U,D=ns["radial"](x)
    Uc,Dc=ns["radial"](x+1j*eps)
    D2=Dc.imag/eps
    assert norm(Uc.imag/eps-D)<2e-10
    assert norm(U[-1]-[0.,0.,0.,1.])<2e-10
    # Maps on the four anchored trial columns. U and D are fixed in
    # material coordinates. Here 'required' is the strong Euler load.
    def apply(field,velocity,accel):
        B,Br,Brr=U @ field,D @ field,D2 @ field
        Bt,Btr,Btt=U @ velocity,D @ velocity,U @ accel
        Pi_t=Pdot*Bt+Z/c*Btt-Tdot*Br-T*Btr
        force_net=-Tr*Bt-T*Btr-Ar*Br-A*Brr+V*B
        required=Pi_t+force_net
        J= (w*y) @ required[:-2]
        M= -(w*y) @ Pi_t[:-2]
        adv= -(w*dy) @ (T*Bt)[:-2]
        edge_rate= -at_edge*T[-2]*Bt[-2]
        value= -(w @ (A[:-2]*dy**2+V[:-2]*y**2))*B[-1]
        direct= -T[-1]*Bt[-1]-A[-1]*Br[-1]
        total=value+J+M+adv+edge_rate
        return np.array([value,J,M,adv,edge_rate,total,direct,total-direct])
    Q=np.eye(12)
    cols=np.column_stack([apply(v[:4],v[4:8],v[8:]) for v in Q])
    index=np.arange(80).reshape(4,5,4)[:,2:,3]+100
    assert norm(data[180:260]-rate[100:180])<1e-14
    inp=np.vstack([data[index],rate[index],rate[index+80]])
    result=cols @ inp
    assert norm(cols[-1])<2e-10
    assert norm(cols[1,8:]+cols[2,8:])<2e-10
    K=action["K80"][np.ix_(index[:,2]-100,index[:,2]-100)]
    unit=np.r_[-solve(K[:3,:3],K[:3,3]),1.]
    lifted=cols[:,:4] @ unit
    norm_v=np.sqrt(w @ (V[:-2]*y*y))
    return dict(rows=["local_static","required_j","minus_momentum_rate","rate_work",
                    "edge_rate","reconstructed","direct","difference"],
        value_rate_acceleration_columns=cols.tolist(),basis_error=float(norm(cols[-1])),
        raw_axes=result.tolist(),stored_acceleration_norm=float(norm(inp[8:])),
        static_trial_column=unit.tolist(),static_trial_reconstruction=lifted.tolist(),
        projected_current_norm=float(norm_v),
        archived_basis_current_direction=((w*V[:-2]*y) @ U[:-2]).tolist(),
        static_trial_min_weighted_net_source=float(abs(lifted[1]+lifted[2])/norm_v))


def spin_apply(P0):
    spin = np.load(p/"native_patch_first_jet/formed_n0_wall_spin_transfer.npz",allow_pickle=False)
    fields = np.load(p/"native_patch_first_jet/formed_n0_equal_local_field_test.npz",allow_pickle=False)
    g = spin["spin_gap_covector"]
    A = spin["action_A"]
    assert norm(A-action["Dirichlet_trial_return20"][4:,4:])<2e-11
    central = np.eye(16)[:,[3,7,11]]
    q = wall_data(raw)["charge"]
    aligned = np.vstack([np.kron(np.eye(3),q[:,None]/norm(q)),np.zeros((4,3))])
    # Recover the central bulk conormal independently of every other block.
    K = action["K80"]
    idx = np.arange(20).reshape(5,4)[2:,3]
    angular = (20*np.arange(4)[:,None]+idx).ravel()
    K4 = K[np.ix_(angular[::3],angular[::3])]
    assert norm(K[np.ix_(angular,angular)]-np.kron(K4,np.eye(3)))<2e-11
    assert norm(K[np.ix_(angular,np.setdiff1d(np.arange(80),angular))])<2e-11
    Kold = K4[3,3]-K4[3,:3] @ solve(K4[:3,:3],K4[:3,3])
    ind = np.r_[np.arange(8,20),np.arange(4)]
    sheet = action["KH20"][np.ix_(ind,ind)]
    assert norm((A-sheet) @ central-Kold*central)<2e-11
    # Replace ONLY the central bulk part before solving for shared traces.
    delta = -P0-Kold
    Aj = A+delta*central @ central.T
    assert norm((Aj-sheet) @ central+P0*central)<2e-11
    left = solve(Aj.T,g)
    old = solve(A,central)
    current = np.load(p/"independent_review/native_spin_odd_current.npz",allow_pickle=False)
    j = current["incoming_spin_odd_internal_spatial3x4"]
    w = wall_data(raw)
    assert norm(g[:12]-w["lapse"]/w["R4"]*j.ravel())<2e-12
    def read(X,car):
        T = solve(X,car)
        Xb = fields["field_covector"] @ T
        j = solve(Xb,[0.,0.,1.])
        y = T @ j
        col = T[:,2]
        chi = car[:,2] @ col
        tau = g @ col
        return dict(unit_rhs_gap=float(tau),unit_traction_trace=float(chi),
               trace_gap=float(tau/chi),free_complement_stiffness=float(1/chi),
               equal_B_gap=float(g @ y),equal_B_load=j.tolist(),state_norm=float(norm(y)),
               residual=float(norm(X @ y-car @ j)),field_error=float(norm(Xb @ j-[0.,0.,1.])))
    data = {}
    for key,car in [("central",central),("H_aligned",aligned)]:
        u = solve(A,car)
        inc = u-delta*old @ solve(np.eye(3)+delta*central.T @ old,central.T @ u)
        new = solve(Aj,car)
        c0,c1 = read(A,car),read(Aj,car)
        data[key] = dict(original=c0,central_replaced=c1,
            direct_low_rank_error=float(norm(new-inc)),
            direct_left_error=float(norm(g @ new-left @ car)),
            source_contact_error=float(norm(-P0*(central.T @ new)+central.T @ sheet @ new-central.T @ car)))
    return dict(axial_central_spin_current=float(j[2,3]),central_K4_return=float(Kold),causal_central_return=float(-P0),delta=float(delta),
                adjoint_central= (left @ central).tolist(),
                sheet_identity=float(norm((Aj-sheet) @ central+P0*central)),
                condition=float(np.linalg.cond(Aj)),carriers=data)



def source_shape(data,rate,h,n,m):
    """Linearize on a fixed material slice, with the reference dual held fixed.

    Vary all 100 geometric coordinates. Keep the four coefficient profiles
    and their rates fixed in the owned material chart. The net Euler load
    here is the one required by these fields, not a supplied source model.
    """
    rho,w,y,dy,at_edge=trial(data,h,n,m,detail=True)
    x=np.r_[rho,h,wall]
    U,D=ns["radial"](x)
    index=np.arange(80).reshape(4,5,4)[:,2:,3]+100
    B,Br,Bt=U @ data[index],D @ data[index],U @ rate[index]
    eps=1e-22
    jets=[]
    for j in range(100):
        test=data.astype(complex)
        test[j]+=1j*eps
        A,V,Z,vp,vm=kinematic(test,x)
        T=-Z*(vp+vm)/(vp-vm)
        jets.append(np.stack([A,V,T]).imag/eps)
    dA,dV,dT=np.moveaxis(np.array(jets),1,0)
    # delta p = A delta b' + Lambda. The geometry part of Lambda includes
    # the edge shift since delta A(h) = -A'(h) delta h.
    contact=dA[:,:,None]*Br+dT[:,:,None]*Bt
    potential=dV[:,:,None]*B
    # Independent derivative of the required net source on the sampled
    # radial profile. Legendre expansion and numerical integration here
    # only touch the pinned regular outer interval.
    t=2*(rho-h)/(wall-h)-1
    deg=44
    P=lp.legvander(t,deg)
    dP=lp.legval(t,lp.legder(np.eye(deg+1))).T*2/(wall-h)
    scale=(2*np.arange(deg+1)+1)/(wall-h)
    values=contact[:,:-2].transpose(1,0,2).reshape(m,-1)
    coeffs=scale[:,None]*((P.T*w) @ values)
    derivative=(dP @ coeffs).reshape(m,100,3).transpose(1,0,2)
    required=potential[:,:-2]-derivative
    net=np.einsum("k,ikj->ij",w*y,required)
    mass=-np.einsum("k,ikj->ij",w*y,potential[:,:-2])
    bulk=-np.einsum("k,ikj->ij",w*dy,contact[:,:-2])
    face=-at_edge*contact[:,-2]
    total=net+mass+bulk+face
    direct=-contact[:,-1]
    dh=-dA[:,-2]/(kinematic(data,[h+1j*eps])[0,0].imag/eps)
    err=norm(total-direct)
    assert err<2e-10
    return dict(geometry_coordinates=100,degree=deg,raw268_order="indices 0 through 99",
        shape_conormal=direct.tolist(),shape_root=dh.tolist(),
        axial_total_terms_by_coordinate=np.stack([net[:,2],mass[:,2],bulk[:,2],face[:,2]],axis=1).tolist(),
        axial_terms=["required_net","potential","radial_contact","edge_contact"],
        shape_residual=float(err),edge_term_norm=float(norm(face)),
        root_rate=float(dh @ rate[:100]),axial_shape_rate=float(direct[:,2] @ rate[:100]),
        axial_edge_shape_rate=float(face[:,2] @ rate[:100]))


def main():
    prior = root/"artifacts/operation_muon_intrinsic_readout_20261213/RESULT.json"
    prior_hash = hashlib.sha256(prior.read_bytes()).hexdigest()
    assert prior_hash=="5c371678961747b667072934770318ce1c686bea8f435f527d8a33cc36d4832a"
    prev = json.loads(prior.read_text())
    assert prev["physical_anomaly"] is None and prev["passed"]
    rate = hist["hi_raw_coordinate_time_derivative"]
    signs = signproof(raw)
    h = signs["roots"][-1]
    levels = [trial(raw,h,n,m) for n,m in [(4,96),(8,96),(12,96),(16,96),(22,96),(22,128),(22,192)]]
    last = levels[-1]
    base = last["upper"]
    derivative = last["admittance_derivative"]
    for result in levels:
        assert abs(result["upper"]-result["lower"]-result["dual_gap_norm_squared"])<2e-12
        assert result["lower"]-2e-12<=base<=result["upper"]+2e-12
    assert last["lower"]>2 and last["dual_gap_norm_squared"]<1e-20
    assert max(abs(l["upper"]-base) for l in levels[1:])<2e-10
    assert max(abs(l["admittance_derivative"]-derivative) for l in levels[3:])<2e-10
    lap = laplace_check(raw,h,base,derivative)
    assert abs(lap["slope_difference"])<2e-10
    assert abs(lap["rows"][0]["wall_P"]-base)<2e-10
    for row in lap["rows"]:
        assert max(row["direct_ratio_error"],row["cut_and_step_change"])<2e-10
        assert row["wall_P"]>=base-2e-10
    moving = motion(raw,rate,h)
    corner = front_check(raw,rate)
    assert max(max(row) for row in moving["shape_check_errors"])<2e-10
    assert min(moving["root_null_speeds"])<moving["root_speed"]<max(moving["root_null_speeds"])
    assert abs(corner["impedance"]-moving["wall_impedance"])<2e-10
    assert abs(corner["interior_flux_slope"]
               -moving["wall_Z_t"]-moving["wall_instantaneous_memory_total"])<2e-10
    records=[]
    for label in ["lo","q000","q001","q002","q003","hi"]:
        data=hist[label+"_raw_fields"]
        pivot=edge(data)
        tr=trial(data,pivot,16,96)
        records.append(dict(label=label,edge=float(pivot),frozen_P0=tr["upper"]))
    assert abs(records[-1]["frozen_P0"]-base)<2e-10
    projection=project_current(raw,rate,h,22,128)
    shape=source_shape(raw,rate,h,22,128)
    assert abs(shape["root_rate"]-moving["root_speed"])<2e-10
    assert shape["edge_term_norm"]>1.e-5
    second=project_current(raw,rate,h,18,96)
    projection_difference=norm(np.array(projection["value_rate_acceleration_columns"])-
                               np.array(second["value_rate_acceleration_columns"]))
    assert projection_difference<2e-10
    matched=spin_apply(base)
    assert matched["central_K4_return"]>4 and matched["causal_central_return"]<0
    for family,row in matched["carriers"].items():
        assert max(row[k] for k in ("direct_low_rank_error","direct_left_error","source_contact_error"))<2e-10
        for key in ("original","central_replaced"):
            assert max(row[key]["residual"],row[key]["field_error"])<2e-10
        original=prev["fixed_chart"]["examples"][family+"_wall_response"]
        assert abs(row["original"]["equal_B_gap"]-original["gap"])<2e-10
    central=matched["carriers"]["central"]
    assert abs(central["original"]["trace_gap"]-central["central_replaced"]["trace_gap"])<2e-10
    assert central["original"]["unit_rhs_gap"]*central["central_replaced"]["unit_rhs_gap"]<0
    weight=norm(matched["adjoint_central"])*projection["projected_current_norm"]
    out=dict(passed=True,classification="CONDITIONAL_CENTRAL_BULK_RETURN_AND_MOVING_PROJECTION",
        guard="2e-10",prior_result_sha256=prior_hash,manifest_sha256=hashlib.sha256(manifest).hexdigest(),
        material_speeds=signs,frozen_primal_dual=levels,laplace_check=lap,
        material_motion=moving,initial_corner=corner,saved_germs=records,
        strong_force_projection=projection,column_refinement_error=float(projection_difference),
        shape_projection=shape,
        mixed_trial=matched,central_bulk_load_sensitivity=float(weight),
        scope="Central n0 classical interior only. Frozen boundary column excludes incoming perturbations by definition. Moving data test the required Euler load, not the physical magnetic source.",
        physical_held_drive=None,physical_current_derivative=None,physical_anomaly=None,
        physical_g_mu=None,total_uncertainty=None,calibrated_terms_added=0)
    for module in tuple(sys.modules.values()):
        loc=getattr(module,"__file__",None)
        if loc:
            path=Path(loc).resolve()
            assert path.is_relative_to(runtime) or path.is_relative_to(p) or path==Path(__file__).resolve()
    dst=Path(args.output)
    dst.write_bytes((json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
    print(json.dumps(dict(passed=True,upper_face=-base,motion=moving["root_speed"],
        axial_reaction=projection["raw_axes"][6][2],load_sensitivity=weight,
        refinement=projection_difference,sha256=hashlib.sha256(dst.read_bytes()).hexdigest())))


if __name__=="__main__":
    main()
