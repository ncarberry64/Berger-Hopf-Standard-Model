"""Independent finite-time checks of the reflected cap and its wall.

Use the ordinary (unexpanded) Hamiltonian at Gauss nodes. Differentiate
at fixed canonical momenta in proper time units. No series products,
characteristic recurrence, integral coefficients or defect registers
enter the reference calculation.
"""
import mpmath as mp
import pytest

from bhsm.systems import coupled, retarded_caps


def _close(observed, expected, tol="1e-19"):
    assert abs(observed-expected) < mp.mpf(tol), (observed, expected, observed-expected)


def _intrinsic(p, state, A, C, w, b):
    """Expectation of the paired spin Hamiltonian and neutral scalar energy."""
    a, d, pa, pd = state[:4]
    v = 2*mp.pi**2*A**2*C
    norm = a**2+d**2
    scalar = ((pa**2+pd**2)/(2*v*p.v0**2)+v*p.v0**4*(norm-1)**2/32
              + v*p.v0**2*norm*((w-b)/(2*C))**2/2)
    total = scalar
    for j, mass in enumerate(p.masses):
        x, y, z = state[4+3*j:7+3*j]
        total += 2*(mass*(x*a+y*d)+z*(C/(2*A**2)+(1+(w+3*b)/4)/C))
    return total


def _coefficients(p, A, C, depth, kf, nu, trace):
    """One cap. The proper-time energy uses P_cap = D_cap * du/deta."""
    r = mp.root(A*A*C, 3)
    rho = mp.pi/2-depth
    sigma = -mp.mpf("0.5")+rho/mp.pi-mp.sin(2*rho)/(2*mp.pi)
    f = mp.sin(rho)**2
    shape = mp.log(C/A)
    D = (2*mp.pi**2*trace*r*kf*(r/p.radius)**nu*(1-4*sigma**2)
         * mp.sin(rho)*mp.exp(-4*shape*f/3))
    return D, 4*mp.exp(8*shape*f/3)/f


def _quadrature(p, potentials, n, eta, A, C, kf, nu):
    roots, weights = mp.gauss_quadrature(10, "legendre")
    samples = []
    for q, trace in zip(potentials, (mp.mpf(2), mp.mpf(10)/3), strict=True):
        for y, weight in zip(roots, weights, strict=True):
            x = (y+1)*eta/2
            value = q.value(n, eta, x)
            gradient = mp.diff(lambda z: q.value(n, eta, z), x)
            v = mp.diff(lambda t: q.value(n, t, x), eta)
            d, _ = _coefficients(p, A, C, x, kf, nu, trace)
            samples.append((x, weight*eta/2, trace, value, d*v, gradient))

    def components(a, c):
        electric = radial = magnetic = mp.mpf(0)
        r = mp.root(a*a*c, 3)
        for x, weight, trace, value, momentum, gradient in samples:
            d, ell = _coefficients(p, a, c, x, kf, nu, trace)
            factor = 2*weight/(2*r)  # sum of the two equal proper-time energies
            electric += factor*momentum**2/d
            radial += factor*d*gradient**2
            magnetic += factor*d*ell*value**2
        return electric, radial, magnetic

    return components


