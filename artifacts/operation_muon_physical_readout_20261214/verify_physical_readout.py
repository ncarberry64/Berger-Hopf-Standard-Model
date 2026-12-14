"""Reconcile the held muon ledger and verify the two-probe soft-limit test.

Uses exact rationals for the recovery calculation. No experimental target.
"""
import sys
if not (sys.flags.isolated and sys.flags.no_site and __debug__):
    raise SystemExit("Use python -I -S without optimization")
import hashlib
import json
import math
from fractions import Fraction as Q
from decimal import Decimal as D, getcontext
from pathlib import Path

getcontext().prec=105
root=Path(__file__).resolve().parent
def sha(b):
    return hashlib.sha256(b).hexdigest()

ledger=(root/"SOURCE_LEDGER.json").read_bytes()
src=json.loads(ledger)
def evidence(key):
    data=(root.parent/key/"RESULT.json").read_bytes()
    assert sha(data)==src["predecessor_sha256"][key]
    r=json.loads(data)
    assert r["passed"] and r["physical_anomaly"] is None and r["total_uncertainty"] is None
    return r

probe=evidence("operation_muon_transverse_probe_20261214")
scalar=evidence("operation_muon_scalar_transfer_20261214")
L=src["local_ledger"]
rows=L["rows"]
included=[r for r in rows if r["in_subtotal"] is True]
missing=[r for r in rows if r["in_subtotal"] is not True]
assert len(included)==8 and len(missing)==2
assert len(set(r["component"] for r in rows))==len(rows)
assert all(r["a_mu"] is None for r in missing)
assert all(L[k] is None for k in ("physical_a_mu","physical_g_mu","full_native_allowance",
    "total_uncertainty","weak_full_bosonic_remaining","weak_quark_Hgamma_HZ_remaining"))
assert probe["physical_guard"]==scalar["guard"]=="2e-10"
assert scalar["native_signed_projection"] is None
assert scalar["protected_calibrated_subtotal"]==L["subtotal"]
assert not scalar["guard_applied_to_full_state"]
a0=D(L["subtotal"])
g0=D(L["g_subtotal"])
added=sum(D(r["a_mu"]) for r in included)
assert abs(a0-added)<=D.from_float(math.ulp(float(a0)))
assert math.fsum(float(r["a_mu"]) for r in included)==float(a0)
# Validate the exact archived binary64 result. The decimal display rounds
# independently, so decompose its effect from the binary calculation.
ba,bg=map(D.from_float,(float(a0),float(g0)))
assert g0==D(repr(2*(1+float(a0)))) and a0==D(repr(float(a0)))
assert abs(bg-2*(1+ba))<=D.from_float(math.ulp(float(g0)))/2
assert g0-2*(1+a0)==(g0-bg)+(bg-2*(1+ba))+2*(ba-a0)
assert L["HVP_HLbL_cross_covariance"] is None
smin,smax=map(D,L["hadronic_sigma_interval"])
sHL=D(L["HLbL_sigma"])
sVP=(smin+smax)/2
assert abs((smax-smin)/2-sHL)<D("1e-25")
assert smax>smin>0 and sVP>sHL
# Cauchy extremes are attainable for these two marginals alone.
for rho,target in [(D(-1),smin),(D(1),smax)]:
    assert abs((sVP*sVP+sHL*sHL+2*rho*sVP*sHL).sqrt()-target)<D("1e-25")

# Recover the two dimensionless nonzero nodes from the prior null polynomial.
p=probe["soft_sampling"]
assert p["evaluation_rank"]==2 and p["zero_transfer_value"]==1
c0,c1,c2=(Q(str(x)).limit_denominator(10**6) for x in p["coefficient_witness"])
def exact_root(q):
    s=Q(math.isqrt(q.numerator),math.isqrt(q.denominator))
    assert s*s==q
    return s
disc=exact_root(c1**2-4*c0*c2)
a,b=((-c1+sgn*disc)/(2*c2) for sgn in (-1,1))
assert (a,b)==(4,9)
assert c0==1 and c1==-1/a-1/b and c2==1/(a*b)
assert p["all_n1_error"]<1e-13

# Ascending coefficient tuples for polynomials over Q.
def plus(*terms):
    return tuple(sum((t[i] for t in terms if i<len(t)),Q(0))
                 for i in range(max(map(len,terms))))
def times(x,y):
    out=[Q(0)]*(len(x)+len(y)-1)
    for i,m in enumerate(x):
        for j,n in enumerate(y):
            out[i+j]+=m*n
    return tuple(out)
def scale(c,x):
    return tuple(c*m for m in x)
def value(x,u):
    return sum((c*u**i for i,c in enumerate(x)),Q(0))

# The exact high-energy obstruction. For every choice of five distinct
# positive supports, the numerator has degree two, denominator degree five.
# The diagnostic support positions are generated from the two nodes. They
# are algebraic test points only and never enter a physical result.
def dispersion_check(support):
    assert len(set(support))==len(support)==5 and min(support)>0
    numerator=(c0,c1,c2)
    weights=[]
    partial=(Q(0),)*5
    for sj in support:
        product=(Q(1),)
        for sk in support:
            if sk!=sj:
                product=times(product,(Q(1),1/sk))
        w=value(numerator,-sj)/value(product,-sj)
        weights.append(w)
        partial=plus(partial,scale(w,product))
    assert partial==(*numerator,0,0)
    assert min(weights)<0<max(weights)
    def read(z):
        return sum(w*s/(s+z) for w,s in zip(weights,support))
    assert (read(0),read(a),read(b))==(1,0,0)
    for power in (1,2):
        assert sum(w*s**power for w,s in zip(weights,support))==0
    return True
