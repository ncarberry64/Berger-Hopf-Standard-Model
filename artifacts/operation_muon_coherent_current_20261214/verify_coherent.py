"""Positive-current, finite interval projection of the retained magnetic response."""
import sys
from pathlib import Path
import importlib.util
import hashlib
import json
import itertools

assert sys.flags.isolated and sys.flags.no_site and __debug__
sys.dont_write_bytecode = True
old = Path(__file__).resolve().parent.parent / "operation_muon_current_torque_20261214"


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


code = old / "verify_torque.py"
source = old / "RESULT.json"
assert digest(code)=="d228de51aa0b650e79f05a05788ebd186159377aef06dd01ba5726680571edcd"
assert digest(source)=="890e22b05a8f250efccc9b83e0a26336887fb529a76450a4937d9895ca1f560f"
spec = importlib.util.spec_from_file_location("torque",code)
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
prev = json.loads(source.read_bytes())
m = q.m
np, adj, norm = q.np,q.adj,q.norm
S,C,H,U,N = m.S,m.charge,m.H,m.U,m.lapse
W = q.W
Y = np.array(prev["coherence_rows"])
D = np.array(prev["current_weights"])

tau=m.proper
tol=2e-10
u=U[-1]
R=m.radii
obs=q.gauge_observables()
op=np.concatenate((obs[0],obs[1][np.arange(64)%4!=0]))
M=q.rows(adj(u) @ op @ u)
assert norm(D @ M-Y)<tol
# Extend the saved dual to the transverse incident field (axis 1).
# The two finite spin labels in the record are polarized on axis 3.
l,r,s=np.linalg.svd(M,full_matrices=False)
assert r[-1]>1e-9
def response(k):
    parts=np.concatenate((S,m.PI[-1],m.A @ C[-1]))
    j=np.tensordot(q.weights,adj(U) @ m.B1[:,k] @ U,axes=1)
    dyn=1j*q.cm(j,adj(u) @ parts @ u)
    low=m.PIb[0,k]
    high=adj(u) @ m.PIb[-1,k] @ u
    z=np.stack([dyn[:3],dyn[3:6]+(high-low)/tau,low,dyn[6:]])
    axes=[(k+1)%3,(k+2)%3]
    z=z[:,axes].reshape(8,30,30)
    coeff=q.rows(z)
    dual=((coeff @ s.T)/r) @ l.T
    return z,j,coeff,dual


def geometry():
    # All generators use the same right-frame signs at the identity.
    E=2j*m.orb[-1,:,6:,6:]
    polar=np.diag([1,-1,-1,-1])
    transform=np.kron(m.frames[-1] @ polar @ adj(m.frames[-1]),np.eye(6))
    K=1j*transform @ E @ transform
    assert norm(K-adj(K))+norm(K @ K-np.eye(24))<tol
    assert norm(q.cm(K[:,None],H[:,6:,6:]))<tol
    return K


def basis(idx,K):
    a=H[idx]/N[idx]
    e,v=np.linalg.eigh(a[:6,:6])
    scores=abs(adj(v) @ (U[idx] @ W)[:6])**2
    modes=scores.argmax(axis=0)
    assert np.min(scores.max(axis=0))>1-1e-8 and len(set(modes))==2
    E,B=np.linalg.eigh(a[6:,6:])
    assert norm(E[::2]-E[1::2])<tol and min(np.diff(E[::2]))>1e-6
    block=B.reshape(24,12,2).transpose(1,0,2)
    Kvals,rot=np.linalg.eigh(adj(block) @ K[2] @ block)
    assert norm(Kvals-[-1,1])<tol
    harmonics=block @ rot
    delta=(E[::2,None]-e[modes])*R[idx]
    return delta,harmonics,e[modes],E[::2]


def vec(x):
    return np.r_[x.real.ravel(),x.imag.ravel()]


checks={}
z,j,coeff,dual=response(0)
K=geometry()
delta,basis1,e0,E=basis(-1,K)

