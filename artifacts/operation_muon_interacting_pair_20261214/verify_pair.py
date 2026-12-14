"""Projected BHSM Hamiltonian and current on the stored incoming-hi trial.

Only pinned action and field data enter. No muon moment, magnetic subtotal,
experimental mass, Schwinger coefficient or external normalization is loaded.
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
from numpy.linalg import norm, solve, eigh
from source_retained_magnetic import wall_data


hist = np.load(p / "incoming_history.npz", allow_pickle=False)
ops = np.load(p / "incoming_spin_operators.npz", allow_pickle=False)
pair = np.load(p / "independent_review/n0_spin_pair_audit.npz", allow_pickle=False)["incoming_approximate_n0_spin_pair"]
from source_retained_magnetic import epsilon
previous = root / "artifacts/operation_muon_transverse_probe_20261214/RESULT.json"
blob = previous.read_bytes()
assert hashlib.sha256(blob).hexdigest() == "0bf6876730e628b5df9090188f40d5635e5266e0b2faed5a812279fbbb715463"
held = json.loads(blob)["static_n1"]
y = float(ops["family_yukawa"][1])
pauli = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]], complex)
G = np.zeros((4, 6, 6), complex)
alpha = np.zeros((3, 6, 6), complex)
for k in range(3):
    G[k, :4, :4] = -1j * np.kron(pauli[k]/2, np.eye(2)) / np.sqrt(2)
    alpha[k, :4, :4] = -np.kron(np.eye(2), pauli[k])
    alpha[k, 4:, 4:] = pauli[k]
G[3] = -1j * np.diag([-.5]*4+[-1.]*2) / np.sqrt(10/3)
Va = -1j * np.einsum("aij,kjl->akil", alpha, G).reshape(12, 6, 6)
Vh = []
for unit in np.eye(4):
    ch = unit[:2] + 1j*unit[2:]
    Y = y * np.kron(ch[:, None], np.eye(2))
    Vh.append(np.block([[np.zeros((4, 4)), Y], [Y.conj().T, np.zeros((2, 2))]]))
Vh = np.array(Vh)
spin_connection = np.diag(np.repeat([-1.5, -1.5, 1.5], 2))
labels = ["B1", "B2", "B3", "axial_companion", "H_norm", "projected_bracket",
          "temporal_Q", "temporal_Z", "radius", "lapse"]


def chart(raw):
    w = wall_data(raw)
    return np.r_[w["connection"][2:].ravel(), raw[260:264], w["connection"][0], w["R4"], w["lapse"]]


def matrices(x):
    """Coordinate-time body and all first variations on the 22-coordinate chart."""
    R, N = x[20:]
    spatial = (spin_connection + np.einsum("a,aij->ij", x[:12], Va))/R
    proper = spatial + np.einsum("a,aij->ij", x[12:16], Vh)
    body = N*proper - 1j*np.einsum("a,aij->ij", x[16:20], G)
    vertices = np.concatenate([N/R*Va, N*Vh, -1j*G, (-N/R*spatial)[None], proper[None]])
    return body, vertices


def neutral_directions(h):
    """Holomorphic continuation of four real components for complex-step jets."""
    a, b, c, d = h
    bloch = np.array([2*(a*b+c*d), 2*(a*d-c*b), a*a+c*c-b*b-d*d])/(h @ h)
    q = np.r_[-np.sqrt(2)*bloch, np.sqrt(10/3)] / np.sqrt(16/3)
    z = np.eye(4)[3] - q*q[3]
    return q, z/np.sqrt(z @ z)



tol = 2e-10
raw = hist["hi_raw_fields"]
x = chart(raw)
R, N = x[20:]
H, derivatives = matrices(x)
H = H/N
W = derivatives[:20]/N
C = -1j*np.einsum("c,cij->ij", wall_data(raw)["charge"], G)
m = y*norm(x[12:16])
beta = np.einsum("a,aij->ij", x[12:16], Vh)/m
Sigma = np.array([np.kron(np.eye(3),s) for s in pauli])
u = pair[:6]
E = np.diag(u.conj().T @ H @ u).real
levels, states = eigh(H)
assert np.argmax(abs(u.conj().T @ states), axis=1).tolist() == [5,4]
full = ops["H_coordinate_time"][-1]/N
direct = ops["direct_magnetic_insertions_per_e"][-1]/N
H1 = full[6:30,6:30]
V1 = direct[:,6:30,:6]


CA = alpha @ C
Avec = R*np.einsum("aij,kmji->kam",CA,V1.reshape(3,4,6,6))/4
D = 1j*R*np.einsum("aij,mjni->amn", alpha,
    (H1-np.kron(np.eye(4),H)).reshape(4,6,4,6))/6
Q3 = -2*np.einsum("kij,jks->si",epsilon(),Avec)/R**2
O = np.c_[D[0] @ Q3[:,0],Q3]


def adj(a):
    return np.asarray(a).conj().swapaxes(-1, -2)


def cv(a):
    return np.stack((a.real,a.imag),axis=-1).tolist()


def mag_norm(a):
    return np.sqrt(np.sum(abs(a)**2,axis=(-2,-1)))


def check(values):
    assert max(values.values()) < tol, values
    return {key:float(v) for key,v in values.items()}


def spin_parts(t):
    # Coefficients in the ordered incoming pair, not external spin axes
    return np.einsum("kij,aji->ak",pauli,t).real/2


def charged_frame(h):
    z = (h[:2]+1j*h[2:])/norm(h)
    other = np.array([z[1].conjugate(),-z[0].conjugate()])
    c = np.zeros((6,4),complex)
    n = np.zeros((6,2),complex)
    c[:4,:2] = np.kron(z[:,None],np.eye(2))
    c[4:,2:] = np.eye(2)
    n[:4] = np.kron(other[:,None],np.eye(2))
    return c,n


def cross(v):
    # Only the blocks reached from the n=0 states at first order.
    # No assumption is made on n=1 to n>=2 matrix elements.
    a = np.zeros((3,30,30),complex)
    a[:,6:,:6] = v
    return a+adj(a)


def reached():
    # Vertical stacking of the n=0 and four n=1 harmonic fibers.
    c,n = charged_frame(x[12:16])
    P, Q = np.kron(np.eye(5),c),np.kron(np.eye(5),n)
    HC = full[:30,:30]
    assert norm(HC[:6,:6]-H)+norm(HC[6:,:6])+norm(full[30:,:30]) < tol
    assert norm(adj(HC)-HC)+norm(adj(O)@O-np.eye(4)) < tol
    # The direction is a held total curl. Read the already solved wall
    # solution including the temporal and intrinsic Higgs response once.
    v = np.array(held["wall_trace"]).reshape(4,20,3)
    assert v.shape==(4,20,3)
    field = np.einsum("sk,kda,dij->asij",O,v,W).reshape(3,24,6)
    dC = np.zeros((4,6,6),complex)
    for j in range(4):
        h = x[12:16]+1e-23j*np.eye(4)[j]
        dq = neutral_directions(h)[0].imag*np.sqrt(16/3)/1e-23
        dC[j] = -1j*np.einsum("c,cij->ij",dq,G)
    CP = P@adj(P)
    Cb = cross(np.einsum("sk,kda,dij->asij",O,v[:,12:16],dC).reshape(3,24,6))
    S = Cb@CP-CP@Cb
    V = cross(field)
    contact = HC@S-S@HC
    Vco = V+contact
    errors = check(dict(projector=norm(CP-np.kron(np.eye(5),C)),
        projector_first=norm(Cb@CP+CP@Cb-Cb),connection=norm(S+adj(S)),
        lifted=norm(S@CP-CP@S-Cb),hermitian=norm(adj(Vco)-Vco),
        complement=norm(CP+Q@adj(Q)-np.eye(30))))
    return HC,P,Q,V,Vco,S,errors


HC,P,Q,V,Vco,S,frame_checks = reached()
P0 = P@adj(P)
Q0 = Q@adj(Q)
U = pair[:30]
I = np.eye(30)
I_P = np.eye(20)
nn = adj(Q)@HC@Q


def maps(z):
    # Solve left and right separately. No complex conjugation of z.
    D0 = z*I-HC
    rn = solve(z*np.eye(10)-nn,np.eye(10))
    X = rn@adj(Q)@HC@P
    Y = adj(P)@HC@Q@rn
    A = P+Q@X
    L = adj(P)+Y@adj(Q)
    A_b = Q@rn@adj(Q)@Vco@A
    L_b = L@Vco@Q@rn@adj(Q)
    RED = adj(P)@D0@A
    H_eff = z*I_P-RED
    VB = L@Vco@A
    Z = I_P+Y@X
    ZB = L_b@A+L@A_b
    err = check(dict(right=norm(D0@A-P@RED),left=norm(L@D0-RED@adj(P)),
        right_b=norm(D0@A_b-Vco@A+P@VB),
        left_b=norm(L_b@D0-L@Vco+VB@adj(P)),
        kinetic=norm(L@A-Z),full_vs_direct=norm(L@D0@A-RED)))
    return dict(energy=z,A=A,L=L,AB=A_b,LB=L_b,H=H_eff,Hb=VB,
                Z=Z,Zb=ZB,RED=RED,err=err)


def ward(left,right):
    # The temporal phase generator includes the simultaneous background
    # rotation. Differentiate both legs and the rotated commutator.
    L, LB = left["L"],left["LB"]
    A, AB = right["A"],right["AB"]
    omega = left["energy"]-right["energy"]
    comm = P0@HC-HC@P0
    dcomm = P0@Vco-Vco@P0
    value = L@comm@A
    jet = LB@comm@A+L@dcomm@A+L@comm@AB
    metric = L@A
    dmetric = LB@A+L@AB
    err = check(dict(vertex=norm(value-omega*(metric-I_P)),
        schur=norm(left["RED"]-right["RED"]-omega*metric),
        contact=norm(jet-omega*dmetric),
        difference_first=norm(right["Hb"]-left["Hb"]-omega*dmetric)))
    return dict(errors=err, temporal_missing_bare_norm=norm(metric-I_P),
                temporal_missing_bare_derivative_norm=mag_norm(dmetric).tolist(),
                separate_contact_sizes=[mag_norm(a).tolist() for a in
                                        (LB@comm@A,L@dcomm@A,L@comm@AB)])


def projected_maps():
    energies = [maps(en) for en in E]
    legs, du = [], []
    for i,t in enumerate(energies):
        ui = U[:,i]
        v = adj(P)@ui
        # Source-selected odd solution of the effective pole equation.
        e = E[i]
        rhs = t["Hb"]@v
        vb = np.zeros((3,20),complex)
        vb[:,4:] = solve(t["RED"][4:,4:],rhs[:,4:].T).T
        ub = (t["AB"]@v)+(t["A"]@vb.T).T+S@ui
        du.append(ub)
        original = solve(e*np.eye(24)-H1,(V[:,6:,:6]@u[:,i]).T).T
        kin = np.vdot(v,t["Z"]@v)
        spin_metric = adj(U)@adj(ub)
        full_right = norm((e*I-HC)@ub.T-(V@ui).T)
        errs = check(dict(pole=norm(t["RED"]@v),norm=abs(kin-1),
            normalized=norm(spin_metric),standing=norm(t["A"]@v-ui),
            source=norm(t["RED"]@vb.T-rhs.T),lift=full_right,
            independent=norm(ub[:,6:]-original),diagonal=norm(adj(U)@(V@ui).T)))
        legs.append(dict(energy=float(e),errors=errs,matrix_checks=t["err"],
            kinetic_norm=float(kin.real),bare_charge=float(np.vdot(v,v).real),
            n0_energy_dependent_H=cv(t["H"][:4,:4]),
            n0_kinetic=cv(t["Z"][:4,:4]),
            n1_by_n0_magnetic_derivative=cv(t["Hb"][:,4:,:4]),
            n1_by_n0_kinetic_derivative=cv(t["Zb"][:,4:,:4]),
            magnetic_interaction_beyond_bare=mag_norm(
                (t["Hb"]-adj(P)@Vco@P)[:,4:,:4]).tolist(),
            magnetic_legs_norm=norm(ub,axis=1).tolist()))
    du = np.stack(du,axis=2)
    # Gauge-covariant motion of the projector back in the original frame.
    dP = du@adj(U)+U@adj(du)
    band = U@adj(U)
    err = check(dict(mixed_projector=norm(dP@band+band@dP-dP),
        liouville=norm(HC@dP-dP@HC+V@band-band@V),
        differentiated_Gram=norm(adj(du)@U+adj(U)@du),
        previous_leg_norms=norm(mag_norm(du)-held["proper_first_order_leg_norms"])))
    return dict(legs=legs,checks=err,projector_derivative_norms=mag_norm(dP).tolist(),
                rotating_frame_contact=mag_norm(Vco-V).tolist(),
                off_diagonal_ward=ward(energies[0],energies[1]),
                regular_equal_energy=ward(energies[0],energies[0]))


def tangent_response(H0, U0, energies, complement, unit):
    """Differentiate the local proper momentum symbol, keeping both legs.

    The unit makes the probe dimensionless. This is a local cotangent
    application, never an identification of angular modes with translations.
    """
    kc = adj(complement)@H0@complement
    uc = adj(U0)
    v = uc@alpha@U0
    j = uc@CA@U0
    du = np.zeros((3,6,2),complex)
    for i,energy in enumerate(energies):
        rhs = adj(complement)@alpha@U0[:,i]
        du[:,:,i] = (complement@solve(energy*np.eye(4)-kc,rhs.T)).T
    # Local current derivative in the parallel frame and its curl,
    # with q = p_out-p_in. The antisymmetrization supplies the factor 1/2.
    def magnetic(d):
        left = adj(d)[:,None]@CA[None]@U0
        derivative = (left-adj(left))/2
        return np.einsum("lji,jiab->lab",epsilon(),derivative)/(2j)
    moment = magnetic(du)
    sides = adj(du)[:,None]@alpha[None]@U0
    sym = sides+adj(sides)
    kinetic = (sym+sym.swapaxes(0,1))/2
    vel = np.diagonal(v,axis1=-2,axis2=-1).real.T
    separation = norm(vel[0]-vel[1])
    # Rephase both states at p by exp(i r.p), first one axis at a time.
    phase = []
    for r in np.eye(3):
        model = -np.einsum("lji,j,iab->lab",epsilon(),r,j)/2
        shifted = magnetic(du+1j*r[:,None,None]*U0)-moment
        assert norm(unit*(shifted-model)) < tol
        phase.append(spin_parts(shifted).ravel())
    # Vary the eigenvectors themselves and align the two-dimensional
    # space by polar overlap instead of a gap denominator within it.
    def align(Hnew):
        _, eig = eigh(Hnew)
        overlap = adj(eig)@U0
        inds = np.argsort(norm(overlap,axis=1))[-2:]
        a1,sv,b1 = np.linalg.svd(overlap[inds,:])
        assert min(sv)>.999
        return eig[:,inds]@a1@b1
    numerical = []
    for frac in [2.**-8,2.**-9,2.**-10]:
        step = unit*frac
        pairs = [(align(H0+step*A),align(H0-step*A)) for A in alpha]
        d = np.array([(a-b)/(2*step) for a,b in pairs])
        current = np.array([(adj(a)@CA@b-adj(b)@CA@a)/(4*step)
                            for a,b in pairs])
        tensor = np.einsum("lji,jiab->lab",epsilon(),current)/(2j)
        numerical.append((d,tensor))
    # Richardson: compare independent angular derivative stencils with
    # analytic derivatives, in dimensionless units.
    def extrapolate(index):
        coarse,mid,fine = [a[index] for a in numerical]
        return (64*fine-20*mid+coarse)/45
    residuals = check(dict(gram=norm(uc @ U0-np.eye(2)),connection=norm(unit*uc @ du),
        moment_hermitian=norm(unit*(moment-adj(moment))),
        velocity_hermitian=norm(v-adj(v)),
        source=norm(unit*((H0@du-du*energies)+alpha@U0-U0@v)),
        leg_difference=norm(unit*(du-extrapolate(0))),
        current_difference=norm(unit*(moment-extrapolate(1)))))
    result = dict(eigenstate_velocities=vel.tolist(),velocity_mismatch=separation,
        best_common_shift_max_error=separation/2,
        projected_velocity=cv(v),projected_charge_current=cv(j),
        traceless_velocity_singular_values=np.linalg.svd(spin_parts(v),compute_uv=False).tolist(),
        kinetic_curvature=cv(kinetic),parallel_current_curl=cv(moment),
        spin_part_of_curl=spin_parts(moment).tolist(),
        spin_curl_phase_singular_values=np.linalg.svd(phase,compute_uv=False).tolist(),
        independent_checks=residuals)
    return result,kinetic,moment


def rest_test():
    # First evaluate the local normal Dirac symbol of this very same
    # fixed-Y Higgs section, leaving the neutral states in the complement.
    c,n = charged_frame(x[12:16])
    positive = (c[:,:2]+c[:,2:])/np.sqrt(2)
    negative = (c[:,:2]-c[:,2:])/np.sqrt(2)
    normal,kin,mag = tangent_response(m*beta,positive,np.array([m,m]),
                                      np.column_stack((negative,n)),m)
    control = check(dict(inverse_mass=norm(m*kin-np.einsum("ji,ab->jiab",np.eye(3),np.eye(2))),
        spin=norm(2*m*mag-pauli),velocity=normal["velocity_mismatch"],
        phase=norm(normal["spin_curl_phase_singular_values"])*m))
    # Keep the spin coframe, temporal, spatial and mass terms in the
    # actual homogeneous embedding. No state or coupling is refitted.
    formed,kin,mag = tangent_response(H,u,E,states[:,:4],1/R)
    return dict(charged_normal_symbol_checks=control,
        local_mass_coefficient=m,formed=formed,
        interpretation="Finite covector test at the given frame. No global momentum inferred.")


def check_field_difference():
    """Check the rotating-frame elimination at both reached energies."""
    errs = []
    for en in E:
        b = maps(en)
        for k in range(3):
            def recover(step):
                # Only its derivative is used. The Cayley lift is unitary.
                rot = solve(I-step*S[k]/2,I+step*S[k]/2)
                J = adj(rot)@(HC+step*V[k])@rot
                lift = solve(en*np.eye(10)-adj(Q)@J@Q,adj(Q)@J@P)
                return np.array([adj(P)@J@(P+Q@lift),I_P+adj(lift)@lift])
            slopes = []
            for h in (2.**-9,2.**-10,2.**-11):
                slopes.append((recover(h)-recover(-h))/(2*h))
            diff = (64*slopes[2]-20*slopes[1]+slopes[0])/45
            for j,target in enumerate([b["Hb"][k],b["Zb"][k]]):
                err = norm((diff[j]-target)[4:,:4])/norm(target[4:,:4])
                errs.append(float(err))
    assert max(errs)<tol
    return dict(magnetic_relative_errors=errs[::2],kinetic_relative_errors=errs[1::2])


def test_recentering():
    """Search the local symbol for a common energy without fitting a mass.

    Coordinates are (energy shift from the pair mean, proper momentum).
    This is not a translation eigenvalue problem on the whole sphere.
    """
    basis = np.concatenate((np.eye(2)[None],pauli))
    low = states[:,:4]
    mid = E.mean()
    half = abs(E[0]-E[1])/2
    radius = 2*half
    gap = mid-levels[3]
    eta = radius/(gap-2*radius)
    delta = 2*eta+eta**2
    base = adj(u)@alpha@u
    def coeff(t):
        return np.einsum("kij,...ji->...k",basis,t).real/2
    t0 = coeff(base)
    jac = np.column_stack(([-1.,0.,0.,0.], t0.T))
    inv = 1/np.linalg.svd(jac,compute_uv=False)[-1]
    bound = inv*(half+radius*eta)
    lipschitz = inv*np.hypot(delta,eta**2)
    sv0 = np.linalg.svd(t0[:,1:],compute_uv=False)
    robust = sv0[-1]-delta
    assert gap>2*radius and 0<bound<radius and lipschitz<1 and robust>0

    def evaluate(y):
        p = np.einsum("i,ijk->jk",y[1:],alpha)
        energy = mid+y[0]
        fixed = H+p
        t = solve(energy*np.eye(4)-adj(low)@fixed@low,adj(low)@fixed@u)
        lift = u+low@t
        a = adj(u)@fixed@lift-energy*np.eye(2)
        return coeff(a),lift,fixed,energy
    y = np.zeros(4)
    trace = []
    for k in range(4):
        defect,_,_,_ = evaluate(y)
        trace.append(norm(defect))
        y -= solve(jac,defect)
    residual,lift,hc,energy = evaluate(y)
    assert norm(y)<radius
    gram = adj(lift)@lift
    weights, axes = eigh(gram)
    legs = lift@(axes/np.sqrt(weights))@adj(axes)
    v = adj(legs)@alpha@legs
    sv = np.linalg.svd(spin_parts(v),compute_uv=False)
    err = check(dict(doublet=norm(hc@legs-energy*legs),
        norm=norm(adj(legs)@legs-np.eye(2)),
        original=norm(np.linalg.eigvalsh(hc)[-2:]-energy),
        reduced=norm(residual)))
    # Independently compare the splitting slope from the complete 6x6
    # spectrum with both signs of the perturbation and three directions.
    estimates = []
    for a,w in zip(alpha,v):
        slopes = []
        for h in (radius/2,radius/4):
            gaps = [np.diff(np.linalg.eigvalsh(hc+s*h*a)[-2:])[0] for s in (1,-1)]
            slopes.append(sum(gaps)/(2*h))
        exact = np.diff(np.linalg.eigvalsh(w))[0]
        estimates.append(dict(predicted=exact,observed=slopes,
                              extrapolated_relative_error=abs((4*slopes[1]-slopes[0])/3/exact-1)))
    assert max(z["extrapolated_relative_error"] for z in estimates)<tol

    # Is the charge projector scalar here? Include the eliminated
    # component in the Ward metric and keep the bare current separate.
    qspec = np.linalg.eigvalsh(adj(legs)@C@legs)
    return dict(half_split=half,search_radius=radius,center_energy=mid,
        gap_to_other_four=gap,max_lift_correction=eta,velocity_change_bound=delta,
        linear_inverse_norm=inv,fixed_point_image_bound=bound,
        fixed_point_Lipschitz_bound=lipschitz,
        box_min_traceless_rank_singular_value=robust,
        rank_one_repair_lower_bound=sv0[1]-delta,
        search_residuals=trace,energy=energy,local_covector=y[1:].tolist(),
        kinetic_Gram=cv(gram),crossing_legs=cv(legs),velocity_matrices=cv(v),
        normalized_traceless_singular_values=sv.tolist(),directional_splits=estimates,
        bare_charge_eigenvalues=qspec.tolist(),errors=err,
        same_velocity_possible_within_trial_ball=False,
        bound_scope="Exact-block estimates with floating point inputs, no interval certification.")


def global_rest_compatibility():
    """Necessary conditions for a two-spin rest plane at any real p.

    These conditions use only the canonical 2 left + 1 right copies of
    spin, the actual local scalar LR vertex and the fixed angular frame.
    """
    parts = H.reshape(3,2,3,2).transpose(0,2,1,3)
    scalar = np.trace(parts,axis1=2,axis2=3)/2
    vector = np.einsum("aij,stji->ast",pauli,parts)/2
    coupling = scalar[:2,2]
    angular = vector[:,:2,:2]+vector[:,2:,2:]*np.eye(2)
    offset = scalar[:2,:2]-scalar[2,2]*np.eye(2)
    sv_ang = np.linalg.svd(angular.reshape(6,2),compute_uv=False)
    sv_s = np.linalg.svd(offset,compute_uv=False)
    mismatch = sv_s[-1]-2*norm(coupling)
    pr = -vector[:,2,2].real
    direct = H+np.einsum("i,ijk->jk",pr,alpha)
    dl = direct[:4,:4].reshape(2,2,2,2).transpose(0,2,1,3)
    check_ops = check(dict(canonical=norm(H-np.kron(scalar,np.eye(2))-
        sum(np.kron(a,b) for a,b in zip(vector,pauli))),
        spinless_mass=norm(vector[:,:2,2]),fixedY=abs(norm(coupling)-m),
        right=norm(direct[4:,4:]-scalar[2,2]*np.eye(2)),
        left=norm(np.einsum("aij,stji->ast",pauli,dl)/2-angular)))
    # Projection of the spin-independent LR coupling has modulus <= m.
    return dict(required_momentum=pr.tolist(),
        stacked_left_spin_singular_values=sv_ang.tolist(),
        scalar_offset_singular_values=sv_s.tolist(),
        twice_mass_mix=2*norm(coupling),scalar_incompatibility_margin=mismatch,
        right_weight_eigenvalues=np.linalg.eigvalsh(adj(u[4:])@u[4:]).tolist(),
        left_time=cv(scalar[:2,:2]),right_time=scalar[2,2].real,
        LR_mass=cv(coupling),left_spin=cv(vector[:,:2,:2]),
        right_spin=cv(vector[:,2,2]),reconstruction_checks=check_ops,
        excludes_exact_common_rest_in_symbol=bool(mismatch>tol or sv_ang[-1]>tol))


def point_interaction():
    """Curvature and Higgs commutator in the spatial operator squared.

    Evaluate on the actual charged normal frame and at the source point.
    The physical energy derivative also needs the covariant kinetic term,
    time evolution, residues and the native/relative quantum completion.
    """
    data = np.array(held["wall_trace"]).reshape(4,20,3)
    der = (adj(O)@D@O)[:,0,:]
    assert norm(der.imag)<tol
    # f=(2,0,0,0) at the designated point, derivative acts on coefficients.
    V0 = 2*data[0]
    grad = 2*np.einsum("ik,kda->ida",der.real,data)
    # A separate direct source is obtained from the original off-block.
    coeff = np.einsum("ks,ais->aki",adj(O),Avec)
    assert norm(coeff.imag)+norm(coeff[:,0])<tol
    direct_grad = np.zeros_like(grad)
    direct_grad[:,:12] = 2*np.einsum("ik,akj,c->ijca",der.real,coeff.real,
                                wall_data(raw)["charge"]).reshape(3,12,3)

    def local(z, dz):
        # Gauge, scalar and Higgs derivative fields. The spin curvature
        # is fixed by the metric, hence scalar on the spin components here.
        Om = np.einsum("ic,cjk->ijk",z[:12].reshape(3,4),G)
        dOm = np.einsum("lic,cjk->lijk",dz[:,:12].reshape(3,3,4),G)
        mass = np.einsum("i,ijk->jk",z[12:16],Vh)
        dm = np.einsum("li,ijk->ljk",dz[:,12:16],Vh)
        LR = Om@mass-mass@Om+dm
        Fg = 2*Om+np.einsum("ijk,jkab->iab",epsilon(),dOm)+np.einsum(
            "ijk,jab,kbc->iac",epsilon(),Om,Om)
        curvature = -1j*np.sum(Sigma@Fg,axis=0)/R**2
        scalar = -1j*np.sum(alpha@LR,axis=0)/R
        B = z[12:14]+1j*z[14:16]
        dB = dz[:,12:14]+1j*dz[:,14:16]
        eH = B/norm(B)
        c,n = charged_frame(z[12:16])
        pos = (c[:,:2]+c[:,2:])/np.sqrt(2)
        cl = adj(pos)@curvature@pos
        sl = adj(pos)@scalar@pos
        # Separate two-component calculation, with both chiral charges
        # and the covariant Higgs phase current, including the derivative.
        left = Om[:,:4:2,:4:2]
        right = Om[:,4,4]
        cov = dB+left@B-right[:,None]*B
        J = (cov @ B.conj()).imag/norm(B)**2
        sl2 = -y*norm(B)*np.einsum("i,ijk->jk",J,pauli)/R
        fL = np.einsum("a,iab,b->i",eH.conj(),Fg[:,:4:2,:4:2],eH)
        fR = Fg[:,4,4]
        cl2 = np.einsum("i,ijk->jk",(-0.5j)*(fL+fR),pauli)/R**2
        assert norm(cl-cl2)+norm(sl-sl2)<tol
        q0 = neutral_directions(z[12:16])[0]/np.sqrt(16/3)
        dq = np.array([neutral_directions(z[12:16]+1e-22j*t)[0].imag
                       for t in dz[:,12:16]])/1e-22/np.sqrt(16/3)
        a = z[:12].reshape(3,4)
        a_grad = dz[:,:12].reshape(3,3,4)@q0+dq@a.T
        curl = (2*a@q0+np.einsum("ijk,jk->i",epsilon(),a_grad))/R**2
        return np.array([cl,sl,cl2,sl2]),curl,curvature,scalar,pos

    def response(value,gradient):
        results = []
        for i in range(3):
            def sample(s):
                return local(x[:20]+s*value[:,i],s*gradient[:,:,i])
            def slopes(h):
                a,b = sample(h),sample(-h)
                return [(r-t)/(2*h) for r,t in zip(a,b,strict=True)]
            a,b,c = [slopes(t) for t in (2.**-7,2.**-8,2.**-9)]
            results.append([(q-20*r+64*t)/45 for q,r,t in zip(a,b,c,strict=True)])
        projected, reduced, curv, phase, frame = [np.array(item) for item in zip(*results,strict=True)]
        op0 = local(x[:20],np.zeros((3,20)))
        cur0,ph0,pos = op0[2:]
        def lifted(A,dA):
            L = adj(frame)@A@pos
            return adj(pos)@dA@pos+L+adj(L)
        errors = check(dict(curl=norm(reduced-np.eye(3)),
            curvature=norm(projected[:,0]-lifted(cur0,curv)),
            scalar=norm(projected[:,1]-lifted(ph0,phase)),
            independent=norm(projected[:,:2]-projected[:,2:]),
            hermitian=norm(projected-adj(projected))))
        return projected[:,0],projected[:,1],errors
    def analytic_density():
        # Differentiate the full matrix in the original gauge. The local
        # insertion and the two globally normalized spinor legs all move.
        Om = np.einsum("ic,cjk->ijk",x[:12].reshape(3,4),G)
        mass = m*beta
        comm = lambda a,b: a@b-b@a
        def vary(dOm,gradOm,dM,gradM):
            # gradOm[j,k]=E_j(dOmega_k); include the right-frame bracket.
            dF = 2*dOm+np.einsum("ijk,jkab->iab",epsilon(),gradOm)
            dF += np.einsum("ijk,jab,kbc->iac",epsilon(),dOm,Om)
            dF += np.einsum("ijk,jab,kbc->iac",epsilon(),Om,dOm)
            dL = gradM+comm(dOm,mass)+comm(Om,dM)
            return np.array([-1j*np.sum(Sigma@dF,axis=0)/R**2,
                             -1j*np.sum(alpha@dL,axis=0)/R])
        zero = local(x[:20],np.zeros((3,20)))
        operators = np.array(zero[2:4])
        orig = np.stack([solve(en*np.eye(24)-H1,(V[:,6:,:6]@u[:,i]).T).T
                         for i,en in enumerate(E)],axis=-1)
        uB = 2*np.einsum("k,akij->aij",adj(O)[0],orig.reshape(3,4,6,2))
        def density(dop,leg):
            single = adj(leg)@operators@u
            contact = single+adj(single)
            return adj(u)@dop@u,contact

        # Vary the gauge at the observation point. For the pure-gradient
        # checks the antisymmetric second jet follows from [E_j,E_k].
        gauge = []
        for gen in G:
            val = vary(comm(gen,Om),np.zeros((3,3,6,6)),comm(gen,mass),np.zeros_like(Om))
            gauge.extend([norm(val-comm(gen,operators)),norm(sum(density(val,gen@u)))])
            for i in range(3):
                eta = np.eye(3)[:,i,None,None]*gen
                dg = comm(eta[:,None],Om[None])+np.einsum("jki,iab->jkab",epsilon(),eta)
                gauge.append(norm(vary(-eta,dg,np.zeros((6,6)),comm(eta,mass))))
        out = []
        for axis in range(3):
            dv = V0[:,axis]
            da = grad[:,:,axis]
            dOm = np.einsum("ic,cjk->ijk",dv[:12].reshape(3,4),G)
            gradOm = np.einsum("lic,cjk->lijk",da[:,:12].reshape(3,3,4),G)
            dM = np.einsum("a,aij->ij",dv[12:16],Vh)
            gradM = np.einsum("la,aij->lij",da[:,12:16],Vh)
            derivative = vary(dOm,gradOm,dM,gradM)
            direct,legs = density(derivative,uB[axis])
            # In the supplied harmonic normalization, f_0(point)=2.
            def at(step):
                data = local(x[:20]+step*dv,step*da)
                state = u+step*uB[axis]
                return adj(state)@np.array(data[2:4])@state
            derivatives = [(at(h)-at(-h))/(2*h) for h in [2.**-7,2.**-8]]
            check = norm((4*derivatives[1]-derivatives[0])/3-direct-legs)
            assert check<tol
            out.append(dict(direct=cv(direct),leg_motion=cv(legs),
                            total=cv(direct+legs),spin=cv((direct+legs).sum(axis=0)),
                            direct_check=check))
        assert max(gauge)<tol
        return dict(axes=out, gauge_identity_max=max(gauge),
                    order=["curvature","Higgs_gradient"],
                    scope="Derivative of the local density in the two Haar-normalized trial legs.")

    bare,g0,checks0 = response(np.zeros_like(V0),direct_grad)
    direct_error = norm(bare-pauli)+norm(g0)
    assert direct_error<tol
    curvature,phase,checks = response(V0,grad)
    return dict(formed_density=analytic_density(),held_curvature=spin_parts(curvature).tolist(),
                held_Higgs_current=spin_parts(phase).tolist(),
                held_combined=spin_parts(curvature+phase).tolist(),
                bare_control_error=direct_error,bare_checks=checks0,held_checks=checks,
                frame="Higgs-selected positive plane of the local mass. Rows are drive axes.",
                scope="Spatial operator squared, fixed geometry. Neither an energy slope nor F2.")


if __name__ == "__main__":
    blocks = projected_maps()
    result = dict(passed=True,scope="Frozen gauge-Higgs Hamiltonian. Finite trial only.",
                  action_sha256=hashlib.sha256(manifest).hexdigest(),
                  held_source_sha256=hashlib.sha256(blob).hexdigest(),
                  physical_guard="2e-10",physical_guard_tested=False,
                  physical_Hamiltonian_admitted=False,physical_anomaly=None,
                  physical_g_mu=None,total_uncertainty=None,
                  frame_checks=frame_checks,charged_return=blocks,
                  finite_canonical=dict(H6=cv(H),Higgs_Y=y,radius=R,lapse=N,
                      neutral_basis=cv(Q[:6,:2]),charged_basis=cv(P[:6,:4]),pair=cv(u),
                      held_first_harmonic_V=cv(V[:,6:,:6]),
                      moving_frame_V=cv(Vco[:,6:,:6]),
                      energy_first_action="Identity on canonical Haar amplitudes"),
                  dtype="Matrices encoded by final [real,imaginary] axis",
                  local_rest=rest_test(),field_difference=check_field_difference(),
                  trial_degeneracy=test_recentering(),
                  all_local_momenta=global_rest_compatibility(),
                  spatial_interaction=point_interaction())
    for module in tuple(sys.modules.values()):
        f = getattr(module,"__file__",None)
        if f:
            path = Path(f).resolve()
            assert path.is_relative_to(runtime) or path.is_relative_to(p) or path==Path(__file__).resolve()
    target = Path(args.output)
    target.write_bytes((json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
    print(json.dumps(dict(passed=True,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
        energies=E.tolist(),numpy=np.__version__,frame=blocks["rotating_frame_contact"],
        indirect=blocks["legs"][0]["magnetic_interaction_beyond_bare"])))
