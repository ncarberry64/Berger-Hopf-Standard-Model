"""Rational bounds for the frozen two scalar directions. No reference values here."""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import permutations
from math import isqrt


def check(ok, label):
    if not ok:
        raise ValueError(label)


def val(x):
    check(type(x) in (Q, str, int), 'use exact integers, Fractions or decimal strings')
    return Q(x)


def rounded(x, ceil=False, places=64):
    f=10**places
    return Q(-((-x*f)//1) if ceil else (x*f)//1, f)


@dataclass(frozen=True)
class Ball:
    lo: Q
    hi: Q

    def __post_init__(self):
        object.__setattr__(self,'lo',val(self.lo))
        object.__setattr__(self,'hi',val(self.hi))
        check(self.lo<=self.hi,'reversed interval')

    def __neg__(self):
        return Ball(-self.hi,-self.lo)

    def __add__(self,x):
        x=box(x)
        return Ball(self.lo+x.lo,self.hi+x.hi)

    __radd__=__add__

    def __sub__(self,x):
        return self+-box(x)

    def __rsub__(self,x):
        return box(x)+-self

    def __mul__(self,x):
        x=box(x)
        y=[u*v for u in (self.lo,self.hi) for v in (x.lo,x.hi)]
        return Ball(min(y),max(y))

    __rmul__=__mul__

    def __truediv__(self,x):
        x=box(x)
        check(x.lo*x.hi>0,'division by a set meeting zero')
        return self*Ball(1/x.hi,1/x.lo)

    def __rtruediv__(self,x):
        return box(x)/self

    def coarse(self,digits=64):
        return Ball(rounded(self.lo,False,digits), rounded(self.hi,True,digits))

    def sqrt(self):
        check(self.lo>=0,'negative radicand')
        s=10**62
        return Ball(Q(isqrt((self.lo*s*s)//1),s),Q(isqrt((self.hi*s*s)//1)+1,s))

    def decimal(self,places=34):
        a=self.coarse(places)
        def show(q):
            z=abs(q)*10**places
            check(z.denominator==1,'decimal grid')
            w=str(z.numerator).zfill(places+1)
            return ('-' if q<0 else '')+w[:-places]+'.'+w[-places:]
        return [show(a.lo),show(a.hi)]


def box(x):
    return x if isinstance(x,Ball) else Ball(x,x)


def pi_enclosure():
    # Machin identity, truncating after an even number of alternating terms.
    def atan_inv(n):
        k=56
        a=sum(Q((-1)**i,(2*i+1)*n**(2*i+1)) for i in range(k))
        return Ball(a,a+Q(1,(2*k+1)*n**(2*k+1)))
    return (16*atan_inv(5)-4*atan_inv(239)).coarse()


def exp_negative(z):
    z=box(z).coarse()
    check(0<=z.lo<=z.hi<=16,'Taylor domain')
    def series(y):
        term=total=Q(1)
        for i in range(1,53):
            term*=(-y)/i
            total+=term
        return total-term*y/53,total
    low=series(z.hi/16)[0]
    high=series(z.lo/16)[1]
    b=Ball(low,high).coarse()
    for _ in range(4):
        b=(b*b).coarse()
    return b


def local(shape,slots):
    a=val(shape)
    check(a>0 and [tuple(row) for row in slots]==[(0,0),(5,2),(9,3)],'wrong family basis or shape')
    pi=pi_enclosure()
    costs=[k*(k+2)+(a*a-1)*(k-2*j)**2 for k,j in slots]
    check(costs==[0,34+a*a,90+9*a*a],'family costs')
    x,y=[exp_negative(cost/(4*pi)) for cost in costs[1:]]
    k=((x-y)/(1-y)).coarse()
    check(0<y.lo<=y.hi<x.lo<=x.hi<1 and 0<k.lo<=k.hi<Q(1,2),'ordered interpolation')
    return dict(pi=pi,mu_tau=x,e_tau=y,k=k)


def triangle(k,h,m,l):
    """Positive components are violated sides. x = (h,m,l) are *slot* magnitudes."""
    w=(k*h,box(m),(1-k)*l)
    return tuple(2*t-sum(w) for t in w)


def tradeoff(k,m,l,diagonal=0,kinetic=1,mu_error=0,e_error=0):
    """Sharp favorable off-diagonal distance for independent upper budgets.
    All additive bounds normalized by target tau and the lower kinetic multiplier.
    """
    k=box(k)
    m,l,b,K,dm,dl=map(val,(m,l,diagonal,kinetic,mu_error,e_error))
    residual=exclusion_margin(k,m,l,b,K,dm,dl)
    check((k-m-(1-k)*l).lo>=0,'nominal point must lie on the proven side')
    if residual.hi<=0:
        return box(0)
    h=1-K*(m+dm)
    check(h>0,'target separation')
    q=residual/(1+k)
    q=Ball(max(0,q.lo),q.hi)
    check(q.hi<h/2,'top spectral gap')
    return (q*(h-q)).sqrt()


def comparison(k,m,l):
    """Tests the fixed dimensionless targets after the intrinsic ratio calculation."""
    k=box(k)
    m,l=map(val,(m,l))
    check(0<l<m<1 and k.lo>0 and k.hi<Q(1,2),'ordered ratios and k')
    vals={'tau':Q(1),'mu':m,'e':l}
    cases={}
    for p in permutations(vals):
        diffs=triangle(k,*[vals[name] for name in p])
        worst=max(diffs,key=lambda v:v.lo)
        check(worst.lo>0,'cannot certify exclusion for '+str(p))
        cases[' '.join(p)]=worst
    g=k-m-(1-k)*l
    check(g.lo>0,'no reverse-triangle exclusion')
    check(all(v.lo>g.hi for key,v in cases.items() if key!='tau mu e'),'alternative ordering needs analysis')
    d=g/2
    eta=g/(k+m+(1-k)*l)
    ratio=k/(m+(1-k)*l)
    sep=min(1-m,m-l)
    # Exact off-diagonal-only threshold via spectral variance and the trace norm.
    A=1-m
    q=(g/(1+k)).coarse()
    offdiag=(q*(A-q)).sqrt()
    check(0<q.lo<=q.hi<A/2 and (m+q).lo>l,'ordered mixing witness')
    check((1-q).lo>(m+q).hi and (1-q).lo>0,'top slot')
    # trace and determinant of the 1-2 block and signed affine equality.
    for residual in ((1-q)+(m+q)-(1+m),(1-q)*(m+q)-q*(A-q)-m,
                     k*(1-q)-(1-k)*l-(m+q),k*(1-d)-(1-k)*(l+d)-(m+d),
                     k*(1-eta)-(1-k)*l*(1+eta)-m*(1+eta)):
        check(residual.lo<=0<=residual.hi and residual.hi-residual.lo<Q(1,10**58),'sharpness identity')
    cos=(m*m-k*k-(1-k)*(1-k)*l*l)/(2*k*(1-k)*l)
    check(cos.hi < -1,'phase boundary')
    mix=tradeoff(k,m,l)
    check(mix.lo<=offdiag.hi and offdiag.lo<=mix.hi,'independent mixing formulas')
    # Achievability witness for distance only. Never used to choose action coefficients.
    check((1-d).lo>(m+d).hi and m>l and (l+d).lo>0,'distance witness order')
    check((1-eta).lo>(m*(1+eta)).hi,'relative witness order')
    check(0<offdiag.lo<sep/2 and offdiag.lo>d.hi,'nontrivial mixing threshold')
    metrics=dict(frozen_mu_tau=box(m),frozen_e_tau=box(l),closest_mu_tau_at_fixed_e_tau=k-(1-k)*l,
                 gap=g,relative_gap=g/m,required_phase_cosine=cos,
                 normalized_operator_distance=d,minimax_relative_singular_change=eta,
                 kinetic_sqrt_condition_product_floor=ratio,kinetic_condition_product_floor=ratio*ratio,
                 target_min_separation=box(sep),off_diagonal_only_distance=offdiag,off_diagonal_slot_shift=q,
                 reference_max_k=(box(m)+l)/(1+l),
                 mixing_floor_at_diagonal_1e_5=tradeoff(k,m,l,diagonal='1e-5'),
                 mixing_floor_at_K_1_0005=tradeoff(k,m,l,kinetic='1.0005'),
                 mixing_floor_at_both=tradeoff(k,m,l,diagonal='1e-5',kinetic='1.0005'),
                 quadratic_coefficient_in_spacing_basis=g/(k*(1-k)))
    return metrics,cases


def exclusion_margin(k,m,l,norm_budget=0,condition_ratio=1,mu_error=0,e_error=0):
    """A positive lower endpoint excludes this additive plus kinetic budget.
    Errors widen the normalized target box. A budget has units of tau times
    the lower singular multiplier of the two kinetic square roots.
    """
    m,l,norm_budget,condition_ratio,mu_error,e_error=map(val,(m,l,norm_budget,condition_ratio,mu_error,e_error))
    check(min(norm_budget,mu_error,e_error)>=0 and condition_ratio>=1,'invalid budgets')
    check(1>m+mu_error and m-mu_error>l+e_error and l-e_error>0,'overlapping target slots')
    k=box(k)
    check(0<k.lo<=k.hi<Q(1,2),'coefficient order')
    return k-condition_ratio*(m+mu_error+(1-k)*(l+e_error))-2*norm_budget
