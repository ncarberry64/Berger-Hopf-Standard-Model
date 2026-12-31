"""Positive and negative tests of the loop reading on the optical branch."""
from fractions import Fraction
from math import cosh, exp
from pathlib import Path

import numpy as np
import pytest
from scipy.special import eval_jacobi

from scripts import bhsm_loop_charge as check
from bhsm.systems import loop_charge as p


def test_operators_include_both_spin_and_mass_and_conjugate_i():
    assert p.phase_test()["conjugation_coefficients"] == 12
    t, m, s, a, c = p.matrices()
    assert np.array_equal(c@c.conj(), np.eye(4))
    for sign in (-1, 1):
        h = 1.5*t+.024*m+sign*.67*np.eye(4)
        h += sign*(.13*a[0].real-.34*a[2].real)
        other = 2*(1.5*t+.024*m)-h
        assert np.allclose(c@h.conj()@c.conj().T, -other)
    # Upper phases are (r,s), lower (r+1,s+1) in the rotating frame.
    for r, k in ((5, 0), (0, 5), (-6, -1), (-1, -6)):
        assert r+k+1 == (r+1)+(k+1)-1
        assert k+.5 == (k+1)-.5


def test_conjugate_pressure_and_current_at_same_point_for_complex_data():
    """Local jets, with no spatial reflection or preselected velocities."""
    rng = np.random.default_rng(83)
    def complex_data(shape):
        return rng.normal(size=shape)+1j*rng.normal(size=shape)
    w, gradients = complex_data((4, 2)), complex_data((4, 4, 2))
    _, m, spin, alpha, c = p.matrices()
    d = np.diag([1., -1.])
    def tensor(x, g, potential):
        kin = -1j*g[1:]+spin@x/2-potential[1:, None, None]*x
        time = 1j*g[0]-potential[0]*x
        def mean(b):
            return np.einsum("ia,...ia,aa->...", x.conj(), b, d).real
        momentum = mean(kin+alpha@time)/2
        stress = mean(alpha[:, None]@kin[None, :])
        return np.r_[mean(time), mean(m@x), momentum, (stress+stress.T).ravel()/2]
    field = np.array([.2, -.3, .04, .1])
    other, jets = c@w[:, ::-1].conj(), c@gradients[:, :, ::-1].conj()
    assert np.allclose(tensor(w, gradients, field), tensor(other, jets, -field))
    assert np.allclose(p.source(w, d), -p.source(other, d))
    assert np.allclose(p.source(w, np.eye(2)), p.source(other, np.eye(2)))
    assert not np.allclose(tensor(w, gradients, field),
                           tensor(w[:, ::-1], gradients[:, :, ::-1], -field))


def test_orientation_is_independent_of_basis_and_phase_origin():
    r = np.random.default_rng(23)
    u = np.linalg.qr(r.normal(size=(2, 2))+1j*r.normal(size=(2, 2)))[0]
    b = u.conj().T@np.diag([.5, 5.5])@u
    d = p.resolve(b, 5)
    assert np.allclose(d@d, np.eye(2))
    assert np.isclose(np.trace(b@d), -5)
    assert np.allclose(p.resolve(b+3.7*np.eye(2), 5), d)
    assert np.allclose(p.resolve(-b, -5), d)
    assert np.allclose(p.resolve(-b.conj(), 5), -d.conj())
    assert np.allclose(p.resolve(np.diag([5.5, .5]), -5), np.diag([1., -1.]))


@pytest.mark.parametrize("rotation,parent", [(np.eye(2), 0), (np.diag([.5, 5.5]), 4),
                                             (np.diag([.5, 5.5]), 6), ([[0, 1j], [0, 1]], 1)])
def test_no_forced_answer_when_angular_inventory_fails(rotation, parent):
    with pytest.raises(ValueError):
        p.resolve(rotation, parent)


def test_unsaturated_budget_has_distinct_coherent_solutions():
    b = np.diag([.5, 5.5])
    plus = .8*np.diag([1., -1.])
    off = .6*np.array([[0., 1.], [1., 0.]])
    for d in (plus+off, plus-off):
        assert np.allclose(d@d, np.eye(2))
        assert np.isclose(np.trace(d@b), -4)
    probe = np.array([1, 1])/np.sqrt(2)
    assert np.isclose(probe@(2*off)@probe, 1.2)


def test_unlabelled_free_currents_and_angular_mixtures():
    for n in range(1, 7):
        row = p.free_control(n)
        assert row["free_child_charge_in_e"] == 2.**(-n)-1
    # All first-plane harmonics have the same second-plane readout.
    phi = np.arange(64)*np.pi/32
    u = np.exp(5j*phi)*np.sqrt(.75)+.25j*np.sqrt(2)*(np.exp(1j*phi)-np.exp(9j*phi))
    basis = np.stack([u, np.ones_like(u)], axis=1)/8
    # The two columns have different second harmonics. Integrate them on the torus.
    torus = (basis[:, None, :]*np.exp(1j*phi[None, :, None]*[0, 5])/8).reshape(-1, 2)
    rotation = torus.conj().T@(torus*[.5, 5.5])
    assert np.allclose(p.resolve(rotation, 5), np.diag([1., -1.]))
    # A second-plane harmonic on just the child can instead close the gap.
    with pytest.raises(ValueError):
        p.resolve(np.diag([5.5, 5.5]), 5)


