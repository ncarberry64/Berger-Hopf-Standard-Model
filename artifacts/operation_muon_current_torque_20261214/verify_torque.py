"""Source and propagation of the transverse spin torque in the saved trial.
Run in the same isolated interpreter and inspected NumPy installation as
the predecessor. Nothing here picks a population or fits an anomaly.
"""
import sys
from pathlib import Path
import importlib.util
import hashlib
import json

assert sys.flags.isolated and sys.flags.no_site and __debug__
sys.dont_write_bytecode = True
old = Path(__file__).resolve().parent.parent / "operation_muon_moving_response_20261214"
def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


code = old / "verify_moving.py"
source = old / "RESULT.json"
assert digest(code)=="77bbdd498d058509845e2a9111148bc318da77dd3484590953ae873a49248feb"
assert digest(source)=="b30164bd55c17848c1072d769e244626198c2a2c915f78ca5f25b83255fd8bf4"
spec = importlib.util.spec_from_file_location("moving",code)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
previous = json.loads(source.read_bytes())
np, adj, norm = m.np, m.adj, m.norm
tol = 2e-10
U,H,S,A,C,N,R,T = m.U,m.H,m.S,m.A,m.charge,m.lapse,m.radii,m.T
V = m.B1
f = m.F/2
odd = np.eye(30)[:,6:]
W = m.base
weights = np.r_[0,np.polynomial.legendre.leggauss(4)[1]/2,0]*T/m.proper
eps = m.epsilon()


def rows(op):
    """Trace pairing with incoming column-to-first-harmonic coherence."""
    a = adj(odd) @ op @ W
    return np.concatenate((a.real,a.imag),axis=-2).reshape(a.shape[:-2]+(96,))


def cm(x,y):
    return x @ y-y @ x


def decomp():
    direct, full, current, drift, density = [],[],[],[],[]
    errors = []
    for u,n,r,c,v in zip(U,N,R,C,V):
        # First moment f_a of the vector current with lepton charge -eC.
        # In this file J is the positive C convention with -e removed.
        J = f[:,None] @ A @ c
        L = u @ adj(U[-1])
        sf = L @ S @ adj(L)
        transport = 1j*cm(v[:,None],sf-S)
        induced = 1j*cm(v[:,None],sf)
        # Scalar in spin space commutes with S. In these indices k is
        # field axis and m is the readout. The third-axis transverse
        # entries reduce to q_m J_3.
        D = n*r/2*(J[1:].swapaxes(0,1)-np.eye(3)[:,:,None,None]*np.einsum("mmij->ij",J[1:]))
        recon = -n*r/2*np.einsum("ijk,jiab->kab",eps,J[1:])
        errors.append(max(norm(recon-v),norm(1j*cm(v[:,None],S)-D),norm(D+transport-induced)))
        def back(x):
            return rows(adj(u) @ x @ u)
        direct.append(back(D))
        full.append(back(induced))
        current.append(back(J))
        drift.append(back(transport))
        density.append(back(f @ c))
    assert max(errors)<tol,errors
    def avg(x):
        return np.tensordot(weights,x,axes=1)
    return avg(full),avg(direct),avg(drift),np.array(current),np.array(density),max(errors)



def magnitude(x):
    return float(norm(x,ord=2))


def sv(x):
    return np.linalg.svd(x,compute_uv=False)


def gauge_observables():
    # Hamiltonian derivatives. Remove N/R from the material Ai rows.
    gen = np.array([np.kron(np.eye(5),-1j*g) for g in m.G])
    base = np.concatenate((gen[:,None],A @ gen[:,None]),axis=1)
    op = (f[:,None,None] @ base).reshape(64,30,30)
    assert norm(op-adj(op))<tol
    w = m.wall_data(m.hist["hi_raw_fields"])
    assert norm(np.einsum("i,ijk->jk",w["charge"],gen)-C[-1])<tol
    # Derivative for the fixed right frame. The clock is already in
    # proper wall time. The normalized current has no geometric weight.
    dh = 1j*cm(H[-1]/N[-1],op)
    return op,dh