def centroid_rows(k):
    I=np.eye(6)
    v=m.ops["direct_magnetic_insertions_per_e"]
    h=m.ops["H_coordinate_time"]
    uu=m.allU
    eps=m.epsilon()
    a,b=[],[]
    for j0 in range(6):
        n,r0=N[j0],R[j0]
        E=1j*r0/n*np.einsum('aij,mjni->amn',m.alpha,(h[j0]-np.kron(np.eye(14),h[j0,:6,:6])).reshape(14,6,14,6))/6
        B=m.alpha @ C[j0,:6,:6]
        Q=-np.einsum('ijk,ilm,kambl->jab',eps,B,v[j0].reshape(3,14,6,14,6))/(n*r0*4)
        w0=q.cm(E[0],Q[0])
        F=np.concatenate([w0[None],Q])
        a.append(F)
        b.append(E)
    F=np.array(a);E=np.array(b)
    checks["coordinate_recovery"]=max(norm(F-F[0]),norm(E-E[0]),norm(F-adj(F)),norm(np.kron(F[0,:,:5,:5],I)-q.f))
    D=np.stack([np.array([q.cm(m.orb[-1,l]*2j,x) for x in q.f]) for l in range(3)])
    d=np.einsum('bij,laji->lba',q.f,D).real/3
    F=np.kron(F[0],I)
    checks["frame_covariance"]=norm(q.cm(E[-1,:,None],a[-1])-np.einsum("lba,bij->laij",d,a[-1]))
    checks["sphere"]=norm((F @ F).sum(axis=0)[:30,:30]-np.eye(30))
    missing=norm(q.cm(v[-1,k,:30,:30],F[:,:30,:30]))
    uh=uu[-1]
    J=np.tensordot(q.weights,adj(uu) @ v[:,k] @ uu,axes=1)
    pos=adj(uh) @ F @ uh
    vel=adj(uh) @ (1j*q.cm(h[-1],F)/N[-1]) @ uh
    dc=1j*q.cm(v[-1,k],F)/N[-1]
    dc0=1j*q.cm(v[0,k],F)/N[0]
    checks["contact"]=norm(dc[:,:30,:30])+norm(dc0[:,:30,:30])
    # On n <= 1 inputs, both orders of two first harmonics are exact
    # including n=2. Their velocity contact is zero by multiplication.
    rows=np.stack([pos,vel,1j*q.cm(J,pos),1j*q.cm(J,vel)])
    checks["moving_dual"]=norm(dual @ M-coeff)
    checks["saved_dual"]=norm(response(2)[2]-Y)
    checks["duhamel"]=norm(J[:30,:30]-j)
    checks["n2_completeness"]=norm(h[:,30:,:30])+norm(m.allU[:,30:,:30])
    return d,rows[:,:,:30,:30],missing,F
gen,ops,lost,F=centroid_rows(0)


def expect(psi,O):
    return (psi.conj() @ O @ psi).real


def phase_coef(base,slope):
    # Coordinate order (y,z) is positive around x.
    return (base[0]*slope[1]-base[1]*slope[0])/(base @ base)


def candidate(n,label,sign):
    hi=basis1[n,:,sign]
    e=(u @ W)[:,label]
    b=np.r_[np.zeros(6),hi]
    cross=e.conj() @ q.f @ b
    anchor=int(0 if abs(cross[0])>=max(abs(cross))*(1-1e-6) else np.argmax(abs(cross)))
    b=b*np.exp(-1j*np.angle(cross[anchor]))
    bf=adj(u) @ b
    c=W[:,label]
    check=norm(u @ c-e)+norm(u @ bf-b)+abs(np.vdot(b,b)-1)+abs(np.vdot(c,bf))
    zeta=bf[6:,None] @ np.eye(2)[label:label+1]
    coords=np.stack([vec(zeta),vec(1j*zeta)],axis=1)
    values=dual @ (M @ coords)
    prior=D @ (M @ coords)
    direct=c.conj() @ z @ bf
    check+=norm(values-np.stack([direct.real,-direct.imag],axis=1))
    check+=norm(prior-Y @ coords)
    charges=(M @ coords)
    check+=norm(charges[:,0]-(e.conj() @ op @ b).real)
    check+=norm(charges[:,1]+(e.conj() @ op @ b).imag)
    checks["worst_channel"]=max(checks.get("worst_channel",0.),check)
    X,A0=c.conj() @ ops[:2] @ bf
    faces=[]
    dxs=[]
    for col in (c,bf):
        high=u @ col
        faces.append([expect(high,S),expect(high,m.PI[-1]),
            expect(col,m.PI[0]),expect(high,m.A @ C[-1]),expect(high,m.A)])
        dxs.append(expect(col,ops[2:]))
    faces=np.array(faces)
    dxs=np.array(dxs)
    report=dict(mode=n,spin_column=label,spectator_sign=2*sign-1,
        phase_anchor=anchor,pattern_parameter=delta[n,label]*(2*sign-1),
        charge=expect(b,C[-1]),phase_density=m.cv(X),
        phase_density_rate=m.cv(A0),moment_data=faces.tolist(),
        drive1=values.tolist(),drive3=prior.tolist(),
        high_odd_column=m.cv(b[6:]),center_variations=dxs.tolist())
    x,v0=X.real,A0.real
    if norm(x)<1e-8 or anchor!=0 or norm(X.real[1:])>1e-8*norm(x):
        return report
    body=x @ gen @ v0
    projected=np.stack([dx @ gen @ v0+x @ gen @ dy for dx,dy in dxs])
    center=[phase_coef(body[1:],t[1:]) for t in projected]
    spin=[phase_coef(a[0,1:],values[:2,0]) for a in faces]
    current=[phase_coef(a[3,1:],values[6:,0]) for a in faces]
    rec=dict(normalized_velocity=(R[-1]*body/(x @ x)).tolist(),
        center_rate_weights=center,spin_rate_over_amplitude_at_ends=spin,
        current_rate_over_amplitude_at_ends=current)
    report["detector_crossing"]=rec
    return report