assert dispersion_check([a+(b-a)*i/6 for i in range(1,6)])
assert dispersion_check([b+i*(b-a) for i in range(1,6)])

# Sharp minimax certificate for two hypothetical *physical* samples and
# a positive threshold l. Prove identities in t=sqrt((l+a)/(l+b)).
# With U=b*t^2-a, V=1-t^2, the common denominator is
# J=ab*V^2+2U[2U+(a+b)V+2(b-a)t]. No choice of l is required.
U=(-a,Q(0),b)
V=(Q(1),Q(0),Q(-1))
R=(Q(0),b-a)
star=plus(U,R)
H=plus(scale(2,star),scale(a+b,V))
J=plus(scale(a*b,times(V,V)),scale(2,times(U,H)))
E=scale(a*b,times(V,V))
X=scale(2*b/(b-a),times(H,plus(U,scale(a,V))))
Y=scale(-2*a/(b-a),times(H,plus(U,scale(b,V))))
zero=(Q(0),)*5
assert plus(times(R,R),scale(-1,times(plus(U,scale(a,V)),plus(U,scale(b,V)))))==zero
# Coefficients in sigma of J*(sigma+a)*(sigma+b)*r(sigma).
r0=scale(a*b,J)
r1=plus(scale(a+b,J),scale(-b,X),scale(-a,Y))
r2=plus(J,scale(-1,X),scale(-1,Y))
# E/J + r(sigma) = 2(E/J)(sigma-star/V)^2 / [(sigma+a)(sigma+b)].
assert plus(r0,scale(a*b,E))==scale(2*a*b,times(star,star))
assert plus(r1,scale(a+b,E))==scale(-4*a*b,times(V,star))
assert r2==E
# E/J - r(sigma) = 2(E/J)(H/V)(sigma-U/V) / [(sigma+a)(sigma+b)].
assert plus(scale(a*b,E),scale(-1,r0))==scale(-2*a*b,times(H,U))
assert plus(scale(a+b,E),scale(-1,r1))==scale(2*a*b,times(H,V))
assert value(E,exact_root(a/b))==value(J,exact_root(a/b))
assert value(E,1)==0 and value(J,1)>0

# Independent signed dual on increasingly long finite supports.
def dual_test(t):
    l=value(U,t)/value(V,t)
    m=value(star,t)/value(V,t)
    e=value(E,t)/value(J,t)
    x=value(X,t)/value(J,t)
    y=value(Y,t)/value(J,t)
    assert 0<l<m and x>0>y and 0<e<1
    def row(s):
        return (s/(s+a),s/(s+b))
    def det(x,y):
        return x[0]*y[1]-x[1]*y[0]
    attained=[]
    for n in (2,32,2**36):
        supp=(l,m,m*n)
        A,B,C=map(row,supp)
        w=(det(B,C),-det(A,C),det(A,B))
        assert w[0]>0>w[1] and w[2]>0
        w=tuple(d/sum(map(abs,w)) for d in w)
        assert sum(map(abs,w))==1
        for f in zip(A,B,C):
            assert sum(r*s for r,s in zip(w,f))==0
        attained.append(sum(w)/e)
        for s in supp:
            r,h=row(s)
            assert abs(1-x*r-y*h)<=e
    assert 0<attained[0]<attained[1]<attained[2]<1
    return attained[-1]
# Arbitrary interior fractions test the symbolic identity only.
checks=[dual_test((1-q)*exact_root(a/b)+q) for q in (Q(1,5),Q(1,2),Q(4,5))]
assert min(checks)>Q(9999999,10000000)
result=dict(passed=True,source_sha256=sha(ledger),
    classification="CALIBRATED_SUBTOTAL_AND_CONDITIONAL_SOFT_LIMIT_TEST",
    included_count=len(included),still_uncomputed=[r["component"] for r in missing],
    prior_calibrated_subtotal=dict(a=str(a0),g=str(g0),
        signed_sum_of_printed_a_inputs=str(added),decimal_difference=str(added-a0),
        exact_g_from_printed_subtotal=str(2*(1+a0)),
        physical_prediction=False),
    hadronic_two_source_only=dict(a_standard_uncertainty_range=[str(smin),str(smax)],
        g_standard_uncertainty_range=[str(2*smin),str(2*smax)],
        complete_error_budget=False),
    soft_test=dict(dimensionless_nodes=[int(a),int(b)],physical_momentum_map_established=False,
        exact_probe_null=True,zero_transfer_change_per_unit=1,
        inverse_power_coefficients_cancelled=2,
        positive_threshold_minimax_identities_exact=True,
        sharp_factor_gapless_limit=1,sharp_factor_large_gap_limit=0,
        finite_dual_checks=len(checks),finite_dual_min_fraction=float(min(checks)),
        physical_spectral_norm=None,physical_threshold=None,physical_samples=None),
    external_target_used=False,original_guard=probe["physical_guard"],
    admitted_physical_state=False,physical_anomaly=None,physical_g_mu=None,total_uncertainty=None)
blob=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
if len(sys.argv)==1:
    assert (root/"RESULT.json").read_bytes()==blob
elif len(sys.argv)==2:
    Path(sys.argv[1]).write_bytes(blob)
else:
    raise SystemExit("Expected an optional output path")
print("PASS",sha(blob))
