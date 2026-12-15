"""Direct initial Dirac currents of a pair of mixed four-component spinors."""
import mpmath as mp
import pytest

from bhsm.systems import bubble_joint as joint


def _pauli(theta, phi):
    c, u = mp.cos(theta), mp.sin(theta)*mp.exp(1j*phi)
    return mp.matrix([[c, mp.conj(u)], [u, -c]])


def _lift(s, off_diagonal):
    op = mp.zeros(4)
    for j in (0, 2):
        k = 2-j if off_diagonal else j
        op[j:j+2, k:k+2] = s
    return op


def _direct(t, sign, q, a, chi, theta, radius, mass, phi_scalar, angle, phase):
    """Differentiate the Cauchy spinors before projecting onto radial currents."""
    phi = mp.mpf(".379")
    u, c, sn = mp.sin(chi), mp.cos(chi), mp.sin(theta)
    xi = mp.matrix([1, 0] if sign == 1 else [0, 1])
    axes = (_pauli(theta, phi), _pauli(theta+mp.pi/2, phi), _pauli(mp.pi/2, phi+mp.pi/2))
    alpha = [_lift(axis, True) for axis in axes]
    lapse_frame = (radius, radius*u, radius*u*sn)
    connection = (mp.zeros(4), 1j*(1-c)*_lift(axes[2], False)/2,
                  -1j*(1-c)*sn*_lift(axes[1], False)/2)
    pot = (0, 0, a*sn**2)
    # Give the two normalized spinors opposite occupation signs. Their
    # difference represents (sin 2angle cos phase, sin 2angle sin phase, cos 2angle).
    f, g = mp.cos(angle), mp.sin(angle)*mp.exp(1j*phase)
    cur = mp.zeros(3, 1)
    rho = dr = energy = mp.mpf(0)
    for weight, n, s in ((1, f, g), (-1, -mp.conj(g), f)):
        def spinor(x, y, z):
            v = mp.cos(x)
            upper = n*mp.sqrt((1+v)*(1+t*(v-mp.mpf(".25"))))*xi
            lower = 1j*s*mp.sqrt((1-v)*(1-t*(v+mp.mpf(".25"))))*_pauli(y, z)*xi
            return mp.matrix([*upper, *lower])

        point = (chi, theta, phi)
        psi = spinor(*point)
        hpsi = mass*mp.diag([1, 1, -1, -1])*psi+q*phi_scalar*psi
        for j in range(3):
            def component(x, k):
                args = list(point)
                args[j] = x
                return spinor(*args)[k]
            diff = mp.matrix([mp.diff(lambda v: component(v, k), point[j]) for k in range(4)])
            momentum = -1j*(diff+connection[j]*psi)-q*pot[j]*psi
            hpsi += alpha[j]*momentum/lapse_frame[j]
            cur[j] += weight*q*mp.re((psi.H*alpha[j]*psi)[0])
        rho += weight*q*mp.re((psi.H*psi)[0])
        dr += weight*q*2*mp.re((psi.H*alpha[0]*(-1j*hpsi))[0])
        energy += weight*mp.re((psi.H*hpsi)[0])
    return rho, cur, dr, energy


@pytest.mark.parametrize("t,sign,angle", [("-.91", 1, ".42"), (".64", -1, "1.04"), ("0", 1, "0")])
def test_instantaneous_equation_from_rotated_spinors(t, sign, angle):
    with mp.workdps(38):
        t, angle = mp.mpf(t), mp.mpf(angle)
        x, h = mp.sin(2*angle), mp.cos(2*angle)
        R, m, q = map(mp.mpf, ("1.319", ".853", "-1.24"))
        for chi, theta, a in ((".43", "1.25", ".78"), ("1.8", ".79", "-.24"), ("2.12", "2.57", "0")):
            chi, theta, a = map(mp.mpf, (chi, theta, a))
            c, u = mp.cos(chi), mp.sin(chi)
            ell = mp.sqrt((1-t/4)**2-(t*c)**2)
            expected = joint.radial_rate(t, c, x, h, m*R, q*sign*a, mp.sin(theta)**2)
            for phi_scalar in (0, 7):
                density, cur, derivative, _ = _direct(t, sign, q, a, chi, theta, R, m, phi_scalar, angle, 0)
                assert abs(density-2*q*h*(1+3*t/4)*c) < mp.mpf("1e-33")
                assert abs(cur[0])+abs(cur[1]) < mp.mpf("1e-33")
                assert abs(cur[2]-2*q*sign*x*u*ell*mp.sin(theta)) < mp.mpf("1e-33")
                assert abs(R*derivative/(2*q)-expected) < mp.mpf("1e-33")


def test_initial_phase_chooses_throughflow_or_tangent_current():
    with mp.workdps(38):
        t, angle, chi, theta = map(mp.mpf, (".35", ".42", "1.27", ".62"))
        u, c = mp.sin(chi), mp.cos(chi)
        ell = mp.sqrt((1-t/4)**2-(t*c)**2)
        for phase in (mp.pi/2, -mp.pi/2, mp.mpf(".81")):
            x = mp.sin(2*angle)*mp.cos(phase)
            y = mp.sin(2*angle)*mp.sin(phase)
            _, cur, _, energy = _direct(t, 1, -1, 0, chi, theta, 2, 1, 0, angle, phase)
            assert abs(cur[0]-2*u*ell*y) < mp.mpf("1e-33")
            assert abs(cur[2]+2*u*ell*x*mp.sin(theta)) < mp.mpf("1e-33")
            data = joint.joint(t, c, x, y, mp.cos(2*angle))
            # Dividing the sphere area and equatorial circumference by
            # the volume 2π²R³ leaves the following dimensionless factors.
            assert abs(data["R_flux"]-2*u*u*cur[0]/mp.pi) < mp.mpf("1e-33")
            assert abs(data["R2_loop"]-u*cur[2]/(mp.pi*mp.sin(theta))) < mp.mpf("1e-33")
            assert abs(2*energy-2*data["mass_coefficient"]-data["kinetic"]) < mp.mpf("1e-33")


def test_angular_residual_survives_mass_and_scalar_potential_changes():
    with mp.workdps(38):
        t, chi, angle, a = map(mp.mpf, (".45", "1.1", ".26", ".715"))
        u, c, h = mp.sin(chi), mp.cos(chi), mp.cos(2*angle)
        for mass, phi_scalar in ((1, 11), (5, -2)):
            def rate(theta):
                return _direct(t, 1, -1, a, chi, theta, 2, mass, phi_scalar, angle, 0)[2]
            # With R=2 and q=-1 the normalized rate is -d j_rhat/dt.
            difference = rate(mp.pi/4)-rate(mp.pi/2)
            expected = a*h*(1+t*(c*c-mp.mpf(".25")))/u
            assert abs(difference-expected) < mp.mpf("1e-33")
            assert abs(difference) > mp.mpf(".1")
