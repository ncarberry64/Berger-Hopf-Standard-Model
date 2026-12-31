"""Conditional change of an electric circulation domain and a separate slit control."""
from functools import lru_cache
from math import cos, log, pi

import numpy as np
from numpy import cos as c, sin as s
from scipy.optimize import brentq

from .gap_metric import require
from .spike_flow import K

END = pi/6
TOTAL = 25*pi*pi/4


def ratio(t, sign):
    return (2*c(2*t)+sign*s(2*t))/c(t)


def fold(tilt=0.):
    level = (1+abs(tilt)**(2/3))**1.5
    return brentq(lambda t: ratio(t, -1)-level, 0., END, xtol=1.e-15)


@lru_cache(None)
def rule(order):
    x, w = np.polynomial.legendre.leggauss(order)
    return (x+1)/2, w/2


def section(t, sign, inner, order=80):
    """Area, energy, outward Poynting flux and gain by boundary motion."""
    a, p = c(t), s(t)
    r = ratio(t, sign)
    if inner and r <= 1:
        return np.zeros(4)
    db = -4*s(2*t)+2*sign*c(2*t)
    dr = (db+p*r)/a
    v, w = rule(order)
    limit = np.arccos(2/r-1) if inner else pi
    x = limit*s(pi*v/2)
    dx = 4*limit*pi/2*c(pi*v/2)*w  # four reflected quarters
    if inner:
        h = 2*s(x/2)**2*r*s((limit+x)/2)*s((limit-x)/2)
    else:
        h = 2*c(x/2)**2*(1+r*s(x/2)**2)
    y = 2*np.arcsin(np.sqrt(h/4))
    hx = s(x)*(r*c(x)-1)
    b0 = -p*c(x)-db*c(2*x)/4
    # Integrate u analytically from 0 to y.
    radial = ((a*hx)**2+b0**2)*y-4*b0*p*s(y)
    energy = (radial+4*a*a*(y/2-s(2*y)/4)+4*p*p*(y/2+s(2*y)/4))/2
    b = b0-2*p*c(y)
    u = ((a*hx)**2+(2*a*s(y))**2+b*b)/2
    out = b*a*(2*s(y)+hx*hx/(2*s(y)))
    sweep = u*dr*s(x)**2/(4*s(y))
    return np.array([dx@y, dx@energy, dx@out, dx@sweep])


def transfer(sign, inner, order):
    end = fold() if inner and sign == -1 else END
    v, w = rule(order)
    terms = np.array([section(end*(1-z*z), sign, inner, order) for z in v])
    _, _, flux, sweep = (2*end*w*v)@terms
    a, u = section(0., sign, inner, order)[:2]
    b, h = section(END, sign, inner, order)[:2]
    require(abs(h-u+flux-sweep) < 2.e-9, "integrated moving energy balance")
    return dict(area_initial=a, area_final=b, initial=u, final=h,
                outward=flux, change_from_boundary=sweep, gain=h-u)


def levels(sign, order):
    inside, common = [transfer(sign, inner, order) for inner in (True, False)]
    return dict(individual_sum=inside, common=common,
                remainder_inside_gain=common["gain"]-inside["gain"],
                exterior_gain=-common["gain"])


def closure(saved, prior):
    """Join at fixed outer tips or fixed length, using the saved balanced period."""
    gap = prior["results"]["gap"]["balanced"]
    require(gap["forward"] == gap["backward"] > 0, "balanced streams")
    row = saved["results"]["period"]["cases"]["balanced_net_gap"]
    a, b = row["a"], row["b"]
    require(abs(row["through"]) < 1.e-12, "stationary gap flux")
    def work(end):
        return -2*log(cos(K*end))/K-row["excess_energy"]
    require(work(b) > 0 > work(b-a), "path dependence")
    return dict(a=a, b=b, start=row["excess_energy"], counterflow_each=gap["forward"],
                fixed_outer=work(b), fixed_length=work(b-a))


def tidy(obj):
    if isinstance(obj, dict):
        return {k: tidy(v) for k, v in obj.items()}
    return float(format(obj, ".10g"))


def audit(saved, prior, horizon):
    require(horizon["Gamma_BH"] is None, "changed horizon transfer status")
    report = dict(total=TOTAL, end=END, merger=fold(), tilted_loss=fold(1/8),
                  balanced_slit=closure(saved, prior))
    for sign, name in [(-1, "merge"), (1, "retain")]:
        low, high = [levels(sign, n) for n in (56, 96)]
        for region in ["individual_sum", "common"]:
            for k, value in high[region].items():
                require(abs(value-low[region][k]) < 2.e-9, "resolution agreement")
        report[name] = high
    require(report["merge"]["individual_sum"]["final"] == 0
            and report["retain"]["individual_sum"]["final"] > 0, "orientation")
    return tidy(report)