def targets():
    # The kinetic momentum direction is in the internal moving frame.
    # Keep the explicit potential contact at BOTH time faces.
    u = U[-1]
    pi = m.PI[-1]
    V3 = V[:,2]
    j = np.tensordot(weights,adj(U) @ V3 @ U,axes=1)
    spin = 1j*cm(j,adj(u) @ S @ u)
    velocity = 1j*cm(j,adj(u) @ A @ C[-1] @ u)
    for i in (0,-1):
        variation = -R[i]/2*np.einsum("ij,jab->iab",eps[:,:,2],f[1:] @ C[i])
        assert norm(variation-m.PIb[i,2])<tol
    before = m.PIb[0,2]
    after = adj(u) @ m.PIb[-1,2] @ u
    state = 1j*cm(j,adj(u) @ pi @ u)
    contact = (after-before)/m.proper
    delta = state+contact
    basis = np.concatenate((spin[:2],delta[:2],before[:2],velocity[:2]))
    p = m.parity
    assert norm(p @ basis+basis @ p)<tol
    # Kinematic overlaps of the stored moving pair, without adding a
    # population or interpreting a coframe matrix as a lab momentum.
    baseline = {}
    for idx in (0,-1):
        t = U[idx] @ W
        baseline[m.labels[idx]] = {
            k:m.cv(adj(t) @ O @ t) for k,O in
            [("spin",S),("kinetic",m.PI[idx]),("charged_velocity",A @ C[idx])]}
    return basis,j,baseline,dict(
        entrance_per_field=norm(rows(before)[:2],axis=1).tolist(),
        exit_per_field=norm(rows(after)[:2],axis=1).tolist(),
        raw_exit_per_field_time=norm(rows(after)[:2]/m.proper,axis=1).tolist(),
        contact_change_per_field_time=norm(rows(contact)[:2],axis=1).tolist(),
        dynamical_per_field_time=norm(rows(state)[:2],axis=1).tolist(),
        combined_per_field_time=norm(rows(delta)[:2],axis=1).tolist())


def dual(M,Y):
    # Construct only the rows used by spin, momentum and charged current.
    u,s,v = np.linalg.svd(M,full_matrices=False)
    assert len(s)==96 and s[-1]>1e-9
    D = ((Y @ v.T)/s) @ u.T
    err = D @ M-Y
    assert magnitude(err)<1e-12
    return D,dict(rows=M.shape[0],coordinates=M.shape[1],sigma_min=s[-1],
        sigma_max=s[0],condition=s[0]/s[-1],residual=magnitude(err),
        row_norms=norm(D,axis=1).tolist(),whole_gain=magnitude(D),
        spin_gain=magnitude(D[:2]),orbital_kick_gain=magnitude(D[2:4]))


def hidden(Y,orbital):
    # Directions annihilated by the orbital readouts. Resolve ranks on
    # these real matrices only. These probes are not density assignments.
    _,s,v = np.linalg.svd(orbital,full_matrices=False)
    assert s[-1]>1e-5
    transverse = Y-(Y @ v.T) @ v
    test = np.linalg.qr(transverse.T,mode="reduced")[0]
    invisible = magnitude(orbital @ test)
    spin = Y @ test
    assert invisible<tol and sv(spin)[-1]>1e-5
    return dict(orbital_rank=len(s),kinematic_directions=test.T.tolist(),
        spin=spin.tolist(),transverse_singulars=sv(spin).tolist(),orbital_visibility=invisible)


def direct_density(directions,j,op,D,Z):
    # Explicit density transport in place of differentiating the observables.
    # Trace output includes the common factor of two.
    u = U[-1]
    def read(O,rho):
        return np.einsum("aij,ji->a",O,rho).real
    results = []
    for v in directions:
        b = v.reshape(2,24,2)
        right = odd @ (b[0]+1j*b[1]) @ adj(W)
        x = right+adj(right)
        rho = u @ x @ adj(u)
        derivative = -1j*u @ j @ x @ adj(u)
        drho = derivative+adj(derivative)
        torqued = read(S,drho)[:2]
        outgoing = read(m.PIb[-1,2],rho)[:2]
        entering = read(m.PIb[0,2],x)[:2]
        impulse = read(m.PI[-1],drho)[:2]+(outgoing-entering)/m.proper
        vel = read(A @ C[-1],drho)[:2]
        direct = np.concatenate((torqued,impulse,entering,vel))
        speed = -1j*cm(H[-1]/N[-1],rho)
        data = np.r_[read(op,rho),read(op,speed).reshape(4,4,4)[:,:,1:].ravel()]
        err = norm(D @ data-direct)
        err2 = norm(2*Z @ v-direct)
        assert max(err,err2)<tol
        results.append(dict(spin=torqued.tolist(),orbital=impulse.tolist(),
            entrance=entering.tolist(),charged_velocity=vel.tolist(),
            current_vs_density=err,readout_vs_density=err2))
    return results


