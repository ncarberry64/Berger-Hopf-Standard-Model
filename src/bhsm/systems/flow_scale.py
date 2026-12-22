"""Weak axial shift on the slow three-dimensional contact trial.

The parent scale, signed angular source and response of the reference leg
are controls. See docs/flow_scale.md for the missing shape equation.
"""
from math import pi

import numpy as np
from numpy.polynomial.legendre import Legendre
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import brentq, minimize, root
from scipy.special import roots_legendre

from .gap_metric import require


def profile(y):
    """h=F/y^3 and three derivatives with respect to log y."""
    r = y*y
    a = r/(1+r)
    d = 4/pi/(1+r)**2
    h = 2/pi*(np.arctan(y)-y/(1+r))/y**3
    small = r < 1.e-3
    h[small] = (4/pi)*sum((j+1)*(-r[small])**j/(2*j+3) for j in range(7))
    h1 = d-3*h
    h2 = -4*a*d-3*h1
    return h, h1, h2, (24*a*a-8*a)*d-3*h2


class Chart:
    """Common quadrature for the phase equation and all energy derivatives."""

    def __init__(self, order, nodes):
        t, w = roots_legendre(nodes)
        t = pi*(1+t)/2
        x = self.x = np.tan(t/2)
        z, s = np.cos(t), np.sin(t)
        p = self.p = w*(1-z)/2
        basis = [Legendre.basis(i) for i in range(order)]
        P, P1, P2 = (np.array([b.deriv(k)(z) for b in basis]) for k in range(3))
        B = self.B = s*P
        Bt = z*P-s*s*P1
        B1 = self.B1 = (1+z)*Bt
        self.B2 = (-B-3*s*z*P1+s**3*P2)*(1+z)**2-s*(1+z)*Bt
        self.gram = (B1*p)@B1.T + (B*(2*p/x**2))@B.T

    def texture(self, c):
        """Kinetic cost and its log-c jet after solving the weak phase equation."""
        x, p = self.x, self.p
        s, z = 2*x*c/(x*x+c*c), (c*c-x*x)/(x*x+c*c)
        a, b = 2*s*z, 1-2*s*s                        # sin 2f, cos 2f
        D = np.array([s, -s*z, b*s])/x
        S = np.array([a, -2*s*b, -4*s*s*a+a*b])
        C = np.array([b, 2*s*a, -a*a-4*s*s*b])
        rhs = -(D*p)@self.B1.T - (S*(p/x**2))@self.B.T
        coeff = np.linalg.solve(self.gram, rhs[:2].T).T
        v = 12*c/(1+c)**3
        t = 1-3*c/(1+c)
        T = np.array([.5+v, v*t, v*(t*t-3*c/(1+c)**2)])
        T -= np.array([rhs[0]@coeff[0], 2*rhs[1]@coeff[0],
                       2*(rhs[2]@coeff[0]+rhs[1]@coeff[1])])/3
        return T, C, coeff[0]

    def sample(self, logs, coupling, drive):
        """Return values, gradients and Hessian in log(R/D), log(L/D), log c."""
        u, v, c = np.exp(logs)
        T, C, coeff = self.texture(c)
        h, h1, h2, h3 = profile(u*self.x)
        p = self.p
        J = p@(h/2+h1*C[0]/6)
        Ju, Jc = p@(h1/2+h2*C[0]/6), p@(h1*C[1]/6)
        Juu, Juc, Jcc = p@(h2/2+h3*C[0]/6), p@(h2*C[1]/6), p@(h1*C[2]/6)
        K1, K2 = T[0]/(2*u*u), .25/(v*v)
        Kc, Kcc = T[1:]/(2*u*u)
        dK = np.array([-2*K1, -2*K2, Kc])
        ddK = np.array([[4*K1, 0, -2*Kc], [0, 4*K2, 0], [-2*Kc, 0, Kcc]])
        t = u+v
        U = coupling*(u-v)**2/(4*u*v*t)
        dU = coupling*np.array([-1/(4*u)+u/t**2, -1/(4*v)+v/t**2, 0])
        cross = -2*u*v/t**3
        ddU = coupling*np.array([[1/(4*u)+u*(v-u)/t**3, cross, 0],
                                 [cross, 1/(4*v)+v*(u-v)/t**3, 0], [0, 0, 0]])
        dJ = np.array([Ju, 0, Jc])
        ddJ = np.array([[Juu, 0, Juc], [0, 0, 0], [Juc, 0, Jcc]])
        return dict(K=K1+K2, U=U, J=J, T=T[0], grad=dK+dU-drive*dJ,
                    hessian=ddK+ddU-drive*ddJ, mixed=dK+2*dU, coeff=coeff, dJ=dJ,
                    width_work=2*(K1+K2)+U, shear_work=-drive*Ju,
                    energy=K1+K2+U-drive*J)

    def residual(self, logs, drive, coeff):
        """Phase residual estimate and a compactified shape variation at fixed phase."""
        u, _, c = np.exp(logs)
        x, p = self.x, self.p
        g, dg, d2g = (coeff@b for b in (self.B, self.B1, self.B2))
        s, z = 2*c*x/(x*x+c*c), (c*c-x*x)/(x*x+c*c)
        df = s/x
        rhs = -4*c*x*(2*c*c+x*x-1)/((c*c+x*x)**2*(1+x*x))
        res = rhs+d2g+(2/x-4*x/(1+x*x))*dg-2*g/x**2
        test, dt = s*z, df*(1-2*s*s)
        work = p@((df+dg/3)*dt+(2*s*z+2*g*(1-2*s*s)/3)*test/x**2)/u**2
        work += drive*(p@(profile(u*x)[1]*2*s*z*test))/3
        return p@((x*res)**2)/6, work

    def solve(self, coupling, drive=None):
        """For drive=None locate contact with the zero energy level, locally."""
        def evaluate(y):
            H = np.exp(y[-1]) if drive is None else drive
            row = self.sample(y[:3], coupling, H)
            grad, hess = row["grad"], row["hessian"]
            if drive is not None:
                return grad, hess
            return (np.r_[grad, row["energy"]],
                    np.vstack([np.column_stack([hess, -H*row["dJ"]]),
                               np.r_[grad, -H*row["J"]]]))

        start = [1.8, 2.4, 2.2, 12] if drive is None else [1.2, 1.8, 2.5]
        sol = root(evaluate, np.log(start), jac=True, tol=2.e-11)
        require(sol.success and max(abs(sol.fun)) < 1.e-9, "stationary branch")
        H = np.exp(sol.x[-1]) if drive is None else drive
        logs = sol.x[:3]
        u, v, c = np.exp(logs)
        r = self.sample(logs, coupling, H)
        err, work = self.residual(logs, H, r["coeff"])
        K, U, B = r["K"], r["U"], H*r["J"]
        a = r["mixed"]
        eig = np.linalg.eigvalsh(r["hessian"])
        require(eig[0] > 0 and v > u and B > 0, "positive restricted curvatures")
        return dict(H=H, R_over_D=u, L_over_D=v, c=c, K=K, electric=U, tilt=B, energy=r["energy"],
                    width_work=r["width_work"], shear_work=r["shear_work"],
                    slip=2*coupling/(3*(u+v)**3), smallest_curvature=eig[0],
                    phase_residual_estimate=err, additional_shape_slope=work,
                    parent_log_slope=2*K+U-3*B,
                    parent_log_curvature_floor=9*B-4*K-U+a@np.linalg.solve(r["hessian"], a))

    def relax(self, count, drive, coupling, seed, linked):
        """Vary the whole radial shape in a finite basis, allowing both widths to move."""
        x, p = self.x, self.p
        B, dB = self.B[:count], self.B1[:count]
        factor = cho_factor(self.gram)
        c = seed["c"]
        f0 = 2*np.arctan(x/c) if linked else np.zeros_like(x)
        df0 = 2*c/(x*x+c*c) if linked else np.zeros_like(x)

        def evaluate(a, report=False):
            u = np.exp(a[0])
            v = brentq(lambda r: coupling*r*((r/(r+u))**2-.25)-.5, u, u+4/coupling)
            f, df = f0+a[1:]@B, df0+a[1:]@dB
            sin2, cos2 = np.sin(2*f), np.cos(2*f)
            rhs = -self.B1@(p*df)-self.B@(p*sin2/x**2)
            coeff = cho_solve(factor, rhs)
            g, dg = coeff@self.B, coeff@self.B1
            T = .5+p@(df*df+(1-cos2)/x**2)-rhs@coeff/3
            h, h1, h2, _ = profile(u*x)
            J = p@(h/2+h1*cos2/6)
            Ju = p@(h1/2+h2*cos2/6)
            K = T/(2*u**2)+.25/v**2
            U = coupling*(u-v)**2/(4*u*v*(u+v))
            E = K+U-drive*J
            gu = -T/u**2+coupling*(u/(u+v)**2-.25/u)-drive*Ju
            gf = (dB@(p*(df+dg/3))+B@(p*(sin2+2*g*cos2/3)/x**2))/u**2
            gf += drive*(B@(p*h1*sin2))/3
            if not report:
                return E, np.r_[gu, gf]
            crossing = None
            if linked:
                i = np.flatnonzero(f >= pi/2)[0]
                require(i > 0, "resolved core")
                def mid(y):
                    t = 2*np.arctan(y)
                    return 2*np.arctan(y/c)+np.sin(t)*np.polynomial.legendre.legval(
                        np.cos(t), a[1:])-pi/2

                crossing = brentq(mid, x[i-1], x[i])
            else:
                require(max(abs(f)) < pi/2, "unlinked comparison")
            return dict(energy=E, R_over_D=u, L_over_D=v, tilt=drive*J,
                        slip=2*coupling/(3*(u+v)**3), electric=U, K=K,
                        first_half_turn_over_R=crossing)

        start = np.r_[np.log(seed["R_over_D"]), np.zeros(count)]
        if not linked:
            start[1] = 1.
        fit = minimize(evaluate, start, jac=True, method="BFGS",
                       options={"gtol": 1.e-10, "maxiter": 800})
        require(max(abs(fit.jac)) < 2.e-7, "unresolved radial variations")
        return evaluate(fit.x, True)


