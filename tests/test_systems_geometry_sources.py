"""Independent spinor, Einstein and Maxwell checks of the compact shift response."""
import json
from pathlib import Path

import pytest
import sympy as sp
from sympy.physics.matrices import msigma

from bhsm.systems import geometry_sources as gs


def records():
    base = Path(__file__).resolve().parents[1]/"artifacts/systems"
    return [json.loads((base/(name+".json")).read_bytes())
            for name in ("electron", "coupled", "distribution")]


def test_saved_pair_and_launch_control():
    source = records()
    row = gs.audit(*source)
    pair = row["round_electron_at_launch"]
    assert pair["positive_leg"]["current"] == pair["reference_deficit"]["current"]
    assert pair["relative_charge_density"] == pair["relative_momentum_density"] == "0"
    e = row["electron_relative_equilibrium"]
    assert float(e["dirac_axial_momentum"]) == -float(e["scalar_axial_momentum"]) != 0
    assert float(e["integrated_matter_Pl"]) < float(e["integrated_matter_Pt"])
    assert float(e["current_from_common_connection"]) < -1
    p = row["conditional_compact_shift"]
    assert p["zero_current_initial_data"]["B_acceleration_projection_in_units_kappa_over_ZV_squared"] == "-1/6"
    assert 0 < float(p["separate_launch_scale_comparison"]["stationary_shift_to_direct_ratio"]) < 0.02
    assert not row["intrinsic_moment_derived"] and not p["selected_by_saved_data"]
    source[0]["results"]["electron"]["static_relative_equilibrium"]["weak_derivative"] = "0"
    with pytest.raises(ValueError, match="projected electron current"):
        gs.audit(*source)


@pytest.mark.parametrize("spin", [-1, 1])
@pytest.mark.parametrize("z", [sp.S.Zero, sp.Rational(3, 5)])
def test_cauchy_packet_stress_with_real_amplitude_gradient(spin, z):
    # Unit radius. Strip the common 1/V. The potential points along the
    # third axis. The gradient points along the first axis in this frame.
    sigma = [msigma(i) for i in (1, 2, 3)]
    tensor = sp.kronecker_product
    ident, unit = sp.eye(2), sp.eye(4)
    alpha = [tensor(sigma[2], t) for t in sigma]
    charge_A, f, df, m = sp.symbols("qA f df m", real=True)
    x = sp.sqrt(1-z*z)
    for side in (1, -1):
        chiral = (ident+side*(x*sigma[0]+z*sigma[2]))/2
        occ = f*tensor(chiral, (ident+spin*sigma[-1])/2)
        spatial = [sp.I*tensor(ident, t)/2 for t in sigma]
        spatial[0] += df*unit/(2*f)
        spatial[2] -= sp.I*charge_A*unit
        time = -sum((a*g for a, g in zip(alpha, spatial)), sp.zeros(4))-sp.I*m*tensor(sigma[0], ident)
        ops = [unit]+alpha
        deriv = [time]+[-g for g in spatial]

        def term(i, j):
            a, g = ops[i], deriv[j]
            return sp.I*sp.trace(occ*(a*g-g.H*a))/4

        stress = sp.Matrix(4, 4, lambda i, j: sp.simplify(term(i, j)+term(j, i)))
        flux = sp.Matrix([0, -spin*df/4, f*(spin-charge_A)])
        assert (stress[1:, 0]-flux).applyfunc(sp.expand) == sp.zeros(3, 1)
        assert sp.simplify(stress[0, 0]-side*f*(m*x+z*(sp.Rational(3, 2)-spin*charge_A))) == 0
        assert (stress[1:, 1:]-side*f*z*(sp.eye(3)/2-sp.diag(0, 0, spin*charge_A))).applyfunc(
            sp.simplify) == sp.zeros(3)
        assert sp.simplify(sp.trace(occ*alpha[-1])-f*side*z*spin) == 0


D, W, a, b = gs.D, gs.W, gs.C2, gs.S2
t = sp.Symbol("shift")