def source_scope(E,Y):
    # Compare only specified finite spaces. An EM sensitivity direction
    # must be tested on the actual six-time EM rows including the charge.
    M = E.reshape(-1,96)
    _,s,v = np.linalg.svd(M,full_matrices=False)
    keep = s>1e-12
    # Form the complement directly. Subtracting two almost equal
    # projected rows loses precision on the 1e-9 residual.
    tail = v[~keep]
    remainder = (Y @ tail.T) @ tail
    i = np.argmax(norm(remainder[:2],axis=1))
    x = remainder[i]/norm(remainder[i])
    assert norm(M @ x)<1e-12 and norm(Y[:2] @ x)>1e-9
    return dict(numerical_cut=1e-12,modes_retained=int(sum(keep)),direction=x.tolist(),
        measured_em_norm=norm(M @ x),spin_visibility=norm(Y[:2] @ x),
        residual_rows=norm(remainder,axis=1).tolist(),
        status="Sensitivity on the sampled EM rows. No proof of continuum kernel.")


def relative_phase(data,coefficients,s_hi,p_lo,p_hi,proper_time):
    """Mean phase derivatives per unit eB on the fixed trial.

    s_hi, p_lo, p_hi must be actual transverse expectations in one
    moving frame, encoded as x+i*y. Independent input directions are
    never normalized here. Neither clock nor gamma maps are inferred.
    """
    if min(abs(s_hi),abs(p_lo),abs(p_hi))==0 or proper_time<=0:
        raise ValueError("Nonzero spin and kinetic directions and a positive interval required")
    values = coefficients @ data
    spin,kick,entry = values[:6:2]+1j*values[1:6:2]
    ws = (spin/s_hi).imag
    wp = ((kick-entry*((p_hi-p_lo)/proper_time)/p_lo)/p_hi).imag
    return ws,wp,ws-wp


def check_phase():
    # The saved centroid has no directed orbital phase.
    try:
        relative_phase(None,None,0j,0j,0j,m.proper)
    except ValueError:
        return True
    raise AssertionError("zero-direction phase must be rejected")


