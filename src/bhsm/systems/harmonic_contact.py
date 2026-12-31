"""Two positive stationary preparations with equal angular powers on the orbit square."""
import numpy as np
from scipy.optimize import least_squares
from scipy.special import eval_legendre, roots_legendre

from . import association_rest, coupled_response, electron_sky, reciprocal_flow
from .gap_metric import require
from .selection_rays import sky


# Exploratory pairs retained, including comparisons with no sign reversal.
FIRST = (0, 5)
SECONDS = ((0,7),(0,9),(2,7),(6,1),(8,1),(2,9),(8,3),(0,11),(10,1))
EXAMPLE = (6, 1)


def grid(state, bath, order):
    t,w = roots_legendre(order)
    p,q = np.meshgrid(t,t,indexing="ij")
    f = bath-state[3].signed((p+q)/2,(p-q)/2)
    return p,q,np.outer(w,w)/4,f


def construct(state, bath, order, second):
    """Reverse two coefficients together. Determine both from inventory alone."""
    p,q,w,f = grid(state,bath,order)
    keys = FIRST,second
    require(all(i%2==0 and j%2==1 and abs(i-j)>4 for i,j in keys), "invisible through degree four")
    modes = np.array([eval_legendre(i,p)*eval_legendre(j,q) for i,j in keys])
    scales = np.array([(2*i+1)*(2*j+1) for i,j in keys])
    old = scales*np.sum(w*f*modes,axis=(1,2))
    safe = bath-state[3].bath
    cap = .4*(safe-sum(abs(old)))
    require(cap>0 and np.min(f)>=safe, "positive initial lower bound")

    def delta(change):
        return np.sum(w*f**.75*np.expm1(.75*np.log1p(change/f)))

    def system(u):
        return np.array([delta(np.einsum("i,ijk->jk",s*u-old,modes)) for s in (1,-1)])*1.e4

    for seed in ([10.,15.],[2.,-14.],[0.,15.],[25.,-20.],[20.,5.],[10.,50.]):
        fit = least_squares(system,seed,bounds=(-cap,cap),gtol=1.e-12,xtol=1.e-13,ftol=1.e-13)
        if max(abs(system(fit.x)))<1.e-8 and min(abs(fit.x))>1.e-4:
            break
    else:
        raise ArithmeticError("inventory matching failed")
    pair = fit.x*np.sign(fit.x[0])
    result = {}
    columns = []
    for name,s in (("plus",1),("minus",-1)):
        change = s*pair-old
        coef = np.zeros((1+second[0],1+max(second[1],5)))
        for key,value in zip(keys,change):
            coef[key] = value
        pop = electron_sky.Population(state[3],coef)
        field = bath-pop.signed((p+q)/2,(p-q)/2)
        observed = scales*np.sum(w*field*modes,axis=(1,2))
        floor = safe-sum(abs(change))
        require(floor>0 and np.min(field)>=floor,"positive over entire orbit square")
        require(max(abs(observed-s*pair))<1.e-9, "measured signed coefficients")
        columns.append(pop)
        result[name] = dict(floor=floor,coefficients=observed,delta=change,
                            inventory_delta=delta(field-f),energy_delta=np.sum(w*(field-f)),
                            normalized_inventory=np.sum(w*(field/np.sum(w*f))**.75))
    return columns,dict(orders=keys,quadrature=order,base=old,
                        base_inventory=np.sum(w*(f/np.sum(w*f))**.75),**result)


def moments(pop):
    """Independent local sky probes include every monomial through degree four."""
    (r,v,t),w = sky(38)
    probes = np.stack([r**i*v**j*t**(n-i-j) for n in range(5)
                       for i in range(n+1) for j in range(n-i+1)])*w
    result = 0.
    for y in (0.,.07,.26,.5,.78,.95,1.):
        x,z = np.sqrt(y)*v,np.sqrt(1-y)*t
        result = max(result,max(abs(probes@(pop.signed(x,z)-pop.base.signed(x,z)))))
    return result


def controls(a,state):
    bath = 4.5/a.lam
    screened = []
    for second in SECONDS:
        pops,case = construct(state,bath,64,second)
        case["crossing"] = [association_rest.study(pop,bath,48)["moment"]["crossing"] for pop in pops]
        screened.append(case)
    pops,record = construct(state,bath,128,EXAMPLE)
    coarse = screened[SECONDS.index(EXAMPLE)]
    require(max(abs(coarse["plus"]["coefficients"]-record["plus"]["coefficients"]))<1.e-7,
            "inventory match refinement")
    for key,pop in zip(("base_flow","plus_flow","minus_flow"),[state[3],*pops]):
        record[key] = association_rest.study(pop,bath,72)
        if key!="base_flow":
            record[key]["moment_error"] = moments(pop)
    return pops,dict(exploration=screened,selected=record)


def audit(raw):
    a,state = coupled_response.fp.ec.build(raw["electron"],raw["circulation"])
    pops,report = controls(a,state)
    for name,pop in zip(("plus","minus"),pops):
        current = (*state[:3],pop,state[4])
        scans = []
        for order in reciprocal_flow.ORDERS[1:]:
            row,z = reciprocal_flow.scan(a,current,raw,order)
            scans.append(row)
            print(name,order[0],z,flush=True)
        row,z = reciprocal_flow.scan(a,current,raw,reciprocal_flow.REFINED,z)
        print(name,"targeted",z,flush=True)
        report[name] = scans+[row]
    return report