x=[candidate(n,i,a) for n,i in np.ndindex(12,2) if abs(delta[n,i])<1 for a in (0,1)]


def check_full(order):
    # Independent 84-state collocation with both the base equation and
    # its first magnetic variation. No manufactured time history.
    grid,wt=np.polynomial.legendre.leggauss(order)
    L=np.polynomial.legendre
    xg=(grid+1)/2
    def interp(samples):
        return np.tensordot(L.legvander(grid,5) @ np.linalg.inv(L.legvander(2*m.s-1,5)),
            samples,axes=1)
    h=interp(m.ops["H_coordinate_time"])
    v=interp(m.ops["direct_magnetic_insertions_per_e"][:,0])
    tabs=[]
    for i in range(order):
        poly=L.Legendre.basis(i).integ()
        tabs.append((poly(grid)-poly(-1))/2)
    integ=np.stack(tabs,axis=1) @ np.linalg.inv(L.legvander(grid,order-1))
    start=np.eye(84)[:,:30]
    a=np.tile(start,(order,1,1))
    b=np.zeros_like(a)
    for _ in range(7):
        f0=-1j*m.T*h @ a
        g0=-1j*m.T*(h @ b+v @ a/tau)
        a=start+np.tensordot(integ,f0,axes=1)
        b=np.tensordot(integ,g0,axes=1)
    aa=start+np.tensordot(wt/2,f0,axes=1)
    bb=np.tensordot(wt/2,g0,axes=1)
    O=np.concatenate((F,1j*q.cm(m.ops["H_coordinate_time"][-1],F)/N[-1]))
    jet=adj(aa) @ O @ bb
    checks["evolution_"+str(order)]=norm(aa-m.allU[-1,:,:30])
    checks["center_variation_"+str(order)]=norm(jet+adj(jet)-np.concatenate(ops[2:]))
    # Independent spin insertion on the 84-row evolution.
    ds=adj(aa) @ m.ops["spin_generators"][1:] @ bb
    checks["spin_variation_"+str(order)]=norm(ds+adj(ds)-z[:2])
    return norm(bb[30:,6:])


def sign_test(rec):
    # Sign check on an interval in weight. Use Bernstein coefficients
    # so a grid cannot miss a sign reversal inside the interval.
    base=np.array(rec["moment_data"])
    vals=np.array(rec["drive1"])[:,0]
    spin,kick,entry,_=vals[::2]+1j*vals[1::2]
    spin0,hi,lo,_,_=(base[:,:,1]+1j*base[:,:,2]).T
    # For forward motion, avoid the direction pole near zero momentum.
    # Require at least the magnitude of the n0 counterflow. For the
    # opposite branch the sign is resolved over the full open interval.
    limits=[-w[0].imag/(w[1]-w[0]).imag for w in (lo,hi)]
    left=2*max(limits) if rec["mode"]==9 else 0.
    assert 0<=left<1
    x=np.array([left,1.])
    h=hi[0]*(1-x)+hi[1]*x
    l=lo[0]*(1-x)+lo[1]*x
    t=kick*l-entry*(h-l)/tau
    bern=[sum((t[i]*h[j].conjugate()*l[k].conjugate()).imag
          for i,j,k in itertools.product([0,1],repeat=3) if i+j+k==d)
          for d in range(4)]
    out=np.array(rec["detector_crossing"]["center_rate_weights"])
    assert min(bern)>0 and max(out)<0
    assert min(abs(spin0.imag))>.49 and spin0[0].imag*spin0[1].imag>0
    ratio_bound=abs(spin)/min(abs(spin0.imag))/min(abs(out))
    return dict(p_lower=left,p_upper=1.,kinetic_z_roots=limits,
        kinetic_positive_coefficients=bern,center_weights=out.tolist(),
        spin_over_center_abs_upper_numeric=ratio_bound,
        spin_coefficient=m.cv(np.array(spin)),kick_coefficient=m.cv(np.array(kick)),
        entry_coefficient=m.cv(np.array(entry)))


