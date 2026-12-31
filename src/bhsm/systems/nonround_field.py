"""Both frequency signs of the longitudinal charged flux on a weighted cap.

The coordinate is chi, the clock is t. See docs/nonround_field.md. Analytic
continuation for derivative checks uses transpose, never complex conjugation.
"""
from dataclasses import dataclass
from functools import cached_property, lru_cache
from math import pi, sqrt

import numpy as np
from scipy.linalg import eigh
from scipy.special import eval_jacobi

from .gap_metric import require
from .passage_modes import Path, cap_ratio, radial


@dataclass(frozen=True)
class Basis:
    chi: np.ndarray
    weights: np.ndarray
    value: np.ndarray
    prime: np.ndarray
    trace: np.ndarray


@lru_cache(maxsize=12)
def basis(order=12, points=96):
    """Fixed round Neumann basis, evaluated on the v15.48 chi quadrature."""
    require(type(order) is int and type(points) is int and 2 <= order <= 48
            and points >= max(32, 3*order), "field resolution")
    t, weights = np.polynomial.legendre.leggauss(points)
    chi, weights = (t+1)*pi/8, weights*pi/8
    x = (t+1)/2
    l = (5+sqrt(37))/2
    gamma = 2*l-6
    k = np.arange(order)
    jac = eval_jacobi(k, 0, gamma, t[:, None])
    deriv = l*jac
    deriv[:, 1:] += (k[1:]+gamma+1)*x[:, None]*eval_jacobi(
        k[1:]-1, 1, gamma+1, t[:, None])
    value = x[:, None]**l*jac
    prime = (4/pi)*x[:, None]**(l-1)*deriv
    rho = 2*chi
    s = np.sin(rho)
    z = (rho-s*np.cos(rho))/pi
    # d rho = 2 d chi and d/d rho = (1/2) d/d chi.
    weight = 2*weights/(4*z*(1-z)*s)
    mass = (value.T*weight)@value
    stiff = (prime.T*(weight/4))@prime+(value.T*(3*weight/s**2))@value
    _, vec = eigh(stiff, mass, driver="gv")
    vec *= np.sign(vec.sum(axis=0))
    grid = Basis(chi, weights, value@vec, prime@vec, vec.sum(axis=0))
    for item in vars(grid).values():
        item.flags.writeable = False
    return grid


