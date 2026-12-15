"""Independent Cartesian spin-frame and constraint tests for polar Cauchy data."""
import json
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.systems import bubble_geometry as bg, coupled


@pytest.fixture(scope="module")
def saved():
    folder = Path(__file__).resolve().parents[1]/"artifacts/systems"

    def read(key):
        return json.loads((folder/(key+".json")).read_bytes())

    with mp.workdps(42):
        p = coupled.parameters(read("slice_path"), read("baseline")["results"]["family"]["kernel"])
        yield p, read("surface_flow")


def sigma(theta, phi):
    """Cartesian Pauli contraction with the outward radial unit vector."""
    v = mp.sin(theta)*mp.exp(1j*phi)
    return mp.matrix([[mp.cos(theta), v.conjugate()], [v, -mp.cos(theta)]])


def cauchy(t, sign, q, a, chi, theta, radius, mass):
    """Use all three covariant derivatives in a parallel radial frame.

    Volume-normalized local bilinears. The Schrödinger derivative is computed
    from the off-diagonal Dirac action on each spinor at the initial instant.
    """
    phi = mp.mpf(".453")
    u, c, sn = mp.sin(chi), mp.cos(chi), mp.sin(theta)
    xi = mp.matrix([1, 0] if sign == 1 else [0, 1])
    sr, st = sigma(theta, phi), sigma(theta+mp.pi/2, phi)
    sp = sigma(mp.pi/2, phi+mp.pi/2)
    frame = sr, st, sp
    metric = radius, radius*u, radius*u*sn
    # In the Euclidean limit this connection vanishes in the Cartesian frame.
    gamma = (mp.zeros(2), 1j*(1-c)*sp/2, -1j*sn*(1-c)*st/2)
    potential = (0, 0, a*sn**2)
    rows = []
    for leg in (1, -1):
        def spinor(x, y, z):
            h = leg*mp.cos(x)
            amp = mp.sqrt((1+h)*(1+t*(h-mp.mpf(".25"))))
            return amp*(xi if leg == 1 else 1j*sigma(y, z)*xi)

        psi = spinor(chi, theta, phi)
        momenta = []
        for j in range(3):
            def component(coord, k):
                args = [chi, theta, phi]
                args[j] = coord
                return spinor(*args)[k]

            point = (chi, theta, phi)[j]
            grad = mp.matrix([mp.diff(lambda v: component(v, h), point) for h in range(2)])
            momenta.append(-1j*(grad+gamma[j]*psi)-q*potential[j]*psi)
        other = sum((frame[j]*momenta[j]/metric[j] for j in range(3)), mp.zeros(2, 1))
        # The occupied leg has H psi = +/- mass psi on itself and 'other'
        # on the opposite leg. Every spatial alpha is off diagonal.
        rho = mp.re((psi.H*psi)[0])
        stress = mp.re((psi.H*(momenta[2]+metric[2]*sp*other))[0])/2
        dcurrent = 2*q*mp.re((psi.H*sr*(-1j*other))[0])/radius
        rows.append((rho, leg*mass*rho, stress, dcurrent))
    return tuple(v-w for v, w in zip(*rows, strict=True))


@pytest.mark.parametrize("t", ["-1.1", "0", ".7"])
def test_three_derivative_angular_momentum_and_electric_term(saved, t):
    p, _ = saved
    t = mp.mpf(t)
    q, radius, a = mp.mpf("-1.3"), p.radius*2, mp.mpf(".39")
    for chi, theta in ((mp.mpf(".27"), mp.mpf("1.2")), (mp.mpf("2.2"), mp.mpf(".69"))):
        u, c, sn = mp.sin(chi), mp.cos(chi), mp.sin(theta)
        row = bg.shape(t, c)
        for sign in (1, -1):
            density, energy, stress, _ = cauchy(t, sign, q, a, chi, theta, radius, p.masses[2])
            assert mp.almosteq(density, 2*row["half_difference"])
            assert mp.almosteq(energy, 2*p.masses[2]*row["mean"])
            canonical = stress+q*a*sn**2*density
            assert abs(canonical-sign*sn**2*u**2*row["canonical_swirl"]) < mp.mpf("1e-37")
            _, dJ = [mp.diff(lambda x: bg.enclosed(t, mp.cos(x), q, sign)[i], chi) for i in (0, 1)]
            assert abs(4*u**2*canonical/(3*mp.pi*sn**2)-dJ) < mp.mpf("1e-37")