def phase_response(rec,p,phi):
    """Evaluate conditional slopes at a supplied weight and phase.

    p is the first harmonic probability in an internally normalized pure
    state. The direction and clock belong to the finite model only.
    """
    if not 0<p<1:
        raise ValueError("A nonzero centroid requires both sectors")
    ab=np.array([1-p,p])
    g=2*np.sqrt(p*(1-p))
    v=np.array([np.cos(phi),np.sin(phi)])
    def real_pair(r):
        c=np.array(r)
        return c[:,0]*v[0]-c[:,1]*v[1]
    pos=real_pair(rec["phase_density"])
    vel=real_pair(rec["phase_density_rate"])
    changes=np.tensordot(ab,np.array(rec["center_variations"]),axes=1)
    if norm(pos)<1e-8:
        raise ValueError("Unresolved center direction")
    body=pos @ gen @ vel
    db=(changes[0] @ gen @ vel+pos @ gen @ changes[1])/g
    face=np.tensordot(ab,np.array(rec["moment_data"]),axes=1)
    if min(norm(a[1:]) for a in (body,*face[:4]))<1e-12:
        raise ValueError("Unresolved transverse phase")
    z=face[:,1]+1j*face[:,2]
    data=g*np.array(rec["drive1"]) @ v
    ws,wp,rel=q.relative_phase(data,np.eye(8),z[0],z[2],z[1],tau)
    wc=phase_coef(body[1:],db[1:])
    return np.array([ws,wp,wc,ws-wp,ws-wc])



