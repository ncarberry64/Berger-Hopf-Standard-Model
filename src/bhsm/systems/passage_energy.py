"""Moving longitudinal cap. Exact Galerkin energy identities and controls.

In this module x = X/sqrt(3), j = J_X/sqrt(3) to keep the controls rational.
See docs/passage_energy.md for the equations and normalization.
"""
from dataclasses import dataclass

from sympy import I, Matrix, Rational as Q, sqrt

from .gap_metric import require


@dataclass(frozen=True)
class Wall:
    radius: Q
    alpha: Q
    m: Q
    charge: Q
    j: Q

    def __post_init__(self):
        for field, value in vars(self).items():
            require(type(value) in (int, str) or isinstance(value, Q), "exact wall data")
            object.__setattr__(self, field, Q(value))
        require(min(self.radius, self.alpha, self.m) > 0, "positive geometry and coefficients")


@dataclass(frozen=True)
class Galerkin:
    mass: Matrix
    stiffness: Matrix
    edge: Matrix

    def __post_init__(self):
        n = self.mass.rows
        require(n and self.edge.shape == (n, 1) and not self.edge.is_zero_matrix,
                "nonempty trace")
        require(all(a.shape == (n, n) and a == a.T and a.is_positive_definite
                    for a in (self.mass, self.stiffness)), "positive bulk forms")

    def matrices(self, wall):
        trace = self.edge*self.edge.T/wall.m
        return self.mass/wall.alpha+trace/3, self.stiffness/wall.alpha+trace

    def endpoint(self, q, v, wall):
        """Endpoint data from the bulk displacement coordinate and its velocity."""
        require(q.shape == v.shape == self.edge.shape, "phase coordinate shape")
        phi = (wall.charge-self.edge.dot(q))/wall.m
        x = -(wall.j+self.edge.dot(v)/3)/wall.m
        pi = self.mass*v/wall.alpha-self.edge*x
        dpi = -self.stiffness*q/wall.alpha+self.edge*phi
        bulk = (v.dot(self.mass*v)+q.dot(self.stiffness*q))/(2*wall.alpha)
        surface = wall.m*(phi**2+3*x*x)/2
        return dict(q=q, v=v, wall=wall, phi=phi, x=x, pi=pi, dpi=dpi,
                    bulk=bulk, surface=surface, energy=bulk+surface)

    def advance(self, before, wall, step):
        """Trapezoidal solve in the canonical variables. Return the new endpoint."""
        h = Q(step)/2
        require(h > 0, "positive time step")
        mass, stiff = self.matrices(wall)
        base = before["q"]+h*before["v"]
        rhs = (before["pi"]+h*before["dpi"]-h*stiff*base
               +self.edge*(h*wall.charge-wall.j)/wall.m)
        v = (mass+h*h*stiff).LUsolve(rhs)
        return self.endpoint(base+h*v, v, wall)

    def balance(self, before, after, step):
        """Verify separate bulk, boundary, external work and proper-time budgets."""
        p, n = before, after
        a, b = p["wall"], n["wall"]
        dt = Q(step)
        dq = n["q"]-p["q"]
        require(dt > 0 and dq == dt*(p["v"]+n["v"])/2 and
                n["pi"]-p["pi"] == dt*(n["dpi"]+p["dpi"])/2, "canonical step")
        phi = (n["phi"]+p["phi"])/2
        dx = n["x"]-p["x"]
        flux = (phi+dx/dt)*self.edge.dot(dq)
        bulk_work = (b.alpha-a.alpha)/(2*a.alpha*b.alpha)*(
            p["v"].dot(self.mass*n["v"])-p["q"].dot(self.stiffness*n["q"]))
        wall_work = (b.m-a.m)*(3*p["x"]*n["x"]-p["phi"]*n["phi"])/2
        current = phi*(b.charge-a.charge)-3*dx*(b.j+a.j)/2
        require(n["bulk"]-p["bulk"] == flux+bulk_work, "bulk flux")
        require(n["surface"]-p["surface"] == -flux+wall_work+current, "trace flux")
        scale = (1/a.radius+1/b.radius)/2
        clock = (n["energy"]+p["energy"])*(1/b.radius-1/a.radius)/2
        delta = n["energy"]/b.radius-p["energy"]/a.radius
        require(delta == scale*(bulk_work+wall_work+current)+clock, "proper energy")
        return {"conformal_into_bulk": flux, "conformal_bulk_work": bulk_work,
                "conformal_trace_work": wall_work, "conformal_current_work": current,
                "proper_change": delta, "proper_geometry_work": scale*(bulk_work+wall_work)+clock,
                "proper_current_work": scale*current, "proper_clock_term": clock}

    def frozen_response(self, wall, omega):
        """Recover signed projections from the finite stiffness without a new contact."""
        alpha, m, e = wall.alpha, wall.m, self.edge
        mass, stiff = self.matrices(wall)
        y = omega**2
        load = alpha*e.dot((self.stiffness-y*self.mass).LUsolve(e))
        h = load/(3*m)
        d = 1+(3-y)*h
        require(d != 0, "charged pole")
        gain = e.dot((stiff-y*mass).LUsolve(e))/m
        require(gain == 3*h/d, "trace response")
        columns = Matrix([[1, 1], [-I*sqrt(3), I*sqrt(3)]])
        transfer = []
        for current in columns.row(1):
            trace = gain*(1+I*omega*current/sqrt(3))
            transfer.append(Matrix([1-trace, -current+I*omega*trace/sqrt(3)]))
        projected = (columns.H*Matrix.hstack(*transfer)).applyfunc(lambda z: z.expand())
        expected = Matrix([[-2-h*(omega+3)**2, 4+h*(9-y)],
                           [4+h*(9-y), -2-h*(omega-3)**2]])/d
        require(projected == expected, "signed current conventions")
        return projected