def test_a_mass_rotation_reverses_passage_but_leaves_charge_unchanged():
    _, m, _, _, _ = p.matrices()
    w = np.eye(4)[:, [0, 2]]@np.diag([2., 1.])
    d = np.diag([1., -1.])
    original = p.source(w, d)
    rotated = p.source(-1j*m@w, d)
    assert original[0] == rotated[0] == 3.
    assert original[3] == -rotated[3] == 5.


def test_jacobi_angular_bounds_and_free_weight():
    y = np.linspace(0., 1., 2049)
    for k in range(39):
        p0 = eval_jacobi(k, 0, 1, 2*y-1)
        assert max(abs(np.sqrt(y)*p0)) <= 1+1.e-12
        norm2 = (2*k+2)*(y*p0**2+(1-y)*p0[::-1]**2)
        assert max(norm2) <= 4*(k+1)+1.e-9
    assert max(6*(y**5+(1-y)**5)) == 6.


def test_exact_interval_comparison_and_domain():
    for order in (12, 16):
        for mix in (1/64, 1/32):
            r = p.cycle_bound(order, mix)
            assert r["contrast_lower"] > .902
            assert r["child_stream_hopf_lower"] > .932
    for args in ((16, .1), (24, 1/64)):
        with pytest.raises(ValueError):
            p.cycle_bound(*args)
    x = Fraction(44, 7)
    assert float(p._series_upper(x, 1)) >= exp(float(x))
    assert float(p._series_upper(x**2, 2)) >= cosh(float(x))


def test_record_is_reproducible_and_preserves_negative_results():
    record = check.audit()
    assert check.encode(record) == (check.ROOT/check.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    r = record["results"]
    assert r["fourfold_growth_retained"] > 0
    assert r["spread_half_magnitude"] < r["stationary_half_magnitude"]
    for row in r["reversal"]:
        assert row["original_half_in_e"] == -row["conjugate_half_in_e"] < -.96
    assert not record["physical_prediction"] and not record["formal_promotion"]
    assert not record["FULL_BHSM_COMPLETE"]


def test_modified_input_is_rejected(tmp_path):
    name = next(iter(check.INPUTS))
    path = Path(tmp_path)/name
    path.parent.mkdir(parents=True)
    path.write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed input"):
        check.audit(tmp_path)


@pytest.fixture(scope="module")
def neutral():
    from bhsm.systems.loop_launch import Overlap
    path = "artifacts/systems/electron.json"
    return Overlap({"results": check.load(check.ROOT, path)}, 12)


@pytest.mark.parametrize("phase", [1j, -1j, -1., -.6+.8j])
def test_launch_charge_flux_and_energy(phase, neutral):
    a, r = neutral.a, neutral
    state = r.initial(phase)
    x, y, wave, speed = r.unpack(state)
    assert not np.any(wave) and not np.any(speed)
    c = x+1j*y
    u, d = a.spin(c)
    f = np.sum(abs(a.u@u)**2+abs(a.d@d)**2, axis=1)
    assert np.allclose(f, 2772*(a.y*(1-a.y))**5)
    assert np.max(abs(f-f[::-1])) < 1.e-12
    assert abs(2*c.conj()@r.base@c-(1-12*phase.real)) < 1.e-10
    dx, dy, _, _ = r.unpack(r.rate(0, state))
    dc = dx+1j*dy
    change = 2*(dc.conj()@(c-2*r.mass@c)).real
    assert abs(change-2*2772/1024*phase.imag) < 1.e-10
    # At launch the field vanishes. Use the cut bilinear
    # directly. Differentiating the velocity only needs the initial first jet.
    from bhsm.systems.circulation_moving import basis
    def flux(vec):
        up, down = a.spin(vec)
        u = 2.**(-2.5)*basis(np.array([.5]), 5, 0, a.order+1)[0]@up
        d = 2.**(-3.5)*basis(np.array([.5]), 6, 1, a.order)[0]@down
        return 4*((u.conj()*d)@[1., -1.]).imag[0]
    assert abs((flux(c+dc)-flux(c-dc))/2-24*2772/1024*phase.real) < 1.e-9


def test_energy_target_is_limited_and_direction_is_not_selected():
    from bhsm.systems.loop_launch import energy_phase
    assert energy_phase(12, 1).conjugate() == energy_phase(12, -1)
    with pytest.raises(ValueError):
        energy_phase(14)


def test_charge_separates_at_zero_initial_current_without_capture(neutral):
    from bhsm.systems.loop_launch import history
    h = history(neutral, -1.)
    assert abs(h["contrast"][0]) < 1.e-12 and h["crossing"][0] == 0
    assert h["contrast"][256] > .989 and abs(h["contrast"][-1]) < .001
    assert np.max(abs(h["contrast"]-h["flux"])) < 1.e-10
    assert np.max(abs(h["derivative"]-h["crossing"])) < 1.e-8
    assert max(h["free_overlap"]) < .26
    assert np.ptp(h["energy"]) < 1.e-8
