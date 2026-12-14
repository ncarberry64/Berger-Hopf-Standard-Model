"""Source-projected virtual exchange. CP-even comparison only, standard library."""
import sys
if not sys.flags.isolated or not sys.flags.no_site or not __debug__:
    raise SystemExit("Use python -I -S without optimization")
import hashlib
import itertools
import json
import math
from pathlib import Path

root = Path(__file__).resolve().parent
def digest(b):
    return hashlib.sha256(b).hexdigest()

raw = (root / "SOURCE_LEDGER.json").read_bytes()
ledger = json.loads(raw)
prior = root.parent / ledger["previous_dir"]
pins = {}
for name, h in ledger["previous_sha256"].items():
    data = (prior / name).read_bytes()
    assert digest(data) == h
    pins[name] = json.loads(data)
P = pins["SOURCE_LEDGER.json"]["inputs"]
p = pins["RESULT.json"]
cfg = ledger["comparison_only"]
m0 = {k:float(v) for k,v in P["mass_GeV"].items()}
H,Z = cfg["H_GeV"], m0["Z"]
alpha = 1/float(P["inverse_alpha"])
s = 1-(m0["W"]/Z)**2
gmu = float(P["fixed_Y"]["mu"])/math.sqrt(2)
v = cfg["v_F_GeV"]
rho = float(p["conditional_family_projection"]["rho_charm_top"])
scale = 3 * alpha * m0["mu"] * gmu / (8*math.pi**3)
flavors = ("t","c","b")
assert 0<s<0.25 and abs(gmu-float(p["fixed_muon_radial_coupling"]))<2e-19
assert p["physical_anomaly"] is None and p["guard"]=="2e-10"

