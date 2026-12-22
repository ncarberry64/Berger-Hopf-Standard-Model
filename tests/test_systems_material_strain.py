"""Independent checks of unit conversions, peak digitization and scope."""
from math import inf

import pytest

from bhsm.systems import material_strain as strain


@pytest.mark.parametrize("name,pressure,field", [
    ("cooling", 6.4, -9.6), ("heating", 5.4, -9.7),
])
def test_specific_gibbs_residual_and_entropy_scale(name, pressure, field):
    r = strain.audit()["hydrostatic_and_field"][name]["apparent"]
    # One kbar and one tesla applied together. Each product is J/kg.
    dv, dm = r["specific_volume_m3_kg"], r["specific_moment_Am2_kg"]
    assert 1e8*dv-dm == pytest.approx(12.5*(pressure+field))
    assert dv*1e6*r["offset_MPa_per_T"] == pytest.approx(dm)
    for entropy in (11.5, 13.5):
        shifted = strain.apparent_jumps(pressure, field, entropy)
        assert shifted["specific_volume_m3_kg"]/dv == pytest.approx(entropy/12.5)
        assert shifted["specific_moment_Am2_kg"]/dm == pytest.approx(entropy/12.5)
        assert shifted["offset_MPa_per_T"] == pytest.approx(r["offset_MPa_per_T"])


@pytest.mark.parametrize("name,segments", [
    ("cooling", [(299.5811, 77.8005, 298.9247, 43.7675),
                 (280.8286, 79.7604, 278.4894, 15.2212),
                 (261.8712, 99.8807, 260.8862, 51.4756)]),
    ("heating", [(313.0408, 56.8321, 314.6410, 101.9052),
                 (293.1390, 28.9390, 294.1240, 65.6508),
                 (274.0991, 47.6862, 275.1659, 105.6289)]),
])
def test_fig2_intersections_and_three_t_interpolation(name, segments):
    # Transformed endpoints bracketing M=60 emu/g from Fig. 2 in the 2014 preprint.
    one, three, five = crossings = [
        x+(60-y)*(u-x)/(v-y) for x, y, u, v in segments]
    branch = strain.audit()["hydrostatic_and_field"][name]
    assert branch["field_crossing_60_emu_g_K_at_1_3_5_T"] == pytest.approx(crossings, abs=.0051)
    assert branch["magnetometry_K_per_T"] == pytest.approx((five-one)/4, abs=.0026)
    assert branch["three_T_measured_minus_endpoint_interpolation_K"] == pytest.approx(
        three-(one+five)/2, abs=.011)
    assert abs(branch["slope_minus_calorimetry_K_per_T"]) < .06
    lo, hi = branch["slope_range_45_60_75_emu_g_K_per_T"]
    assert lo <= branch["magnetometry_K_per_T"] <= hi


def test_pressure_transfer_and_uniaxial_load_are_separate():
    data = strain.audit()
    for name in ("cooling", "heating"):
        branch = data["hydrostatic_and_field"][name]
        assert 3*branch["pure_dilation_100_MPa_axial_shift_K"] == pytest.approx(branch["pressure_K_per_kbar"])
        assert branch["pure_dilation_100_MPa_axial_shift_K"] < 2.8
    uniaxial = data["uniaxial"]
    assert uniaxial["local_field_offset_for_100_MPa_T"] == pytest.approx(.3)
    assert uniaxial["shift_100_MPa_K_and_propagated_slope_spread"] == [3, 1]
    assert uniaxial["thermal_extrema_minus_calorimetric_shift_K"] == pytest.approx(.1)


def test_cubic_spacing_and_relaxation_clocks():
    data = strain.audit()
    nd = data["neutron"]
    assert (1+nd["equivalent_cubic_delta_a_over_a"])**3 == pytest.approx(1.008, abs=2e-9)
    assert strain.cubic_spacing(-.875) == pytest.approx(-.5)
    assert nd["time_difference_s_endpoint_sensitivity"] == [44-55, 56-45]
    for key in ("hysteretic_peaks_establish_equilibrium", "smooth_magnetoelastic_derivative_recovered",
                "causal_order_identified", "single_electron_scale_identified", "physical_prediction"):
        assert data[key] is False


def test_failure_outside_selected_phase_convention():
    for args in ((5.4, 9.7, 12.5), (0, -9.7, 12.5), (5.4, -9.7, -12.5), (inf, -9.7, 12.5)):
        with pytest.raises(ValueError):
            strain.apparent_jumps(*args)
    with pytest.raises(ValueError):
        strain.cubic_spacing(-1)