def _display(row):
    return {k: None if x is None else ("0" if abs(x) < 1.e-10 else format(x, ".5g"))
            for k, x in row.items()}


def audit(prior):
    contact = prior["results"]["electric_contact"]
    A = float(contact["q_squared_over_Z"])
    M = float(contact["fixed_L_trials"]["e"]["mass_times_R"])
    require(A == 1/16 and M > 800 and contact["common_electric_field_retained"]
            and not contact["joint_dilation_stabilized_by_electrostatics"], "electric control")
    coupling, drive = M*A/(2*pi*pi), 16
    chart = Chart(64, 384)
    zero = chart.solve(coupling)
    branch = chart.solve(coupling, drive)
    coarse = Chart(32, 192).solve(coupling, drive)
    require(11 < zero["H"] < 12 and branch["energy"] < 0 and
            abs(branch["width_work"]-branch["shear_work"]) < 1.e-9 and
            branch["additional_shape_slope"] < -.05 and
            branch["phase_residual_estimate"] < coarse["phase_residual_estimate"]/5,
            "restricted equilibrium and omitted deformation")
    spread = float(prior["results"]["parent_support"]["normal"]["shape"]["spread_metric"])
    require(0 < spread < 1, "saved metric projection")
    rows = {}
    last = 0
    for n in (4, 8, 16, 32, 64):
        a, b = (chart.relax(n, drive, coupling, branch, linked) for linked in (True, False))
        require(a["first_half_turn_over_R"] > last and b["energy"] < a["energy"] < branch["energy"]
                and a["electric"] > 0 and a["tilt"] > 0, "shape relaxation")
        last = a["first_half_turn_over_R"]
        rows[str(n)] = dict(linked=_display(a), unlinked=_display(b),
                            energy_difference=format(a["energy"]-b["energy"], ".3g"))
    return {
        "scope": "slow charged contact on a local flat chart with prescribed weak axial shift",
        "m_times_D_control": str(M), "q_squared_over_Z": str(A), "drive_control": drive,
        "energy_unit": "1/(m D^2)", "normal_gap": 0, "compensation": "mobile unpolarized deficit",
        "local_zero_energy_crossing": _display(zero), "restricted_branch": _display(branch),
        "fixed_angular_parent_footprint": {
            "dlogD_dspread": format(-spread, ".9g"),
            "dE_dspread_at_restricted_branch": format(spread*branch["parent_log_slope"], ".6g"),
            "energy_transferred_to_cap_problem": False,
        },
        "phase_functions": 64, "quadrature_nodes": 384,
        "coarse_phase_residual_estimate": format(coarse["phase_residual_estimate"], ".5g"),
        "radial_relaxation": rows, "linked_radial_infimum_equals_unlinked_on_infinite_chart": True,
        "free_common_scale_log_curvature_at_stationarity": "-2(K+U)",
        "stationary_parent_derived": False, "stationary_full_texture_derived": False,
        "compact_parent_limit_established": False, "physical_prediction": False,
    }