def routes():
    # Canonical Killing momentum and the current split use different
    # angular generators. Both are in the archive's homogeneous gauge.
    p=np.zeros((3,30,30),complex)
    p[:,6:,6:]=K
    Hkin=1j*q.cm(j,adj(u) @ p @ u)
    torque=1j*q.cm(m.B1[:,0,None],p[None])
    checks["angular_torque"]=norm(Hkin-np.tensordot(q.weights,
        adj(U)[:,None] @ torque @ U[:,None],axes=1))
    checks["angular_conservation"]=norm(q.cm(p[:,None],H))
    h=m.ops["H_coordinate_time"][-1]/N[-1]
    v=m.ops["direct_magnetic_insertions_per_e"][-1,0]/N[-1]
    velocity=1j*q.cm(h,F)
    contact=1j*q.cm(v,F)
    alpha=np.array([np.kron(np.eye(14),a) for a in m.alpha])
    flow=R[-1]*np.einsum("iab,ajk,bkl->ijl",gen,F,velocity,optimize=True)
    fc=R[-1]*np.einsum("iab,ajk,bkl->ijl",gen,F,contact,optimize=True)
    checks["continuity"]=norm(velocity-np.einsum("iba,bjk,ikl->ajl",gen,F,alpha,optimize=True)/R[-1])
    checks["flow_on_columns"]=norm((flow-alpha)[:,:30,:30])
    checks["flow_contact_cross"]=norm(fc[:,:6,6:30])+norm(fc[:,6:30,:6])
    # A single first-harmonic insertion on this pair requires the
    # product's 0-to-2 and 2-to-0 rows as well.
    checks["flow_auxiliary"]=norm(flow[:,30:,:6])+norm(flow[:,:6,30:])
    da=1j*q.cm(j,adj(u) @ m.A @ u)
    drive=m.ops["direct_magnetic_insertions_per_e"][:,0]
    Jfull=np.tensordot(q.weights,adj(m.allU) @ drive @ m.allU,axes=1)
    def centered_flow(psi):
        # The derivative of each subtracted mean multiplies a zero
        # centered expectation. The projected [V,F] contact is zero
        # in these ordered products, as tested above.
        dh=-1j*m.allU[-1] @ Jfull @ psi
        t=m.allU[-1] @ psi
        xc=F-expect(t,F)[:,None,None]*np.eye(84)
        vc=velocity-expect(t,velocity)[:,None,None]*np.eye(84)
        left=dh.conj() @ xc
        right=vc @ t
        diff=left @ right.T+(t.conj() @ xc) @ (vc @ dh).T
        return R[-1]*np.einsum("iab,ab->i",gen,diff.real)
    ptest=(1+np.polynomial.legendre.leggauss(2)[0])/2
    for rec in x:
        bb=np.array(rec["high_odd_column"])
        psi=np.r_[np.zeros(6),bb[:,0]+1j*bb[:,1]]
        lo=adj(u) @ psi
        e=W[:,rec["spin_column"]]
        dh=e.conj() @ Hkin @ lo
        spin=e.conj() @ da @ lo
        rec["killing_variation"]=m.cv(dh)
        rec["integrated_current_variation"]=m.cv(spin)
        if "detector_crossing" not in rec:
            continue
        rel=rec["detector_crossing"]
        a0=np.array(rec["phase_density"])[:,0]
        a1=np.array(rec["phase_density_rate"])[:,0]
        body=a0 @ gen @ a1
        c=np.array(rec["center_variations"])
        center=R[-1]*(np.einsum("ka,iab,b->ki",c[:,0],gen,a1)
                       +np.einsum("a,iab,kb->ki",a0,gen,c[:,1]))
        flow_remainder=spin.real-center
        body_k=expect(psi,p)
        rel["integrated_current_terms"]=dict(center= center.tolist(),
            internal=flow_remainder.tolist(),center_unperturbed= (R[-1]*body).tolist())
        rel["killing_rate_coefficient"]=phase_coef(body_k[1:],dh[1:].real)
        rel["killing_unperturbed"]=body_k.tolist()
        rec["instantaneous_first_moment_norm_per_amplitude"]=norm(a0)
        # Recover both coefficients of the linear polynomial after
        # factoring out the common coherence. No population is selected.
        ab=np.stack([1-ptest,ptest],axis=1)
        direct=[]
        for aa,bb in ab:
            state=np.r_[np.sqrt(aa)*e+np.sqrt(bb)*lo,np.zeros(54)]
            direct.append(centered_flow(state)/(2*np.sqrt(aa*bb)))
        checks["current_split"]=max(checks.get("current_split",0.),
            norm(np.linalg.solve(ab,np.array(direct))-flow_remainder))
        # Test the response scale on the two high-overlap branches.
        if rec["mode"] in (9,11):
            assert rel["killing_rate_coefficient"]>.17
            assert min(abs(center[:,1]))>.05
            assert max(abs(spin.real))<1e-4
            rel["max_first_moment_norm_squared"]=a0 @ a0


def axial_comparison(rec):
    # A falsifiable extra condition: the velocity of the center agrees
    # with the integrated matter or charged velocity on the axial crossing.
    # These equalities are diagnostics only. Neither selects a physical p.
    face=np.array(rec["moment_data"])
    det=rec["detector_crossing"]
    v=det["normalized_velocity"][2]
    idx=rec["spin_column"]
    e=(u @ W)[:,idx]
    charges=np.array([expect(e,C[-1]),rec["charge"]])
    controls={}
    for k,name in [(4,"number"),(3,"charged")]:
        den=np.ones(2) if k==4 else charges
        change=face[:,k,2]-v*den
        p=change[0]/(change[0]-change[1])
        assert 0<p<1 and p>sign_test(rec)["p_lower"]
        ab=np.array([1-p,p])
        g=2*np.sqrt(p*(1-p))
        zB=ab @ face[:,k]
        spot=zB/(ab @ den)
        gap=norm(spot-np.array(det["normalized_velocity"]))
        checks["matched_axial"]=max(checks.get("matched_axial",0.),abs(spot[2]-v))
        ws,wp,wc,sp,sc=phase_response(rec,p,0.)
        if k==4:
            rate=g*np.array(rec["integrated_current_variation"])[:,0]
        else:
            rate=g*np.array(rec["drive1"])[6:,0]
        wcov=phase_coef(zB[1:],rate[-2:])
        wk=g/p*det["killing_rate_coefficient"]
        assert wp>0 and wk>0 and wc<0 and abs(wcov-wc)>.5
        checks["phase_weights"]=max(checks.get("phase_weights",0.),
            abs(wc-ab @ det["center_rate_weights"]/g))
        controls[name]=dict(zero_field_weight_test_only=p,restored_velocity=spot.tolist(),
            zero_field_vector_gap=gap,weight_sensitivity=abs((ab @ den)/(change[0]-change[1])),
            spin=ws,kinetic=wp,center=wc,killing=wk,current=wcov,
            current_minus_center=wcov-wc,spin_minus_center=sc,
            spin_minus_kinetic=sp,spin_minus_killing=ws-wk,
            zero_field_test_extends_to_magnetic_variation=False)
    return controls