def run():
    total,direct,transport,emj,em0,error = decomp()
    basis,j,baseline,contacts = targets()
    Z = rows(basis)
    checks = dict(direct_commutator=error,
        spin_split=norm(total-direct-transport),
        spin_propagation=norm(Z[:2]-total[2,:2]),
        pair_first_order=norm(adj(W) @ basis @ W))
    saved = previous["missing_interference"]
    sample = saved["trajectory_sensitivity"]["improved_sensitivity_probe"]
    probes = np.array(sample["basis"])
    checks["previous_spin"] = norm(Z[:2] @ probes.T-np.array(sample["spin_matrix"]))
    s = saved["contractions"]["spin_per_proper"]
    ref = np.array(s)
    checks["prior_rows"] = norm(Z[:2]-np.concatenate((ref[:2,:,:,0],ref[:2,:,:,1]),axis=1).reshape(2,96))
    op,derivative = gauge_observables()
    z = adj(U[-1]) @ op @ U[-1]
    zd = adj(U[-1]) @ derivative @ U[-1]
    spatial = np.arange(64)%4!=0
    M = np.vstack([rows(z),rows(zd[spatial])])
    D,report = dual(M,Z)
    # Reconstruct the scalar charge contact with independent gauge moments
    # and check the sign of the action variation in coordinate time.
    g0 = rows(z).reshape(4,4,4,96)
    w = m.wall_data(m.hist["hi_raw_fields"])
    c = np.einsum("c,kcma->kma",w["charge"],g0)
    checks["source_current"] = norm(c[:,1:]-emj[-1])+norm(c[:,0]-em0[-1])
    reduced = source_scope(np.concatenate([emj,em0[:,:,None]],axis=2),Z)
    # Alternative source basis without any derivative of a charge density.
    # Compare with all 128 rows, including temporal derivatives.
    allD,alt = dual(np.vstack([rows(z),rows(zd)]),Z)
    checks["alternate"] = norm(allD @ np.vstack([rows(z),rows(zd)])-D @ M)
    primary = hidden(Z[:2],Z[2:6])
    extended = hidden(Z[:2],Z[2:])
    directions = np.vstack([probes,primary["kinematic_directions"],extended["kinematic_directions"]])
    audit = direct_density(directions,j,op,D,Z)
    # Verify the complex phase functional by contracting the archived
    # off-diagonal readout elements. This is a numerical identity test
    # on matrix elements. No orbit or spin occupation is selected.
    a0 = m.coh(adj(W) @ m.PI[0] @ W)
    a1 = m.coh(adj(m.w) @ m.PI[-1] @ m.w)
    se = m.coh(adj(m.w) @ S @ m.w)
    assert min(abs(a0),abs(a1),abs(se))>0
    calculated = relative_phase(M @ probes[0],D,se,a0,a1,m.proper)
    zr = (Z @ probes[0]).reshape(4,2)
    zs,zk,ze,_ = zr[:,0]+1j*zr[:,1]
    raw = ((ze+m.proper*zk)/a1-ze/a0).imag/m.proper
    checks["two_face_phase_scaled"] = abs((raw-calculated[1])*a1)
    checks["spin_phase_scaled"] = abs(((zs/se).imag-calculated[0])*se)
    # Check storage order for a simultaneous cyclic permutation of the
    # three SU(2) current labels in the source and the dual. This is a
    # basis test, not a proof of local gauge invariance.
    perm = [1,2,0,3]
    index = np.arange(64).reshape(4,4,4)[:,perm,:].ravel()
    rate_index = np.arange(48).reshape(4,4,3)[:,perm,:].ravel()
    P = np.r_[index,64+rate_index]
    checks["basis_permutation"] = norm(D[:,P] @ M[P]-Z)
    # A moving internal frame following the archive's temporal connection.
    # At the endpoint the frame is the identity and its derivative cancels
    # the original temporal connection in the Hamiltonian.
    omega = np.kron(np.eye(5),np.einsum("c,cij->ij",w["connection"][0],m.G))/N[-1]
    rotated = 1j*cm(H[-1]/N[-1]+1j*omega,op)
    contact = cm(omega,op)
    checks["moving_gauge"] = norm(rotated+contact-derivative)
    shift = rows(adj(U[-1]) @ contact[spatial] @ U[-1])
    missing_frame = magnitude(D[:2,64:] @ shift)
    assert norm(omega+adj(omega))<tol and norm(shift)>0
    # The stored temporal shift is near roundoff. Exercise a resolvable
    # pure coordinate rotation at unit inverse-radius rate as a control.
    twist = np.kron(np.eye(5),m.G[0])/R[-1]
    shift_control = cm(twist,op)
    moved = 1j*cm(H[-1]/N[-1]+1j*twist,op)
    checks["moving_frame_control"] = norm(moved+shift_control-derivative)
    diagnostic = rows(adj(U[-1]) @ shift_control[spatial] @ U[-1])
    omitted = magnitude(D[:2,64:] @ diagnostic)
    assert omitted>1e-6
    # Bound the response to loss-source errors in the proper derivative
    # rows in this basis, leaving its actual spin selectivity unknown.
    assert check_phase()
    assert max(checks.values())<tol
    return dict(passed=True,scope="Saved incoming trial at fixed geometry and direct applied harmonic",
        source_result_sha256=digest(source),source_code_sha256=digest(code),
        checks=checks,clock=m.proper,axis=3,local_field="unit eB, fixed material basis",
        physical_anomaly=None,physical_g_mu=None,total_uncertainty=None,
        physical_guard_tested=False,guard="2e-10",anomaly_input=False,
        direct=dict(row_norms=norm(direct[2,:2],axis=1).tolist(),
            evolution_norms=norm(transport[2,:2],axis=1).tolist(),
            primary_probe_direct=(direct[2,:2] @ probes.T).tolist(),
            primary_probe_evolution=(transport[2,:2] @ probes.T).tolist(),
            combined=(Z[:2] @ probes.T).tolist()),contacts=contacts,
        kinetic_vs_spin=primary,kinetic_and_charged_velocity_vs_spin=extended,
        six_node_em=reduced,source_recovery=report,all_rates=alt,
        current_weights=D.tolist(),coherence_rows=Z.tolist(),
        frame_motion=dict(current_rate_shift=magnitude(shift),
            omitted_spin_row_change=missing_frame,test_basis_omitted_spin=omitted),
        rate_source_gain_spin=magnitude(D[:2,64:]),
        rate_source_gain_kick=magnitude(D[2:4,64:]),
        zero_direction_rejected=True,
        orientation=["delta_spin_x_per_time","delta_spin_y_per_time",
            "delta_pi_kick_x_per_time","delta_pi_kick_y_per_time",
            "entry_contact_x","entry_contact_y","delta_charged_velocity_x_per_time",
            "delta_charged_velocity_y_per_time"],
        trial_pair_baseline=baseline,independent_density_checks=audit,
        reversible_trial=True,spin_dependent_loss_available=False,
        physical_applied_field_calibration=None,formed_moving_sources=None)


if __name__=="__main__":
    result = run()
    target = Path(m.args.output)
    target.write_bytes((json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
    print(json.dumps(dict(passed=True,sha256=digest(target),numpy=np.__version__,
        maximum_check=max(result["checks"].values()),
        max_density_error=max(max(r["current_vs_density"],r["readout_vs_density"])
           for r in result["independent_density_checks"]),
        current=result["source_recovery"],contacts=result["contacts"],
        kinetic=result["kinetic_vs_spin"]["transverse_singulars"],
        extended=result["kinetic_and_charged_velocity_vs_spin"]["transverse_singulars"],
        em_measured=result["six_node_em"]["measured_em_norm"],frame=result["frame_motion"])))