def gauss(n):
    """Generate the full Legendre rule from the recurrence and check moments."""
    pts=[]
    for i in range(1,n//2+1):
        x=math.cos(math.pi*(i-.25)/(n+.5))
        for step in range(20):
            prev,cur=1.,x
            for j in range(2,n+1):
                prev,cur=cur,((2*j-1)*x*cur-(j-1)*prev)/j
            derivative=n*(prev-x*cur)/(1-x*x)
            if abs(cur/derivative)<4e-16:
                break
            x-=cur/derivative
        else:
            raise ArithmeticError("root")
        weight=2/((1-x*x)*derivative**2)
        pts.extend([(x,weight),(-x,weight)])
    for j in range(2*n):
        assert abs(math.fsum(w*x**j for x,w in pts)-(0 if j%2 else 2/(j+1)))<4e-14
    return pts

rules={n:gauss(n) for n in (8,16)}
def B(a):
    """Integral of (1-2u(1-u))/(1+a u(1-u)) over u in [0,1]."""
    if a<.125:
        term,ans=1.,0.
        for j in range(14):
            r=(j+1)/(2*(2*j+3))
            ans+=term*(1-2*r)
            term*=-a*r
        assert abs(term)<1e-20
        return ans
    return (1+2/a)*4*math.asinh(math.sqrt(a)*.5)/math.sqrt(a*(a+4))-2/a

for a in (1e-12,.124999999,.125,.25,1.):
    check=math.fsum(w*(1+x*x)/(4+a*(1-x*x)) for x,w in rules[16])
    assert abs(B(a)-check)<8e-15

def charge(f):
    Q,I=(-1/3,-.5) if f=="b" else (2/3,.5)
    return Q*Q,Q*(I-2*s*Q)*(1-4*s)/(8*s*(1-s))

def interval(m,h,lo,hi,n):
    """Integrate in log(P/m^2), P in GeV^2, keeping the two currents separate."""
    count=math.ceil(hi-lo)
    half=(hi-lo)/(2*count)
    g,z=[],[]
    for i in range(count):
        mid=lo+(2*i+1)*half
        for node,weight in rules[n]:
            a=math.exp(mid+half*node)
            P2=m*m*a
            val=half*weight*B(a)*P2/(P2+h*h)
            g.append(val)
            z.append(val*P2/(P2+Z*Z))
    return math.fsum(g),math.fsum(z)

def kernels(m,h,n):
    # Physical breakpoints held fixed when changing only quadrature order.
    cuts=[-42,2*math.log(Z/m),2*math.log(h/m),54]
    out=[interval(m,h,x,y,n) for x,y in zip(cuts,cuts[1:])]
    assert all(g>z>0 for g,z in out)
    return out

comparisons=[]
def evaluate(f,m,h):
    gq,zq=charge(f)
    low,high=(kernels(m,h,n) for n in (8,16))
    err=max(abs(c/d-1) for i,j in zip(low,high) for c,d in zip(i,j))
    comparisons.append(err)
    assert err<3e-12,err
    G,T=(math.fsum(p) for p in zip(*high))
    bands=[(gq*a+zq*b)/(gq*G+zq*T) for a,b in high]
    assert abs(sum(bands)-1)<1e-14
    A=-scale*(gq*G+zq*T)/m
    return dict(gamma=-scale*gq*G/m,Z=-scale*zq*T/m,A=A,K=A*m/v,
                fractions_below_Z_Z_to_H_above_H=bands)

# Direct comparison with the earlier two one-dimensional analytic series.
prior_errors=[]
for f in flavors:
    actual=evaluate(f,m0[f],m0["H"])
    old=p["rows_per_signed_unit_radial"][f]
    for k in ("gamma","Z"):
        prior_errors.append(abs(actual[k]/float(old[k])-1))
assert max(prior_errors)<5e-13,prior_errors

families={}
for mu,reference in cfg["running_GeV"].items():
    m={f:reference[f][0] for f in flavors}
    mt,mc,mb=(m[f] for f in flavors)
    masses={f:[m[f]-reference[f][1],m[f]+reference[f][1]] for f in flavors}
    k={f:evaluate(f,m[f],H) for f in flavors}
    # K_f is monotone in m_f because B(P/m_f^2) increases pointwise.
    kb={f:[evaluate(f,x,H)["K"] for x in masses[f][::-1]] for f in flavors}
    assert all(kb[f][0]<k[f]["K"]<kb[f][1]<0 for f in flavors)
    ratio_lim=[rho*masses["t"][0]/masses["c"][1],rho*masses["t"][1]/masses["c"][0]]
    assert ratio_lim[0]>2 and ratio_lim[0]<rho*mt/mc<ratio_lim[1]
    families[mu]=dict(components=k,K_input_ranges=kb,required_kappa_c_over_t=rho*mt/mc,
        required_ratio_input_range=ratio_lim,
        mass_c_over_t=mc/mt,required_relative_mass_dressing_c_over_t=mc/(mt*rho),
        common_radial_homogeneity=math.fsum(r["K"] for r in k.values()),
        retained_ratio_if_homogeneous_mass_test_passed=(ratio_lim[0]<=1<=ratio_lim[1]))

primary=families["MH"]
central=primary["components"]
def corners(kt,kc,kb,weights):
    """Endpoint image over the input box. Independent free signs for b,c."""
    values=[]
    for t,c,b in itertools.product(kt,kc,kb):
        for T,C,Bb in itertools.product(*(weights[f] for f in flavors)):
            values.append(T*t+C*c+Bb*b)
    assert max(values)<0
    return [min(values),max(values)]

def image(family,fit):
    def span(entry):
        y,minus,plus=entry
        return [y-minus,y+plus]
    t,ab=span(fit["t"]),span(fit["abs_b"])
    b=[-ab[1],-ab[0],ab[0],ab[1]]
    lim=fit["abs_c_upper"]
    c=[-lim,lim]
    mid={f:[family["components"][f]["K"]] for f in flavors}
    kb=family["K_input_ranges"]
    box=corners(t,c,b,kb)
    # The top sign dominates both undetermined signs even with mass excursions.
    bound=kb["t"][1]*t[0]-kb["c"][0]*lim-kb["b"][0]*ab[1]
    assert bound<0 and abs(bound-box[1])<1e-25
    # A second image if the response ratio transfers. Propagate the shared top
    # factor once. The independent mass/ratio endpoints deliberately overcover.
    r=family["required_ratio_input_range"]
    assert r[1]*t[1]<lim
    ratio_vals=[(T+C*R)*tt+Bb*bb
        for T,C,Bb,R,tt,bb in itertools.product(kb["t"],kb["c"],kb["b"],r,t,b)]
    shape=[min(ratio_vals),max(ratio_vals)]
    assert box[0]<=shape[0]<shape[1]<=box[1]
    return dict(free_signs_central_masses=corners(t,c,b,mid),
        free_signs_with_mass_boxes=box,
        ratio_transfer_if_applicable=shape,
        abs_charm_if_positive_transfer=[t[0]*r[0],t[1]*r[1]],
        top_minimum_magnitude=-kb["t"][1]*t[0],
        maximum_opposing_c_and_b=-kb["c"][0]*lim-kb["b"][0]*ab[1])

for name,family in families.items():
    family["fit_images"]={k:image(family,fit) for k,fit in cfg["fits"].items()}

# An exact norm bound per unit of total variation for a disjoint scalar
# continuum in the same current tensor. No spectral weight is assigned.
def remainder_norm(f,m,n):
    """Sharp TV dual constant with both zero moments on sigma >= 4 H^2."""
    start=4*H*H
    q,z=charge(f)
    # b(r) = sum a r/(1+d r), r=start/sigma, d=P/start.
    # Nodes generated separately from the three-band pole integration.
    nodes=[]
    for left in range(-42,54):
        for x,w in rules[n]:
            a=math.exp(left+.5+.5*x)
            P2=m*m*a
            d=P2/start
            factor=scale/m*(q+z*P2/(P2+Z*Z))
            nodes.append((factor*w*.5*B(a)*d,d))
    def b(r):
        return math.fsum(y*r/(1+d*r) for y,d in nodes)
    def slope(r):
        return math.fsum(y/(1+d*r)**2 for y,d in nodes)
    end=b(1)
    lo,hi=0.,1.
    assert slope(lo)>end>slope(hi)
    for _ in range(52):
        r=(lo+hi)*.5
        if slope(r)>end:
            lo=r
        else:
            hi=r
    r=(lo+hi)*.5
    assert 0<r<1 and abs(slope(r)/end-1)<2e-13
    norm=.5*(b(r)-r*end)
    assert 0<norm<end/2
    # The best affine subtraction leaves defects -norm,+norm,-norm.
    def residual(x):
        return b(x)-x*end-norm
    for x,val in ((0,-norm),(r,norm),(1,-norm)):
        assert abs(residual(x)/val-1)<1e-13
    # Concavity bounds the affine defect everywhere. Verify reconstruction
    # for a unit point, with both moments explicitly nonzero.
    for u in (r/2,r,(1+r)/2):
        affine=norm+u*end
        assert abs(b(u)-affine)<=norm*(1+1e-13)
        assert abs((affine+residual(u))/b(u)-1)<1e-13
    # Interior witnesses avoid any use of an infinite-mass atom. Their two
    # signed moments vanish and the response tends to the analytic supremum.
    witness=[]
    for j in (4,10,24):
        u=r*2**(-j)
        v1=1-(1-r)*2**(-j)
        wl=(v1-r)/(v1-u)
        points=[(r,.5),(u,-wl/2),(v1,-(1-wl)/2)]
        assert abs(math.fsum(y for x,y in points))<2e-16
        assert abs(math.fsum(y*x for x,y in points))<2e-16
        assert abs(math.fsum(abs(y) for x,y in points)-1)<2e-16
        witness.append(math.fsum(b(x)*y for x,y in points)/norm)
    assert 0<witness[0]<witness[1]<witness[2]<1 and witness[-1]>.999
    return dict(unit_TV_two_zero_moments=norm,optimum_r=r,
                relative_to_unrestricted=norm/end,interior_witness_ratios=witness,
                unconstrained_endpoint=end)

spectral={}
for f in flavors:
    m=cfg["running_GeV"]["MH"][f][0]
    two=evaluate(f,m,2*H)
    one=central[f]
    assert 0<-two["A"]<-one["A"]<-4*two["A"]
    coarse,fine=[remainder_norm(f,m,j) for j in (8,16)]
    dr=abs(coarse["unit_TV_two_zero_moments"]/fine["unit_TV_two_zero_moments"]-1)
    assert dr<1e-12 and abs(fine["unconstrained_endpoint"]/(-two["A"])-1)<1e-13
    optimum_mass=2*H/math.sqrt(fine["optimum_r"])
    third=evaluate(f,m,optimum_mass)
    assert abs((-third["A"]+fine["optimum_r"]*two["A"])/(2*fine["unit_TV_two_zero_moments"])-1)<1e-12
    spectral[f]=dict(unit_radial_TV_threshold_2H=-two["A"],
        two_moment_projection=fine, relative_norm_change_8_16=dr,
        ratio_to_pole_weight=two["A"]/one["A"],
        subtracted_moment_relative_response=4*two["A"]/one["A"]-1)

ref=cfg["older_MZ_GeV"]
sign_margin=-max(x["free_signs_central_masses"][1] for x in primary["fit_images"].values())
assert sign_margin>0
# At central M_h inputs only, per unit of total variation summed over
# independent radial loads, the worst sector is the largest coefficient.
nmax=max(o["two_moment_projection"]["unit_TV_two_zero_moments"] for o in spectral.values())
assert nmax==spectral["t"]["two_moment_projection"]["unit_TV_two_zero_moments"]
protected=P["protected_subtotal"]
assert p["unchanged_calibrated_subtotal"]==protected
assert all(not r["retained_ratio_if_homogeneous_mass_test_passed"] for r in families.values())
assert all(r["fit_images"]["effective"]["free_signs_with_mass_boxes"][1]<0 for r in families.values())
def summary_image(name):
    vals=[x for family in families.values() for fit in family["fit_images"].values() for x in fit[name]]
    return [min(vals),max(vals)]

res=dict(
    passed=True,classification="CALIBRATED_POINT_VERTEX_SENSITIVITY_ONLY",
    source_sha256=digest(raw),scope="Only heavy-quark Hgamma and HZ with fixed muon vertex",
    order=["top","charm","bottom"],scales=families,
    prior_mixed_mass_kappa_ratio=rho*m0["t"]/m0["c"],
    historical_MZ_kappa_ratio=rho*ref["t"]/ref["c"],
    common_scale_primary="MH",
    union_sensitivity_hull_across_scales_and_fits=summary_image("free_signs_with_mass_boxes"),
    family_conditional_hull=summary_image("ratio_transfer_if_applicable"),
    at_MH_scalar_exchange=spectral,
    at_MH_central_masses_only=dict(calibrated_sign_margin=sign_margin,
        total_TV_sign_threshold_if_two_moments_cancel_and_no_other_load=sign_margin/nmax),
    numerical_checks=dict(prior_series_max_relative_difference=max(prior_errors),
                          quadrature_max_cell_relative_change=max(comparisons),
                          low_and_high_tail_bound_each_dimensionless_kernel=
                          2/3*(max(m0["t"],ref["t"])/H)**2*math.exp(-42)
                          +110*math.exp(-54)+2*math.exp(-108)),
    guard="2e-10",guard_applied_to_full_state=False,
    protected_calibrated_subtotal=protected,
    native_signed_projection=None,physical_anomaly=None,physical_g=None,total_uncertainty=None)
def rounded(x):
    if isinstance(x,float):
        return float(format(x,".13g"))
    if isinstance(x,dict):
        return {k:rounded(v) for k,v in x.items()}
    if isinstance(x,list):
        return [rounded(v) for v in x]
    return x

blob=(json.dumps(rounded(res),sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
if len(sys.argv)==1:
    assert (root/"RESULT.json").read_bytes()==blob
elif len(sys.argv)==2:
    Path(sys.argv[1]).write_bytes(blob)
else:
    raise SystemExit("Supply at most one output filename")
print("PASS",digest(blob))
