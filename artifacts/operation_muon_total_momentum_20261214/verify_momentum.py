"""Angular momentum balance for moving modes of the finite wall action."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

assert sys.flags.isolated and sys.flags.no_site and __debug__
sys.dont_write_bytecode=True


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


old=Path(__file__).resolve().parent.parent / "operation_muon_coherent_current_20261214"
code=old/"verify_coherent.py"
source=old/"RESULT.json"
assert sha(code)=="52a145ecbbd9c6a4864ce29d89a95cabc39854260523f382ad2b39478d400095"
assert sha(source)=="f15f7d829526a2cdb1ec9e683f4c19765f1ec95bacdaea79a9fe83e0320f2131"
spec=importlib.util.spec_from_file_location("coherent",code)
c=importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
previous=json.loads(source.read_bytes())
np,adj,norm=c.np,c.adj,c.norm
m,q=c.m,c.q
U,H=m.allU,m.ops["H_coordinate_time"]
V=m.ops["direct_magnetic_insertions_per_e"][:,0]
F,d,tau=c.F,c.gen,c.tau
R,N=c.R,c.N
tol=2e-10
cm=q.cm
eps=m.epsilon()
checks={}
gens=np.array([np.kron(np.eye(14),-1j*g) for g in m.G])
alpha=np.array([np.kron(np.eye(14),g) for g in m.alpha])
# Reflection reverses quaternion multiplication order. The output frame
# is chosen to agree with the right frame at the identity.
p=np.diag([1,-1,-1,-1])
left=-p @ d @ p
rot=np.einsum("ibk,ack->iabc",left,d)
rot=(rot+rot.swapaxes(-1,-2))/2
xi=np.einsum("iabc,btj,cjl->iatl",rot,F,F,optimize=True)
K=np.zeros((3,84,84),complex)
K[:,6:30,6:30]=c.K
J=np.tensordot(q.weights,adj(U) @ V @ U,axes=1)
checks["mean"]=norm(np.einsum("iabb->ia",rot))
checks["rotation"]=norm(xi-adj(xi))
checks["K_action"]=norm((1j*cm(K[:,None],F)-np.einsum("iba,bkj->iajk",left,F.swapaxes(-1,-2)))[:,:,:30,:30])
checks["K_commutes"]=norm(cm(K[:,None],H))


def project(x):
    return x[...,:30,:30]


def pull(t,X):
    return adj(U[t]) @ X @ U[t]


def connection(t):
    w=m.wall_data(m.hist[m.labels[t]+"_raw_fields"])
    C=np.einsum("c,cij->ij",w["charge"],gens)
    B=np.einsum("ac,cij->aij",w["connection"][2:],gens)
    dB=-R[t]**2/2*np.einsum("ab,bij->aij",eps[:,:,0],F[1:] @ C)
    base=np.sum(xi @ B,axis=1)
    prime=np.sum(xi @ dB,axis=1)
    # Only the reached n0/n1 cross block is used for this cubic.
    pm=np.einsum("iabc,aj,bk,cj->ik",rot,eps[:,:,0],np.eye(4),np.eye(4)[:,1:])/3
    pm=-R[t]**2/2*pm
    exact=np.einsum("ib,bjk->ijk",pm,F @ C)
    checks["harmonic_contact_"+str(t)]=norm(project(prime-exact))
    checks["source_"+str(t)]=norm(N[t]/R[t]*np.sum(alpha @ dB,axis=0)-V[t])
    return base,prime,pm


B0,P0,_=connection(0)
B1,P1,_=connection(-1)
Kprime=1j*cm(J,pull(-1,K))
explicit=(pull(-1,P1)-P0)/tau
motion=1j*cm(J,pull(-1,B1))
momentum=Kprime+explicit+motion


def columns(rec):
    b=np.array(rec["high_odd_column"])
    e=c.W[:,rec["spin_column"]]
    a=np.r_[e,np.zeros(54)]
    b=adj(U[-1]) @ np.r_[np.zeros(6),b[:,0]+1j*b[:,1],np.zeros(54)]
    return a,b


def decompose(t):
    # Canonical momentum along y, transverse B along x. Columns are
    # coefficients of w,q1,q2,q3 for each of three frame components.
    field=np.zeros((3,4))
    field[:,1:]=-R[t]**2/2*eps[:,:,0]
    test=field @ left[1].T
    div=np.einsum("iab,ib->a",d,test)
    grad=np.einsum("iab,b->ia",d,-div/3)
    trans=test-grad
    w=m.wall_data(m.hist[m.labels[t]+"_raw_fields"])
    a=w["charge"]
    f=np.array([a,a*[1,1,1,0],a*[0,0,0,1]])
    T=np.einsum("sc,cij->sij",f,gens)
    def operator(C):
        return np.einsum("ia,ajk,ikl,slm->sjm",C,F,alpha,T,optimize=True)
    return test,grad,trans,operator(test),operator(grad),operator(trans),T


def compute(t):
    test,grad,trans,A,Ag,At,T=decompose(t)
    w=m.wall_data(m.hist[m.labels[t]+"_raw_fields"])
    div=np.einsum("iab,ib->a",d,test)
    phi=-div/3
    G=np.einsum("a,ajk->jk",phi,F)
    _,prime,pm=connection(t)
    tag="_"+str(t)
    checks["scalar"+tag]=norm(phi-pm[1])
    checks["div"+tag]=norm(np.einsum("iab,ib->a",d,trans))
    checks["curl"+tag]=norm(2*trans+np.einsum("ijk,jab,kb->ia",eps,d,trans)-3*trans)
    checks["transverse"+tag]=abs(norm(trans)**2/4-R[t]**4/24)
    checks["orthogonal"+tag]=abs(np.sum(grad*trans))
    raw=m.hist[m.labels[t]+"_raw_fields"]
    h=raw[260:262]+1j*raw[262:264]
    assert norm(h)>1e-9
    GH=np.concatenate((-1j*m.pauli/(2*np.sqrt(2)),(-.5j*np.eye(2)/np.sqrt(10/3))[None]))
    checks["neutral_higgs"+tag]=norm(np.einsum("c,cij->ij",w["charge"],GH) @ h)
    unit=trans/(norm(trans)/2)
    current=-N[t]/R[t]*np.einsum("ia,ajk,ikl,lm->jm",unit,F,alpha,gens[-1],optimize=True)
    aL=w["charge"][-1]*norm(trans)/2
    checks["sheet_exchange"+tag]=norm(aL*current+N[t]/R[t]*At[2])
    phiT=G @ T
    cov=G @ (1j*cm(H[t],T))
    check=norm(project(1j*cm(H[t],phiT)-cov-Ag*N[t]/R[t]))
    checks["gradient"+tag]=check
    return phiT,At,Ag,cov,current,aL,prime[1]


from native_n0_action_builder import ns
from numpy.polynomial import legendre as lp


def geom(t,rho):
    raw=m.hist[m.labels[t]+"_raw_fields"]
    e,r,l,k,beta=ns["cf"](raw,np.atleast_1d(rho))[:,:5].T
    g=ns["normalization"]
    return g*(r-e*beta**2),9*g*l,g*e*beta,g*e


def radius(t,nx,order):
    # Use the outer transition already bracketed in the central
    # return on this geometry. Do not cross a stationary zero.
    left,right=1.1,1.24
    assert geom(t,left)[0][0]<0<geom(t,right)[0][0]
    for _ in range(52):
        middle=(left+right)/2
        if geom(t,middle)[0][0]>0:
            right=middle
        else:
            left=middle
    h=(left+right)/2
    delta=ns["wall"]-h
    x,w=lp.leggauss(order)
    w*=delta/2
    rr=h+delta*(x+1)/2
    A,V,T,M=geom(t,rr)
    assert A.min()>0 and V.min()>0
    # With the new angular eigenvalue 9, evaluate the regular
    # zero-rate bulk column and its independent conormal dual.
    J=lp.legvander(x,nx-1)
    dJ=lp.legval(x,lp.legder(np.eye(nx))).T
    B=(1-x[:,None])*J/2
    Br=((1-x[:,None])*dJ-J)/delta
    D=(1+x[:,None])*J/2
    Dr=((1+x[:,None])*dJ+J)/delta
    H=(Br.T*(w*A)) @ Br+(B.T*(w*V)) @ B
    G=(Dr.T*(w/V)) @ Dr+(D.T*(w/A)) @ D
    a=np.linalg.solve(H,-B.T @ (w*V))
    g=np.linalg.solve(G,np.ones(nx))
    y,dy=1+B @ a,Br @ a
    p,dp=D @ g,Dr @ g
    P=w @ (A*dy**2+V*y**2)
    dual=2*sum(g)-w @ (p*p/A+dp*dp/V)
    err=w @ ((A*dy-p)**2/A+(V*y-dp)**2/V)
    interior=1+(-1.)**np.arange(nx) @ a
    # Full pointwise Green identity, using independently variable
    # time and radial derivatives on both source legs. The mixed
    # coefficient T appears once in pi and once in p.
    pi=np.array([M,-T])
    conormal=np.array([T,A])
    dt=np.array([1.,0.])
    dr=np.array([0.,1.])
    coeff=np.einsum("i,jk->ijk",dt,pi)-np.einsum("i,jk->ijk",dr,conormal)
    green=norm(coeff-coeff.swapaxes(0,1))
    # Transpose wall application for all test-space distributed
    # loads (zero wall value). y is carried by the constant lift and B.
    transfer=(Br.T*(w*A)) @ dy + B.T @ (w*V*y)
    # Independent z and p over all polynomials through degree nx.
    # Test the result after subtracting the finite incoming value
    # from the rate term, before applying the 1/A weight.
    solids=lp.legvander(x,nx)
    deriv=lp.legval(x,lp.legder(np.eye(nx+1))).T*2/delta
    inner=(-1.)**np.arange(nx+1)
    z_row=-solids.T @ (w*V*y)-deriv.T @ (w*A*dy)
    p_row=inner+deriv.T @ (w*y)+(solids-inner).T @ (w*dy)
    trace=max(norm(z_row+P),norm(p_row-1))
    return dict(root=h,quadrature=order,dimension=nx,primal=P,dual=dual,
        defect_sq=err,inner_value=interior,green_error=green,stationarity=norm(transfer),
        conormal_row_error=trace,
        source_gain=np.sqrt(w @ (V*y*y)),
        gradient_gain=np.sqrt(w @ (A*dy**2)),combined_gain=np.sqrt(P))


arr=[np.array(a) for a in zip(*(compute(i) for i in range(6)))]
der=np.polynomial.legendre.legvander(2*m.s-1,5)
Dtab=np.stack([np.polynomial.legendre.Legendre.basis(i).deriv()(2*m.s-1)*2/m.T for i in range(6)],axis=1) @ np.linalg.inv(der)
derP=np.einsum("ab,bsij->asij",Dtab,arr[0]-arr[0][0])


def integ(x):
    return np.tensordot(q.weights,adj(U)[:,None] @ x @ U[:,None],axes=1)


Tforce=-integ(arr[1]*(N/R)[:,None,None,None])
Gforce=-integ(arr[2]*(N/R)[:,None,None,None])
Eforce=integ(derP)
Cforce=integ(arr[3])
check=project(Kprime[1]+explicit[1]-Tforce[0]-Eforce[0]-Cforce[0])
checks["charge_integrated"]=norm(check)
checks["torque_integrated"]=norm(project(Kprime[1]-Tforce[0]-Gforce[0]))
checks["commutes_propagation"]=norm(pull(-1,K)-K)
checks["tm_contact"]=norm(project(arr[0][:,0]-arr[6]))
field_exchange=-integ((arr[4]*arr[5][:,None,None])[:,None])[0]
checks["angular_exchange"]=norm(Tforce[2]+field_exchange)


def phase(L,H,step,entry):
    assert abs(L)>.01 and abs(H)>.01
    # Differentiate the difference of two phases without subtracting
    # almost equal response vectors.
    return ((step-entry*((H-L)/tau)/L)/H).imag


def yz(v):
    return complex(v[1],v[2])


def inputs(rec):
    a,b=columns(rec)
    key=str(rec["mode"])
    rho=a.conj() @ pull(-1,F @ decompose(-1)[-1][0]) @ b
    response={}
    for name,row in previous["sign_tests"][key]["axial_velocity_test"].items():
        p=row["zero_field_weight_test_only"]
        amp=2*np.sqrt(p*(1-p))
        def mean(X):
            return yz((1-p)*(a.conj() @ X @ a).real+p*(b.conj() @ X @ b).real)
        def cross(X):
            return yz((a.conj() @ X @ b).real)*amp
        matter=phase(mean(K+B0),mean(pull(-1,K+B1)),cross(momentum),cross(P0))
        wk=phase(mean(K),mean(pull(-1,K)),cross(Kprime),0)
        checks["canonical_phase_"+key+name]=abs(wk-row["killing"])
        response[name]=dict(weight_test_only=p,canonical=wk,connection_improved=matter,
            spin=row["spin"],spin_minus_improved=row["spin"]-matter,center=row["center"])
    data=dict(gradient=Gforce,transverse=Tforce,clock=Eforce,charge_rotation=Cforce)
    vals={k:m.cv(a.conj() @ x @ b) for k,x in data.items()}
    kg=dict(canonical=Kprime[1],explicit=explicit[1],motion=motion[1],
            connection_improved=momentum[1],field_opposite=field_exchange)
    terms={k:m.cv(np.atleast_1d(a.conj() @ x @ b))[0] for k,x in kg.items()}
    assert abs(rho[0].real)>.35 and abs(terms["field_opposite"][0])>.05
    return dict(aligned_gauss_moment=m.cv(rho),min_first_harmonic_norm=2*norm(rho.real),
                y_terms=terms,projections=vals,phase=response)


def main():
    out={str(rec["mode"]):inputs(rec) for rec in previous["mode_scan"]
         if rec["mode"] in (9,11) and "detector_crossing" in rec}
    assert set(out)=={"9","11"}
    profiles=[]
    for t in range(6):
        fine=radius(t,24,96)
        checks["green_"+str(t)]=fine["green_error"]
        checks["stationary_"+str(t)]=fine["stationarity"]
        checks["conormal_"+str(t)]=fine["conormal_row_error"]
        checks["dual_gap_"+str(t)]=abs(fine["primal"]-fine["dual"])
        checks["radial_defect_"+str(t)]=np.sqrt(fine["defect_sq"])
        aL=arr[5][t]
        # The known drive multiplies the independent interior b leg
        # as -aL * (p_b - P b_L) in the wall Wronskian.
        profiles.append(dict(radial=fine,drive=aL,
           raw_endpoint_coefficient=-aL*fine["inner_value"],
           subtracted_endpoint_coefficient=-aL,
           bulk_dual_gain=aL*fine["combined_gain"],
           forcing_gain=aL*fine["source_gain"],rate_gain=aL*fine["gradient_gain"]))
    extra=[radius(-1,i,k) for i,k in ((12,48),(36,144))]
    checks["refinement"]=max(abs(profiles[-1]["radial"][key]-extra[1][key])
            for key in ["combined_gain","inner_value","primal","dual"])
    checks["extra_conormal"]=max(r["conormal_row_error"] for r in extra)
    assert max(checks.values())<tol,checks
    assert all(t["subtracted_endpoint_coefficient"]<0 for t in profiles)
    assert min(row["phase"]["number"]["connection_improved"] for row in out.values())>0
    return dict(passed=True,source_sha256=sha(source),source_code_sha256=sha(code),
        assumptions="Fixed incoming-hi geometry, finite coherent matter inputs, local drive. Regular interior radial identity only.",
        angular_order=["aligned","weak_part","central_part"],complex_order=["real","imaginary"],
        tau_trial=tau,profiles=profiles,high_refinement_controls=extra,branches=out,
        normalization=ns["normalization"],wall=ns["wall"],curl_eigenvalue=3,
        checks=checks,common_survival_cancels=True,spin_selective_survival=None,
        probability_selected=False,incident_matching=None,anomaly_input=False,
        physical_guard_tested=False,guard="2e-10",physical_anomaly=None,
        physical_g_mu=None,total_uncertainty=None)


if __name__=="__main__":
    result=main()
    target=Path(m.args.output)
    target.write_bytes((json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
    print(json.dumps(dict(passed=True,sha256=sha(target),numpy=np.__version__,
        error=max(checks.values()),sample=result["profiles"][-1])))
