"""Read the angular frame, rotation parity and depth domains of the renewed pattern."""
import numpy as np
from scipy.spatial.transform import Rotation

from . import depth_domain as dd, mixed_induction as mi
from . import renewal_profile as pr, return_contact as rc
from .gap_metric import require


def angular_fields(sol, pose):
    """Common B,E in scaled normal components, positive curl convention."""
    pat = sol.contact
    c = pat.caps
    h = pat.samples()[0]
    _, y, v, *_ = rc.unpack(pose)
    b = 2*h*(c.basis.T@y)/(pat.ratio*np.cos(c.x)[:, None])
    e = -h*(c.basis.T@v)
    return b, e


def frame(sol, pose):
    """Directed columns in a single invariant triad at fixed material and metric."""
    b, e = angular_fields(sol, pose)
    weight = sol.dx*sol.material.P
    return np.column_stack((weight@b, weight@e))


def rotation_frame(pair):
    """Orthonormal frame on the rank-two set, with right-handed third axis."""
    u, v = pair.T
    a = u/np.linalg.norm(u)
    c = np.cross(a, v)
    require(np.linalg.norm(c) > 0, "degenerate angular frame")
    c /= np.linalg.norm(c)
    return np.column_stack((a, np.cross(c, a), c))


def spinor(theta):
    return np.cos(theta/2)*np.eye(4)-1j*np.sin(theta/2)*mi.S[2]


def frame_loop(sol):
    """Active turns of the reference in the fixed external triad."""
    pat = sol.contact
    q, y, v, z, w, sigma, ds = rc.unpack(pat.pose)
    pair = frame(sol, pat.pose)
    basis = rotation_frame(pair)
    # Identify the continuous lift by positive overlap on each short arc.
    last = np.array([0., 0., 0., 1.])
    signs = []
    for k in range(1, 65):
        theta = np.pi*k/16
        turn = spinor(theta)
        rot = Rotation.from_rotvec([0., 0., theta]).as_matrix()
        state = rc.pack(turn@q@turn.conj().T, *(a@rot.T for a in (y, v, z, w)), sigma, ds)
        new = rotation_frame(frame(sol, state))
        lift = Rotation.from_matrix(new@basis.T).as_quat()
        if last@lift < 0:
            lift = -lift
        require(last@lift > .99, "resolved lifted turn")
        last = lift
        if k in (32, 64):
            require(np.linalg.norm(state-pat.pose) < 1.e-10, "return of measured pattern")
            signs.append(int(np.rint(last[-1])))
    require(signs == [-1, 1], "frame rotation endpoints")
    singular = np.linalg.svd(pair, compute_uv=False)
    coeff = np.sum((sol.dx*sol.material.P)**2/pat.caps.weight)
    return dict(singular_values=singular.round(10).tolist(),
                mean_square_coefficient=round(coeff, 10),
                rank_loss_energy_lower_bound=round(singular[-1]**2/(2*coeff), 10),
                frame_lift_2pi_4pi=signs, measured_pattern_2pi_4pi=[1, 1])


def occupation(sol):
    """The particle-hole transition transforms in the tensor product with the dual."""
    q, y, v, z, w, *_ = rc.unpack(sol.contact.pose)
    values, u = np.linalg.eigh(q)
    require(np.max(abs(values-[-1, 0, 0, 1])) < 1.e-10, "signed preparation")
    excited, removed = u[:, -1], u[:, 0]
    transition = np.outer(excited, removed.conj())
    # C2 = 0 or 2 on operator space for two spin halves.
    action = (mi.S@transition-transition@mi.S)/2
    triplet = np.linalg.norm(action)**2/2
    one = np.vdot(excited, mi.S[2]@excited).real/2
    hole = -np.vdot(removed, mi.S[2]@removed).real/2
    wave = np.cross(y, v).sum(axis=0)+np.cross(z, w).sum(axis=0)
    require(abs(one+hole+wave[2]) < 1.e-10 and abs(1-triplet) < .002,
            "relative angular accounting")
    for m in (1, 2):
        op = spinor(m*2*np.pi)
        require(np.linalg.norm(op@excited-(-1)**m*excited) < 1.e-12 and
                np.linalg.norm(op@transition@op.conj().T-transition) < 1.e-12, "central signs")
    return dict(added_leg_z=round(one, 10), hole_including_removal_sign_z=round(hole, 10),
                wave_z=round(wave[2], 10), relative_z=round(one+hole, 10),
                single_leg_casimir=.75, single_2pi_4pi=[-1, 1], transition_2pi_4pi=[1, 1],
                transition_triplet_fraction=round(triplet, 10),
                transition_singlet_fraction=round(1-triplet, 10),
                leg_charges=[-1, 1], net_charge=0)


def branches(n, power):
    """Apply the changed carrier to the earlier separated Dirac endpoint tests."""
    rows = []
    for entry in dd.channels(n):
        lam = entry["eigenvalue"]
        twice_f = n+int(np.sign(lam))
        bare = abs(lam)-power
        rows.append(dict(n=n, eigenvalue=lam, active_f=twice_f/2, spectator=n/2,
                         bare_power=round(float(bare), 10), bare_l2=bool(bare > -.5),
                         bare_h1_zero_trace=bool(bare > .5),
                         active_2pi=(-1)**twice_f, point_fixing_2pi=(-1)**(n+twice_f),
                         point_fixing_spins=[i/2 for i in range(1, n+twice_f+1, 2)],
                         half_fraction_uniform_spectator=round(2/((n+1)*(twice_f+1)), 10)))
    return rows


def audit(renewal, sol):
    previous = renewal["results"]["profile"]
    require(abs(sol.contact.omega-previous["refined"]["omega"]) < 1.e-7
            and abs(previous["exponents"]["carrier"]-pr.A) < 1.e-9, "renewal branch")
    frame_data, matter = frame_loop(sol), occupation(sol)
    table = [branches(n, pr.A) for n in range(5)]
    complete = [n for n, block in enumerate(table) if all(row["bare_h1_zero_trace"] for row in block)]
    require(complete == [3, 4] and table[2][1]["bare_l2"], "shifted endpoint")
    required = (3*pr.A-1)/2
    require(2.5 < required < 3.5, "no matching regular separated power")
    return dict(status="conditional projected frame and supplied charged representation",
                assumptions=["same invariant coframe and normal canonical fields as the renewal projection",
                             "ordered electric and magnetic readings in one external frame",
                             "spherical limiting angular operator for separated endpoint comparison",
                             "uniform spectator dilution only for the reported half fractions"],
                frame=frame_data, occupation=matter,
                depth=dict(carrier_power=previous["exponents"]["carrier"],
                           first_complete_block=min(complete), first_complete_half_active_block=4,
                           n2_complete_requires_power_below=2,
                           required_same_mode_amplitude_power=round(required, 10),
                           same_regular_separated_density=False, channels=[r for block in table for r in block]),
                odd_frame_character_selected=False, physical_electron_spin_derived=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
