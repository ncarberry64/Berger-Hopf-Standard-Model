"""Independent quadrature of the projected matter and canonical field Hamiltonian."""
import mpmath as mp

from bhsm.systems import coupled, distributed_fields


def _close(a, b):
    assert abs(a-b) < mp.mpf("1e-24"), (a, b, a-b)


def _integrals(s):
    # Integrate in the polar angle rho. Use actual proper-time metric
    # coefficients with unit parent radius, without a Taylor expansion.
    def integrate(fun):
        def sample(rho):
            y, c = mp.sin(rho), mp.cos(rho)
            f = y*y
            a = y*mp.exp(-s*f/3)
            l = y*mp.exp(2*s*f/3)
            sigma = (rho-y*c)/mp.pi-mp.mpf("0.5")
            weight = (1-4*sigma**2)*a**2/l
            p = 2*f/((mp.pi-2)*(1+c))
            return fun(y, c, a, l, weight, p)

        return mp.quadgl(sample, [0, mp.pi/2], maxdegree=6)

    x = integrate(lambda y, c, a, l, w, p: p*l/a**2)
    z = integrate(lambda y, c, a, l, w, p: p/l)
    beta = mp.matrix([integrate(lambda y, c, a, l, w, p: p*y**(2*i)/l)/z for i in (1, 2)])
    mass = mp.matrix(2)
    stiffness = mp.matrix(2)
    for i, j in ((1, 1), (1, 2), (2, 2)):
        def entry(y, c, a, l, w, p):
            gi, gj = 2*i*y**(2*i-1)*c, 2*j*y**(2*j-1)*c
            return w*(gi*gj+4*(l/a**2)**2*y**(2*i+2*j))

        mass[i-1, j-1] = mass[j-1, i-1] = integrate(lambda y, c, a, l, w, p: w*y**(2*i+2*j))
        stiffness[i-1, j-1] = stiffness[j-1, i-1] = integrate(entry)
    return x, z, beta, mass, stiffness


def _energy(p, data, radius, q, pi, state):
    x, y, beta, M, K = data
    # Read the projected lengths directly from the two inverse-length integrals.
    R = radius*mp.root(x*y*y, 3)
    A, C = R/mp.sqrt(x*y), R/y
    w, b = [mp.fdot(beta, v) for v in q]
    W = 2*mp.pi**2*A**2*C*p.v0**2
    a, d, pa, pd = state[:4]
    matter = ((pa**2+pd**2)/(2*W)+W*p.v0**2*(a*a+d*d-1)**2/32
              +W*(a*a+d*d)*(w-b)**2/(8*C**2))
    for i, mass in enumerate(p.masses):
        u, v, z = state[4+3*i:7+3*i]
        matter += 2*(mass*(a*u+d*v)+z*(C/(2*A*A)+(1+(w+3*b)/4)/C))
    kf = (R/(p.radius*2*mp.log(2)/(mp.pi-2)))**5
    electric = magnetic = 0
    for t, mode, momentum in zip((2, mp.mpf(10)/3), q, pi, strict=True):
        scale = 4*mp.pi**2*kf*t
        electric += mp.fdot(momentum, M**-1*momentum)/(2*R**2*scale)
        magnetic += scale*mp.fdot(mode, K*mode)/2
    return matter+electric+magnetic, matter, electric, magnetic, R, A, C, w, b, kf


def test_nonzero_shape_weak_form_and_canonical_variations():
    with mp.workdps(46):
        p = coupled.Parameters(mp.mpf("1.25"), mp.mpf(".01"), mp.mpf("2.4"),
                               tuple(map(mp.mpf, ("1.2", ".3", ".12"))), (6, 10), mp.mpf(10))
        basis = distributed_fields.Basis(2)
        r, s, h, k = map(mp.mpf, ("1.37", "-0.000007", ".23", "-.14"))
        u = list(coupled.initial(p, seed=0)[8:21])
        u[:4] = map(mp.mpf, (".98", ".09", ".15", "-2.4"))
        # Deliberately off the constraint surface to test unrestricted derivatives.
        q, pi = [[mp.matrix(list(map(mp.mpf, mode))) for mode in pair] for pair in
                 (((".13", "-.07"), ("-.01", ".08")), ((".2", ".1"), ("-.16", ".23")))]
        state = (r, s, h, k, *u, *q[0], *q[1], *pi[0], *pi[1], *((0,)*6))
        deriv, control = distributed_fields.evaluate(state, p, basis)
        step = mp.mpf("1e-14")
        base, plus, minus = [_integrals(s+ds) for ds in (0, step, -step)]
        angle, slope, ratio, dlog, beta, dbeta, M, dM, K, dK = basis.coefficients(s)

        def derivative(func):
            return (func(plus)-func(minus))/(2*step)

        def theta(row):
            return mp.log(row[0]/row[1])/2

        _close(angle, theta(base))
        _close(slope, derivative(theta))
        _close(ratio, mp.root(base[0]*base[1]**2, 3))
        _close(dlog, derivative(lambda row: mp.log(row[0]*row[1]**2)/3))
        for idx, value, gradient in ((2, beta, dbeta), (3, M, dM), (4, K, dK)):
            _close(mp.norm(mp.matrix(value)-base[idx]), 0)
            _close(mp.norm(mp.matrix(gradient)-derivative(lambda row: row[idx])), 0)

        def energy(row=base, radius=r, modes=q, momenta=pi):
            return _energy(p, row, radius, modes, momenta, u)

        keys = ("energy", "matter", "electric", "magnetic_and_depth", "parent_radius",
                "A", "C", "w", "b", "KF5")
        for name, target in zip(keys, energy(), strict=True):
            _close(control[name], target)
        assert control["w"] != control["median_w"] and control["b"] != control["median_b"]

        def vary(pair, index, offset):
            copy = [v.copy() for v in pair]
            copy[index//2][index % 2] += offset
            return copy

        gain = 0
        for i in range(4):
            speed = mp.diff(lambda z: energy(momenta=vary(pi, i, z))[0], 0)
            force = -mp.diff(lambda z: energy(modes=vary(q, i, z))[0], 0)
            reaction = -mp.diff(lambda z: energy(modes=vary(q, i, z))[1], 0)
            _close(deriv[17+i], speed)
            _close(deriv[21+i], force)
            gain += speed*reaction
        _close(control["power_to_field"], gain)
        trace = -r*mp.diff(lambda z: energy(radius=z)[0], r)
        delta = -3*derivative(lambda row: energy(row)[0])/(2*derivative(theta))
        _close(2*control["Pt"]+control["Pl"], trace)
        _close(control["Pl"]-control["Pt"], delta)
        _close(deriv[-6], -(2*h+k)*trace/3-2*(k-h)*delta/3)
        _close(deriv[-4], gain)

        def field(row=base, radius=r):
            data = energy(row, radius)
            return data[2]+data[3]

        def fixed_lengths(row):
            # Vary just the two field overlaps at unchanged intrinsic A, C.
            return energy((base[0], base[1], row[2], base[3], base[4]))[1]

        field_work = (r*(2*h+k)*mp.diff(lambda z: field(radius=z), r)/3
                      +(k-h)*derivative(field)/derivative(theta))
        projection = -3*derivative(fixed_lengths)/(2*derivative(theta))
        assert abs(projection) > mp.mpf("1e-6")
        _close(deriv[-5], field_work)
        _close(control["projection_pressure_difference"], projection)