def metric(row):
    # Order (time,D,alpha,beta). Include two arbitrary rigid rotations.
    u, v = row["shift_derivatives"]
    x, y = gs.primitive(u)+3, gs.primitive(v)-1
    lower = sp.diag(-1, 1/(4*W), a, b)
    upper = sp.diag(-1, 4*W, 1/a, 1/b)
    for j, s in ((2, x), (3, y)):
        lower[j, 0] = lower[0, j] = t*lower[j, j]*s
        upper[j, 0] = upper[0, j] = t*s
    return x, y, lower, upper


@pytest.mark.parametrize("d,h", [(D, 0), (3*D**2-1, sp.Rational(1, 3))])
def test_einstein_shift_from_four_dimensional_ricci_tensor(d, h):
    x, y, lower, upper = metric(gs.profile_response(d, h))
    # Only D derivatives occur. Keep constant and linear terms.
    n = range(4)
    def derivative(i, j, k):
        return lower[i, j].diff(D) if k == 1 else 0

    def connection(i, j, k):
        g = sum(upper[i, a]*(derivative(a, j, k)+derivative(a, k, j)-derivative(j, k, a))
                for a in n)/2
        return g.subs(t, 0) + t*g.diff(t).subs(t, 0)
    G = [[[connection(i, j, k) for k in n] for j in n] for i in n]

    def ricci(i, j):
        assert j != 1
        return sp.diff(G[1][i][j], D)+sum(
            G[k][k][l]*G[l][i][j]-G[k][j][l]*G[l][i][k] for k in n for l in n)

    # Unit radius, q=s=+1, common source coefficient stripped.
    A = sp.integrate(d, (D, -1, D))
    ja = (1-h)*d-b*d.diff(D)-h*A/(1+D)
    jb = -(1-h)*d-a*d.diff(D)-h*A/(1-D)
    for i, j in ((2, a*ja), (3, b*jb)):
        normal = ricci(0, i)-t*(x*ricci(2, i)+y*ricci(3, i))
        assert sp.cancel(normal.diff(t).subs(t, 0)+j) == 0


@pytest.mark.parametrize("d,h", [(D, 0), (3*D**2-1, sp.Rational(1, 3))])
def test_maxwell_divergence_and_initial_bianchi_acceleration(d, h):
    row = gs.profile_response(d, h)
    x, y, _, inv = metric(row)
    E = row["electric"]
    for stationary in (False, True):
        # Spatial orientation dr d_alpha d_beta gives -dD d_alpha d_beta/4.
        F = sp.zeros(4)
        X, Y = row["magnetic"] if stationary else (0, 0)
        F[1, 2] = (2*h-t*Y)/4
        F[1, 3] = (2*h+t*X)/4
        F[1, 0] = E/(4*W)+t*(x*F[1, 2]+y*F[1, 3])
        F -= F.T
        Fup = inv*F*inv.T
        coord = [d, 0, 4*h-t*x*d, -4*h-t*y*d]
        residual = [sp.diff(Fup[i, 1], D)-coord[i] for i in range(4)]
        assert all(sp.cancel(tensor.subs(t, 0)) == 0 for tensor in residual)
        first = [sp.cancel(v.diff(t).subs(t, 0)) for v in residual]
        if stationary:
            assert first == [0]*4
        else:
            # Here first is dE/dt. The temporal derivative of the radial
            # Faraday term has no angular derivatives. Use dF=0 once more.
            dd = (-4*sp.diff(b*first[3], D), 4*sp.diff(a*first[2], D))
            assert all(sp.cancel(v-w) == 0 for v, w in zip(dd, row["initial_acceleration"]))


def test_gap_and_profile_degeneracy():
    h = gs.POYNTING
    for n in (1, 2, 3, 7):
        d = sp.legendre(n, D)
        row = gs.profile_response(d)
        variance = sp.Rational(1, 2*n+1)
        assert row["inverse_norm"] == variance/(n*(n+1))
        assert sp.expand(row["projection"]-(1-h)*variance/(4*n*(n+1))) == 0
    first = gs.profile_response(D, 0)
    reverse = gs.profile_response(-D, 0)
    assert first["magnetic"] == reverse["magnetic"]
    assert first["electric"] == -reverse["electric"]
    assert gs.profile_response(0)["initial_acceleration_projection"] == 0
    with pytest.raises(ValueError, match="unbalanced"):
        gs.profile_response(1)