def main():
    with np.load(m.p/"independent_review/native_spin_odd_current.npz",allow_pickle=False) as cur:
        rho=cur["incoming_density_difference6"]
        pair=m.pair[:6]
        checks["spin_difference"]=norm(rho-pair @ np.diag([-1.,1]) @ adj(pair))
        checks["archived_current"]=norm(np.einsum("ijk,kj->i",
            (m.A @ C[-1])[:,:6,:6],rho)-cur["incoming_spin_odd_EM_spatial3"])
        checks["archived_mixed"]=norm(op[:,:6,:6])
    checks["spectator_commutation"]=norm(q.cm(K[:,None],H[:,6:,6:]))
    checks["orientation"]=norm(gen[:,0,1:]-np.eye(3))
    second=[check_full(n) for n in (6,9)]
    routes()
    assert min(second)>0 and lost>0
    pattern=[]
    for i in range(6):
        d,b,ep,eo=basis(i,K)
        ps=[np.flatnonzero(abs(j)<1) for j in d.T]
        diff=abs(abs(d[ps[0],0,None])-abs(d[ps[1],1]))
        j,k=np.unravel_index(np.argmin(diff),diff.shape)
        assert ps[0][j]==11 and ps[1][k]==9
        pattern.append(dict(proper_energy_pair=ep.tolist(),proper_first_harmonic=eo.tolist(),
            all_speed_parameters=d.tolist(),nearest_gap=diff.min()))
    phase=np.sum(q.weights*N/R*np.array([r["nearest_gap"] for r in pattern]))*tau
    signs={}
    for rec in x:
        if "detector_crossing" not in rec or rec["mode"] not in (9,11):
            continue
        key=str(rec["mode"])
        signs[key]=sign_test(rec)
        signs[key]["axial_velocity_test"]=axial_comparison(rec)
        # Identity test at opposite phases of an equal-weight pair.
        # The two orthogonal states flip the three slopes together.
        values=[phase_response(rec,0.5,theta) for theta in (0.,np.pi)]
        checks["parity_"+key]=norm(values[0]+values[1])
        checks["relative_sign_"+key]=abs(values[0][3]-values[0][0]+values[0][1])
        assert values[0][1]>0>values[0][2]
    assert set(signs)=={"9","11"}
    assert max(checks.values())<tol,checks
    return dict(passed=True,source_sha256=digest(source),source_code_sha256=digest(code),
        assumptions="Finite n0/n1 coherent inputs, n2 magnetic return, local drive, fixed geometry",
        frame_generator=gen.tolist(),clock=tau,spectral_slices=pattern,
        phase_slip_if_same_sign_tracking=phase,n2_leak_if_truncated=second,
        dropped_n2_velocity_contact=lost,mode_scan=x,
        conversion_per_trial_B=q.previous["field"]["recoil_charge"],
        drive_order=["spin_1","spin_2","kick_1","kick_2","entry_1","entry_2","charged_velocity_1","charged_velocity_2"],drive1_axis_order=["y","z"],
        drive3_axis_order=["x","y"],sign_tests=signs,
        checks=checks,common_survival_cancels=True,spin_selective_survival=None,
        probability_selected=False,incident_matching=None,anomaly_input=False,
        physical_guard_tested=False,guard="2e-10",physical_anomaly=None,
        physical_g_mu=None,total_uncertainty=None)


if __name__=="__main__":
    result=main()
    target=Path(m.args.output)
    target.write_bytes((json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
    print(json.dumps(dict(passed=True,sha256=digest(target),numpy=np.__version__,checks=checks,
        slip=result["phase_slip_if_same_sign_tracking"],n2=result["n2_leak_if_truncated"],
        checked=list(result["sign_tests"]))))
