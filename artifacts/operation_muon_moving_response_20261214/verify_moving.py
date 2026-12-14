"""Finite-time variation on the saved moving muon history.
No anomaly, rest-pair constraint, fitted mass or invented lifetime is used.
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
from numpy.linalg import norm
from source_retained_magnetic import wall_data, epsilon, FRAME


hist = np.load(p / "incoming_history.npz", allow_pickle=False)
ops = np.load(p / "incoming_spin_operators.npz", allow_pickle=False)
pair = np.load(p / "independent_review/n0_spin_pair_audit.npz", allow_pickle=False)["incoming_approximate_n0_spin_pair"]
y = float(ops["family_yukawa"][1])
pauli = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]], complex)
G = np.zeros((4, 6, 6), complex)
alpha = np.zeros((3, 6, 6), complex)
for k in range(3):
    G[k, :4, :4] = -1j * np.kron(pauli[k]/2, np.eye(2)) / np.sqrt(2)
    alpha[k, :4, :4] = -np.kron(np.eye(2), pauli[k])
    alpha[k, 4:, 4:] = pauli[k]
G[3] = -1j * np.diag([-.5]*4+[-1.]*2) / np.sqrt(10/3)

tol = 2e-10
times = ops["sample_time"]
T = float(times[-1]-times[0])
s = (times-times[0])/T
lapse = ops["sample_lapse"]
proper = T*(lapse[1:-1] @ np.polynomial.legendre.leggauss(4)[1])/2
S = ops["spin_generators"][:,:30,:30]
allU = ops["sample_U"]
H = ops["H_coordinate_time"][:,:30,:30]
U = allU[:,:30,:30]
B1 = ops["direct_magnetic_insertions_per_e"][:,:,:30,:30]
A = np.array([np.kron(np.eye(5),a) for a in alpha])
E3 = np.eye(3)
labels = ("lo","q000","q001","q002","q003","hi")


def adj(x):
    return x.conj().swapaxes(-1,-2)


def cv(a):
    return np.stack((a.real,a.imag),axis=-1).tolist()


def sqnorm(a):
    return np.sqrt(np.sum(abs(a)**2,axis=(-2,-1)))


def check(errors):
    assert max(errors.values()) < tol, errors
    return {k:float(v) for k,v in errors.items()}


def make_fields():
    """Hold the reduced local magnetic field fixed in the moving coframe."""
    out = []
    eps = epsilon()
    for idx,label in enumerate(labels):
        raw = hist[label+"_raw_fields"]
        w = wall_data(raw)
        N,R = w["lapse"],w["R4"]
        assert abs(N-lapse[idx])<tol
        charge = w["charge"]
        C = -1j*np.einsum("c,cij->ij",charge,G)
        # Angular derivative in the same representation as the trial.
        core = H[idx,:6,:6]
        E = 1j*R/N*np.einsum("aij,mjni->amn",alpha,
            (H[idx,6:,6:]-np.kron(np.eye(4),core)).reshape(4,6,4,6))/6
        d = np.zeros((3,5,5),complex)
        d[:,1:,1:] = E
        E30 = np.array([np.kron(a,np.eye(6)) for a in d])
        orbital = -1j*E30/2
        OM = np.einsum("ac,cij->aij",w["connection"][2:],G)
        momentum = -1j*(E30+np.array([np.kron(np.eye(5),a) for a in OM]))/R
        # Verify the Hamiltonian reconstruction in the retained 30 rows.
        om_t = np.einsum("c,cij->ij",w["connection"][0],G)
        ch = raw[260:262]+1j*raw[262:264]
        Y = y*np.kron(ch[:,None],np.eye(2))
        mass = np.block([[np.zeros((4,4)),Y],[adj(Y),np.zeros((2,2))]])
        fixed = N*(mass+np.diag(np.repeat([-1.5,-1.5,1.5],2))/R)-1j*om_t
        h = N*(A @ momentum).sum(axis=0)+np.kron(np.eye(5),fixed)
        # Recover the archived first harmonic field coefficients and its
        # real frame via the same oriented axes as the pinned action.
        CA = alpha @ C
        f = R/N*np.einsum("aij,kmji->kam",CA,B1[idx,:,6:,:6].reshape(3,4,6,6))/4
        q = -2*np.einsum("kij,jks->si",eps,f)/R**2
        O = np.c_[E[0] @ q[:,0],q]
        curl = 2*f + np.einsum("ijl,jst,klt->kis",eps,E,f)
        field = 2*np.einsum("s,kis->ki",O[:,0].conj(),curl)/R**2
        # dPi/d(eB) for the prescribed n1 drive then for the separately
        # defined homogeneous comparison. Include the potential contact.
        P1 = np.zeros((3,3,30,30),complex)
        P1[:,:,6:,:6] = np.einsum("kis,ab->kisab",f,C).reshape(3,3,24,6)/R
        P1 = P1+adj(P1)
        P0 = R/2*E3[:,:,None,None]*np.kron(np.eye(5),C)
        V0 = N*(A @ P0).sum(axis=1)
        P = np.concatenate([P1,P0])
        # On the second drive dA_i=Q R^2/2 so the reduced curl is I.
        to_q = np.zeros((4,4))
        to_q[0,0] = 1.
        to_q[1:,1:] = -np.eye(3)[::-1]
        QA = np.kron(np.eye(5),C)
        err = check(dict(H=norm(H[idx]-h),charge=norm(C @ C-C),
            odd=norm(N*(A @ P1).sum(axis=1)-B1[idx]),
            frame=norm(adj(O) @ O-np.eye(4)),local_field=norm(field-E3),
            right_frame=norm(adj(O) @ E @ O-to_q @ FRAME.transpose(0,2,1) @ to_q.T),
            charge_lift=abs(charge @ charge-16/3),
            proper=norm(V0-N*R/2*A @ QA),
            orbital_algebra=norm(orbital[0] @ orbital[1]-orbital[1] @ orbital[0]-1j*orbital[2]),
            hermitian=norm(momentum-adj(momentum))))
        out.append((V0,orbital,momentum,P,R,QA,err,O))
    return tuple(np.array(v) for v in zip(*out))


V0,orb,PI,PIb,radii,charge,errors,frames = make_fields()
V = np.concatenate((B1,V0),axis=1)
# Identify the saved pair at hi once. Its preimage under the unperturbed
# propagation is held fixed under the applied field. No terminal data are
# imposed on the varied trajectory.
base = adj(U[-1]) @ pair[:30]
parity = ops["angular_parity"][:30,:30]
nzero = np.zeros_like(PIb[-1])


assert norm(base[6:])+norm(pair[6:])<tol
def quadrature():
    """Duhamel insertion in the interaction picture using saved U nodes."""
    nodes,wt = np.polynomial.legendre.leggauss(4)
    assert norm((nodes+1)/2-s[1:-1])<tol
    a = 0
    for k,w in enumerate(wt):
        a = a+w/2*(adj(U[k+1]) @ V[k+1] @ U[k+1]) @ base
    # Derivatives divided by T to avoid loss of significant digits.
    return -1j*U[-1] @ a


def collocation(order):
    """Independent polynomial coefficient evolution and first variation."""
    nodes,wt = np.polynomial.legendre.leggauss(order)
    x = (nodes+1)/2
    # Map from field samples to the requested time points.
    lag = np.ones((len(x),len(s)))
    for i in range(len(s)):
        for j in range(len(s)):
            if j!=i:
                lag[:,i]*=(x-s[j])/(s[i]-s[j])
    h = np.einsum("nj,jab->nab",lag,H)
    v = np.einsum("nj,jkab->nkab",lag,V)
    # Integrated Lagrange polynomials in a Legendre basis.
    polys = np.polynomial.legendre
    Vand = polys.legvander(nodes,order-1)
    W = []
    for k in range(order):
        antider = polys.Legendre.basis(k).integ()
        W.append((antider(nodes)-antider(-1))/2)
    Aint = np.column_stack(W) @ np.linalg.inv(Vand)
    def apply(X):
        return np.tensordot(Aint,X,axes=1)
    def endpoint(X):
        return np.tensordot(wt/2,X,axes=1)
    t = np.tile(base,(order,1,1))
    d = np.zeros((order,6,30,2),complex)
    for _ in range(8):
        h0 = -1j*T*h @ t
        d0 = -1j*(T*h[:,None] @ d+v @ t[:,None])
        t,d = base+apply(h0),apply(d0)
    assert norm(t-base-apply(-1j*T*h @ t))<tol
    assert norm(d-apply(-1j*(T*h[:,None] @ d+v @ t[:,None])))<tol
    return base+endpoint(h0),endpoint(d0)


def observable(w,dw,X,dX):
    """Operator pullback on both spin amplitudes. No occupation chosen."""
    z = adj(w) @ X @ w
    p1 = adj(dw)[:,None] @ X @ w
    p2 = adj(w) @ dX @ w
    return z,p1+adj(p1),p2


def coherence_phase_error(z,dz):
    """Dependence on any common B-dependent real survival factor."""
    # d ln W / dB enters as a multiplicative real multiple of z.
    assert abs(z)>0
    return abs(((dz+z)/z).imag-(dz/z).imag)


w = U[-1] @ base
dw = quadrature()
Xobs = dict(spin=S,velocity=A,body_rotation=orb[-1],pi_orbital=PI[-1],
            pi_spin_covariant=PI[-1]+S/radii[-1])
def harmonic_operators():
    # Real functions (2w,2q1,2q2,2q3). Only the block connecting the
    # constant and first harmonic is needed at first order.
    assert norm(frames-frames[0])<tol
    a = np.zeros((4,30,30),complex)
    a[:,6:,:6] = np.einsum("sk,ij->ksij",frames[-1],np.eye(6)).reshape(4,24,6)
    return a+adj(a)


F = harmonic_operators()


def weighted(X,f):
    # Symmetric derivative of the covariant momentum density.
    return (X @ f+f @ X)/2


def first_jet(X,dX,f):
    z,d,contact = observable(w,dw,weighted(X,f),weighted(dX,f))
    # State response above is per unit coordinate interval. dX is
    # instantaneous, and must not be multiplied by that interval.
    return z,T*d+contact


def coh(z):
    return z[0,1,0]+1j*z[1,1,0]


def phase_kernel(z,dz):
    amp = coh(z)
    if abs(amp)<1.e-15:
        return None
    return (coh(dz)/amp).imag/proper


def detector(X,dX):
    a,b = first_jet(X,dX,np.eye(30))
    jets = [first_jet(X,dX,f) for f in F]
    assert max(norm(t[0]) for t in jets)<tol
    harmonics = np.array([t[1] for t in jets])
    lab = b[2]+2*harmonics[0,2]
    opposite = b[2]-2*harmonics[0,2]
    return dict(transverse_abs=abs(coh(a)),
                averaged_odd=phase_kernel(a,b[2]),
                point_odd=phase_kernel(a,lab),
                antipode_odd=phase_kernel(a,opposite),
                homogeneous_control=phase_kernel(a,b[5]),
                first_harmonic_norm_per_field=sqnorm(harmonics[:,2].reshape(4,6,2)).tolist(),
                matrix_at_zero=cv(a),averaged_odd_matrix=cv(b[2]),
                point_odd_matrix=cv(lab),harmonic_odd_matrix=cv(harmonics[:,2]))


def centroid():
    z,db,_ = observable(w,dw,F,nzero)
    Xdot = 1j*(H[-1] @ F-F @ H[-1])
    dXdot = 1j*(V[-1,:,None] @ F-F @ V[-1,:,None])
    speed,ds,contact = observable(w,dw,Xdot,dXdot)
    assert norm(z)+norm(speed)+norm(contact)<tol
    return dict(centroid_zero=norm(z)/2,velocity_zero=norm(speed)/2,
        position_per_field=cv(T*db[:3]/2),velocity_per_field=cv((T*ds+contact)[:3]/2/lapse[-1]),
        position_norms=sqnorm((T*db[:3]/2).reshape(3,8,2)).tolist(),
        velocity_norms=sqnorm(((T*ds+contact)[:3]/2/lapse[-1]).reshape(3,8,2)).tolist())
def odd_readout():
    """Work in the incoming-time basis. Keep all cross coherences free."""
    Uend = U[-1]
    odd = np.eye(30)[:,6:]
    obs = {
        "position": F/2,
        "rate": 1j*(H[-1] @ F-F @ H[-1])/(2*lapse[-1])}
    # Full 0->1 block of the integrated perturbation on the saved basis.
    gauss = np.polynomial.legendre.leggauss(4)[1]/2
    j = sum(a*adj(b) @ v @ b for a,b,v in zip(gauss,U[1:-1],V[1:-1,2]))*T
    Sig = adj(Uend) @ S @ Uend
    L = adj(Uend) @ orb[-1] @ Uend
    obs["spin_per_proper"]=1j*(j @ Sig-Sig @ j)/proper
    obs["body_rotation_per_proper"]=1j*(j @ L-L @ j)/proper
    matrices = {}
    for k,x in obs.items():
        if not k.endswith("_per_proper"):
            x = adj(Uend) @ x @ Uend
        matrices[k] = adj(odd) @ x @ base
        assert norm(adj(base) @ x @ base)+norm(adj(odd) @ x @ odd)<tol
    # Frobenius-real coordinates for 2 Re Tr(K^+ X). A normalized
    # functional outside the row span cannot be inferred from the rows.
    def rows(x):
        return np.concatenate((x.real,x.imag),axis=1).reshape(len(x),-1)
    X = np.concatenate([rows(matrices[k]) for k in ("position","rate")])
    Y = rows(matrices["spin_per_proper"])
    Z = rows(matrices["body_rotation_per_proper"])
    def eliminate(M):
        a = M/norm(M,axis=1)[:,None]
        u0,sv,vh = np.linalg.svd(a,full_matrices=False)
        keep = sv>tol
        proj = vh[keep]
        resid = Y-(Y @ proj.T) @ proj
        i = np.argmax(norm(resid[:2],axis=1))
        witness = resid[i]/norm(resid[i])
        # Retain BOTH residual rows: one real phase projection suffices
        # once a nonzero incoming spin orientation is specified.
        vals = np.linalg.svd(resid[:2],compute_uv=False)
        assert vals[1] > .27 and norm(M @ witness)<tol
        coeff = Y[:2] @ np.linalg.pinv(M)
        assert norm(Y[:2]-coeff @ M-resid[:2])<tol
        assert len(keep)==sum(keep)
        return dict(dimension=int(sum(keep)),singular_values=sv.tolist(),
                    two_transverse_singulars=vals.tolist(),
                    minimal_transverse_rows=resid[:2].tolist(),
                    coefficients_on_measured_rows=coeff.tolist(),
                    remainder_norms=norm(resid,axis=1).tolist(),
                    relative_remainders=(norm(resid,axis=1)/norm(Y,axis=1)).tolist(),
                    row_errors=norm(M @ witness),transverse_visibility=(Y @ witness).tolist(),
                    unit_direction=witness.tolist())
    # Can an extended measurement of the retained trajectory see these
    # differences? Evaluate every saved centroid and proper velocity.
    # This is a sensitivity test, with no rank cutoff on the history.
    history = []
    for ui,hi,ni in zip(U,H,lapse):
        at = np.concatenate((F/2,1j*(hi @ F-F @ hi)/(2*ni)))
        history.append(rows(adj(odd) @ adj(ui) @ at @ ui @ base))
    assert norm(history[-1]-X)<tol
    trajectory = np.vstack(history+[Z])
    scaled = trajectory/norm(trajectory,axis=1)[:,None]
    primary = eliminate(np.vstack([X,Z]))
    directions = np.array(primary["minimal_transverse_rows"])
    directions = directions/norm(directions,axis=1)[:,None]
    # Using actual directional derivatives avoids claiming a kernel
    # based on small nonzero singular values.
    leak = scaled @ directions.T
    visibility = Y[:2] @ directions.T
    # Use the singular gap only to *find* a better test pair. Its actual
    # overlap is measured directly, without setting singular values to 0.
    _,svals,vh = np.linalg.svd(scaled,full_matrices=False)
    cut = np.argmax(svals[:-1]/svals[1:])+1
    reduced = Y[:2]-(Y[:2] @ vh[:cut].T) @ vh[:cut]
    witnesses = np.linalg.qr(reduced.T,mode="reduced")[0]
    spin_gap = np.linalg.svd(Y[:2] @ witnesses,compute_uv=False)[-1]
    leak_max = np.linalg.svd(scaled @ witnesses,compute_uv=False)[0]
    assert spin_gap>.27 and leak_max<1e-11
    # Independent density calculation. Only a linear direction, never
    # assigned as an actual incoming density or as a population.
    def read(x,rho):
        return np.einsum("kij,ji->k",x,rho).real/2
    tested = []
    for v in witnesses.T:
        block = v.reshape(2,24,2)
        tangent = odd @ (block[0]+1j*block[1]) @ adj(base)
        tangent = tangent+adj(tangent)
        measurements = []
        for ui,hi,ni in zip(U,H,lapse):
            rho = ui @ tangent @ adj(ui)
            measurements.extend(read(F/2,rho))
            measurements.extend(read(1j*(hi @ F-F @ hi)/(2*ni),rho))
        # First variation of the density by independent left and right
        # propagation. Here the equal-time trial is unitary.
        left = -1j*Uend @ j @ tangent @ adj(Uend)/proper
        drho = left+adj(left)
        measurements.extend(read(orb[-1],drho))
        measured = np.array(measurements)/norm(trajectory,axis=1)
        spins = read(S[:2],drho)
        assert norm(measured-scaled @ v)+norm(spins-Y[:2] @ v)<1e-12
        assert norm(measured)<1e-11 and norm(spins)>.27
        tested.append(dict(scaled_motion_norm=norm(measured),spin=spins.tolist(),
            discrepancy=norm(measured-scaled @ v)+norm(spins-Y[:2] @ v)))
    assert norm(witnesses.T @ witnesses-np.eye(2))<tol
    extended = dict(basis=witnesses.T.tolist(),directions_removed=int(cut),
        measured_visibility_norm=leak_max,spin_min_sv=spin_gap,
        spin_matrix=(Y[:2] @ witnesses).tolist(),density_check=tested,
        sensitivity_ratio=spin_gap/leak_max if leak_max>0 else None)
    trajectory_test = dict(rows=len(scaled),probed_real_dimension=scaled.shape[1],
        improved_sensitivity_probe=extended,
        normalized_observations=leak.tolist(),spin_variations=visibility.tolist(),
        max_observation=abs(leak).max(),spin_min_sv=np.linalg.svd(visibility,compute_uv=False)[-1],
        response_over_max_observation=np.max(abs(visibility))/abs(leak).max() if abs(leak).max()>0 else None,
        scaled_row_singular_values=svals.tolist())
    return dict(orbital_rows=eliminate(X),plus_rotation_variation=primary,
                trajectory_sensitivity=trajectory_test,
                contractions={k:cv(v) for k,v in matrices.items()},
                spin_strengths=norm(Y,axis=1).tolist())

def run():
    # a six-point, time-dependent calculation and two independent
    # collocation orders on the same interpolation, no orbital state fit.
    parity84 = ops["angular_parity"]
    totalV = ops["direct_magnetic_insertions_per_e"]
    checks = dict(
        unitarity=norm(adj(allU) @ allU-np.eye(84)),
        state=norm(w-pair[:30]),initial_odd=norm(base[6:]),
        parity_U=norm(parity84 @ allU-allU @ parity84),
        parity_H=norm(parity84 @ ops["H_coordinate_time"]-ops["H_coordinate_time"] @ parity84),
        parity_source=norm(parity84 @ totalV+totalV @ parity84),
        no_omitted_H=norm(ops["H_coordinate_time"][:,30:,:30]),
        no_omitted_V=norm(totalV[:,:,30:,:6]),
        odd=norm(dw[:3,:6]),constant=norm(dw[3:,6:]),
        moving_basis=norm(frames-frames[0]),
        Gram=norm(adj(dw) @ w+adj(w) @ dw))
    for n in (6,9):
        t,d = collocation(n)
        checks["evolution_"+str(n)] = norm(t-w)
        checks["variation_"+str(n)] = norm(d-dw)
    # Propagate from high back to low in the *unperturbed* basis only.
    # The commutator check uses a separate construction of the tangent.
    W = np.polynomial.legendre.leggauss(4)[1]/2
    J = sum(a*adj(b) @ v @ b for a,b,v in zip(W,U[1:-1],V[1:-1]))
    initial_spin = adj(U[-1]) @ S @ U[-1]
    dspin = 1j*(J[:,None] @ initial_spin-initial_spin @ J[:,None])
    checks["spin_commutator"] = norm(adj(base) @ dspin @ base-observable(w,dw,S,nzero)[1])
    checks["trajectory"] = max(max(rec.values()) for rec in errors)
    channels = {k:detector(x0,PIb[-1] if k.startswith("pi_") else nzero) for k,x0 in Xobs.items()}
    # Baseline cell phases can be extracted without selecting a spin
    # orientation. A nonzero off-diagonal spin coherence is an operator,
    # not an assertion that a physical beam is polarized.
    spin = channels["spin"]
    current = channels["velocity"]
    assert channels["body_rotation"]["averaged_odd"] is None
    assert all(q["averaged_odd"]==0 for k,q in channels.items() if k!="body_rotation")
    checks["opposite"] = abs(spin["point_odd"]+spin["antipode_odd"])
    z0 = coh(adj(base) @ S @ base)
    z1 = coh(adj(w) @ S @ w)
    spinchange = coh(observable(w,dw,S,nzero)[1][5])*T
    checks["survival"] = coherence_phase_error(z1,spinchange)
    # Spin-independent losses impose no field phase in an instantaneous
    # conditional readout. Nothing is inferred about spin-dependent loss.
    assert abs(z0)>0.99 and abs(z1)>0.99
    kappa = np.sqrt(4*np.pi/137.035999206)  # independently fixed Rb recoil
    center = centroid()
    # The centroid's *variation* has even parity. Check the full driven
    # operator, including the velocity contact, on all mixed directions.
    for name,O,dO in [("position",F,0*F),
                      ("velocity",1j*(H[-1] @ F-F @ H[-1]),1j*(V[-1,2] @ F-F @ V[-1,2]))]:
        out = adj(U[-1]) @ O @ U[-1]
        variation = 1j*T*(J[2] @ out-out @ J[2])+adj(U[-1]) @ dO @ U[-1]
        checks["orbit_mixed_"+name] = norm(variation[:,6:,:6])
    assert center["centroid_zero"]<tol and center["velocity_zero"]<tol
    assert min(center["position_norms"])>1.e-12
    return dict(passed=True,scope="Time-dependent coefficient trial, no physical orbit assigned",
       source_manifest=hashlib.sha256(manifest).hexdigest(),history="incoming",
       field=dict(unit="e B in local proper coframe, total reduced curl at origin",
                  recoil_charge=kappa,field_in_tesla_known=False,
                  applied_exterior_calibration=None,charge_source="Rb2020 inverse alpha 137.035999206"),
       checks=check(checks),times=times.tolist(),proper_interval=proper,
       unperturbed_spin_coherence_phase=np.angle(z1/z0),
       state_derivative_Frobenius_per_eB=(T*sqnorm(dw)).tolist(),
       state_derivative_Frobenius_per_B_trial=(kappa*T*sqnorm(dw)).tolist(),
       homogeneous_spin_minus_current=spin["homogeneous_control"]-current["homogeneous_control"],
       clock_scope="BHSM action units. No conversion from this interval to a laboratory lifetime.",
       survival=dict(common_scalar_affects_phase=False,
                     physical_spin_selective_decay_channel_known=False),
       centroid=center,readouts=channels,missing_interference=odd_readout(),
       original_guard="2e-10",physical_guard_tested=False,measured_moment_used=False,
       anomaly_input=False,orbital_precession=None,
       physical_anomaly=None,physical_g_mu=None,total_uncertainty=None)


if __name__ == "__main__":
    result = run()
    for module in tuple(sys.modules.values()):
        f = getattr(module,"__file__",None)
        if f:
            path = Path(f).resolve()
            assert path.is_relative_to(runtime) or path.is_relative_to(p) or path==Path(__file__).resolve()
    target = Path(args.output)
    target.write_bytes((json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
    print(json.dumps(dict(passed=True,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
        max_check=max(result["checks"].values()),numpy=np.__version__,
        coherence_phase=result["unperturbed_spin_coherence_phase"],
        homogeneous_relative=result["homogeneous_spin_minus_current"])))
