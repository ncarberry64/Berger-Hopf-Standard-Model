"""Check the first variation in a rotating spin frame, before angular projection."""
import mpmath as mp
import pytest

from bhsm.systems import bubble_correction as bc


X = mp.matrix([[0, 1], [1, 0]])
Y = mp.matrix([[0, -1j], [1j, 0]])
Z = mp.diag([1, -1])
BETA = mp.diag([1, 1, -1, -1])


def alpha(sigma):
    a = mp.matrix(4)
    a[:2, 2:] = a[2:, :2] = sigma
    return a


def basis(chi, theta, phi, spin):
    # In the polar orthonormal frame (theta,phi,chi) the radial Pauli matrix is Z.
    # Rotate the fixed Cartesian spinor into that frame by exp(i θY/2) exp(i φZ/2).
    a, b = mp.cos(theta/2), mp.sin(theta/2)
    xi = mp.expj(spin*phi/2)*mp.matrix([a, -b] if spin == 1 else [b, a])
    c = mp.cos(chi)
    n = mp.sqrt(1+c)*xi
    s = mp.j*mp.sqrt(1-c)*Z*xi
    K = spin*mp.cos(theta)*Z-mp.eye(2)/3
    modes = mp.matrix(4, 6)
    modes[:2, 0], modes[2:, 1] = n, s
    modes[:2, 2], modes[2:, 3] = (c-mp.mpf(".25"))*n, (c+mp.mpf(".25"))*s
    modes[:2, 4], modes[2:, 5] = (1-c)*K*n, (1+c)*K*s
    return modes/(mp.sqrt(2)*mp.pi)


def dirac(chi, theta, phi, spin, mu):
    # The spin connection contributes cot(chi) and cot(theta)/2 in this frame.
    modes = basis(chi, theta, phi, spin)
    dchi = mp.diff(lambda t: basis(t, theta, phi, spin), chi)+mp.cot(chi)*modes
    dtheta = mp.diff(lambda t: basis(chi, t, phi, spin), theta)+mp.cot(theta)*modes/2
    dphi = mp.diff(lambda t: basis(chi, theta, t, spin), phi)
    angular = alpha(X)*dtheta+alpha(Y)*dphi/mp.sin(theta)
    return mu*BETA*modes-mp.j*(alpha(Z)*dchi+angular/mp.sin(chi))


@pytest.mark.parametrize("spin", [-1, 1])
def test_direct_covariant_derivative_and_first_order_invariance(spin):
    with mp.workdps(45):
        z = mp.mpf("1.3")
        for point, m in [((1, 2, 3), ".0004"), ((4, 3, 8), ".9"), ((6, 5, 2), "2.5")]:
            chi, theta, phi = [mp.pi*t/7 for t in point]
            mu = mp.mpf(m)
            sol = bc.solution(mu, z)
            modes = basis(chi, theta, phi, spin)
            D = dirac(chi, theta, phi, spin, mu)
            for i, k in enumerate((1.5, 2.5, -2.5)):
                cols = slice(2*i, 2*i+2)
                assert mp.norm(D[:, cols]-modes[:, cols]*(mu*Z+k*X)) < 500*mp.eps
            H = mu*Z+mp.mpf("1.5")*X
            r = sol["x"]*X+sol["h"]*Z
            dr = sol["dx"]*X+sol["dh"]*Z
            assert mp.norm(H/mp.hypot(mu, 1.5)-r) < 100*mp.eps
            v, g = sol["h"]/(3*mp.pi**2*z), sol["x"]/(4*mp.pi**2*z)
            V = v*mp.cos(chi)*mp.eye(4)-g*spin*mp.sin(chi)*mp.sin(theta)*alpha(Y)
            dH = v*Z/4-g*X/2
            assert mp.norm(r*dr+dr*r) < 100*mp.eps
            assert mp.norm(H*dr-dr*H+dH*r-r*dH) < 100*mp.eps
            T = mp.matrix(6, 2)
            T[2:4, :], T[4:, :] = sol["C"], sol["L"]
            # (D0+V)(B+dB)=(B+dB)(H+dH), through linear order.
            B = modes[:, :2]
            assert mp.norm(D*T+V*B-modes*T*H-B*dH) < 500*mp.eps


@pytest.mark.parametrize("spin", [-1, 1])
def test_pointwise_currents_and_loop(spin):
    with mp.workdps(40):
        for mass in ("0", ".0004", ".95", "4"):
            sol = bc.solution(mass, ".8")
            r = sol["x"]*X+sol["h"]*Z
            dr = sol["dx"]*X+sol["dh"]*Z
            assert sol["dloop"] < 0
            for i, j in [(2, 5), (6, 6), (9, 3)]:
                chi, theta = mp.pi*i/12, mp.pi*j/12
                modes = basis(chi, theta, mp.pi/7, spin)
                B = modes[:, :2]
                dB = modes[:, 2:4]*sol["C"]+modes[:, 4:]*sol["L"]
                cross = dB*r*B.H
                for density, loop, sep in [(B*r*B.H, "x", "h"),
                                           (B*dr*B.H+cross+cross.H, "dloop", "dsep")]:
                    def current(pauli):
                        op = alpha(pauli)*density
                        return sum(op[k, k] for k in range(4))
                    assert abs(current(Z)) < 100*mp.eps
                    assert abs(current(X)) < 100*mp.eps
                    expected = spin*sol[loop]*mp.sin(chi)*mp.sin(theta)
                    assert abs(mp.pi**2*current(Y)-expected) < 100*mp.eps
                    rho = sum(density[k, k] for k in range(4))
                    assert abs(mp.pi**2*rho-sol[sep]*mp.cos(chi)) < 100*mp.eps


def test_charge_from_integrated_signed_spinor_density():
    with mp.workdps(40):
        nodes, weights = mp.gauss_quadrature(20, "legendre")
        polar, angular = mp.gauss_quadrature(3, "legendre")
        for spin, mass in [(1, ".0004"), (-1, "1.7")]:
            sol = bc.solution(mp.mpf(mass), mp.mpf(".73"))
            r = sol["x"]*X+sol["h"]*Z
            dr = sol["dx"]*X+sol["dh"]*Z
            assert sol["dh"] > 0 and sol["dQ"] < 0
            overlap, norm = mp.matrix(2), mp.matrix(2)
            for side in (1, -1):
                density = mp.matrix(4)
                for t, w in zip(nodes, weights):
                    chi = mp.pi/2+side*(t-1)*mp.pi/4
                    for u, a in zip(polar, angular):
                        # All six columns carry a common azimuthal phase.
                        modes = basis(chi, mp.acos(u), mp.pi/3, spin)
                        B = modes[:, :2]
                        dB = modes[:, 2:4]*sol["C"]+modes[:, 4:]*sol["L"]
                        cross = dB*r*B.H
                        jac = 2*mp.pi*(mp.pi/4)*mp.sin(chi)**2
                        density += w*a*jac*(B*dr*B.H+cross+cross.H)
                        overlap += w*a*jac*(B.H*dB)
                        norm += w*a*jac*(dB.H*dB)
                dq = sum(density[i, i] for i in range(4))
                assert abs(dq-side*sol["dQ"]) < mp.mpf("1e-32")
            assert mp.norm(overlap) < mp.mpf("1e-32")
            assert mp.norm(norm-sol["squared_shape_norm"]*mp.eye(2)) < mp.mpf("1e-32")
