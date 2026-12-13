"""Intrinsic spin and charge readouts of the pinned, finite incoming-hi trial.

Run from repository root with -I -S. Only the bundled finite action is used.
The independent Green functions of the physical completion are not inputs.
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
from source_action_magnetic_kernel import bracket

hist = np.load(p / "incoming_history.npz", allow_pickle=False)
ops = np.load(p / "incoming_spin_operators.npz", allow_pickle=False)
pair = np.load(p / "independent_review/n0_spin_pair_audit.npz")["incoming_approximate_n0_spin_pair"]
action = np.load(p / "native_n0_coupled_static.npz")
ref = np.load(p / "native_patch_first_jet/formed_n0_equal_local_field_test.npz")
prior_path = root / "artifacts/operation_muon_residual_projection_20261120/RESULT.json"
assert hashlib.sha256(prior_path.read_bytes()).hexdigest() == "d15300fba55b170aac1db6a1d5f0354e27316faacca00817573d0856b5c01419"
prior = json.loads(prior_path.read_text())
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


def read(x):
    """Reduced local curl, phase current, norm and full-minus-reduced curvature."""
    R, N = x[20:]
    a = x[:12].reshape(3, 4)
    h = x[12:16]
    q, z = neutral_directions(h)
    return np.r_[2*(a @ q)/R**2, a[2] @ z, np.sqrt(h @ h),
                 (q @ bracket(a[0], a[1]))/R**2, x[16:20] @ q, x[16:20] @ z, R, N]


def jets(x):
    return np.array([read(x + 1e-23j*u).imag/1e-23 for u in np.eye(22)]).T


def decompose(rows, target):
    """Projection and independent worst-case dual norm in the declared metric."""
    scale = norm(rows, axis=1)
    basis = rows/scale[:, None]
    coeff = np.linalg.lstsq(basis.T, target, rcond=1e-12)[0]/scale
    residual = target - coeff @ rows
    sv = np.linalg.svd(basis, compute_uv=False)
    return dict(coefficients=coeff.tolist(), residual_norm=float(norm(residual)),
                residual_row=residual.tolist(), normalized_singular_values=sv.tolist(),
                normalized_condition=float(sv[0]/sv[-1]))


def pair_eval(x, seed):
    H, V = matrices(x)
    E, U = eigh(H)
    ids = np.argmax(abs(seed.conj().T @ U)**2, axis=1)
    assert len(set(ids)) == 2
    r = U[:, ids]
    der = np.einsum("ik,aij,jk->ka", r.conj(), V, r).real
    return E[ids], r, der[1]-der[0]


def moving_test():
    """Use each of the six supplied germs, with no interpolation or evolution."""
    results = []
    for i, label in enumerate(["lo", "q000", "q001", "q002", "q003", "hi"]):
        raw = hist[label+"_raw_fields"]
        x = chart(raw)
        rate = chart(raw+1e-23j*hist[label+"_raw_coordinate_time_derivative"]).imag/1e-23
        matrix, V = matrices(x)
        actual = ops["H_coordinate_time"][i]
        E, r, g = pair_eval(x, pair[:6])
        J = jets(x)
        dec = decompose(J, g)
        gap = E[1]-E[0]
        proper_g = g/x[21]
        proper_g[21] -= gap/x[21]**2
        proper = decompose(J, proper_g)
        predicted = np.array(proper["coefficients"]) @ J @ rate
        speed = proper_g @ rate
        results.append(dict(sample=label, coordinate_time=float(ops["sample_time"][i]),
            full_embedding_error=float(norm(actual[:, :6]-np.vstack([matrix, np.zeros((78, 6))]))),
            isolated_pair_energy=E.tolist(), offblock=float(norm(actual[:6, 6:])),
            coordinate_residual=dec["residual_norm"], proper_residual=proper["residual_norm"],
            proper_B3=proper["coefficients"][2], coordinate_B3=dec["coefficients"][2],
            proper_gap_coordinate_rate=float(speed), reconstructed_rate_error=float(abs(speed-predicted)),
            rate_norm=float(norm(rate)), radius=float(x[20]), lapse=float(x[21])))
    return results


def charge_basis(h):
    """Charged and neutral columns of the actual Higgs-selected section."""
    u = (h[:2]+1j*h[2:])/norm(h)
    m = np.array([u[1].conj(), -u[0].conj()])
    c = np.zeros((6, 4), complex)
    c[:4, :2] = np.kron(u[:, None], np.eye(2))
    c[4:, 2:] = np.eye(2)
    n = np.zeros((6, 2), complex)
    n[:4] = np.kron(m[:, None], np.eye(2))
    return c, n


def neutral_check(x, energies, r, g):
    """Exact energy-dependent Schur calculation in the reached six-state block."""
    c, n = charge_basis(x[12:16])
    H, V = matrices(x)
    cc, nc, nn = c.conj().T @ H @ c, n.conj().T @ H @ c, n.conj().T @ H @ n
    X, details, responses = [], [], []
    for i, E in enumerate(energies):
        v = c.conj().T @ r[:, i]
        inv = solve(E*np.eye(2)-nn, np.eye(2))
        t = inv @ nc
        X.append(t)
        S = E*np.eye(4)-cc-nc.conj().T @ t
        Z = np.eye(4)+t.conj().T @ t
        a = c+n @ t
        residue = np.vdot(v, Z @ v).real
        # The charged basis is fixed at the expansion point in this derivative.
        # d(basis) contacts of the nonlinear Schur null vanish on both external legs.
        pole = np.einsum("i,aij,j->a", (a @ v).conj(), V, a @ v).real/residue
        responses.append(pole)
        details.append(dict(charged_norm_squared=float(norm(v)**2),
            neutral_probability=float(norm(t @ v)**2), pole_residue_pairing=float(residue),
            schur_null_error=float(norm(S @ v)), reconstruction_error=float(norm(a @ v-r[:, i])),
            min_neutral_distance=float(min(abs(E-np.linalg.eigvalsh(nn))))))
    overlap = r.conj().T @ c @ c.conj().T @ r
    # Each pair of distinct energies has its own divided difference. At equal
    # energies it is the derivative. No division by a tiny pair splitting is needed.
    corrected = np.zeros((2, 2), complex)
    for i in range(2):
        for j in range(2):
            M = np.eye(4)+X[i].conj().T @ X[j]
            corrected[i, j] = np.vdot(c.conj().T @ r[:, i], M @ c.conj().T @ r[:, j])
    poles = np.array(responses)
    q = neutral_directions(x[12:16])[0]
    C = c @ c.conj().T
    error = norm(C+1j*np.einsum("c,cij->ij", q*np.sqrt(16/3), G))
    # Resolve the true neutral leakage, avoiding 1 minus nearly unit norm.
    ngram = r.conj().T @ n @ n.conj().T @ r
    lam = np.linalg.eigvalsh(ngram)
    bare_spread = lam[-1]-lam[0]
    charge_comm = norm(C @ H-H @ C)
    projected = r.conj().T @ C @ alpha @ r
    velocities = np.diagonal(projected, axis1=1, axis2=2).T.real.copy()
    velocities /= np.diag(overlap).real[:, None]
    return dict(legs=details, bare_charge_eigenvalue_spread=float(bare_spread),
        best_common_scalar_operator_error=float(bare_spread/2),
        bare_charge_commutator_norm=float(charge_comm), charge_generator_error=float(error),
        inverse_slope_gram_error=float(norm(corrected-np.eye(2))),
        all_22_schur_gap_derivative_error=float(norm(poles[1]-poles[0]-g)),
        charge_normalized_local_spatial_currents=velocities.tolist(),
        local_current_difference_norm=float(norm(velocities[1]-velocities[0])),
        Ward_scope="Inverse-energy divided difference of the projected symbol. A physical conserved vertex requires the other action terms.")


def curvature_test(x):
    """An invariant obstruction to a covariantly constant Higgs-null generator."""
    a = x[:12].reshape(3, 4)
    q = neutral_directions(x[12:16])[0]
    F = np.array([2*a[i]+bracket(a[j], a[k]).real for i,j,k in ((0,1,2),(1,2,0),(2,0,1))])/x[20]**2
    M = np.column_stack([bracket(F, u).real.ravel() for u in np.eye(4)])
    s = np.linalg.svd(M[:, :3], compute_uv=False)
    return dict(curvature_commutator=float(norm(M @ q)), central_kernel_norm=float(norm(M[:, 3])),
        su2_singular_values=s.tolist(), all_Higgs_null_unit_lower=float(s[-1]*np.sqrt(3/8)),
        implication="No parallel Higgs-null generator across a smooth patch through this trial point. Only the central direction commutes with all three tangential curvatures.")


def coordinate_controls(x, rows, g):
    """Independent directional extraction without a least-squares fit to the gap."""
    q, z = neutral_directions(x[12:16])
    A = x[:12].reshape(3, 4)
    # Six independent trial displacements. The last rescales the two transverse
    # connections together. Its normalization uses the quadratic bracket itself.
    controls = np.zeros((16, 6))
    controls[:12, :3] = np.kron(np.eye(3), q[:, None])*x[20]**2/2
    controls[8:12, 3] = z
    controls[12:, 4] = x[12:16]/norm(x[12:16])
    controls[:8, 5] = A[:2].ravel()/(2*read(x)[5].real)
    D = rows @ controls
    co = solve(D.T, controls.T @ g)
    return dict(coefficients=co.tolist(), identity_error=float(norm(D-np.eye(6))),
        full16_remainder_norm=float(norm(g-co @ rows)),
        direct_B3=float(g @ controls[:, 2]), proper_B3=float(g @ controls[:, 2]/x[21]))


def restored_source_tests(x, g, J):
    A = action["Dirichlet_trial_return20"][4:, 4:]
    sheet = action["KH20"][19, np.r_[np.arange(8, 20), np.arange(4)]]
    phase = np.load(p/"native_patch_first_jet/formed_higgs_invariant_companion.npz")["invariant_companion"]
    old = np.vstack([ref["field_covector"], phase, sheet])
    new = np.vstack([old, J[5]])
    hat = np.r_[np.zeros(12), x[12:16]/norm(x[12:16])]
    Ft = solve(A.T, new.T).T
    gap = solve(A.T, g)
    data = dict(reduced_field_phase_row_error=float(norm(J[:4]-old[:4])),
        old_force_test=decompose(Ft[:5], gap), new_force_test=decompose(Ft, gap),
        amplitude_force_from_six=decompose(Ft, hat),
        intrinsic_sheet_from_local=decompose(J, sheet), local_columns=coordinate_controls(x, J, g))
    originals = {k:ref[k] for k in ("central_wall_response","H_aligned_wall_response","field_null_difference")}
    originals["previous_force_witness"] = np.array(prior["local_witness"]["state"])
    results = {}
    for key, u in originals.items():
        force = A @ u
        a = J @ u
        contrib = a*np.array(data["local_columns"]["coefficients"])
        predicted = sum(contrib)
        amp = np.array(data["amplitude_force_from_six"]["coefficients"]) @ new @ u
        f84 = action["K84"] @ action["lift84x20"] @ np.r_[np.zeros(4),u]
        results[key] = dict(readouts=a.tolist(), terms=contrib.tolist(), gap=float(g @ u),
            subtracted_gap=float(g @ u-sum(contrib[3:])), reconstruction_error=float(abs(predicted-g @ u)),
            amplitude_force=float(hat @ force), amplitude_force_error=float(abs(amp-hat @ force)),
            bulk_Gauss_error=float(norm(f84[action["interior64"]])),
            state_norm=float(norm(u)), force_norm=float(norm(force)))
    data["examples"] = results
    data["subtracted_carrier_difference"] = float(abs(results["field_null_difference"]["subtracted_gap"]))
    return data


def gauge_jet_test(x, J):
    """Use projector derivatives instead of the homogeneous connection shortcut."""
    T = np.concatenate((-1j*pauli/(2*np.sqrt(2)), (-.5j*np.eye(2)/np.sqrt(10/3))[None]))
    angle = .47
    U = np.cos(angle/2)*np.eye(2)-1j*np.sin(angle/2)*pauli[1]
    # A local gauge first jet. The phase and noncommuting generators are both nonzero.
    L = np.einsum("ac,cij->aij", np.array([[.17,-.1,.29,.18],[-.35,.19,.11,.24],
                                               [-.3,.31,.05,-.49]]), T)
    def evaluate(xx, rotate):
        a, h = xx[:12].reshape(3,4), xx[12:16]
        u = (h[:2]+1j*h[2:])/norm(h)
        omega = np.einsum("ac,cij->aij",a,T)
        du = np.zeros_like(omega[:, :, 0])
        if rotate:
            u = U @ u
            du = L @ u
            omega = U @ omega @ U.conj().T - L
        P = np.outer(u,u.conj())
        dP = np.einsum("mi,j->mij",du,u.conj())+np.einsum("i,mj->mij",u,du.conj())
        DP = dP+omega @ P-P @ omega
        comm = DP[0] @ DP[1]-DP[1] @ DP[0]
        tau = (4j*np.trace(P @ comm)/np.sqrt(16/3)/xx[20]**2).real
        phase = -np.sqrt(5)*np.vdot(u,(du+omega @ u)[2]).imag
        return np.array([phase,tau])
    eps = 1e-4
    edges = []
    for rot in [False,True]:
        def derivative(u, step):
            return (evaluate(x+step*u,rot)-evaluate(x-step*u,rot))/(2*step)
        diffs = np.array([(4*derivative(u,eps/2)-derivative(u,eps))/3 for u in np.eye(22)]).T
        edges.append(norm(diffs-J[[3,5]]))
    return dict(local_rotation_error=float(norm(evaluate(x,True)-evaluate(x,False))),
                projector_formula_error=float(norm(evaluate(x,False)-read(x)[[3,5]])),
                original_and_rotated_jet_errors=[float(v) for v in edges])


def independent_test(x, r, g):
    """Literal matrix eigenvalue derivative with the spin labels followed by overlap."""
    def gap(xx):
        lam, U = eigh(matrices(xx)[0])
        overlaps = abs(r.conj().T @ U)**2
        idx = np.argmax(overlaps, axis=1)
        assert len(set(idx)) == 2 and np.min(np.max(overlaps,axis=1))>.999
        return lam[idx[1]]-lam[idx[0]]
    directions = {"central":ref["central_wall_response"], "aligned":ref["H_aligned_wall_response"],
                  "old_witness":np.array(prior["local_witness"]["state"])}
    q = neutral_directions(x[12:16])[0]
    directions["direct"] = np.r_[np.zeros(8), q*x[20]**2/2, np.zeros(4)]
    results = {}
    for name, v in directions.items():
        u = np.r_[v/max(1,norm(v)),np.zeros(6)]
        errors = []
        for h in (4e-5,2e-5):
            fd = (gap(x-2*h*u)-8*gap(x-h*u)+8*gap(x+h*u)-gap(x+2*h*u))/(12*h)
            errors.append(float(abs(fd-g @ u)))
        results[name] = errors
    return results


def sensitivity(x, r):
    """Independent kinematic identity for the local axial coefficient."""
    denominator = np.sqrt(16/3)
    c, _ = charge_basis(x[12:16])
    current = c @ c.conj().T @ alpha[2]
    v = np.diag(r.conj().T @ current @ r).real
    scale = x[20]/denominator
    proper = scale*(v[1]-v[0])/2
    # The local angle-independent probe satisfies curl A = 2 A/R.
    # A Pauli slope at zero momentum cannot be inferred from that one wavelength.
    return dict(direct_proper_from_current=float(proper), kinematic_upper_bound=float(scale),
                signed_angular_currents=v.tolist(), fraction_of_bound=float(proper/scale))


def frame_test(x, g, r):
    """Transform the raw charge section and action, then rebuild every derivative."""
    angle = 0.71
    O = np.cos(angle/2)*np.eye(2)-1j*np.sin(angle/2)*(pauli[0]+pauli[1])/np.sqrt(2)
    rot = np.eye(4)
    rot[:3, :3] = [[np.trace(sa @ O @ sb @ O.conj().T).real/2 for sb in pauli] for sa in pauli]
    T = np.eye(22)
    T[:12, :12] = np.kron(np.eye(3),rot)
    T[12:16, 12:16] = np.block([[O.real,-O.imag],[O.imag,O.real]])
    T[16:20, 16:20] = rot
    S = np.eye(6, dtype=complex)
    S[:4, :4] = np.kron(O,np.eye(2))
    f = T @ x
    H0 = matrices(x)[0]
    Hrot = matrices(f)[0]
    # Transport exact eigenvectors, avoiding a second nearly degenerate phase choice.
    V = matrices(f)[1]
    dr = np.einsum("ik,aij,jk->ka", (S @ r).conj(), V, S @ r).real
    return dict(body_error=float(norm(Hrot-S @ H0 @ S.conj().T)), readout_error=float(norm(read(f)-read(x))),
                jet_error=float(norm(jets(f) @ T-jets(x))), gap_error=float(norm((dr[1]-dr[0]) @ T-g)))



def probe_match(x):
    """Can a homogeneous variation realize the local magnetic first jet?"""
    from source_retained_magnetic import fields
    from source_action_magnetic_kernel import curvature, curvature_first
    def invariants(xx):
        a = xx[:12].reshape(3,4)
        h = xx[12:16]
        q,z = neutral_directions(h)
        # G_ij = Tr(D_i P D_j P)/(2 R^2) on the homogeneous section.
        # D_i P = (A_i x n).sigma/(2 sqrt(2)) in the archived gauge units.
        n = -q[:3]/np.sqrt(3/8)
        cross = np.cross(a[:,:3],n)
        gram = (cross @ cross.T)/(8*xx[20]**2)
        F = np.array([2*a[i]+bracket(a[j],a[k]) for i,j,k in ((0,1,2),(1,2,0),(2,0,1))])/xx[20]**2
        return np.r_[2*a @ q/xx[20]**2, a @ z, np.sqrt(h @ h), gram[np.triu_indices(3)],
                     np.sum(F[:2]*F[:2])]
    rows = np.array([invariants(x+1e-23j*d).imag/1e-23 for d in np.eye(22)[:16]]).T
    J, stress = rows[:-1], rows[-1]
    # Remove the nearly-zero G_33 gradient only to test the weaker necessary rows.
    J = J[:-1]
    target = np.zeros(len(J))
    target[2] = 1.
    proof = decompose(J,stress)
    coeff = np.array(proof["coefficients"])
    # Absolute residual criterion, not an energy-space assumption.
    affine = coeff @ target
    q = neutral_directions(x[12:16])[0]
    d = np.r_[np.zeros(8), q*x[20]**2/2,np.zeros(4)]
    raw = hist["hi_raw_fields"]
    # The quaternion source coordinate vanishes at x0=1. Determine the actual sign from the original
    # source implementation, not from a convention for the orientation.
    _, base, probes, *_ = fields(raw,np.array([[1.,0.,0.,0.]]))
    v = probes[2]
    A = v.value.reshape(5,4)
    F = curvature(base)[-1].reshape(3,4).real/x[20]**2
    b = curvature_first(base,v)[-1].reshape(3,4).real/x[20]**2
    B = float(b[2] @ q)
    normalized = b/B
    delta = float(2*np.sum(F[:2]*normalized[:2]))
    a,bg = x[:12].reshape(3,4), d[:12].reshape(3,4)
    corr = np.array([2*bg[i]+bracket(a[j],bg[k]).real+bracket(bg[j],a[k]).real
                     for i,j,k in ((0,1,2),(1,2,0),(2,0,1))])/x[20]**2
    mismatch = abs(affine-delta)
    G = invariants(x)[7:13].real
    determinant = G[0]*G[3]-G[1]**2
    err = norm(normalized-np.outer([0.,0.,1.],q))
    return dict(angular_probe_base_potential=float(norm(A)), normalized_B3_source_factor=B,
        supplied_axis_error=float(err), transverse_norm2_jet_n1=delta, transverse_norm2_jet_homogeneous=float(stress @ d),
        homogeneous_field_jet=corr.tolist(), actual_normalized_field_jet=normalized.tolist(),
        homogeneous_necessary_row_error=float(norm(J @ d-target)),
        direct_norm2_jet_error=float(abs(stress @ d-2*np.sum(F[:2]*corr[:2]))),
        identity=proof, target_difference=float(mismatch),
        transverse_gram_minor=float(determinant),
        scope="Floating finite sensitivity for the stated coframe invariants. No canonical error norm or actual exterior profile inferred.")



def angular_return(body, direct, W, E):
    """Solve the original constrained eigenvector jets and compare to the spectral return."""
    P = ops["angular_parity"]
    allH = ops["H_coordinate_time"]
    allV = ops["direct_magnetic_insertions_per_e"]
    eye = np.eye(len(body))
    parity = dict(involution=float(norm(P @ P-eye)), even_body=float(norm(P @ allH-allH @ P)),
                  odd_insertion=float(norm(P @ allV+allV @ P)), even_legs=float(norm(P @ W-W)),
                  self_adjoint=float(norm(P-P.conj().T)),
                  hermitian_insertions=float(norm(allV-allV.conj().swapaxes(-2,-1))))
    assert max(parity.values())<2e-10
    lam, U = eigh(body)
    J = ops["spin_generators"]
    spin = np.diag(W.conj().T @ J[2] @ W).real
    results = []
    for i in range(2):
        r = W[:,i]
        v = (direct @ r).T
        f = -(v-np.outer(r, r.conj() @ v))
        # Border out only this simple pole. Keep its spin partner.
        K = body-E[i]*eye
        L = np.block([[K,r[:,None]],[r[None,:].conj(),np.zeros((1,1))]])
        sol = solve(L,np.vstack([f,np.zeros((1,3))]))
        d = sol[:-1]
        j = np.argmax(abs(U.conj().T @ r))
        mask = np.arange(len(lam))!=j
        B = U[:,mask]
        alt = B @ ((B.conj().T @ v)/(E[i]-lam[mask])[:,None])
        # Second derivative for the literal affine perturbation only.
        born = 2*np.real(np.sum(v.conj()*d,axis=0))
        errors = dict(row=float(norm(K @ d-f)), orthogonality=float(norm(r.conj() @ d)),
                      other_spin=float(norm(W[:,1-i].conj() @ d)), odd_jet=float(norm(P @ d+d)),
                      spectral=float(norm(d-alt)), direct_slope=float(norm(r.conj() @ v)))
        assert max(errors.values())<2e-10
        results.append(dict(leg=i, residuals=errors,
            source_norms=norm(v,axis=0).tolist(), angular_leg_jet_norms=norm(d,axis=0).tolist(),
            affine_second_order_energy_derivatives=born.tolist()))
    return dict(parity=parity, angular_z_spin_expectations=spin.tolist(), angular_response=results,
        scope="Three stored direct insertions per e, no induced source or second-order contact. Even eigenbranches for this affine family only.")



def transverse_test(x, g, R_pair, direct):
    """Local first-jet restriction has a visible kernel even on coexact test forms."""
    from source_retained_magnetic import FRAME, fields, rule8, rule24
    raw = hist["hi_raw_fields"]
    q = neutral_directions(x[12:16])[0]
    R = x[20]
    p0 = np.eye(4)[0]
    u, v, _ = FRAME @ p0
    # Infinitesimal rotation fixing the observation point. Both Kx and x0*Kx
    # are tangent and divergence-free in the round metric, with the same jet.
    K = (np.outer(v,u)-np.outer(u,v))/2
    assert norm(K+K.T)+norm(K @ p0)<1e-15
    def evaluate(points, odd):
        E = np.einsum("aij,pj->pai",FRAME,points)
        V = points @ K.T
        a = np.einsum("pai,pi->pa",E,V)
        da = np.einsum("aij,pkj,pi->pka",FRAME,E,V)+np.einsum("pai,pki->pka",E,E @ K.T)
        if odd:
            da = points[:,0,None,None]*da+E[:,:,0,None]*a[:,None,:]
            a = points[:,0,None]*a
        return R**2*a,R**2*da
    _,_,probes,*_ = fields(raw,p0[None])
    expected = probes[2].angular.reshape(3,5,4)[:,2:].real/np.sqrt(16/3)
    samples = []
    for odd in [False,True]:
        mean = R**2*np.einsum("aij,ij->a",FRAME,K)/4 if not odd else np.zeros(3)
        a, da = evaluate(p0[None],odd)
        errors = [float(norm(a)),float(norm(da[0,:,:,None]*q-expected))]
        for rule in [rule8,rule24]:
            points, weights = rule()
            a,da = evaluate(points,odd)
            errors.extend([float(norm(weights @ a-mean)),float(norm(np.trace(da,axis1=1,axis2=2)))])
        assert max(errors)<2e-12
        slope = g[:12] @ np.outer(mean,q).ravel()
        samples.append(dict(odd=odd, mean_over_R2=(mean/R**2).tolist(), gap_slope=float(slope),
                            value_jet_mean_and_divergence_errors=errors))
    assert abs(samples[0]["gap_slope"]-samples[1]["gap_slope"])>.2
    # The direct n1 multiplication norm also follows from the Haar second
    # moment of the stored field and the 6-state spatial action, independently.
    pts,weights = rule8()
    _,_,n1,*_ = fields(raw,pts)
    norms = []
    for psi in n1:
        V = x[21]/R*np.einsum("pk,kij->pij",psi.value.reshape(-1,20)[:,8:],Va)
        norms.append(np.sqrt(weights @ np.sum(abs(V @ R_pair)**2,axis=1)))
    error = norm(np.array(norms)-norm(direct @ np.vstack([R_pair,np.zeros((78,2))]),axis=1))
    assert error<2e-12
    return dict(cases=samples, supplied_direct_haar_norm_error=float(error),
                scope="Probe-space test on the round angular slice with fixed homogeneous legs. No coupled field or exterior solutions assigned.")


def main():
    x = chart(hist["hi_raw_fields"])
    body = ops["H_coordinate_time"][-1]
    E0, columns = eigh(body)
    ids = np.argmax(abs(pair.conj().T @ columns)**2, axis=1)
    W = columns[:, ids]
    E, r, g = pair_eval(x, pair[:6])
    cent = np.min(abs(E0[~np.isin(np.arange(84), ids), None]-E))
    J = jets(x)
    decomp = decompose(J, g)
    tests = restored_source_tests(x, g[:16], J[:6, :16])
    charge = neutral_check(x, E, r, g)
    frame = frame_test(x, g, r)
    samples = moving_test()
    curv = curvature_test(x)
    direct = ops["direct_magnetic_insertions_per_e"][-1]
    poles = dict(full_84_indices=ids.tolist(), exact_H84_pair_residual=float(norm(body @ W-W*E)),
        eigenpair_tail=float(norm(W[6:])), cluster_separation=float(cent),
        internal_splitting=float(abs(E[1]-E[0])), projected_direct_n1=float(norm(W.conj().T @ direct @ W)),
        n1_action_norm=float(norm(direct @ W)))
    soft = dict(unit_sphere_curl=2, intrinsic_curl_wavenumber=2/x[20], local_Yukawa_scale=y*norm(x[12:16]),
        curl_over_Yukawa_scale=2/(x[20]*y*norm(x[12:16])),
        scope="Geometric coframe curl and local mass coefficient only. Neither is an admitted physical momentum or pole mass.")
    local_gauge = gauge_jet_test(x, J)
    eigdiff = independent_test(x, r, g)
    check = sensitivity(x, r)
    probe = probe_match(x)
    sector = angular_return(body, direct, W, E)
    shape = transverse_test(x, g, r, direct)
    assert abs(2*shape["cases"][0]["gap_slope"]-check["direct_proper_from_current"]*x[21])<2e-10
    assert max(probe[k] for k in ("angular_probe_base_potential","supplied_axis_error",
               "homogeneous_necessary_row_error","direct_norm2_jet_error"))<2e-10
    assert abs(probe["normalized_B3_source_factor"]-np.sqrt(16/3))<2e-10
    assert probe["identity"]["residual_norm"]<2e-10 and probe["target_difference"]>1.
    assert probe["transverse_gram_minor"]>1e-5 and probe["identity"]["normalized_condition"]<5.
    assert poles["projected_direct_n1"]<2e-10 and poles["n1_action_norm"]>.1
    assert tests["local_columns"]["identity_error"]<2e-10
    assert max(local_gauge["original_and_rotated_jet_errors"])<2e-10
    assert local_gauge["projector_formula_error"]<2e-12 and local_gauge["local_rotation_error"]<2e-12
    assert max(max(v) for v in eigdiff.values())<2e-10
    assert abs(check["direct_proper_from_current"]-tests["local_columns"]["proper_B3"])<2e-12
    assert max(s["full_embedding_error"] for s in samples)<2e-12
    assert max(s["coordinate_residual"] for s in samples)<2e-10
    assert max(s["proper_residual"] for s in samples)<2e-10
    assert max(s["reconstructed_rate_error"] for s in samples)<2e-10
    assert max(frame.values())<2e-10
    assert poles["exact_H84_pair_residual"]<2e-10 and cent>.2 and poles["eigenpair_tail"]<2e-12
    assert charge["inverse_slope_gram_error"]<2e-12 and charge["all_22_schur_gap_derivative_error"]<2e-10
    assert charge["charge_generator_error"]<2e-12
    for leg in charge["legs"]:
        assert leg["min_neutral_distance"]>1e-5
        assert max(leg["schur_null_error"], leg["reconstruction_error"],
                   abs(leg["pole_residue_pairing"]-1))<2e-10
    assert charge["best_common_scalar_operator_error"]>2e-10
    assert curv["all_Higgs_null_unit_lower"]>.1 and curv["central_kernel_norm"]<1e-15
    assert tests["old_force_test"]["residual_norm"]>1e-8
    assert tests["new_force_test"]["residual_norm"]<2e-10
    assert tests["amplitude_force_from_six"]["residual_norm"]<2e-10
    assert tests["intrinsic_sheet_from_local"]["residual_norm"]<2e-10
    assert tests["local_columns"]["full16_remainder_norm"]<2e-10
    assert tests["reduced_field_phase_row_error"]<2e-12
    assert tests["subtracted_carrier_difference"]<2e-10
    assert abs(tests["examples"]["previous_force_witness"]["amplitude_force"]-1)<2e-10
    for result in tests["examples"].values():
        assert max(result[k] for k in ("amplitude_force_error","bulk_Gauss_error","reconstruction_error"))<2e-10
    out = dict(classification="FINITE_CONDITIONAL_INTRINSIC_READOUT", passed=True,
        original_guard="2e-10", charge_and_inverse_slope=charge, curvature=curv,
        local_gauge_jet=local_gauge, eigenvalue_FD_errors=eigdiff, kinematics=check,
        input_manifest_sha256=hashlib.sha256(manifest).hexdigest(), spin_poles=poles,
        source_comparison=probe, angular_return=sector,
        transverse_first_jet_kernel=shape,
        chart_labels=labels, fixed_chart=tests, moving_chart=decomp, saved_samples=samples, passive_frame=frame,
        source_scale=soft, physical_anomaly=None, physical_g_mu=None, physical_uncertainty=None,
        calibrated_terms_added=0, retarded_exterior_supplied=False,
        scope="Same 84-component finite trial and 22 variations of its closed local body. No physical translation limit, interacting pole, quantum vertex or source admission inferred.")
    for module in tuple(sys.modules.values()):
        loc = getattr(module, "__file__", None)
        if loc:
            path = Path(loc).resolve()
            assert path.is_relative_to(runtime) or path.is_relative_to(p) or path==Path(__file__).resolve()
    Path(args.output).write_bytes((json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
    print(json.dumps(dict(passed=True, coordinate_B3=tests["local_columns"]["direct_B3"],
        reduced=tests["new_force_test"]["residual_norm"], local_source_difference=probe["target_difference"],
        direct_proj=poles["projected_direct_n1"], transverse=[i["gap_slope"] for i in shape["cases"]],
        result_sha256=hashlib.sha256(Path(args.output).read_bytes()).hexdigest())))


if __name__ == "__main__":
    main()
