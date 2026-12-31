"""Can a round, constraint-balanced overlap supply both saved circulation regions?"""
from math import comb, sqrt

import numpy as np
from numpy.polynomial import Chebyshev, Polynomial
from scipy.special import binom, roots_legendre

from . import formation_gravity as fg
from .gap_metric import require


def pair(y, energy):
    """Signed pair energy and angular momentum densities in normalized dy."""
    c = (1-energy)/12
    require(-1 <= c <= -.9999, "comparison phases")
    f = 2772*(y*(1-y))**5
    def j(p):
        return f*(-1+(26-14*c)*p-26*(1-c)*p*p)
    return energy*f, j(y), -j(1-y)


def inventory(total, energy, n):
    """Direct quadrature and an independent Taylor lower bound."""
    u, w = roots_legendre(n)
    w = w/2
    y = (1+u)/2
    e, j, k = pair(y,energy)
    m = np.sqrt(j*j/y+k*k/(1-y))
    a = total-e
    axis = 3*m
    I = a[:,None]-axis[:,None]*u
    direct = w@(I**.75@w)
    # |j/f|<=15 from the endpoints and vertex, f/sqrt(y)<=2772/512.
    span = 3*sqrt(2)*15*2772/512
    require(total-13*2772/1024-span>1040, "positive uniform floor")
    require(total+span<1767, "uniform upper bound")
    ref = total-energy
    r = .27
    require((13*(2772/1024-1)+span)/ref < r, "Taylor argument")
    def moment(k):
        return sum(comb(k,t)*(energy-e)**(k-t)*axis**t/(t+1)
                   for t in range(0,k+1,2))@w/ref**k
    tail = abs(binom(.75,5))*moment(4)*r/(1-r)
    lower = ref**.75*(1+sum(binom(.75,t)*moment(t) for t in (2,3,4))-tail)
    return dict(direct=direct, lower=lower, tail=ref**.75*tail,
                angular=[w@j,w@k], energy=w@e, sampled_min=np.min(a-axis))


def witness():
    """Bound the angular average of (1-.016u+.033u²)^-3 from above."""
    d = Polynomial([0.,.016,-.033])
    r = .049
    integrated = sum(comb(k+2,2)*(d**k) for k in range(13)).integ()
    return (integrated(1)-integrated(-1))/2 + 105*r**13/(1-16*r/14)


def target(a, state, cut, n):
    """Reconstruct normal-frame moments independently on the saved cap."""
    require(.5 < cut < 1, "disjoint reflected regions")
    bath = 4.5/a.lam
    S = 1+(a.lam/3)*state[1][0]
    fields = state[2]
    t, w = roots_legendre(n)
    y = cut+(1-cut)*(1+t)/2
    def read(v):
        return Chebyshev.fit(a.y,v,2*a.field_order,domain=[0.,1.])(y)
    values = np.array([bath-read(fields["energy"]),
                       np.sqrt(y)*read(fields["flow1"]/np.sqrt(a.y)),
                       bath/3-read(fields["p11"])])
    moments = values@((1-cut)*w/(2*(1+read(S-1))))
    cost = moments[0]-witness()**(1/3)*(moments@np.array([1.,-.016,.033]))
    return dict(cut=cut, moments=moments, cost=cost, total_cost=2*cost,
                volume=a.w@S**3, energy=a.w@((bath-fields["energy"])/S),
                equator_occupied=float(Chebyshev.fit(a.y,fields["energy"],2*a.field_order,
                                                     domain=[0.,1.])(.5)))


def directional_check():
    """First stress change in the common initial normal frame, per unit epsilon/gamma."""
    x, basis = fg.frame(.4,1.2,.74)
    v, w = fg.sky()
    V = v@basis
    result = {}
    for name, T in fg.tensors().items():
        h, grad, q = fg.geometry(x,basis,T)
        derivative = v@grad
        cubic = np.einsum("ai,aj,ak,ijk->a",V,V,V,T)
        f0 = -5*derivative-25*cubic
        rate = -15*h-45*np.sum((V@(T@x))*V,axis=1)
        initial = max(abs(w@f0),max(abs((w*f0)@v)),np.max(abs(v.T@((w*f0)[:,None]*v))))
        stress = v.T@((w*rate)[:,None]*v)
        require(initial<1.e-12 and np.max(abs(stress+q))<1.e-12,"angular moments")
        result[name] = dict(initial=initial, stress_slope=stress, hessian_error=np.max(abs(stress+q)))
    return result


def compare(a, state, cut, trials):
    gamma = a.lam/3
    total = 1.5/gamma-state[1][-1]
    ref = target(a,state,cut,64)
    error = max(abs(ref["moments"]-target(a,state,cut,96)["moments"]))
    require(error < 1.e-9, "target quadrature")
    v, E, d = ref["volume"],ref["energy"],ref["cost"]
    ceiling = (E-2*d)**.75*v**.25
    # Double both coordinate widths as a sensitivity test on the same
    # profile. Never add this cost to that of the nested, narrower caps.
    wide = target(a,state,2*cut-1,64)
    require(np.max(abs(wide["moments"]-target(a,state,2*cut-1,96)["moments"]))<1.e-9,
            "wide region quadrature")
    # A signed amplitude bound chosen as a control. No measured input.
    epsilon = .0005
    # Every real symmetric trace-free cubic with <H^2>=1/8 has
    # Frobenius norm 2, hence |5 DH + 25 H(v)| <= 80.
    loss = 3/32*(1040-80*epsilon/gamma)**(-1.25)*62.5*(epsilon/gamma)**2
    q = 2*epsilon/gamma
    loss_min = 3/32*(1767+80*q)**(-1.25)*62.5*q*q
    loss_max = 3/32*(1040-80*q)**(-1.25)*62.5*q*q
    require(1040-80*q>0, "both signs remain positive")
    runs = {}
    for name, trial in trials.items():
        energy = trial["energy"]
        raw = inventory(total,energy,64)
        check = inventory(total,energy,96)
        require(abs(raw["direct"]-check["direct"]) < 1.e-10, "launch quadrature")
        require(raw["lower"] <= raw["direct"], "inventory bound")
        require(np.max(abs(np.array(raw["angular"])-[5,-5])) < 1.e-10, "axis charges")
        rows = []
        for change in (0., loss):
            N = raw["lower"]-change
            allowance = E-N**(4/3)*v**(-1/3)
            rows.append(dict(inventory_lower=N, excess_over_ceiling=N-ceiling,
                             allowance_upper=allowance, minimum_extra_energy=2*d-allowance,
                             minimum_volume_fraction=N**4/((E-2*d)**3*v)-1))
        lower_N = raw["lower"]-loss_max
        upper_N = raw["lower"]+2*raw["tail"]-loss_min
        lo = E-upper_N**(4/3)/v**(1/3)
        hi = E-lower_N**(4/3)/v**(1/3)
        extra = dict(allowance=[lo,hi], narrow_witness_margin_lower=lo-2*d,
                     wide_gap_lower=wide["total_cost"]-hi)
        runs[name] = dict(energy=energy, equator=2772*energy/1024, inventory=raw,
                          quadrature_change=abs(raw["direct"]-check["direct"]), tests=rows,
                          doubled_cubic=extra)
    return dict(total=total, gamma=gamma, target=ref, moment_change=error, runs=runs,
                initial_direction_check=directional_check(),
                wider_target=wide, doubled_cubic=2*epsilon, doubled_loss=[loss_min,loss_max],
                two_region_ceiling=ceiling, cubic_limit=epsilon, inventory_loss_upper=loss)
