"""One spatial pair, arbitrary relative phase. See docs/bubble_geometry.md."""
import mpmath as mp

from .bubble_geometry import shape, enclosed
from .phase_bounds import check


def joint(t, c, x, y, h, q=-1, sign=1):
    """Charge, canonical angular content, R I, R² circulation, R V T00 at A=0 split by mass."""
    check(abs(x*x+y*y+h*h-1) < 128*mp.eps, "signed pure occupation")
    g = shape(t, c)
    t, c = map(mp.mpf, (t, c))
    w = 1-t/4
    u = mp.sqrt(1-c*c)
    l = mp.sqrt(w*w-t*t*c*c)
    Q, J = enclosed(t, c, q, sign)
    return {
        "charge": h*Q, "canonical_angular": h*J,
        "R_flux": -4*q*y*u**3*l/mp.pi,
        "R2_loop": 2*q*sign*x*u**2*l/mp.pi,
        "mass_coefficient": 2*h*g["mean"],
        "kinetic": x*(3*l+t*w*u*u/l),
    }


def radial_rate(t, c, x, h, mu, qa, sin2):
    """R V/(2q) times radial current derivative for y=0 on an unshifted round slice."""
    g = shape(t, c)
    t, c = map(mp.mpf, (t, c))
    check(abs(c) < 1 and 0 <= sin2 <= 1, "angles for the local radial equation")
    w, d = 1-t/4, 1+3*t/4
    l, u = mp.sqrt(w*w-t*t*c*c), mp.sqrt(1-c*c)
    return u*(h*(d+2*w)-2*mu*x*l)-2*h*qa*sin2*g["mean"]/u


def audit(p, prior):
    with mp.workdps(48):
        mu, z = p.radius*p.masses[2], sum(p.kinetic)
        q = mp.mpf(prior["results"]["twist"]["controls"]["q"])
        check(q == -1 and z > 0, "same charge and Maxwell scale")
        # w < 4/3 and d < 8/5, valid even with the best sign of the axial field.
        eps = q*q*mp.mpf(4)/(18*mp.pi**2*z)
        check(eps < 1, "positive lower bound for the restoring denominator")
        cap = 4/(3*mp.pi)*8/5*mu/(1-eps)
        check(cap < mp.mpf(".00031"), "joint northern charge bound")
        t, c = mp.mpf(".5"), mp.mpf(0)
        w, d = 1-t/4, 1+3*t/4
        x, y, h = (mp.mpf(i)/13 for i in (3, 4, 12))
        case = joint(t, c, x, y, h)
        fac = q*q/(4*mp.pi**2*z)
        xmax = 2*mu*w/(d+2*w-4*fac*w*w/3)
        check(xmax > 0 and xmax*4*d/(3*mp.pi) < cap, "fixed shape bound")
        check(radial_rate(t, c, 1, 0, mu, fac*w, 0) < 0
              and radial_rate(t, c, 0, 1, mu, 0, 1) > 0,
              "pure endpoints fail pointwise stationarity")

        def fmt(v):
            return mp.nstr(v, 17)
        return {
            "scope": "one signed occupation, fixed unshifted round metric, no applied magnetic field",
            "example": {"t": "1/2", "c": "0", "x_y_h": ["3/13", "4/13", "12/13"],
                        **{k: fmt(v) for k, v in case.items()}},
            "necessary_for_stationary_enclosed_charge_at_every_cut": {
                "absolute_northern_charge_over_q_upper_bound": fmt(cap),
                "absolute_h_over_x_bound_at_t_half": fmt(xmax),
            },
            "stationary_local_current_possible_in_this_pair": False,
            "first_missing_angular_dependence_in_radial_rate": "P2(cos(theta))",
            "material_transmission_probability_determined": False,
        }