def control():
    """Two arbitrary positive rational forms, solely for an exact algebra check."""
    return Galerkin(Matrix([[2, Q(1, 2)], [Q(1, 2), 1]]),
                    Matrix([[6, -1], [-1, 4]]), Matrix([0, 1]))


def audit(transitions):
    kernel = transitions["results"]["kernel"]
    require(not kernel["physical_prediction"] and not kernel["parent_factor_determined"]
            and set(kernel["channels"]) == {"mu_e", "tau_e", "tau_mu"}, "charged inputs")
    model = control()
    base = Wall(1, 2, 3, 1, -1)
    changed = Wall("6/5", 2*Q(6, 5)**6, 3*Q(6, 5)**2, "3/4", "1/2")
    for row in kernel["channels"].values():
        model.frozen_response(base, Q(row["omega_R"]))
    start = model.endpoint(Matrix([1, -1]), Matrix([2, 1]), base)
    end = model.advance(start, changed, Q(1, 10))
    work = model.balance(start, end, Q(1, 10))
    require(all(work.values()), "exercise nonzero work terms")
    return {
        "scope": "moving round longitudinal identity and exact finite algebra controls",
        "assumptions": ["reflected cap with fixed angular shape and evolving R, alpha, m",
                        "single intrinsic trace, linearized longitudinal gauge sector",
                        "prescribed current, regular finite-energy pole branch"],
        "control": {
            "bulk_mass": [["2", "1/2"], ["1/2", "1"]],
            "bulk_stiffness": [[6, -1], [-1, 4]], "edge": [0, 1],
            "wall_order": ["R", "alpha", "m", "J0", "JX/sqrt(3)"],
            "wall_endpoints": [[str(x) for x in vars(w).values()] for w in (base, changed)],
            "initial_q": [1, -1], "initial_velocity": [2, 1], "step": "1/10",
            "energies_conformal": [str(start["energy"]), str(end["energy"])],
            "work": {k: str(v) for k, v in work.items()},
            "frozen_projection_identity_checks": len(kernel["channels"]),
            "bulk_trace_and_proper_residuals": [0, 0, 0],
            "represents_physical_cap_data": False,
        },
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
