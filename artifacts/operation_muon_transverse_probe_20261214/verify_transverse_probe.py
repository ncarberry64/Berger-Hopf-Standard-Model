"""Compact transverse source, coupled reaction and finite Pauli identifiability.

This is an incoming-hi trial, not an interacting pole or a physical anomaly.
Use the pinned numerical environment and an external output path.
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
pair = np.load(p / "independent_review/n0_spin_pair_audit.npz")["incoming_approximate_n0_spin_pair"]
previous = root / "artifacts/operation_muon_coupled_return_20261213/RESULT.json"
assert hashlib.sha256(previous.read_bytes()).hexdigest() == "e126717e3af59e2f14e99ffb74199026f797e5913483c25b4485b9198deaf911"
from source_retained_magnetic import FRAME, epsilon
from source_integrated_source import integrate_form, probe_coefficients
import source_build_higgs_response as hg

# Read the registered radial functions, then restore the original n1 sheet.
n1maps = hg.maps
from native_n0_action_builder import ns
hg.maps = n1maps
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


def comm(a,b):
    return a @ b - b @ a


def gap(v):
    z = u.conj().T @ v @ u
    return float((z[1,1]-z[0,0]).real)


def gordon():
    """Take the exact commutator on both individual homogeneous eigenvectors."""
    h_spatial = np.einsum("i,ijk->jk", x[:12], Va)/R
    h_time = -1j*np.einsum("i,ijk->jk", x[16:20], G)/N
    h_spin = spin_connection/R
    direction = beta @ alpha[2]
    P = beta @ Sigma[2]/(2*m)
    J = R/2*alpha[2] @ C
    factor = R/(4*m)
    spin = gap(P)
    spatial = -factor*gap(comm(h_spatial,direction))
    temporal = -factor*gap(comm(h_time,direction))
    difference = gap(J)-1.5*spin-spatial-temporal
    errors = dict(
        mass=norm(beta @ beta-C), state=norm(H @ u-u*E),
        spin=norm(-factor*comm(h_spin,direction)-1.5*P),
        decomposition=norm(H-h_spin-h_spatial-h_time-m*beta),
        operator=norm(factor*comm(m*beta,direction)-J),
        gap_error=abs(difference), conserved_pair=norm(u.conj().T @ u-np.eye(2)))
    assert max(errors.values()) < tol
    return dict(local_mass_coefficient=m, mR=m*R, proper_energies=E.tolist(),
        signed_gap=float(E[1]-E[0]), direct_gap_per_charge_field=gap(J),
        common_spin_shape=spin, coframe_remainder=spin/2,
        spatial_connection=spatial, temporal_connection=temporal,
        density_mixing=-factor*gap(comm(h_spatial-C @ h_spatial @ C,direction)),
        errors=errors)


# Convert the real coordinate harmonics 2x to (2w,2q1,2q2,2q3).
T = np.zeros((4,4))
T[0,0] = 1.
T[1:,1:] = -np.eye(3)[::-1]
# Identify the saved complex angular frame from the three magnetic vertices.
CA = alpha @ C
Avec = R*np.einsum("aij,kmji->kam",CA,V1.reshape(3,4,6,6))/4
D = 1j*R*np.einsum("aij,mjni->amn", alpha,
    (H1-np.kron(np.eye(4),H)).reshape(4,6,4,6))/6
Q3 = -2*np.einsum("kij,jks->si",epsilon(),Avec)/R**2
O = np.c_[D[0] @ Q3[:,0],Q3]
Grad = D.reshape(12,4)
Curl = 2*np.eye(12)+np.einsum("ijk,jst->iskt",epsilon(),D).reshape(12,12)
a = Avec.reshape(3,12).T
phi = Grad.conj().T @ a/3
a_trans = a-Grad @ phi
coframe = np.kron(np.eye(3),O)
B0 = (coframe.conj().T @ Curl @ a/R**2).real


def spatial(a_complex, vertex):
    """Insert complex harmonic coefficients, (3 x 4) per column."""
    return np.einsum("akm,kij->amij",a_complex.T.reshape(-1,3,4),vertex).reshape(-1,24,6)


def response(v, vec=u, energy=E):
    """Homogeneous input to first-harmonic output, retaining full resolvent."""
    cols = []
    for i,e in enumerate(energy):
        A = e*np.eye(24)-H1
        load = (v @ vec[:,i]).T
        sol = solve(A,load)
        assert norm(A @ sol-load) < tol
        cols.append(sol.T)
    return np.stack(cols,axis=2)


def hodge():
    """Separate the exact gradient with its full frozen gauge commutator."""
    frame = T @ FRAME.transpose(0,2,1) @ T.T
    Hcalc = np.kron(np.eye(4),H)-1j/R*sum(np.kron(d,c) for d,c in zip(D,alpha))
    sample = {k:hist["hi_"+k] for k in ("raw_fields","raw_coordinate_time_derivative",
        "H_selected_charge_coefficients","H_selected_charge_coordinate_rate")}
    source = probe_coefficients(sample)["W"].reshape(4,5,4,4,3)[3,2:]
    expected = np.einsum(
        "ma,icak->icmk",O @ T,source)
    measured = np.einsum("kam,c->acmk",Avec,wall_data(raw)["charge"])
    G1 = np.array([np.kron(f[:,None],C) for f in phi.T])
    pure = -1j*(G1 @ H-H1 @ G1)
    contact = 1j*np.array([np.kron(f[:,None],comm(C,H)) for f in phi.T])
    Vt = spatial(a_trans,CA)/R
    covariant = Vt+contact
    err = dict(frame=norm(O.conj().T @ D @ O-frame), unitarity=norm(O.conj().T @ O-np.eye(4)),
        source=norm(expected-measured), V=norm(spatial(a,CA)/R-V1), H=norm(Hcalc-H1),
        H_reduction=norm(full[6:30,30:])+norm(full[:6,6:])+norm(full[:6,:6]-H),
        V_reduction=norm(direct[:,30:,:6])+norm(direct[:,:6,:6]),
        angular_gradient=norm(Grad.conj().T @ Grad-3*np.eye(4)),
        curl_identity=norm(Curl @ Grad)+norm(Curl @ a_trans-3*a_trans),
        divergence=norm(Grad.conj().T @ a_trans), field=norm(2*B0[::4]-np.eye(3)),
        real=norm(coframe @ B0-Curl @ a/R**2), split=norm(V1-pure-covariant),
        state_gauge=norm(response(pure)+1j*G1 @ u),
        current_contact=norm(response(V1)-response(covariant)+1j*G1 @ u))
    assert max(err.values()) < tol and norm(response(contact)) > 1.e-4
    return dict(reconstruction_errors=err, curl_eigenvalue=3., geometric_wavenumber=3/R,
        transverse_squared_fraction=float(norm(a_trans)**2/norm(a)**2),
        reduced_B=B0.tolist(), raw_state_jet=norm(response(V1)),
        corrected_transverse_jet=norm(response(covariant)),
        omitted_if_gradient_simply_dropped=norm(response(contact)),
        energy_slope_norm=norm(pair.conj().T @ direct @ pair))

# 4 real harmonics, each with 12 spatial, 4 Higgs, 4 temporal entries.
F = np.einsum("sk,dij->kdsij",O,W).reshape(80,24,6)
def reduced(xx):
    qhat,_ = neutral_directions(xx[12:16])
    return xx[:12].reshape(3,4) @ qhat/np.sqrt(16/3)

dg = np.array([reduced(x+1e-22j*v).imag/1e-22 for v in np.eye(22)[:20]]).T
M = coframe.conj().T @ Curl @ np.einsum("ic,ab->iabc",dg,O).reshape(12,80)/R**2
assert norm(M.imag)<tol
M = M.real
Y, singular, _ = np.linalg.svd(M,full_matrices=False)
assert singular[7]>1. and singular[8]<tol
Y = Y[:,:8]
B8 = Y.T @ B0
assert norm(Y @ B8-B0)<tol

# One trial curvature coefficient for each of the eight coexact directions.
P8 = spatial(coframe @ Y,beta @ Sigma)/2
sheet = np.zeros((80,336))
sheet[:16,320:] = np.eye(16)
sheet[16+np.arange(64),np.arange(320).reshape(4,5,4,4)[3,[0,2,3,4]].ravel()] = 1
wall_map = np.einsum("lm,jma->lja",T,
    sheet.reshape(20,4,336)[np.r_[8:20,0:4,4:8]]).reshape(80,336)
KH = hg.higgs_blocks(raw)["K"]
Q = Y.T @ M @ wall_map


def joint(n):
    """Original static Maxwell and single Higgs sheet, without temporal pinning."""
    r0,w = np.polynomial.legendre.leggauss(n)
    rho = (r0+1)*ns["wall"]/2
    w *= ns["wall"]/2
    bas,dr = ns["radial"](rho)
    co = ns["cf"](raw,rho)
    g,gt,gr = [np.einsum("rj,jfc->rfc",b,raw[i:i+80].reshape(4,5,4))
               for b,i in [(bas,100),(bas,180),(dr,100)]]
    for j,v in enumerate((g,gt,gr)):
        v[:,2:] += (co[:,5+j]-int(j==0))[:,None,None]*np.sqrt(8)*np.eye(3,4)
    sample = dict(metric_densities=co[:,:5],radial_basis=bas,radial_derivative_basis=dr,
        radial_quadrature=w,connection_value=g,connection_coordinate_time=gt,
        connection_radial=gr,connection_angular=np.zeros((n,3,5,4)))
    k = sheet.T @ KH @ sheet
    k[:320,:320] += integrate_form(sample,ns["normalization"])["K"]
    return k


def gauge_columns():
    """Central exact 1-form with zero tangential wall trace, one per harmonic."""
    r = np.arange(1,8)/8
    b,dr = ns["radial"](ns["wall"]*r)
    alpha0 = ns["alpha"]
    l = r**(alpha0+1)*(1-r)
    dl = r**alpha0*((alpha0+1)-(alpha0+2)*r)/ns["wall"]
    c0 = np.linalg.lstsq(b[:,[0,1]],l,rcond=None)[0]
    c1 = np.linalg.lstsq(b[:,[0,3]],dl,rcond=None)[0]
    assert max(norm(dr[:,[0,1]] @ c0-dl), norm(b[:,[0,3]] @ c1-dl)) < tol
    g = np.zeros((344,4))
    arr = g[:320].reshape(4,5,4,4,4)
    for k,i in enumerate([0,1]):
        arr[i,2:,3] = c0[k]*FRAME.transpose(0,2,1)
    for k,i in enumerate([0,3]):
        arr[i,1,3] = c1[k]*np.eye(4)
    return g/norm(g,axis=0)


def held(n):
    """Stationary trial reaction to prescribed total curvature, with zero other loads."""
    k = joint(n)
    saddle = np.block([[k,-Q.T],[-Q,np.zeros((8,8))]])
    rhs = -np.vstack((np.zeros((336,8)),np.eye(8)))
    null = gauge_columns()
    reduced_basis = np.linalg.qr(null,mode="complete")[0][:,4:]
    w = reduced_basis.T @ saddle @ reduced_basis
    sv = np.linalg.svd(w,compute_uv=False)
    sol = reduced_basis @ solve(w,reduced_basis.T @ rhs)
    state = sol[:336]
    trace = wall_map @ state
    lam = sol[336:]
    probed = trace @ B8
    signed = B8.T @ lam @ B8
    # Independently constrain the gauge with multipliers, retaining the original rows.
    aug = np.block([[saddle,null],[null.T,np.zeros((4,4))]])
    other = solve(aug,np.vstack([rhs,np.zeros((4,8))]))
    trows = np.arange(320).reshape(4,5,4,4)[:,0].ravel()
    e = dict(null=norm(saddle @ null), invisible=norm(wall_map @ null[:336]),
        original=norm(saddle @ sol-rhs), curvature=norm(M @ trace-Y),
        charge=norm((k @ state)[trows]), symmetry=norm(lam-lam.T),
        work=norm(state.T @ k @ state-lam), gauge_multiplier=norm(other[344:]),
        independent_force=norm(lam-other[336:344]),
        independent_trace=norm(wall_map @ other[:336]-trace))
    assert max(e.values()) < tol and sv[-1]>2.e-4
    data = dict(order=n, rank_on_quotient=len(sv), sigma_min=sv[-1],
        condition=sv[0]/sv[-1], errors=e, reaction=signed.tolist(),
        curvature_return=(Y @ lam @ Y.T).tolist(),
        wall_temporal_norm=norm(probed.reshape(4,20,3)[:,16:]),
        wall_Higgs_norm=norm(probed.reshape(4,20,3)[:,12:16]),
        wall_trace=probed.tolist(), proper_first_order_leg_norms=norm(
            response(np.einsum("ka,kij->aij",probed,F)),axis=(1,2)).tolist())
    return data,trace,lam

def stack(v):
    """Columns of complex response arrays viewed in the real Hilbert space."""
    arr = v.reshape(len(v),-1)
    return np.c_[arr.real,arr.imag].T


def indicators(vec, energy, trace, use_dual=False):
    """Calibrate the finite signatures without choosing occupations."""
    t = stack(response(F,vec,energy))
    d = stack(response(P8,vec,energy))
    design = np.c_[t,d]
    l,s,rh = np.linalg.svd(design,full_matrices=False)
    rank = int(np.sum(s>tol))
    z = np.block([[Y.T @ M,np.zeros((8,8))],[np.zeros((8,80)),np.eye(8)]])
    result = dict(columns=len(energy),rank=rank,smallest_retained=s[rank-1],
        gap_to_odd=float(np.min(abs(np.linalg.eigvalsh(H1)[:,None]-energy))))
    if not use_dual:
        # Unit null direction maximizing the unseen magnetic coefficient vector.
        null = rh[rank:].T
        _,_,vh = np.linalg.svd(null[80:],full_matrices=False)
        miss = null @ vh[0]
        result.update(null_residual=norm(design @ miss), missed_dipole=norm(miss[80:]),
                      missed_field=norm(Y.T @ M @ miss[:80]), witness=miss.tolist())
        assert rank==76 and result["null_residual"]<tol and result["missed_dipole"]>1.e-5
        return result
    assert rank==88
    dual = (z @ rh.T/s) @ l.T
    # Basis of fields held fixed by the trial and pure dipole signature columns.
    typed = np.einsum("ka,kij->aij",trace @ B8,F)
    ctrl = np.einsum("ka,kij->aij",B8,P8)
    readouts = {}
    for label,v,bb,dd in (("archived",V1,B8,0*B8),("relaxed",typed,B8,0*B8),
                           ("unit_signature",ctrl,0*B8,B8)):
        obs = stack(response(v,vec,energy))
        field, dip = np.split(dual @ obs,2)
        readouts[label] = dict(field_error=norm(field-bb),dipole_error=norm(dip-dd),
            residual=norm(obs-l @ (l.T @ obs)),
            mass_scaled_trial_ratios=(m*np.sum(field*dip,axis=0)/np.sum(field*field,axis=0)).tolist()
            if norm(bb)>0 else None)
        assert max(readouts[label][k] for k in ("field_error","dipole_error","residual")) < tol
    error = norm(dual @ design-z)
    assert error < tol
    result.update(dual_error=error, field_norm=norm(dual[:8],2), dipole_norm=norm(dual[8:],2),
                  trials=readouts, design_condition=s[0]/s[-1])
    return result


def representation_test():
    """A change of basis can produce the same finite inter-shell image."""
    ptest = np.einsum("ka,kij->aij",B8,P8)
    gen = response(ptest,states,levels) @ states.conj().T
    err = norm(gen @ H-H1 @ gen-ptest)
    assert err<tol
    little = np.zeros((30,30),complex)
    little[:6,:6] = H
    little[6:,6:] = H1
    spectra = []
    for z in gen:
        s = np.zeros_like(little)
        s[6:,:6] = z
        s[:6,6:] = -z.conj().T
        # exp(eta S) is evaluated through the Hermitian eigensystem of i S.
        ev,U = eigh(1j*s)
        rot = (U*np.exp(-.01j*ev)) @ U.conj().T
        spectra.append(norm(np.linalg.eigvalsh(rot @ little @ rot.conj().T)-np.linalg.eigvalsh(little)))
    assert max(spectra)<tol
    return dict(all_six_column_commutator_error=err, unitary_spectrum_errors=spectra,
        interpretation="First-order inter-shell state changes alone require a fixed operator and frame convention.")



def held_detector(trace):
    """Spin-pair test when the eight total curvature coefficients are held."""
    t, d = stack(response(F)), stack(response(P8))
    _,_,vh = np.linalg.svd(M,full_matrices=True)
    invisible = vh[8:].T
    l,s,_ = np.linalg.svd(t @ invisible,full_matrices=False)
    retained = l[:,s>tol]
    orth = np.eye(len(t))-retained @ retained.T
    # Test each archived axis. The laboratory field orientation is fixed in this chart.
    signature = orth @ d @ B8
    lengths = norm(signature,axis=0)
    assert min(lengths[:2])>tol and lengths[2]<tol
    r = np.linalg.pinv(signature[:,:2],rcond=1e-12) @ orth
    b = r @ t @ np.linalg.pinv(M,rcond=1e-12)
    witness = invisible @ np.linalg.lstsq(t @ invisible,d @ B8[:,2],rcond=1.e-12)[0]
    outputs = dict(
        constraint=norm(M @ witness), axial_mimic=norm(t @ witness-d @ B8[:,2]),
        independent_dual=norm(r @ t-b @ M),
        transverse=norm(r @ d @ B8-np.eye(2,3)),
        relaxed=norm(r @ t @ trace @ B8-b @ B0), bare=norm(r @ stack(response(V1))-b @ B0))
    assert max(outputs.values())<tol
    return dict(errors=outputs, orthogonal_shape_norms=lengths.tolist(),
        transverse_dual_norm=norm(r,2), axial_witness_norm=norm(witness),
        axial_witness= witness.tolist(), field_offset=(b @ B0).tolist(),
        scope="Other 80 trace variations unconstrained except for reduced curvature. This witness is not a physical Maxwell solution.")


def energy_control():
    """Calibrate the sign and the energy test directly on both homogeneous legs."""
    ref = R/2*alpha[2] @ C
    P = beta @ Sigma[2]/2
    data = []
    for label,op in (("minimal",ref),("spin_shape",P)):
        errs = []
        for step in (1.e-4,5.e-5,2.5e-5):
            def tracked(sign):
                v,U = eigh(H+sign*step*op)
                ids = np.argmax(abs(u.conj().T @ U),axis=1)
                assert len(set(ids))==2
                return v[ids[1]]-v[ids[0]]
            errs.append(float(abs((tracked(1)-tracked(-1))/(2*step)-gap(op))))
        assert max(errs)<tol
        data.append(dict(name=label, slope=gap(op), centered_absolute_errors=errs))
    return data


def soft_rank():
    """Sampling ambiguity for a response depending only on scaled curl squared."""
    z = Curl @ Curl
    I = np.eye(12)
    full_test = (I-z/4) @ (I-z/9) @ Curl
    design = np.array([[1.,4.,16.],[1.,9.,81.]])
    polynomial = np.array([1.,-13/36,1/36])
    assert max(norm(full_test),norm(design @ polynomial),norm(Curl @ Curl-3*Curl))<tol
    return dict(evaluation_rank=int(np.linalg.matrix_rank(design)),zero_transfer_value=polynomial[0],
        coefficient_witness=polynomial.tolist(),all_n1_error=norm(full_test),
        scope="Reduced static magnetic variations, fixed radius. No physical Fourier identification assumed.")


def run():
    g,hd = gordon(),hodge()
    low,base,base_force = held(96)
    high,trace,force = held(160)
    delta = dict(force=norm(base_force-force),wall=norm(trace-base))
    assert max(delta.values())<tol
    two = indicators(u,E,trace)
    three = indicators(np.c_[u,states[:,3]],np.r_[E,levels[3]],trace,True)
    six = indicators(states,levels,trace,True)
    assert levels[2]<0<levels[3] and abs(levels[3]-E[0])>.1
    assert norm(pair[6:])<tol and hd["energy_slope_norm"]<tol
    return dict(classification="FINITE_HELD_CURVATURE_AND_SOURCE_IDENTIFICATION",
        scope="Frozen incoming-hi static trial. No physical incident field, inter-shell measurement or native pole selected.",
        passed=True,source_hash=hashlib.sha256(manifest).hexdigest(),
        previous_sha256=hashlib.sha256(previous.read_bytes()).hexdigest(),
        field_reduction=hd, homogeneous_split=g, static_n1=high, coarse_errors=low["errors"],
        refinement=delta, proper_levels=levels.tolist(), spin_only=two,
        positive_auxiliary=three, full_fiber=six, basis_test=representation_test(),
        held_detector=held_detector(trace), energy_control=energy_control(),
        soft_sampling=soft_rank(),
        physical_guard="2e-10",physical_anomaly=None,physical_g_mu=None,
        total_uncertainty=None,terms_added_to_reference=0)


if __name__ == "__main__":
    res = run()
    for module in tuple(sys.modules.values()):
        f = getattr(module,"__file__",None)
        if f:
            path = Path(f).resolve()
            assert path.is_relative_to(runtime) or path.is_relative_to(p) or path==Path(__file__).resolve()
    target = Path(args.output)
    target.write_bytes((json.dumps(res,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
    print(json.dumps(dict(passed=True,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
        constrained=res["static_n1"]["errors"]["original"],
        rank2=res["spin_only"]["rank"],rank3=res["positive_auxiliary"]["rank"],
        reaction=np.diag(res["static_n1"]["reaction"]).tolist())))
