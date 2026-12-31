"""Torus-invariant electric contact and induction on the stationary linked pair."""
from fractions import Fraction as Q
from math import comb, sqrt

import numpy as np
from numpy.polynomial import Polynomial

from .circulation_moving import Linked
from .gap_metric import require

Y = Polynomial([Q(0), Q(1)])
Z = Polynomial([Q(1), Q(-1)])


def radial_series(column, left, right):
    """Freeze the represented binary amplitudes, then use exact polynomial arithmetic."""
    ans = Polynomial([Q(0)])
    for k, value in enumerate(column):
        scale = sqrt((2*k+left+right+1)*comb(k+left+right, right)/comb(k+right, right))
        p = sum(Y**i*(-Z)**(k-i)*comb(k+right, i)*comb(k+left, k-i)
                for i in range(k+1))
        ans += p*Q(float(value*scale))
    return ans


def mirror(p):
    return Polynomial([sum(a*comb(i, k)*(-1)**k for i, a in enumerate(p.coef) if i >= k)
                       for k in range(len(p.coef))])


def derivative(p):
    return Polynomial([k*a for k, a in enumerate(p.coef) if k])


def integral(p):
    return sum(a/Q(i+1) for i, a in enumerate(p.coef))


def finite_profile(a, c):
    """Return normalized density and first toroidal current coefficient of the exact trial."""
    up, down = a.spin(c)
    u, v = [radial_series(s, a.n, 0) for s in up.T]
    d, e = [radial_series(s, a.n+1, 1) for s in down.T]
    density = Y**a.n*(u*u+v*v+Y*Z*(d*d+e*e))
    norm = integral(density)
    j = Y**a.n*(u*u-v*v-Y*Z*(d*d-e*e))
    cross = Y**a.n*(u*d-v*e)*2
    one, two = j-Z*cross, j+Y*cross
    return (density-mirror(density))*(1/norm), (one+mirror(two))*(1/norm)


def half_pairing(a, b):
    return a*b+Y*Z*(b*derivative(a)-a*derivative(b))


def bernstein_floor(p):
    n = p.degree()
    return min(sum(p.coef[k]*Q(comb(i, k), comb(n, k)) for k in range(i+1))
               for i in range(n+1))

def pairing(y, e1, e2, de1, de2):
    """Local E dot curl E. Inputs are angular contravariant components and y derivatives."""
    return 2*(e1*e2+y*(1-y)*(e2*de1-e1*de2))


def limits(dipole, lam, hand=.5, capacity=2.):
    """Necessary bounds given a uniform initial-to-final lower bound on absolute dipole."""
    require(0. < dipole <= 1. and 0. < hand < 1. and lam > 0. and capacity >= 0.,
            "dipole, handedness and current assumptions")
    box = (1-hand)/4+(1-hand)**2/(12*(1+hand))
    energy = lam*dipole**2*hand/(8*box)
    electric = lam*.5*sqrt(hand/box)*(1.5**1.5)*(dipole/2)**2
    duration = np.pi/2+max(0., lam*capacity/(2*electric)-1)
    return dict(absolute_dipole_floor=round(dipole, 10), normalized_hand_floor=2*hand,
                projected_current_capacity=capacity, hopf_electric_lower=round(electric, 12),
                electric_energy_lower=round(energy, 12), duration_upper=round(duration, 10))


def audit(electron, circulation, prepared=None):
    if prepared is None:
        from .circulation_streams import response
        a = Linked(electron, 5)
        data = response(a, a.lam/3)
    else:
        a, data = prepared
    f, state, _, _, c = data
    old = circulation["results"]["joint"]
    rho, j = finite_profile(a, c)
    w = half_pairing(j, mirror(j))
    current = float(2*integral(Y*j))
    dipole = float(integral((Y-Q(1, 2))*rho))
    require(a.n == 5 and abs(old["hopf_current"]-current) < 1.e-9 and
            abs(old["charge_contrast"]-a.contrast(c)) < 1.e-8 and
            abs(dipole-a.w@((a.y-.5)*f["charge"])) < 1.e-10, "same moving profile")
    require(bernstein_floor(j) > Q(19, 100) and bernstein_floor(w) > Q(9, 100),
            "positive induction on the entire represented profile")
    scale = 1+a.lam*state[0]/3
    kinetic = a.w@(f["energy"]-f["field"]-a.mu*scale*f["scalar"])
    trials = [limits(.70, a.lam, hand) for hand in (.25, .5, .75, .90, .99)]
    require(kinetic > 0. and dipole > .70 and trials[1]["duration_upper"] < 2*np.pi,
            "optical preparation and contact limit")
    return dict(status="local handed induction and conditional torus-invariant lifetime bounds",
                assumptions=["same conformal optical chart and Maxwell coefficient",
                             "binary polynomial trial from the stationary moving pair",
                             "common mass rotation at launch, no added transverse Maxwell field",
                             "duration bound assumes no extra turn between axes and sustained dipole",
                             "absolute projected current bounded by the two carrier units"],
                phase_power=a.n, order=a.order, initial_dipole=round(dipole, 10),
                normalized_launch_angular_current_floor=.19,
                normalized_launch_half_pairing_floor=.09,
                normalized_mean_pairing_coefficient=round(float(2*integral(w)), 11),
                initial_spatial_energy=round(kinetic, 10),
                duration_tests=trials, half_hand=trials[1],
                periodic_nonzero_torus_contact_possible=False,
                intrinsic_twist_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