@pytest.mark.parametrize("nu", [0, 5])
def test_direct_cap_energy_stress_and_wall_exchange(nu):
    with mp.workdps(40):
        # Dimensionless, nonunit initial scale and nondegenerate matter slots.
        p = coupled.Parameters(mp.mpf("1.25"), mp.mpf("0.1"), mp.mpf("2.4"),
                               tuple(map(mp.mpf, ("1.2", ".3", ".12"))), (6, 10), mp.mpf(10))
        kf, n, eta = mp.mpf("0.75"), 16, mp.mpf("0.02")
        obs, _, wall, raw = retarded_caps.build(p, n, kf=kf, nu=nu)
        potentials = raw[0]

        def at(name, t=eta):
            return obs[name].value(n, t)

        A, C = at("A"), at("C")
        r = mp.root(A*A*C, 3)
        _close(mp.diff(lambda t: at("proper_time", t), eta), r)
        assert abs(A-C) > mp.mpf("1e-9")
        components = _quadrature(p, potentials, n, eta, A, C, kf, nu)
        parts = components(A, C)
        for name, value in zip(("electric", "radial", "angular_magnetic"), parts, strict=True):
            assert value > 0
            _close(at(name), value)
        _close(at("caps"), sum(parts))

        u = [at(f"state_{j}") for j in range(13)]
        w, b = at("w"), at("b")
        matter = _intrinsic(p, u, A, C, w, b)
        _close(at("matter"), matter)
        _close(at("energy"), matter+sum(parts))
        _close(sum(u[6::3])+u[0]*u[3]-u[1]*u[2], 0)
        _close(at("electric_current"), -2*sum(u[6::3]))
        for j in (4, 7, 10):
            _close(sum(x*x for x in u[j:j+3]), 1)

        # Vary logarithmic lengths, holding the canonical cap and matter data fixed.
        def pressures(energy):
            pt = -mp.diff(lambda a: energy(a, C), A)*A/2
            pl = -mp.diff(lambda c: energy(A, c), C)*C
            return pt, pl

        pt, pl = pressures(lambda a, c: sum(components(a, c)))
        mt, ml = pressures(lambda a, c: _intrinsic(p, u, a, c, w, b))
        _close(at("Pt"), mt+pt)
        _close(at("Pl"), ml+pl)
        _close(at("pressure_difference"), ml+pl-mt-pt)
        h, k = (mp.diff(lambda t: at(name, t), eta)/(r*at(name)) for name in ("A", "C"))
        curvature = h*h+2*h*k+4/A**2-C**2/A**4
        _close(curvature, p.kappa*(matter+sum(parts))/(2*mp.pi**2*A*A*C))
        cap_work = -2*h*pt-k*pl
        total_work = cap_work-2*h*mt-k*ml

        # Vary the wall trace once and compare with *both* normal fluxes.
        loads = (mp.diff(lambda z: _intrinsic(p, u, A, C, z, b), w),
                 mp.diff(lambda z: _intrinsic(p, u, A, C, w, z), b))
        power = mp.mpf(0)
        for q, trace, load, rate in zip(potentials, (mp.mpf(2), mp.mpf(10)/3),
                                       loads, ("w_dot", "b_dot"), strict=True):
            d, _ = _coefficients(p, A, C, 0, kf, nu, trace)
            gradient = mp.diff(lambda x: q.value(n, eta, x), 0)
            velocity = mp.diff(lambda t: q.value(n, t), eta)/r
            _close(2*d*gradient/r, load)
            _close(wall[rate].value(n-1, eta), velocity)
            power -= velocity*load
            _close(q.value(n, eta, eta), 0)
            # Check the divergence equation inside the moving front directly,
            # taking the time derivative at fixed depth, not along the ray.
            x = eta*mp.mpf("0.375")
            d, ell = _coefficients(p, A, C, x, kf, nu, trace)
            dt = mp.diff(lambda t: _coefficients(
                p, at("A", t), at("C", t), x, kf, nu, trace)[0], eta)
            dx = mp.diff(lambda z: _coefficients(p, A, C, z, kf, nu, trace)[0], x)
            v = lambda t: q.value(n, t, x)
            u_x = lambda z: q.value(n, eta, z)
            _close(mp.diff(v, eta, 2)+dt*mp.diff(v, eta)/d+ell*v(eta),
                   mp.diff(u_x, x, 2)+dx*mp.diff(u_x, x)/d, tol="1e-16")
        assert power > 0
        _close(wall["power"].value(n-1, eta), power)
        for name, derivative in (("into_caps", power), ("cap_work", cap_work),
                                 ("caps", cap_work+power), ("work", total_work),
                                 ("matter", total_work-cap_work-power), ("energy", total_work)):
            _close(mp.diff(lambda t: at(name, t), eta)/r, derivative)