@pytest.mark.parametrize("t,sign,speed", [("-.8", 1, ".5"), (".59", -1, "-.31"), ("0", 1, "0")])
def test_acceleration_from_dirac_current_and_moving_flux(saved, t, sign, speed):
    p, _ = saved
    t, speed, q = mp.mpf(t), mp.mpf(speed), mp.mpf(-1)
    r = 2*p.radius
    chi = mp.pi/2
    points, weights = mp.gauss_quadrature(4, "legendre")
    Q = bg.enclosed(t, 0, q, sign)[0]
    for a in (mp.mpf("-.47"), bg.demand(t, speed)/(q*sign)):
        # Integrate the angle-dependent current, which is not constant when a != 0.
        flux_rate = sum(w*cauchy(t, sign, q, a, chi, mp.acos(v), r, p.masses[2])[3]
                        for v, w in zip(points, weights, strict=True))/mp.pi
        # The moving-cut term depends on the equatorial charge gradient.
        # Its acceleration is arbitrary because the net density at the cut vanishes.
        def sweep(time):
            angle = chi+speed*time/r+7*time**2
            return bg.enclosed(t, mp.cos(angle), q, sign)[0]
        charge_acceleration = -flux_rate+mp.diff(sweep, 0, 2)
        assert abs(-r**2*charge_acceleration/Q-bg.loss(t, q*sign*a, speed)) < mp.mpf("1e-35")
    assert abs(charge_acceleration) < mp.mpf("1e-35")


def test_norms_and_enclosed_sources(saved):
    p, prior = saved
    info = bg.audit(p, prior)
    assert not info["self_consistent_Einstein_Dirac_solution"]
    for row in info["controls"]:
        t = mp.mpf(row["t"])
        for name in ("north", "south"):
            val = mp.quad(lambda x: mp.sin(x)**2*bg.shape(t, mp.cos(x))[name], [0, mp.pi])
            assert mp.almosteq(2*val/mp.pi, 1)
        assert bg.enclosed(t, -1) == bg.enclosed(t, 1) == (0, 0)
        assert mp.mpf(row["initial_loss_with_test_field"]) > 0
        assert mp.mpf(row["initial_loss_with_moving_cut_speed_half"]) > mp.mpf(row["initial_loss_with_test_field"])
    for bad in (-2, 1):
        with pytest.raises(ValueError):
            bg.shape(bad, 0)
    with pytest.raises(ValueError):
        bg.demand(0, 1)


def test_displacement_from_spatial_scalar_curvature(saved):
    p, _ = saved
    t, q = mp.mpf(".51"), mp.mpf(-1)
    Z, r = sum(p.kinetic), p.radius
    row = bg.displacement(t, q, p)
    def field(x):
        return bg.enclosed(t, mp.cos(x), q)[0]/(4*mp.pi*Z*r**2*mp.sin(x)**2)
    def energy(x):
        return Z*field(x)**2/2
    volume = 2*mp.pi**2*r**3
    integrated = mp.quad(lambda x: 4*mp.pi*r**3*mp.sin(x)**2*energy(x), [0, mp.pi])
    assert mp.almosteq(integrated, row["electrostatic_energy"])
    def perturb(x):
        return row["conformal_quadrupole"]*(mp.cos(x)**2-mp.mpf(".25"))
    # The exact warped-sphere curvature in proper radial distance l is
    # -4 s''/s + 2(1-s'^2)/s². Differentiate the two spatial lengths together.
    for x in (mp.mpf(".6"), mp.pi/2, mp.mpf("2.3")):
        def curvature(eps):
            def radial(y):
                return r*mp.exp(eps*perturb(y))
            def area_radius(y):
                return radial(y)*mp.sin(y)
            def slope(y):
                return mp.diff(area_radius, y)/radial(y)
            second = mp.diff(slope, x)/radial(x)
            return -4*second/area_radius(x)+2*(1-slope(x)**2)/area_radius(x)**2
        matter = 2*p.masses[2]*(bg.shape(t, mp.cos(x))["mean"]-1)/volume
        source = matter+energy(x)-integrated/volume
        assert abs(mp.diff(curvature, 0)-2*p.kappa*source) < mp.mpf("1e-37")
    meridian = mp.quad(perturb, [0, mp.pi])/mp.pi
    assert mp.almosteq(meridian-perturb(mp.pi/2), row["shape_ratio_change"])
