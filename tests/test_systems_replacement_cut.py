"""Observer motion, signed sweep and local consistency at the density zero."""
import numpy as np

from bhsm.systems import association_mode, replacement_cut as cut
from scripts import bhsm_moving_association as driver


def test_swept_strip_shapes_and_shift():
    # For y>c, an increasing c removes a strip. Compare the product with
    # direct azimuthal integration including a moving normal congruence.
    rate = .003-.999j
    eta, shift = .07-.15j, .02+.11j
    amplitudes = np.array([.7+.2j, -.6-.1j, .01-.04j])
    s = 1.07
    phase = np.exp(2j*np.pi*np.arange(127)/127)
    v = rate*eta+shift
    direct = -4*s**3*np.mean((phase*v).real*(amplitudes[:, None]*phase).real, axis=1)
    np.testing.assert_allclose(direct, cut._product(s, v, amplitudes), atol=2.e-15)
    # Relabel y by y + epsilon xi. The graph velocity increases and shift decreases.
    xi = .05+.17j
    moved = rate*(eta+xi)+(shift-rate*xi)
    np.testing.assert_allclose(cut._product(s, moved, amplitudes), direct, atol=2.e-15)

    def shell(t):
        e = phase*np.exp(rate*t)
        return -4*s**3*np.mean((e*eta).real*(amplitudes[:, None]*e).real, axis=1)

    dt = 1.e-4
    np.testing.assert_allclose((shell(dt)-shell(-dt))/(2*dt), 2*rate.real*shell(0), atol=5.e-13)


def test_optical_charged_maxwell_on_one_cut():
    run = association_mode.linear(driver.inputs(), 1, 20)
    result = cut.measure(run)
    assert max(result["checks"].values()) < 1.e-8
    assert 5.e-5 < result["optical_projection_gap"] < 2.e-4
    assert .043 < result["sweep"]["optical"] < .045
    assert -.045 < result["sweep"]["charged"] < -.043
    assert -1.2e-5 < result["sweep"]["maxwell"] < -1.e-5
    for k in ("sweep", "strip", "strip_rate", "sampled_rate", "coordinate_sweep"):
        d = result[k]
        assert abs(d["total"]-sum(d[j] for j in result["labels"][:3])) < 1.e-12
    for j in result["labels"]:
        assert abs(result["strip_rate"][j]-result["coordinate_sweep"][j]-result["sampled_rate"][j]) < 1.e-12
