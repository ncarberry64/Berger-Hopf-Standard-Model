"""Independent electrostatic boundary solve and transverse energy checks."""
import json
from pathlib import Path

from flint import ctx
import numpy as np
import pytest
from scipy.integrate import solve_bvp
from scipy.special import roots_legendre

from bhsm.systems import closure_pressure as study


def quadrature(a, b):
    x, w = roots_legendre(200)
    return (a+b)/2+x*(b-a)/2, w*(b-a)/2


def test_dipole_from_regular_solution_in_log_pole_distance():
    gamma = (np.sqrt(37)-5)/2
    C = 15/(2*np.pi)
    def geometry(t):
        rho = np.exp(t)
        c, s = np.sin(rho), np.cos(rho)
        F = 1-2*(rho-c*s)/np.pi
        L = 2*(1+F)*(rho-c*s)/np.pi
        return rho, c, s, F, L
    def system(t, u):
        rho, c, s, F, L = geometry(t)
        dL = 8*F*c*c/np.pi
        return np.array([u[1], (rho/c)**2*(3*u[0]-C*c*L)
                         -(rho*(dL/L+3*s/c)-1)*u[1]])
    t = np.linspace(-8., np.log(np.pi/2), 128)
    result = solve_bvp(system, lambda a, b: [a[1]-gamma*a[0], b[1]], t,
                       np.zeros((2, len(t))), tol=2.e-9)
    assert result.success
    nodes, w = quadrature(t[0], t[-1])
    rho, c, s, F, L = geometry(nodes)
    y = np.pi/2-rho
    phi, slope = result.sol(nodes)
    assert np.all(phi > 0) and np.all(slope > 0)
    radial = L*c**3*(slope/rho)**2/2
    angular = 3*L*c*phi**2/2
    E = radial+angular
    energy = w@(rho*E)
    force = w@(rho*(angular-radial-y*s/c*(angular+3*radial)))
    source = C*c*c*L**2*slope/rho
    tau = 4*c*c/np.pi
    minus_moment = w@(rho*F*(source/tau+2*F*E/L))
    assert minus_moment > force > 0
    assert force == pytest.approx(w@(rho*y*(source+2*F*tau*E/L)), abs=2.e-9)
    assert energy == pytest.approx(w@(rho*C*c*c*L**2*phi)/2, abs=2.e-9)
    lo, hi, left, right, *_ = map(float, study.bounds())
    assert lo < energy < hi and left < force < right


def test_magnetic_and_radial_costs_together_exceed_matched_energy():
    y, w = quadrature(0, np.pi/2)
    s, c = np.sin(y), np.cos(y)
    F = 2*(y+c*s)/np.pi
    L = 1-F*F
    zeta = w@(15*c*L**2/(2*np.pi))
    beta = 15*c*L**2/(2*np.pi*zeta)
    # Minimum within an independent span. A transverse gradient alone
    # or an angular magnetic term alone would yield a different matrix.
    frequencies = np.arange(1, 23, 2)
    modes = np.cos(np.outer(y, frequencies))
    gradient = -np.sin(np.outer(y, frequencies))*frequencies
    matrix = gradient.T@((w*L*c)[:, None]*gradient)
    matrix += 9*modes.T@((w*L/c)[:, None]*modes)
    J = modes.T@(w*beta)
    compliance = 9*J@np.linalg.solve(matrix, J)
    lo, _, _, _, Z, Q = map(float, study.bounds())
    assert Z == pytest.approx(zeta)
    assert compliance < Q and 6*lo/(Z*Z*Q) > 1.013


def test_work_and_wave_primitives_for_returning_transverse_mode():
    eta, w = quadrature(0, 1.)
    A = 1-np.cos(2*np.pi*eta)
    speed = 2*np.pi*np.sin(2*np.pi*eta)
    J = (2*np.pi)**2*np.cos(2*np.pi*eta)+9*A
    assert abs(w@(J*speed)) < 1.e-11
    assert abs(w@(J*A+speed**2-9*A**2)) < 1.e-11
    assert w@(A**2) > 0


def test_scope_and_precision():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems"
    inputs = [json.loads((path/(name+".json")).read_bytes())
              for name in ("redistribution", "cycle", "recovery", "restoration",
                           "induction", "parent_response", "finite_surface")]
    before = ctx.prec
    row = study.audit(*inputs)
    assert ctx.prec == before
    assert not row["physical_prediction"]
    assert not row["if_same_launch_energy"]["longitudinal_return_excluded_by_transverse_test"]
