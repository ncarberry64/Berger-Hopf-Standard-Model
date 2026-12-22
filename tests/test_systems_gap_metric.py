"""Four-dimensional shift signs, Maxwell flux, electric virial and size control."""
import sympy as sp
import pytest

from bhsm.systems.gap_metric import sheet_moment, vertical_work


def test_shifted_maxwell_divergence_and_spin_source():
    # Independent F^{ij} construction with g_{0i}=-v_i and E=-grad Phi.
    x, y, z, t = sp.symbols("x y z t")
    coords = (x, y, z)
    D = -sp.Matrix([x*x*y*z+2*x*y**2+z**4]).jacobian(coords).T
    spin = sp.Matrix([0, 0, 1])
    v = spin.cross(D)
    B = sp.Matrix([x*y, y*z, -y*z-z**2/2])
    def div(a):
        return a.jacobian(coords).trace()
    def curl(a):
        return sp.Matrix([a[k].diff(coords[j])-a[j].diff(coords[k])
                          for j, k in [(1, 2), (2, 0), (0, 1)]])
    rho = div(D)
    assert div(v) == 0 and div(B) == 0
    # kappa/(2q)=1 in this identity.
    assert sum((v.diff(i, 2) for i in coords), sp.zeros(3, 1)) == -sp.Matrix([rho]).jacobian(
        coords).T.cross(spin)
    inv = sp.diag(-1, 1, 1, 1)
    inv[1:, 0] = -t*v
    inv[0, 1:] = -t*v.T
    inv[1:, 1:] -= t*t*v*v.T
    F = sp.zeros(4)
    F[1:, 0] = D
    F[0, 1:] = -D.T
    F[1:, 1:] = t*sp.Matrix([[0, B[2], -B[1]], [-B[2], 0, B[0]], [B[1], -B[0], 0]])
    upper = (inv*F*inv.T).diff(t).subs(t, 0)
    current = sp.Matrix([div(upper[i, 1:].T) for i in range(1, 4)])
    M = -v.cross(D)
    assert (current-curl(B)+curl(M)).expand() == sp.zeros(3, 1)
    assert div(curl(M)).expand() == 0
    assert div(rho*v).expand() != 0  # Free advection would be inconsistent here.
    assert (M[2]-D[0]**2-D[1]**2).expand() == 0


def test_localized_anisotropic_virial_and_advection():
    # Compact potential with zero first derivative at faces. No spherical symmetry.
    x, y, z = r = sp.symbols("x y z")
    potential = (1-x**2)**2*(1-y**2)**2*(1-z**2/4)**2
    def integral(p):
        total = 0
        for (a, b, c), weight in sp.Poly(p, *r).terms():
            if not (a % 2 or b % 2 or c % 2):
                total += weight*sp.Rational(16*2**c, (a+1)*(b+1)*(c+1))
        return total
    dx, dy, dz = [-potential.diff(i) for i in r]
    rho = dx.diff(x)+dy.diff(y)+dz.diff(z)
    transverse, normal = integral(dx**2+dy**2)/2, integral(dz**2)/2
    work = integral(z*rho*dz)
    assert vertical_work(transverse+normal, work) == (transverse, normal)
    # Projection of the convective term as an algebraic identity only.
    assert integral(rho*(x*dx+y*dy))/2 == normal


def test_scale_and_polarity():
    assert -1.89e-48 < sheet_moment(1.) < -1.87e-48
    assert sheet_moment(0, 2.) == 0
    assert sheet_moment(1.) == -sheet_moment(0., 2., orientation=-1, advected=True)
    assert sheet_moment(1., orientation=0) == 0
    with pytest.raises(ValueError):
        vertical_work(1, -1.1)
    with pytest.raises(ValueError):
        sheet_moment(-1.)