@dataclass(frozen=True)
class Block:
    grid: Basis
    lapse: np.ndarray
    shift: np.ndarray
    radial: np.ndarray
    orbit: np.ndarray
    coupling: np.ndarray
    wall_lapse: float
    m: float
    wall_radius: float
    mass: np.ndarray
    drift: np.ndarray
    stiffness: np.ndarray

    @property
    def clock(self):
        """d(wall conformal time)/dt, with zero shift at the wall."""
        return self.wall_lapse/self.wall_radius

    @cached_property
    def matrix(self):
        """Full Hessian in (q,p,j0,jx), including the local current term."""
        e = self.grid.trace
        n = len(e)
        a = np.column_stack((self.drift, np.eye(n), np.zeros(n), -e/(sqrt(3)*self.m)))
        h = a.T@np.linalg.solve(self.mass, a)
        h[:n, :n] += self.stiffness
        h[:n, -2] = h[-2, :n] = -self.clock*e/self.m
        h[-2, -2] += self.clock/self.m
        h[-1, -1] -= self.clock/self.m
        return .5*(h+h.T)

    @property
    def H(self):
        return self.matrix[:-2, :-2]

    @property
    def H0(self):
        return self.matrix[:-2, -2]

    @property
    def HX(self):
        return self.matrix[:-2, -1]

    @property
    def contact(self):
        return self.matrix[-2:, -2:]

    def rhs(self, q, p, j0=0., jx=0.):
        """Return (dq/dt, dp/dt), with prescribed conformal wall currents."""
        e = self.grid.trace
        dq = np.linalg.solve(self.mass, p+self.drift@q-e*(jx/(sqrt(3)*self.m)))
        dp = -self.stiffness@q-self.drift.T@dq+e*(self.clock*j0/self.m)
        return dq, dp

    def wall(self, q, p, j0=0., jx=0.):
        """Temporal and gradient wall components (Phi,X) in the conformal frame."""
        e = self.grid.trace
        dq, _ = self.rhs(q, p, j0, jx)
        return (j0-e@q)/self.m, -(jx+e@dq/(sqrt(3)*self.clock))/self.m

    def energy(self, q, p, j0=0., jx=0.):
        """Time generator including current work, H = field charge + clock*jx*X."""
        e = self.grid.trace
        # Form the kinetic square before solving. Contracting the expanded
        # inverse mass directly can lose digits for a large trace load.
        v = p+self.drift@q-e*(jx/(sqrt(3)*self.m))
        return (.5*(v@np.linalg.solve(self.mass, v)+q@self.stiffness@q)
                +self.clock*(j0*j0-jx*jx-2*j0*(e@q))/(2*self.m))

    def gradients(self, q, p, j0=0., jx=0.):
        """Partial derivatives of H at fixed (q,p,j0,jx), quadrature included.

        Coefficients are independent here. Chain through coupling, clock,
        matter currents and intrinsic mass for the full geometry variation.
        """
        e = self.grid.trace
        dq, _ = self.rhs(q, p, j0, jx)
        flux = self.grid.value@q
        slope = self.grid.prime@q
        velocity = self.grid.value@dq-self.shift*slope
        n, c, r = self.lapse, self.radial, self.orbit
        scale = self.grid.weights/(6*self.coupling*r)
        t = scale*c/n*velocity**2
        u = scale*n/c*slope**2
        v = 3*scale*n*c*(flux/r)**2
        phi = (j0-e@q)/self.m
        x = -(jx+e@dq/(sqrt(3)*self.clock))/self.m
        clock_force = self.m*(phi**2+x**2)/2+jx*x
        return dict(lapse=(t+u+v)/n, shift=2*scale*c/n*velocity*slope,
                    radial=(-t-u+v)/c, orbit=(t-u-3*v)/r, coupling=(t-u-v)/self.coupling,
                    wall_lapse=clock_force/self.wall_radius,
                    mass=.5*self.clock*(x**2-phi**2),
                    wall_radius=-self.clock*clock_force/self.wall_radius)


def assemble(grid, lapse, shift, radial, orbit, coupling, wall_lapse, mass, wall_radius):
    """Assemble M,D,K. p=M dq/dt-D q+trace*jx/(sqrt(3)*mass).

    Spatial inputs are N, beta^chi, C, r=AB/sqrt(A^2+B^2), k=4 K_F5 W,
    each scalar or sampled on grid.chi. Wall inputs are N_b, m=(v R_b)^2/4,
    R_b with the endpoint-preserving chart beta_b=0.
    """
    fields = [np.broadcast_to(item, grid.chi.shape)
              for item in (lapse, shift, radial, orbit, coupling)]
    n, beta, c, r, k = fields
    require(all(np.ndim(x) == 0 for x in (wall_lapse, mass, wall_radius))
            and all(np.all(np.isfinite(x)) and np.all(np.real(x) > 0)
                    for x in (n, c, r, k, wall_lapse, mass, wall_radius))
            and np.all(np.isfinite(beta)), "invalid field coefficients")
    rate = wall_lapse/wall_radius
    f, g = grid.value, grid.prime
    wall = np.outer(grid.trace, grid.trace)/mass
    a = grid.weights*c/(3*k*r*n)
    b = grid.weights*n/(3*k*r*c)
    d = grid.weights*n*c/(k*r**3)
    m = (f.T*a)@f+wall/(3*rate)
    drift = (f.T*(a*beta))@g
    stiff = (g.T*(b-a*beta**2))@g+(f.T*d)@f+rate*wall
    return Block(grid, *fields, wall_lapse, mass, wall_radius, .5*(m+m.T), drift,
                 .5*(stiff+stiff.T))


def exchange(block, omega):
    """Dimensionless h and exit current response at a frozen conformal frequency.

    The local one-body term is still present. Use only away from poles.
    """
    j = np.kron([[0., 1.], [-1., 0.]], np.eye(len(block.mass)))
    current = np.column_stack((block.H0, block.HX))
    response = block.contact-current.T@np.linalg.solve(
        block.H-1j*omega*block.clock*j, current)
    signs = np.array([[1., 1.], [-1j*sqrt(3), 1j*sqrt(3)]])
    return (block.m/block.clock)*signs.conj().T@response@signs


