"""Inclusive daughter momentum, common motion and spin transport tests."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

assert sys.flags.isolated and sys.flags.no_site and __debug__
sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[1]


def pinned(name, expected):
    path = root / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected
    return path


code = pinned("operation_muon_moving_response_20261214/verify_moving.py",
              "77bbdd498d058509845e2a9111148bc318da77dd3484590953ae873a49248feb")
cal = json.loads(pinned("operation_muon_weak_field_20261214/SOURCE_LEDGER.json",
                        "44eaee685833b076a6a9b1be6148057afc797449c232d28dcb16814431ee43ba").read_bytes())
coh = pinned("operation_muon_coherent_current_20261214/verify_coherent.py",
             "52a145ecbbd9c6a4864ce29d89a95cabc39854260523f382ad2b39478d400095")
spec = importlib.util.spec_from_file_location("coherent",coh)
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
m = c.m
np, adj, norm = m.np, m.adj, m.np.linalg.norm
sig = m.pauli
eye = np.eye(2)
eta = np.array([1.,-1.,-1.,-1.])
L = np.concatenate((eye[None],-sig))
H = np.array([np.kron(eye,eye)]+[np.kron(np.diag([-1,1]),a) for a in sig])
mass = np.kron(sig[0],eye)
ratio = 1/float(cal["calibration"]["muon_electron_mass_ratio"]["value_decimal"])
checks = {}


def directions(n):
    x,w = np.polynomial.legendre.leggauss(n)
    x = np.repeat(x,2*n)
    phi = np.tile(np.pi*np.arange(2*n)/n,n)
    s = np.sqrt(1-x*x)
    return np.column_stack((s*np.cos(phi),s*np.sin(phi),x)),np.repeat(w/(4*n),2*n)


def daughter_rows(n,k):
    """Rows (0,E,px,py,pz) in units M=1, normalization 1/(1536 pi^3).

    The 16-dimensional indices are egh and acd in the independent
    left and right daughter tensors. Parent spin indices stay open.
    """
    r = ratio**2
    x,w = np.polynomial.legendre.leggauss(n)
    t = -np.log(ratio)*(x+1)/2
    wt = -np.log(ratio)*w/2
    axis,aw = directions(k)
    pair = np.einsum("i,ieb,idh->ebdh",eta,L,L)
    neutral = np.einsum("i,igc,idh->gcdh",eta,H,L)
    rows = np.zeros((3,5,16,16),complex)

    def sumrow(j,e,p,weight,tensor):
        x = np.column_stack((np.ones(len(axis)),np.full(len(axis),e),axis*p))
        rows[j] += 24*weight*np.einsum("na,n,nij->aij",x,aw,tensor.reshape(-1,16,16))

    for u,v in zip(t,wt):
        # Tagged charged daughter. The two remaining legs are neutral.
        e,p = ratio*np.cosh(u),ratio*np.sinh(u)
        vec = np.column_stack((np.full(len(axis),e),p*axis))
        q = np.array([1,0,0,0])-vec
        Q = np.einsum("na,aij->nij",q,L)
        N = np.einsum("nea,ndh->neadh",Q,Q)/6+(1+r-2*e)*pair/12
        E = np.einsum("na,aij->nij",vec,H)+ratio*mass
        sumrow(0,e,p,v*p*p,np.einsum("neadh,ngc->neghacd",N,E))
        # Tagged neutral. Reparametrize s so the small endpoint is resolved.
        s = np.exp(-2*u)
        z = r/s
        p = (1-s)/2
        vec = np.column_stack((np.full(len(axis),p),p*axis))
        q = np.array([1,0,0,0])-vec
        tag = np.einsum("na,aij->nij",vec,L)
        Qn = np.einsum("na,aij->nij",q,L)
        Qc = np.einsum("na,aij->nij",q,H)
        X = (1-z)*(1+2*z)/6*np.einsum("ngc,ndh->ngcdh",Qc,Qn)
        X += s*(1-z)**2/12*neutral
        X += ratio*(1-z)/2*np.einsum("gc,ndh->ngcdh",mass,Qn)
        sumrow(1,p,p,v*s*p*(1-z),np.einsum("nea,ngcdh->neghacd",tag,X))
        sumrow(2,p,p,v*s*p*(1-z),np.einsum("ndh,ngcea->neghacd",tag,X))
    return rows


def flux(rows, tag):
    rate = rows[0,0]
    target = np.zeros_like(rows[0,1:])
    target[0] = rate
    checks[tag+"_rate"] = norm(rows[:,0]-rate)/norm(rate)
    checks[tag+"_energy_momentum"] = norm(rows[:,1:].sum(0)-target)/norm(rate)
    checks[tag+"_adjoint"] = norm(rows-adj(rows))/norm(rate)
    return dict(rate_norm=norm(rate),individual_space_norms=[norm(a)/norm(rate) for a in rows[:,2:]])


def va_control(rows):
    # Local V-A control only. The inclusive tensor check does not use this choice.
    C = np.zeros((2,4,4,2),complex)
    C[:,:2,:2,:] = np.einsum("i,iab,icd->abcd",eta,L,L)
    U = np.vstack((eye,eye))
    W = np.einsum("abcd,bs->acds",C,U).reshape(16,2)
    out = adj(W) @ rows @ W
    r = ratio**2
    f = 1-8*r+8*r**3-r**4-12*r*r*np.log(r)
    checks["va_rate"] = norm(out[:,0]-eye*f)
    energy = np.trace(out[:,1],axis1=1,axis2=2).real/(2*f)
    soft = out[:,2:]/f
    anis = np.einsum("niab,iba->n",soft,sig).real/6
    checks["va_spin"] = norm(soft-anis[:,None,None,None]*sig)
    checks["va_sum"] = abs(energy.sum()-1)+abs(anis.sum())
    return dict(phase_factor=f,energy_fractions=energy.tolist(),
                momentum_along_spin_over_mass=anis.tolist())


def lab_flux(rows):
    """Moving spin-index tensor and field tangent for every open daughter pair.

    The analytic boost derivatives use rapidity, with gamma time dilation.
    For the transverse change use rotation around axis 1. No velocity is
    chosen for the physical particle. Quadrature nodes are control points.
    """
    errors = dict(inclusive=0.,rapidity=0.,turn=0.,kernel=0.)
    for u0 in np.polynomial.legendre.leggauss(8)[0]:
        # Bounded lab checks in either direction; the identity is algebraic.
        sh = u0
        ch = np.hypot(1,sh)
        v = sh/ch
        boost = np.eye(4)
        boost[0,0] = boost[3,3] = ch
        boost[0,3] = boost[3,0] = sh
        dboost = np.zeros((4,4))
        dboost[0] = boost[3]
        dboost[3] = boost[0]
        rot = np.zeros((4,4))
        rot[2,3],rot[3,2] = -1,1
        # Densities have ordered electron left/right Weyl blocks.
        BL = np.diag([np.sqrt(ch-sh),np.sqrt(ch+sh)])
        BR = np.diag([np.sqrt(ch+sh),np.sqrt(ch-sh)])
        Be = np.kron(np.diag([1.,0.]), BL)+np.kron(np.diag([0.,1.]), BR)
        Z = np.kron(BL,np.kron(Be,BL))
        e4 = np.eye(4)
        def infinitesimal(l,b):
            return (np.kron(l,np.eye(8))+np.kron(eye,np.kron(b,eye))+
                    np.kron(np.eye(8),l))
        long = infinitesimal(-sig[2]/2,np.kron(np.diag([-1,1]),sig[2])/2)
        turn = infinitesimal(-1j*sig[0]/2,np.kron(eye,-1j*sig[0]/2))
        lab = Z @ rows @ adj(Z)/ch
        weighted = np.einsum("ia,sajk->sijk",boost,lab[:,1:]).sum(0)
        rate = lab[0,0]
        P = boost[:,0,None,None]
        errors["inclusive"] = max(errors["inclusive"],norm(weighted-P*rate)/norm(weighted))
        # Each bilinear row is open, so additional left and right tensor
        # derivatives multiply the already checked identity independently.
        for key,X,Bp,g in (("rapidity",long,dboost,v),("turn",turn,rot @ boost,0.)):
            dl = X @ lab + lab @ adj(X)-g*lab
            dw = np.einsum("ia,sajk->sijk",Bp,lab[:,1:]).sum(0)
            dw += np.einsum("ia,sajk->sijk",boost,dl[:,1:]).sum(0)
            diff = dw-Bp[:,0,None,None]*rate-P*dl[0,0]
            errors[key] = max(errors[key],norm(diff)/norm(weighted))
        # Independent check against the boosted Weyl spin sums.
        errors["kernel"] = max(errors["kernel"],norm(BL @ BL-ch*eye+sh*sig[2])+norm(Be @ mass @ Be-mass))
    checks.update({"lab_"+key:value for key,value in errors.items()})


def spin_transport():
    # Positive transverse momentum. Units of the invariant mass, with
    # eB factored out for a negative lepton. Dirac representation.
    alpha = np.array([np.kron(sig[0],s) for s in sig])
    beta = np.kron(sig[2],eye)
    axes = np.array([np.kron(eye,s) for s in sig])
    errors = dict(projector=0.,spin=0.,orbit=0.,transport=0.,relative=0.,response=0.,loss=0.)
    samples = []
    for t in (1+np.polynomial.legendre.leggauss(9)[0])/2:
        E = (1+t*t)/(1-t*t)
        p = 2*t/(1-t*t)
        U = np.vstack((eye,t*sig[2]))/np.sqrt(1+t*t)
        h = beta+p*alpha[2]
        P = U @ adj(U)
        err = norm(h/E @ U-U)+norm(P-(np.eye(4)+h/E)/2)
        errors["projector"] = max(errors["projector"],err)
        X = adj(U) @ alpha[1] @ (np.eye(4)-P) @ alpha[2] @ U/(2*E)
        local = -0.5j*(X-adj(X))
        dU = -p/E*np.vstack((np.zeros((2,2)),sig[1]))/np.sqrt(2*E*(E+1))
        rotation = -1j*adj(U) @ dU
        orbital = p/E/p
        errors["spin"] = max(errors["spin"],norm(2*local-sig[0]/E**2))
        errors["orbit"] = max(errors["orbit"],norm(adj(U) @ alpha[2] @ U/p-eye*orbital))
        errors["transport"] = max(errors["transport"],norm(2*rotation-sig[0]*(E-1)/E**2))
        errors["relative"] = max(errors["relative"],norm(2*(local+rotation)-sig[0]*orbital))
        # Test the readout's derivative in a unit Pauli direction,
        # without assigning a value to its coefficient.
        tangent = adj(U) @ beta @ axes[0] @ U
        errors["response"] = max(errors["response"],norm(tangent-sig[0]))
        # Linear spin loss may mix both columns. Check all Hermitian
        # directions in a rotating frame and both antipodal spin states.
        for G in L:
            loss = -0.5*G
            for op in (local+rotation,tangent/2):
                deriv = -1j*op+loss
                herm = 0.5j*(deriv-adj(deriv))
                diff = 0j
                for sign in (1,-1):
                    rho = (eye+sign*sig[2])/2
                    dr = deriv @ rho+rho @ adj(deriv)
                    dr -= rho*np.trace(dr)
                    diff -= sign*np.trace(dr @ sig[1])/2
                errors["loss"] = max(errors["loss"],norm(herm-op)+abs(diff-np.trace(sig[0] @ op)))
        samples.append(dict(velocity=p/E,gamma=E,orbital=orbital,
            local=np.trace(sig[0] @ local).real,frame=np.trace(sig[0] @ rotation).real))
    checks.update({"spin_"+key:value for key,value in errors.items()})
    return samples


def common_motion():
    """Test for two spin columns with common current in the actual
    retained Dirac operator. No rest condition or momentum fit."""
    out = []
    for i,name in enumerate(m.labels):
        h = m.H[i,:6,:6]/m.lapse[i]
        blocks = h[:4,:4].reshape(2,2,2,2).transpose(0,2,1,3)
        left = np.einsum("kij,abji->kab",sig,blocks)/2
        w = np.einsum("kab,jba->kj",left,sig)/2
        field = m.wall_data(m.hist[name+"_raw_fields"])
        R = field["R4"]
        checks["angular_"+name] = norm(2*np.sqrt(2)*R*w-field["connection"][2:,:3])
        checks["mass_"+name] = norm(h[:4,4:]-np.kron(
            np.trace(h[:4,4:].reshape(2,2,2),axis1=1,axis2=2)[:,None]/2,eye))
        g = -R*w.real
        sv = np.linalg.svd(w.real,compute_uv=False)
        s_high,s_low = R*sv[0],R*sv[-1]
        assert 0<s_low<s_high<1
        bound = s_low**2*(1-s_high**2)**2
        # Check the two compatibility directions in each frame pair.
        comm = []
        for j in range(3):
            a,b = g[(j+1)%3],g[(j+2)%3]
            d = np.cross(a,b)
            f1,f2 = a-np.cross(b,d),b-np.cross(d,a)
            ob = norm(np.cross(f1,f2))
            assert ob>=bound-1e-13
            comm.append(ob)
            s1,s2 = np.linalg.svd(np.stack((a,b)),compute_uv=False)
            checks["bracket_"+name+str(j)] = abs(ob-s1*s2*(1-s2*s2)*(1-s1*s1))
        out.append(dict(slice=name,spin_isospin_matrix=w.real.tolist(),
                        singular_values=sv.tolist(),spatial_min=s_low,spatial_max=s_high,
                        obstruction_lower_bound=bound,axis_tests=comm))
    return out


def irreducible(h,sl,n):
    """Recover the angular representation from the archive itself."""
    k = n+1
    x = (h[sl,sl]-np.kron(np.eye(k*k),h[:6,:6])).reshape(k*k,6,k*k,6)
    J = m.radii[0]/12*np.einsum("iab,lbma->ilm",m.alpha,x)
    z = np.arange(k)-n/2
    up = np.diag(np.sqrt((n/2-z[:-1])*(n/2+1+z[:-1])),-1)
    spin = np.array([(up+up.T)/2,(up-up.T)/(2j),np.diag(z)])
    legs = [np.linalg.eigh(J[2])[1][:,-k:]]
    for coef in np.diag(up,-1)[::-1]:
        legs.append((J[0]-1j*J[1]) @ legs[-1]/coef)
    basis = np.stack(legs[::-1],axis=2).reshape(k*k,k*k)
    checks["angular_su2_"+str(n)] = norm(J[0] @ J[1]-J[1] @ J[0]-1j*J[2])
    checks["angular_frame_"+str(n)] = norm(adj(basis) @ basis-np.eye(k*k))
    checks["angular_reconstruction_"+str(n)] = norm(adj(basis) @ J @ basis-np.kron(np.eye(k),spin))
    return np.kron(basis,np.eye(6)),spin


def angular():
    """Whole retained angular spectrum and spin response on all 84 rows."""
    h = m.ops["H_coordinate_time"]/m.lapse[:,None,None]
    U = m.allU
    S = np.kron(np.eye(14),np.kron(np.eye(3),sig))/2
    A = np.kron(np.eye(14),m.alpha)
    V = m.ops["direct_magnetic_insertions_per_e"]
    parity = np.diag(np.repeat([1.,-1.,1.],[6,24,54]))
    ordered = (slice(0,6),slice(6,30),slice(30,84))
    sectors = np.diag(np.repeat([0.,1.,2.],[6,24,54]))
    checks["hamiltonian_sector"] = norm(h @ sectors-sectors @ h)
    checks["spin_matrix"] = norm(S[:,:30,:30]-m.S)
    checks["velocity_matrix"] = norm(A[:,:30,:30]-m.A)
    checks["propagator_sector"] = norm(U @ sectors-sectors @ U)
    checks["field_odd"] = norm(V @ parity+parity @ V)
    wt = np.r_[0.,np.polynomial.legendre.leggauss(4)[1],0.]*m.T/(2*m.proper)
    J = np.tensordot(wt,adj(U)[:,None] @ V @ U[:,None],axes=1)
    obs = adj(U[-1]) @ S @ U[-1]
    torque = 1j*(J[:,None] @ obs-obs @ J[:,None])
    checks["finite_spin_odd"] = norm(torque @ parity+parity @ torque)
    frames = [irreducible(h[0],sl,l) for l,sl in enumerate(ordered)]
    result = []
    for t in range(6):
        groups = []
        for l,sl in enumerate(ordered):
            a = h[t,sl,sl]
            k = l+1
            e,f = np.linalg.eigh(a)
            c = e.reshape(-1,k)
            W = f.reshape(len(a),-1,k).transpose(1,0,2)
            width = np.ptp(c,axis=1).max()
            checks["width_%d_%d"%(t,l)] = width
            def anisotropy(O):
                x = adj(W)[:,None] @ O[:,sl,sl] @ W[:,None]
                return norm(x-np.eye(k)*np.trace(x,axis1=-2,axis2=-1)[:,:,None,None]/k)
            sa,va = anisotropy(S),anisotropy(A)
            Q,Jl = frames[l]
            tag = str(t)+"_"+str(l)
            hred = np.kron(np.eye(k),h[t,:6,:6])+2*sum(
                np.kron(a,b) for a,b in zip(Jl,m.alpha))/m.radii[t]
            checks["angular_h_"+tag] = norm(a-Q @ np.kron(np.eye(k),hred) @ adj(Q))
            er,T = np.linalg.eigh(hred)
            checks["angular_e_"+tag] = norm(c-er[:,None])
            reduced = []
            for label,op in (("spin",S),("velocity",A)):
                B = np.kron(np.eye(k),op[:,:6,:6])
                checks["angular_"+label+"_"+tag] = norm(op[:,sl,sl]-Q @ np.kron(np.eye(k),B) @ adj(Q))
                reduced.append(np.diagonal(adj(T) @ B @ T,axis1=1,axis2=2).real.T)
            s,vel = reduced
            groups.append(dict(n=l,multiplicity=k,distinct=len(c),width=width,
                central_energies=er.tolist(),direct_spin_spread=sa,direct_velocity_spread=va,
                spin=s.tolist(),velocity=vel.tolist(),
                max_transverse_spin=max(norm(s[:,:2],axis=1))))
        gap = np.diff(np.sort(np.concatenate([q["central_energies"] for q in groups]))).min()
        result.append(dict(groups=groups,min_gap=gap))
    return dict(slices=result,finite_direct_torque_norm=norm(torque))


def angular_current(S,V,U,wt):
    """Evaluate the one integrated moment with controlled spin transport.
    The bound is internal to the retained Hamiltonian interpolant."""
    lp = np.polynomial.legendre
    t = 2*m.s-1
    grid = lp.legvander(t,5)
    H = m.ops["H_coordinate_time"]
    coef = np.tensordot(np.linalg.inv(grid),H,axes=1)
    hsup = sum(np.linalg.norm(q,ord=2) for q in coef)
    x = 2*hsup*m.T
    tail = 2*norm(S,ord=2)*sum(abs(w)*norm(v,ord=2) for w,v in zip(wt,V))
    tail *= np.exp(x)*x**3/6
    def first(z):
        weights = np.array([p.integ()(1)-p.integ()(z) for p in
                           (lp.Legendre.basis(k) for k in range(6))])
        integral = np.tensordot(weights*m.T/2,coef,axes=1)
        return 1j*c.q.cm(integral,S)
    # deg H=5 and deg (integrated H)=6. Six nodes integrate degree 11.
    zz,ww = lp.leggauss(6)
    sums = np.zeros((3,84,84),complex)
    for i,z in enumerate(t):
        if wt[i]==0:
            continue
        nodes = z+(1-z)*(1+zz)/2
        mat = np.tensordot(lp.legvander(nodes,5),coef,axes=1)
        inner = np.stack([first(a) for a in nodes])
        second = 1j*(1-z)*m.T/4*np.tensordot(ww,c.q.cm(mat,inner),axes=1)
        s = np.stack([S,first(z),second])
        sums += wt[i]*adj(U[i]) @ (1j*c.q.cm(V[i],s)) @ U[i]
    return np.cumsum(sums,axis=0),hsup,tail


def stress(U,wt,B,Pi):
    """Resolve the first transported spin correction into its two
    independent terms, using the covariant kinetic momentum."""
    A = np.kron(np.eye(14),m.alpha)
    Sigma = np.kron(np.eye(42),sig)
    eps = m.epsilon()
    checks["spin_angular"] = norm(1j*c.q.cm(m.ops["H_coordinate_time"],Sigma[1]/2)-
        np.einsum("jk, kab,tjbc->tac",eps[1],A,Pi,optimize=True))
    lp = np.polynomial.legendre
    t = 2*m.s-1
    fit = np.linalg.inv(lp.legvander(t,5))
    values = np.zeros((2,84,84),complex)
    contacts = np.zeros((6,84,84),complex)
    for h,z in enumerate(t):
        if wt[h]==0:
            continue
        f = np.array([p.integ()(1)-p.integ()(z) for p in
                      (lp.Legendre.basis(i) for i in range(6))])
        P = np.tensordot((m.T/2*f) @ fit,Pi,axes=1)
        pieces = np.zeros_like(values)
        for j,k in np.argwhere(eps[1]):
            pieces[1] += 1j*eps[1,j,k]*c.q.cm(B[h,k],P[j])
            for i,r in np.argwhere(eps[:,k,:]):
                u = B[h,i] @ P[j]
                pieces[0] -= eps[1,j,k]*eps[i,k,r]*Sigma[r] @ (u+adj(u))
        values += wt[h]*adj(U[h]) @ pieces @ U[h]
        contacts[h] = wt[h]*pieces[1]
    return values,contacts


def positive_test(x,signal,Q,label):
    """SVD factors give two positive densities. No prepared state picked."""
    a,s,b = np.linalg.svd(x,full_matrices=False)
    assert abs(2*sum(s)-1)<1e-12
    half = []
    for sign in (-1,1):
        r = np.zeros((84,len(s)),complex)
        r[6:30] = a
        r[np.r_[0:6,30:84]] = sign*adj(b)
        rho = (r*s) @ adj(r)
        checks[label+"trace_"+str(sign)] = abs(np.trace(rho)-1)
        checks[label+"positivity_"+str(sign)] = max(0.,-np.linalg.eigvalsh(rho)[0])
        half.append(rho)
    diff = (half[1]-half[0])/2
    checks[label+"positive_signal"] = abs(np.trace(Q @ diff)-signal)
    checks[label+"same_even"] = norm(diff[6:30,6:30])+norm(diff[np.ix_(np.r_[0:6,30:84],np.r_[0:6,30:84])])
    return [np.trace(Q @ rho).real for rho in half]


def motion_projection():
    """Reduce the 84-row spin response modulo equal measured motion.
    Never choose a weight, a phase or a spin density."""
    U,F,A = c.m.allU,c.F,np.kron(np.eye(14),m.alpha)
    S = .5*np.kron(np.eye(42),sig)
    eps = m.epsilon()
    v = m.ops["direct_magnetic_insertions_per_e"][:,0]
    wt = c.q.weights
    J = np.tensordot(wt,adj(U) @ v @ U,axes=1)
    D = -np.diag([1,-1,-1,-1]) @ c.gen @ np.diag([1,-1,-1,-1])
    even = np.r_[0:6,30:84]
    def block(a):
        return a[...,6:30,:][...,even]
    def real(a):
        b = block(a).reshape(-1,1440)
        return np.c_[b.real,b.imag]
    def back(v):
        return (v[:1440]+1j*v[1440:]).reshape(24,60)
    rows = []
    labels = []
    source_rows = []
    drive,physical = [],[]
    def retain(label,M):
        for j,row in enumerate(real(M)):
            labels.append(label+"_"+str(j))
            rows.append(row)
    K = np.zeros((3,84,84),complex)
    Y = np.zeros_like(K)
    direct = np.zeros((84,84),complex)
    kinetic,velocity,current,contact = [],[],[],[]
    for i in range(6):
        def pull(a):
            return adj(U[i]) @ a @ U[i]
        h = m.ops["H_coordinate_time"][i]/m.lapse[i]
        R = m.radii[i]
        w = m.wall_data(m.hist[m.labels[i]+"_raw_fields"])
        g = np.kron(np.eye(14),-1j*m.G)
        C = np.einsum("i,ijk->jk",w["charge"],g)
        source_rows.append(real(pull((F[:,None,None] @ g[None,:,None] @
            np.concatenate((np.eye(84)[None],A))[None,None,:]).reshape(64,84,84))))
        field = np.zeros((3,4))
        field[:,1:] = -R*R/2*eps[:,:,0]
        # dH/d(eB) in the invariant frame. K denotes its integrated
        # canonical torque via the opposite translation Lie derivative.
        t = field @ D.transpose(0,2,1)
        phi = -np.einsum("jab,ijb->ia",c.gen,t)/3
        coexact = t-np.einsum("jab,ib->ija",c.gen,phi)
        def vertex(f,T):
            return m.lapse[i]/R*np.einsum("ija,akl,jln->ikn",f,F,A @ T,optimize=True)
        K -= wt[i]*pull(vertex(t,C))
        Y -= wt[i]*pull(vertex(coexact,w["charge"][-1]*g[-1]))
        direct += wt[i]*pull(1j*c.q.cm(v[i],S[1]))
        checks["mixed_"+str(i)] = norm(1j*c.q.cm(v[i],S[1])-m.lapse[i]*R/2*F[2] @ A[0] @ C)
        retain("position_"+str(i),pull(F))
        retain("charge_"+str(i),pull(F @ C))
        retain("velocity_"+str(i),pull(1j*c.q.cm(h,F)))
        # First harmonics of the aligned current and of the ordinary
        # lepton current are deliberately left available for spin.
        derivative = 1j*R*np.einsum("aij,mjni->amn",m.alpha,
            (h-np.kron(np.eye(14),h[:6,:6])).reshape(14,6,14,6))/6
        B = np.einsum("ai,ijk->ajk",w["connection"][2:],g)
        pi = (-1j*np.kron(derivative,np.eye(6))+B)/R
        physical.append(m.lapse[i]*pi)
        drive.append(m.lapse[i]/R*np.einsum("ia,ajk->ijk",field,F @ C))
        kinetic.append(pull(pi))
        contact.append(pull(np.einsum("ia,ajk->ijk",field,F @ C)/R))
        velocity.append(pull(A))
        current.append(pull(A @ C))
    retain("canonical",K)
    retain("central_exchange",Y)
    retain("kinetic_entry",contact[0])
    retain("kinetic_exit",1j*c.q.cm(J,kinetic[-1])+(contact[-1]-contact[0])/m.proper)
    retain("number_response",1j*c.q.cm(J,velocity[-1]))
    retain("charge_response",1j*c.q.cm(J,current[-1]))
    torque = 1j*c.q.cm(J,pull(S[1]))
    checks["homogeneous_contact"] = norm(block(K)[1,:,:6]-block(c.q.cm(J,embed(c.K[1]))*1j)[:,:6])
    # These constraints are a diagnostic, not the physical orbit.
    M = np.array(rows)
    scales = norm(M,axis=1)
    assert [l for l,s in zip(labels,scales) if s==0]==["kinetic_entry_0"]
    use = scales>0
    labels = [l for l,k in zip(labels,use) if k]
    M = M[use]
    scales = scales[use]
    rows = M.copy()
    M = M/scales[:,None]
    a,s,b = np.linalg.svd(M,full_matrices=False)
    y = real(torque)[0]
    report = []
    null = y-b.T @ (b @ y)
    null /= 2*sum(np.linalg.svd(back(null),compute_uv=False))
    checks["all_motion"] = norm(M @ null)
    strength = 2*y @ null
    pair = positive_test(back(null),strength,torque,"motion_")
    approx,hsup,tail = angular_current(S[1],v,U,wt)
    errors = [norm(block(torque-approx[i]),ord=2) for i in range(3)]
    checks["integrated_current"] = norm(approx[0]-direct)
    checks["transport_current"] = norm(approx[-1]-torque)
    cond = dict(interpolant_operator_bound=hsup,successive_operator_errors=errors,
                interpolation_tail=tail,current_on_probe=2*real(direct)[0] @ null,
                transported_on_probe=2*real(approx[-1])[0] @ null,
                positive_density_readouts=pair,half_difference=strength,
                mixed_density=m.cv(back(null)))
    # Supplying only the weighted direct current can still leave
    # an upstream spin-rotation signal. Check a second numerical direction.
    d = real(direct)[0]
    delta = d-b.T @ (b @ d)
    aug = null-(null @ delta)/(delta @ delta)*delta
    for _ in range(2):
        aug -= b.T @ (b @ aug)
        aug -= (aug @ delta)/(delta @ delta)*delta
    aug /= 2*sum(np.linalg.svd(back(aug),compute_uv=False))
    checks["matched_current_and_motion"] = norm(M @ aug)+abs(d @ aug)
    cond["after_direct_signals"] = positive_test(back(aug),2*y @ aug,torque,"direct_")
    cond["after_direct_mixed_density"] = m.cv(back(aug))
    CM = np.vstack(source_rows)
    ss = norm(CM,axis=1)
    inv = (CM/ss[:,None])
    # Check whether the direct and next transport pieces can be
    # evaluated with only archived classes of instantaneous currents.
    left,values,right = np.linalg.svd(inv,full_matrices=False)
    read = []
    rest = real(torque-direct)[0]
    for cut in (1e-6,1e-9,1e-12):
        num = int(np.sum(values>cut*values[0]))
        weights = left[:,:num] @ ((right[:num] @ rest)/values[:num])
        delta_y = rest-weights @ inv
        read.append(dict(cut=cut,count=num,weight_norm=norm(weights),
                           remaining=norm(back(delta_y),ord=2)))
    pieces,contacts = stress(U,wt,np.array(drive),np.array(physical))
    # Time-local decomposition of the first connection commutator into
    # angular density currents and of the direct torque into flux currents.
    basis = (F[:,None] @ g[None,:]).reshape(16,-1).T
    weights = np.zeros((6,4,4,4))
    for i in range(6):
        z = np.linalg.lstsq(basis,contacts[i].ravel(),rcond=None)[0]
        checks["density_contact_"+str(i)] = norm(basis @ z.real-contacts[i].ravel())
        weights[i,:,:,0] = z.real.reshape(4,4)
        Q = m.wall_data(m.hist[m.labels[i]+"_raw_fields"])["charge"]
        weights[i,2,:,1] = wt[i]*m.lapse[i]*m.radii[i]/2*Q
    extra = pieces[0]+approx[2]-approx[1]
    readout = weights.ravel() @ CM+real(extra)[0]
    cond["local_current_weights"] = weights.tolist()
    cond["extra_norm"] = norm(block(extra),ord=2)
    cond["local_readout_error"] = norm(back(y-readout),ord=2)
    checks["local_readout"] = norm(y-readout)
    cond["correlation_block"] = m.cv(block(extra))
    checks["stress"] = norm(pieces.sum(0)-(approx[1]-direct))
    checks["trace_rows"] = norm(rows @ null)
    joined = np.vstack((M,inv))
    rot,ssj,full = np.linalg.svd(joined,full_matrices=False)
    joint = []
    for cut in (1e-6,1e-9,1e-12,1e-14):
        k = int(np.sum(ssj>cut*ssj[0]))
        weights = rot[:,:k] @ ((full[:k] @ rest)/ssj[:k])
        r0 = rest-weights @ joined
        joint.append(dict(cut=cut,count=k,weights_norm=norm(weights),bound=norm(back(r0),ord=2)))
    cond["joint_reconstruction"] = joint
    k = joint[0]["count"]
    projector = (rot[:,:k]/ssj[:k]) @ full[:k]
    stress_row = real(pieces[0])[0]
    seagull = real(pieces[1])[0]
    w = projector @ (rest-stress_row)
    residual = rest-stress_row-w @ joined
    cond["with_stress"] = dict(weight_norm=norm(w),
        bound=norm(back(residual),ord=2),seagull_residual=norm(back(
                    seagull-(projector @ seagull) @ joined),ord=2))
    two = real(approx[2]-approx[1])[0]
    w2 = projector @ (rest-stress_row-two)
    cond["with_both"] = dict(weight_norm=norm(w2),bound=norm(back(
                            rest-stress_row-two-w2 @ joined),ord=2))
    applied = {}
    terms = np.stack((direct,pieces[0],pieces[1],approx[2]-approx[1],torque))
    for record in c.x:
        if record["mode"] not in (9,11) or "detector_crossing" not in record:
            continue
        key = str(record["mode"])
        odd = np.array(record["high_odd_column"])
        u = np.r_[c.W[:,record["spin_column"]],np.zeros(54)]
        z = adj(U[-1]) @ np.r_[np.zeros(6),odd[:,0]+1j*odd[:,1],np.zeros(54)]
        cross = u.conj() @ terms @ z
        expected = np.array(record["drive1"])[0]
        checks["prior_"+key] = norm(np.array([cross[-1].real,-cross[-1].imag])-expected)
        checks["response_"+key] = abs(sum(cross[:-1])-cross[-1])
        applied[key] = m.cv(cross)
    cond["previous_trial_terms"] = applied
    mixed = rest.copy()
    for _ in range(2):
        mixed -= full.T @ (full @ mixed)
    mixed /= 2*sum(np.linalg.svd(back(mixed),compute_uv=False))
    checks["all_source"] = norm(joined @ mixed)
    cond["all_source_signals"] = positive_test(back(mixed),2*y @ mixed,torque,"all_")
    cond["all_source_mixed_density"] = m.cv(back(mixed))
    cond["correlation_on_all_source_test"] = 2*real(extra)[0] @ mixed
    cond["stress_terms"] = (2*real(pieces) @ mixed).tolist()
    cond["current_cuts"] = read
    cond["stress_error"] = 2*real(torque-approx[1])[0] @ mixed
    cond["second_error"] = 2*real(torque-approx[2])[0] @ mixed
    cond["stress_norms"] = [norm(block(X),ord=2) for X in pieces]
    cond["ordered_current_rows"] = len(inv)
    cond["normalized_signal_mismatch"] = norm(joined @ mixed)
    cond["ordinary_signal_mismatch"] = norm(CM @ mixed)
    for scale in (1e-5,1e-8):
        k = int(np.sum(s>s[0]*scale))
        lam = a[:,:k] @ ((b[:k] @ y)/s[:k])
        residual = y-lam @ M
        coef = lam/scales
        checks["row_reassembly_"+str(k)] = norm(y-residual-coef @ np.array(rows))
        X = back(residual)
        sv = np.linalg.svd(X,compute_uv=False)
        probe = residual/(2*sum(sv))
        report.append(dict(rank_at_cut=k,relative_cut=scale,
            raw_norm=norm(y),remaining_norm=norm(residual),bound=sv[0],
            coefficients=coef.tolist(),normalized_motion_on_probe=norm(M @ probe),
            spin_on_probe=2*y @ probe,weight_norm=norm(lam)))
    return dict(mixed=cond,rows=labels,scales=scales.tolist(),dual=report,
                spin_block=m.cv(block(torque)),direct_block_norm=norm(block(direct)),
                propagated_minus_direct=norm(block(torque-direct)))


def embed(matrix):
    out = np.zeros((84,84),complex)
    out[6:30,6:30] = matrix
    return out


def calibration():
    # Use only independent optical / recoil constants. No moment as input.
    values = cal["calibration"]
    exact = cal["exact_SI"]
    unit = lambda key: float(values[key]["value_decimal"])
    kg = 2*float(exact["h_J_s"])*unit("R_infinity")*unit("alpha_inverse_0")**2/(
        float(exact["c_m_s"])*ratio)
    return dict(optical_mass_kg=kg,muon_electron_ratio=1/ratio,
                gamma_times_orbital_Hz_per_T=float(exact["e_C"])/(2*np.pi*kg))


def run():
    a = daughter_rows(26,3)
    b = daughter_rows(36,4)
    checks["orders"] = norm(b-a)/norm(b)
    first,second = flux(a,"coarse"),flux(b,"fine")
    control = va_control(b)
    lab_flux(b)
    spin = spin_transport()
    common = common_motion()
    ang = angular()
    trial = motion_projection()
    x = trial["mixed"]
    # The three sensitivity directions are regenerated above. The
    # exported matrix is the reusable extra observable, not a density.
    for key in ("mixed_density","after_direct_mixed_density","all_source_mixed_density"):
        del x[key]
    del trial["spin_block"]
    assert len(trial["rows"])==89 and x["ordered_current_rows"]==384
    assert min(s["min_gap"] for s in ang["slices"])>1e-5
    assert min(z["obstruction_lower_bound"] for z in common)>.14
    assert min(abs(i) for i in x["all_source_signals"])>1e-11
    assert x["successive_operator_errors"][-1]<x["interpolation_tail"]<1e-12
    assert x["local_readout_error"]<1e-13 and x["extra_norm"]>1e-6
    for data in x["previous_trial_terms"].values():
        assert sum(row[0] for row in data[:3])*data[-1][0]<0
    assert max(checks.values())<1e-11,checks
    return dict(passed=True,checks=checks,normalization=calibration(),
                local_decay=dict(coarse=first,fine=second,va_control=control,
                    order=["electron","nu_mu","anti_nu_e"]),
                local_negative_lepton_control=spin,local_common_motion=common,
                angular=ang,trial=trial,trial_proper_interval=m.proper,
                assumptions="Local three-body inclusive kinematics and isolated moving spin controls. Fixed incoming-hi field derivative on 84 retained rows.",
                physical_guard_tested=False,guard="2e-10",physical_anomaly=None,
                physical_g_mu=None,total_uncertainty=None,anomaly_input=False,
                probability_selected=False,physical_mixed_correlation=None)


if __name__ == "__main__":
    out = run()
    target = Path(m.args.output)
    target.write_bytes((json.dumps(out,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode())
    print(json.dumps(dict(passed=True,result=hashlib.sha256(target.read_bytes()).hexdigest(),
        numpy=np.__version__,checks=len(checks),largest=max(checks.values()),
        calibration=out["normalization"],bound=min(x["obstruction_lower_bound"]
            for x in out["local_common_motion"]),coupling=out["trial"]["mixed"]["extra_norm"])))
