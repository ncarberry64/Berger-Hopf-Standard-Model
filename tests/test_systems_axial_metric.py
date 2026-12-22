"""Independent tensor checks for the stationary axial comparison.

Keep the exact shifted metric while differentiating, with a book-keeping
parameter on both axial amplitudes. No background Einstein solution is assumed.
"""
from functools import lru_cache

import sympy as sp


t, r, theta, phi = coords = sp.symbols("t r theta phi", real=True)
eps, Z, kappa = sp.symbols("epsilon Z kappa", real=True)
N, D, s, omega, potential, a = [sp.Function(name)(r) for name in ("N", "D", "s", "omega", "Phi", "a")]
sn = sp.sin(theta)
dims = range(4)

# Coordinates in the orthonormal coframe, with n dual to the first row.
frame = sp.diag(N, D, s, s*sn)
frame[3, 0] = -eps*omega*s*sn
g = frame.T*sp.diag(-1, 1, 1, 1)*frame
inverse = g.inv().applyfunc(sp.factor)
normal = sp.Matrix([1, 0, 0, eps*omega])/N
density = frame.det()
A = sp.Matrix([-potential, 0, 0, eps*a*sn**2])
F = A.jacobian(coords).T-A.jacobian(coords)
E = -potential.diff(r)/(D*N)
flux = 4*sp.pi*Z*s**2*E


def linear(expr):
    return expr.diff(eps).subs(eps, 0)


def test_full_maxwell_normal_split_and_rigid_rotation():
    upper = inverse*F*inverse.T
    current = sp.Matrix([
        Z*sum((density*upper[i, j]).diff(coords[j]) for j in dims)/density for i in dims
    ])
    rho = -(normal.T*g*current)[0]
    assert sp.simplify(4*sp.pi*D*s**2*rho.subs(eps, 0)-flux.diff(r)) == 0
    assert sp.simplify(linear(rho)) == 0
    assert current[1] == current[2] == 0
    current_phi = linear(current[3]-eps*omega*current[0])
    source = N*D*s**2*current_phi
    stiffness = Z*(-(N*a.diff(r)/D).diff(r)+2*N*D*a/s**2)
    assert sp.simplify(source-stiffness-flux*omega.diff(r)/(4*sp.pi)) == 0

    # At fixed normal-frame current, constant shifts change j^phi by the
    # convected density. Enforcing j^phi=0 is a different source prescription.
    rigid = sp.Symbol("rigid")
    def change(expr):
        return sp.simplify(expr.subs(omega, omega+rigid).doit()-expr)

    assert change(source) == 0
    assert sp.simplify(change(linear(current[3]))-rigid*rho.subs(eps, 0)/N) == 0


def test_electric_magnetic_invariant_and_poynting_direction():
    e = F*normal
    b = sp.Matrix([F[2, 3], F[3, 1], F[1, 2]])/(D*s**2*sn)
    eb = linear(e[1:, :].dot(b))
    pfaffian = F[0, 1]*F[2, 3] - F[0, 2]*F[1, 3] + F[0, 3]*F[1, 2]
    assert sp.simplify(eb+linear(pfaffian)/density) == 0
    assert sp.trigsimp(eb-2*E*a*sp.cos(theta)/s**2) == 0

    invariant = (F.T*inverse*F*inverse).trace()
    tensor = Z*(F*inverse*F.T-g*invariant/4)
    azimuthal = -linear((normal.T*tensor)[3])
    assert sp.simplify(D*s**2*azimuthal+flux*a.diff(r)*sn**2/(4*sp.pi)) == 0
    assert azimuthal.subs(a, 0).doit() == 0


def test_direct_ricci_normal_projection_and_momentum_balance():
    # Build Ricci from the four-dimensional metric independently of the
    # spatial momentum constraint. Its trace term vanishes in this projection.
    @lru_cache(None)
    def christoffel(i, j, k):
        return sp.factor(sum(inverse[i, m]*(g[m, k].diff(coords[j])+g[j, m].diff(coords[k])
                                             -g[j, k].diff(coords[m])) for m in dims)/2)

    def ricci(i, j):
        return sum(christoffel(k, i, j).diff(coords[k])-christoffel(k, i, k).diff(coords[j])
                   +sum(christoffel(k, k, m)*christoffel(m, i, j)
                        -christoffel(k, j, m)*christoffel(m, i, k) for m in dims) for k in dims)

    assert sp.expand((normal.T*g)[3]) == 0
    projected = linear((ricci(0, 3)+eps*omega*ricci(3, 3))/N)
    shear = s**4*omega.diff(r)/(D*N)
    assert sp.simplify(2*D*s**2*projected/sn**2-shear.diff(r)) == 0

    M = sp.Function("M")(r)
    momentum = sn**2*(s**2*M-Z*E*a.diff(r)/D)
    constraint = 2*D*s**2*(projected+kappa*momentum)/sn**2
    angular = D*s**4*M-flux*a.diff(r)/(4*sp.pi)
    assert sp.simplify(constraint-shear.diff(r)-2*kappa*angular) == 0
    # No surface angular momentum is left at an endpoint where flux*a=0.
    canonical = D*s**4*M+flux.diff(r)*a/(4*sp.pi)
    assert sp.simplify(canonical-angular-(flux*a).diff(r)/(4*sp.pi)) == 0
