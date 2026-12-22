"""Check the collective cap solution without combining precomputed single-family modes."""
from pathlib import Path
import json

import mpmath as mp
import pytest

from bhsm.systems import coupled, electron_stability, family_caps, joint_caps


@pytest.fixture(scope="module")
def common():
    folder = Path(__file__).resolve().parents[1]/"artifacts/systems"
    e, b, c = (json.loads((folder/(s+".json")).read_bytes()) for s in ("electron", "bubble", "coupled"))
    single = family_caps.audit(e, b, c)
    joint = joint_caps.audit(e, c, single)
    with mp.workdps(55):
        local = c["results"]["local"]
        r = mp.mpf(local["branches"]["empty"]["initial"]["A"])
        v = mp.mpf(local["v0"])
        masses = tuple(v*mp.mpf(i["kernel_Y_12_significant_digits"])/mp.sqrt(2)
                       for i in e["results"]["families"]["slots"])
        ref = e["results"]["electron"]
        chi = mp.mpf(ref["radial_comparison"][-1]["gain"])
        p = coupled.Parameters(r, 0, v, masses, (6, 10), 8)
        state = joint_caps.equilibrium(r, v, masses, chi)
        yield joint, state, p, r*mp.mpf(ref["zeta"]), chi


def cartesian(a, x, z):
    return (a, 0, 0, -sum(z)/a, *(t for pair in zip(x, z) for t in (pair[0], 0, pair[1])))


def test_simultaneous_balance_and_energy(common):
    joint, state, p, R, chi = common
    a, B, energies, x, z, w, b = state
    r = p.radius
    item = coupled.matter(r, r, w, b, cartesian(a, x, z), p)
    omega = -sum(z)/(item["V"]*p.v0**2*a*a)
    tangent = (0, a, sum(z)/a, 0, *(t for val in x for t in (0, val, 0)))
    assert max(abs(i-omega*j) for i, j in zip(item["du"], tangent)) < mp.mpf("1e-34")
    assert abs(item["twice_total_T3"])+abs(item["axial_momentum"]) < mp.mpf("1e-40")
    field_energy = -mp.fdot(item["sources"], [w, b])/2
    static = joint["static"]
    assert abs(item["matter"]+field_energy-mp.mpf(static["total_energy"])) < mp.mpf("1e-12")
    assert abs(2*item["Pt"]+item["Pl"]-mp.mpf(static["pressure_trace"])) < mp.mpf("1e-12")
    assert abs(item["electric_current"]-mp.mpf(static["electric_current"])) < mp.mpf("1e-12")
    assert float(static["required_other_moment"]) < -1.5
    assert .003 < float(static["current_minus_sum_of_separate_runs"]) < .004


def test_six_variable_hessian_and_dynamic_response(common):
    joint, state, p, R, chi = common
    a, B, energies, x, z, w, b = state
    r = p.radius

    def energy(t, u, e, a, w, b):
        zz = (t, u, e)
        xx = [mp.sqrt(1-s*s) for s in zz]
        return coupled.matter(r, r, w, b, cartesian(a, xx, zz), p)["matter"]

    def gradient(*args):
        return mp.matrix([mp.diff(energy, args, tuple(int(i == j) for j in range(6)))
                          for i in range(6)])

    hess = mp.jacobian(gradient, (*z, a, w, b))
    K, M, f = electron_stability.matrices(16)
    A = [2*m*a*s for m, s in zip(p.masses, x)]
    W = 2*mp.pi**2*r**3*p.v0**2
    for index, row in enumerate(joint["collective_modes"]):
        lam = mp.mpf(row["squared_frequency"])
        gain = mp.fdot(f, mp.lu_solve(K-lam*M, f))
        L = hess+mp.diag([*(lam/(value*R**2) for value in A), -lam*W/R**2,
                          8*mp.pi**2/gain, 40*mp.pi**2/(3*gain)])
        scale = mp.diag([*(R*mp.sqrt(v) for v in A), R/mp.sqrt(W), 1, 1])
        eig, vectors = mp.eigsy(scale*L*scale)
        k = min(range(6), key=lambda i: abs(eig[i]))
        assert abs(eig[k]) < mp.mpf("1e-12")
        weights = [vectors[j, k]**2 for j in (2, 1, 0)]
        assert weights[index] == max(weights)
        assert max(abs(val/sum(weights)-mp.mpf(ref))
                   for val, ref in zip(weights, row["matter_weights_e_mu_tau"])) < mp.mpf("2e-11")


def test_formal_zero_load_cancels_energy():
    # Signed occupations with zero current and zero scalar load span a line.
    # Even such a cancellation also removes the entire projected matter energy.
    with mp.workdps(45):
        masses = mp.matrix([3, 1, .1])
        B = mp.mpf(2)
        d = mp.matrix([mp.sqrt(B*B+4*m*m) for m in masses])
        z = mp.matrix([B/t for t in d])
        h = mp.matrix([4*m*m/t for m, t in zip(masses, d)])
        coeff = mp.matrix([z[(i+1)%3]*h[(i+2)%3]-z[(i+2)%3]*h[(i+1)%3] for i in range(3)])
        assert mp.norm(coeff) > 1
        assert max(abs(mp.fdot(coeff, v)) for v in [z, h, d]) < mp.mpf("1e-40")