def _check_derivatives(grid):
    """Complex variation of a nonround, shifting field with two wall currents."""
    x = grid.chi
    window = np.sin(2*x)**2
    w = (2*x-.5*np.sin(4*x))/pi
    data = dict(lapse=np.exp(.07*np.cos(4*x)), shift=.08*np.sin(4*x),
                radial=2*np.exp(.05*window), orbit=np.sin(2*x)*np.exp(-.03*window),
                coupling=8*w*(1-w)*(1+.1*window), wall_lapse=np.exp(-.07),
                mass=4., wall_radius=np.exp(-.03))
    block = assemble(grid, **data)
    k = np.arange(1, len(grid.trace)+1)
    state = np.cos(k)/k**2, np.sin(k)/k, .7, -.2
    grad = block.gradients(*state)
    for name, value in data.items():
        variation = value*np.cos(4*x) if np.ndim(value) else value
        trial = assemble(grid, **{**data, name: value+1.e-20j*variation})
        observed = trial.energy(*state).imag/1.e-20
        require(abs(observed-np.sum(grad[name]*variation)) < 1.e-10, "cap derivative "+name)


def audit(weak):
    """Normalize the unreduced canonical field against the saved round model."""
    grid = basis(12)
    _check_derivatives(grid)
    rho = 2*grid.chi
    z = (rho-.5*np.sin(2*rho))/pi
    localization = 4*z*(1-z)
    _, b = radial(12)
    require(np.max(abs(b-grid.trace)) < 1.e-9, "round trace signs")
    checks = {}
    for family, unit in (("tau", 1.), ("mu", .1)):
        path = Path.saved(weak, family, unit, order=12)
        a = float(weak["results"]["levels"]["channels"][family+"_e"]["first_vR"])
        r, m = unit*a/path.initial, a*a/4
        alpha = path.beta(a)*m
        # Proper coordinate t. The comparison uses wall conformal time.
        block = assemble(grid, 1., 0., 2*r, r*np.sin(rho), (alpha/r)*localization, 1., m, r)
        saved = path.state(a)
        lam, cols = eigh(block.stiffness, block.mass)
        q = np.sqrt(lam[:3])/block.clock
        weight = (grid.trace@cols[:, :3])**2/(3*block.clock*m)
        require(np.max(abs(q-saved.q)) < 1.e-8 and np.max(abs(weight-saved.weight)) < 1.e-8,
                "charged round branches")
        for omega in (-3.01, 3.01):
            signs = np.array([1., -1.])
            v = 1+signs*omega
            den = cap_ratio(omega, 12)+path.beta(a)*(3-omega**2)
            target = 1-3*np.outer(signs, signs)-3*path.beta(a)*np.outer(v, v)/den
            require(np.max(abs(exchange(block, omega)-target)) < 1.e-9, "signed exchange")
        # Match each saved pair at its own anchor and remove only the same
        # local one-body contraction. The propagating modes already occur here.
        n = saved.n
        sign = np.full(n, -1.)
        sign[0] = 1.
        energy = np.sqrt(2.25+.5*(a*np.array(path.y))**2)
        legs = np.sqrt(.5*(1-sign*1.5/energy))/(pi*a)
        legs[1:] /= sqrt(2)
        result = np.empty_like(saved.target, dtype=complex)
        for i, j in np.ndindex((n, n)):
            result[i, j] = exchange(block, saved.anchors[i, j])[int(i > 0), int(j > 0)]
        result[0, 0] += 2
        require(np.max(abs(result*np.outer(legs, legs)-saved.target)) < 1.e-16,
                "charged matching with one-body subtraction")
        checks[family] = dict(initial_radius=unit, first_frequency=round(float(q[0]), 9),
                              first_weight=round(float(weight[0]), 9))
    return {
        "scope": "canonical longitudinal cap with intrinsic charged trace",
        "frequency_signs": [-1, 1], "round_radial_order": 12,
        "round_weight": "localization", "round_electron_exit_controls": checks,
        "first_three_frequency_and_weight_error_below": 1.e-8,
        "signed_response_error_below": 1.e-9, "leg_weighted_matching_error_below": 1.e-16,
        "cap_directional_derivative_error_below": 1.e-10,
        "physical_prediction": False,
    }
