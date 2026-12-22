"""Independent geometry, rotor and channel tests."""
from fractions import Fraction as Q
import json

import mpmath as mp
import pytest
import sympy as sp

from bhsm.systems import rotor_selection as rs


def test_spin_endpoint_by_conjugation_and_full_fiber_contraction():
    # A Spin(4) element (a,b) acts by w -> a w b^-1, w=z1+z2*j.
    for p in range(-5, 6):
        for q in range(-5, 6):
            if sp.gcd(p, q) != 1:
                continue
            row = rs.rotation(p, q)
            left, right = Q(p+q, 2), Q(q-p, 2)
            assert (left-right, left+right) == (p, q)
            assert (-1)**int(2*right) == row["spin_endpoint"] == (-1)**int(2*left)
            if row["free_action"]:
                assert row["spin_endpoint"] == 1
    with pytest.raises(ValueError):
        rs.rotation(2, -2)
    # A based homotopy with values in unit quaternions written as SU(2) matrices.
    theta, t = sp.symbols("theta t", real=True)
    a, b = sp.cos(t)*sp.exp(sp.I*theta), sp.sin(t)
    v = sp.Matrix([[a, b], [-b, sp.conjugate(a)]])
    h = v*v.subs(theta, 0).H
    assert (v.H*v-sp.eye(2)).applyfunc(sp.simplify) == sp.zeros(2)
    assert h.subs(t, 0) == sp.diag(sp.exp(sp.I*theta), sp.exp(-sp.I*theta))
    assert h.subs(t, sp.pi/2) == sp.eye(2)
    for endpoint in (0, 2*sp.pi):
        assert h.subs(theta, endpoint).applyfunc(sp.simplify) == sp.eye(2)


def test_connection_by_energy_variation_and_coherent_exit_projection():
    A, B, speed = sp.symbols("A B speed", positive=True)
    energy = A**2*(1+speed)**2+B**2*speed**2
    v = -A**2/(A**2+B**2)
    assert sp.simplify(energy.diff(speed).subs(speed, v)) == 0
    assert sp.simplify(energy.subs(speed, v)-A**2*B**2/(A**2+B**2)) == 0
    with mp.workdps(48):
        for d in map(mp.mpf, ["0", ".2", ".5", ".92"]):
            lam = rs.cap(d)["lambda"]
            # Gauge-weighted endpoint amplitudes, both polarizations.
            for phase in [0, mp.pi/2, mp.pi*mp.mpf(".8")]:
                preds = rs.split(d, phase)
                for s, pred in zip((1, -1), preds):
                    a = mp.exp(-mp.j*mp.pi*s*lam)
                    b = mp.exp(mp.j*(phase+mp.pi*s*lam))
                    assert abs(abs(a+b)**2/4-pred) < 100*mp.eps
                    assert abs(abs(a-b)**2/4+pred-1) < 100*mp.eps
            assert rs.split(d)[0] == rs.split(d)[1]
        assert all(abs(x-y) < 100*mp.eps for x, y in
                   zip(rs.split(".5", mp.pi/2), reversed(rs.split("-.5", mp.pi/2))))


def test_identity_cap_vs_integrated_normal_profile():
    with mp.workdps(44):
        norm = mp.quad(lambda a: (mp.cos(a)*mp.sin(a))**2, [0, mp.pi/4])
        for frac in (1, 2, 3, 4):
            chi = mp.pi*frac/16
            row = rs.cap(mp.cos(2*chi) if frac < 4 else 0)
            sigma = -mp.mpf(".5")+mp.quad(
                lambda a: (mp.cos(a)*mp.sin(a))**2, [0, chi])/(2*norm)
            assert abs(row["carrier"]+2*sigma) < 50*mp.eps
            assert mp.almosteq(row["relative_inertia_density"],
                               8*(mp.cos(chi)*mp.sin(chi))**3*(1-4*sigma**2))
            # The alternate covariant angular problem has a cusp at d=0.
            gap = min((j+row["lambda"])**2 for j in range(-5, 6))
            assert mp.almosteq(gap, row["covariant_angular_gap_squared"])
        with pytest.raises(ValueError):
            rs.cap(1)


def test_cyclic_phase_is_independent_of_endpoint_gauge():
    with mp.workdps(37):
        for j in range(5):
            state = rs.odd_state(Q(j, 4))
            p = mp.mpf(j)/4
            def v(a):
                g = mp.exp(mp.j*(a/3+mp.sin(a)))
                return (g*mp.sqrt(p)*mp.exp(mp.j*a/2),
                        g*mp.sqrt(1-p)*mp.exp(-mp.j*a/2))
            def inner(a, b):
                return sum(mp.conj(u)*w for u, w in zip(a, b))
            def connection(a):
                return mp.im(inner(v(a), (mp.diff(lambda t: v(t)[k], a) for k in (0, 1))))
            arg = mp.arg(inner(v(0), v(2*mp.pi)))-mp.quad(connection, [0, 2*mp.pi])
            phase = state["cyclic_phase_over_pi_mod_two"]
            assert abs(mp.exp(mp.j*arg)-mp.exp(mp.j*mp.pi*phase.numerator/phase.denominator)) < 1e-30
            assert state["energy_times_inertia"] == Q(1, 8)
            assert state["mean_J"]**2+state["variance"] == Q(1, 4)


def test_filter_envelope_and_reciprocal_single_channel():
    for a in range(12):
        for b in range(12):
            t, r = Q(a, 11), Q(b, 11)
            out = rs.filter_pair(t, r)
            assert out["through_moment"]+out["return_moment"] == 0
            if t+r:
                assert abs(out["conditional_through_J"]) <= out["abs_conditional_through_J_ceiling"]
            if 0 < t+r < 2 and (a in (0, 11) or b in (0, 11)):
                assert abs(out["conditional_through_J"]) == out["abs_conditional_through_J_ceiling"]
    # Opposite orientations paired by transpose. Independent input and output phases.
    for a in (0, 1, 2):
        unitary = sp.diag(sp.I, 1)*sp.Matrix([[a, 1], [-1, a]])*sp.diag(1, -sp.I)/sp.sqrt(1+a*a)
        assert unitary.H*unitary == sp.eye(2)
        ab = [Q(abs(s[1, 0])**2) for s in (unitary, unitary.T)]
        assert rs.filter_pair(*ab)["conditional_through_J"] == 0


def test_report_reproducibility_and_scope():
    with mp.workdps(20):
        a = rs.audit()
    with mp.workdps(70):
        b = rs.audit()
    assert json.dumps(a, allow_nan=False) == json.dumps(b)
    assert a["identity_cap"][0]["fundamental_half_trace"] == "-1.0"
    assert not any(a[key] for key in ("physical_spin_derived", "physical_transmission_selected",
                                      "full_bubble_stability_established", "physical_prediction"))
