"""First variation of the diagonal scalar kinetic energy for the saved angular paths."""
from sympy import Matrix, Poly, Rational as R, Symbol, cancel

from .gap_metric import require
from .seed_velocity import Y, radial, integral
from .seed_split_cost import required


def metric_test(rows, paths):
    require(paths["leading_unit_texture_hopf_number"] == -1
            and paths["leading_current_mean_twist"] == -2, "angular convention")
    x = Symbol("x")
    strain, drift = {}, {}
    for s, row in rows.items():
        for i in (1, 2):
            k, q = row[i]["k"], row[i]["q"]
            p = radial(k, q)
            # F=sqrt(k+1)y^(q/2) p. Use 2 y^(1-q/2) times its radial derivative.
            derivative = q*p+2*Poly(Y, Y)*p.diff()
            result = []
            for weight in ((2*Y-1)**2, 1-2*Y, 1):
                core = Poly((1-Y)**2, Y)*derivative**2+q*q*Poly(weight, Y)*p**2
                term = (core*Poly(Y**q, Y)).exquo(Poly(Y, Y))
                result.append((k+1)*integral(term)/2)
            strain[s, i] = Matrix(result)
            drift[s, i] = q
    pairs = [(u, d, i) for u, d in ("UD", "NE") for i in (1, 2)]
    kinematic = Matrix.hstack(*(strain[u, i]-strain[d, i] for u, d, i in pairs)).T
    def moment(s, i):
        v = rows[s][i]
        return R(v["slope"], 2*v["K"])
    p = Matrix([moment(u, i)-moment(d, i) for u, d, i in pairs])
    y = -x/(1+x)
    shifted = -kinematic+p*Matrix([[1-y, 3+y, 1-y]])
    rhs = required(rows, x)[:4, :]
    det = cancel(shifted.row_join(rhs).det())
    require(det == R(604496, 385), "metric span")
    q = Matrix([drift[u, i]-drift[d, i] for u, d, i in pairs])
    augmented = shifted.subs(x, 0).row_join(q)
    solution = augmented.inv()*rhs.subs(x, 0)
    require(solution[0] > 0 and 4*solution[0]*solution[2] > solution[1]**2, "rank two")
    return dict(derivative_rows=[list(map(str, row)) for row in kinematic.tolist()],
                determinant=str(det), round_with_rigid_drift=list(map(str, solution)),
                origin_weights_missing_from_linear_and_quadratic=[4, 6])
