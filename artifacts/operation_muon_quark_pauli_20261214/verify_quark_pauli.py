"""Independent F2(0) heavy-quark Higgs weights and calibrated controls.

Python 3.14, standard library only. See README for conventions and limits.
"""
import sys
if not sys.flags.isolated or not sys.flags.no_site or not __debug__:
    raise SystemExit("Run Python -I -S without optimization")
import hashlib
import json
import math
from decimal import Decimal as D, getcontext
from pathlib import Path

getcontext().prec = 70
pi = D("3.141592653589793238462643383279502884197169399375105820974944592307816")
one = D(1)
root = Path(__file__).resolve().parent
ledger = root / "SOURCE_LEDGER.json"
p = json.loads(ledger.read_bytes())
P = p["inputs"]
mass = {key:D(value) for key,value in P["mass_GeV"].items()}
alpha = one / D(P["inverse_alpha"])
gf = D(P["GF_GeV_minus2"])
s = 1 - (mass["W"]/mass["Z"])**2
radial = {k:D(v)/D(2).sqrt() for k,v in P["fixed_Y"].items()}
assert 0 < s < D(".25") and all(t > 0 for t in mass.values())
cut = D("1e-50")

def photon(x):
    """F_gamma, number of terms, upper bound on analytic series truncation."""
    if x > D(".25"):
        # B_n and H_(2n+1)-H_n for the full [0,1] interval.
        n, B, H, total = 0, one, one, D(0)
        logx, power = x.ln(), one
        while True:
            B1 = B*(n+1)/(2*(2*n+3))
            H1 = H + one/(2*n+3) - one/(2*n+2)
            term = power*(logx*(B-2*B1) + 2*B*H - 4*B1*H1)
            assert term > 0 and n < 300
            tail = term / (1 - one/(4*x))
            if tail < cut:
                return -total, n, tail
            total += term
            n, B, H, power = n+1, B1, H1, power/x
    assert 0 < x < D(".25")
    lam = (1-4*x).sqrt()
    r = 4*x/(1+lam)**2
    # Li_2(-r) is alternating. Use the first omitted term.
    n, power, dilog = 1, -r, D(0)
    while True:
        term = power/n**2
        tail = x*(1-2*x)*4*abs(term)/lam
        assert n < 300
        if tail < cut:
            break
        dilog += term
        n, power = n+1, -r*power
    I = (r.ln()**2 + pi**2/3 + 4*dilog)/lam
    return -x*((1-2*x)*I + 2*(x.ln()+2)), n-1, tail

def direct(x,z,div):
    """Separate real quadrature of Eqs. 14 and 16, without F_gamma subtraction."""
    x,z = float(x),float(z)
    def L(a,t):
        d=(t-a)/a
        if d == 0:
            return 1/a
        return math.log1p(d)/(t-a) if abs(d)<.5 else math.log(t/a)/(t-a)
    gamma,zloop=[],[]
    for j in range(4*div+1):
        v=j/div
        e=math.exp(-math.pi*math.sinh(v))
        t=e/(1+e)**2
        wt=(1 if j==0 else 2)*math.pi*math.cosh(v)*t*(1-2*t)/div
        gamma.append(-wt*x*L(x,t))
        zloop.append(wt*x*z*(L(x,z)-L(x,t))/(z-t))
    return tuple(D(str(math.fsum(a))) for a in (gamma,zloop))

def row(f):
    m=mass[f]
    x,z=(m/mass["H"])**2,(m/mass["Z"])**2
    a,na,ta=photon(x)
    b,nb,tb=photon(z)
    h=(x*b-z*a)/(x-z)
    tz=(x*tb+z*ta)/abs(x-z)
    assert a < h < 0
    rel=[]
    for div in (32,64):
        aa,hh=direct(x,z,div)
        rel.append(max(abs(aa/a-1),abs(hh/h-1)))
    assert max(rel)<D("1e-13"),(f,rel)
    if f in ("t","c"):
        color,Q,I=3,D(2)/3,D(".5")
    elif f=="b":
        color,Q,I=3,-one/3,D("-.5")
    else:
        color,Q,I=1,-one,D("-.5")
    common=alpha*mass["mu"]*radial["mu"]*color/(8*pi**3*m)
    weak=Q*(I-2*Q*s)*(1-4*s)/(8*s*(1-s))
    Ag,Az=common*Q**2*a, common*weak*h
    assert Ag < 0 and Az < 0 and ta < cut and tz < 10*cut
    return dict(F_gamma=a,F_Z=h,series_terms_x_z=[na,nb],
        max_relative_crosscheck_32_64=rel,
        series_tail_bound_per_unit_radial=common*(Q**2*ta+abs(weak)*tz),
        gamma=Ag,Z=Az,both=Ag+Az)

rows={f:row(f) for f in ("t","b","c","tau","mu","e")}
lepton={key:sum(rows[k][key]*v for k,v in radial.items()) for key in ("gamma","Z")}
for k,v in lepton.items():
    assert abs(v/D(P["prior_lepton_checks"][k])-1)<D("5e-10"),(k,v)
rho=(-(48+36*(D(P["frozen_shape"])**2-1))/(4*pi)).exp()
assert abs(rho-D(P["charm_response_ratio"]))<D("2e-16")
A={f:d["both"] for f,d in rows.items()}
up=A["t"]+rho*A["c"]
down=A["b"]
assert up<0 and down<0
assert p["owners"]["AE31_missing_quark_trilinears"] is True
assert p["owners"]["AE4_scale_selected"] is False
assert p["owners"]["calibrated_quark_Hgamma_HZ_included"] is False

# Separate calibrated references only. Do not insert their couplings in the action.
vev=one/(D(2).sqrt()*gf).sqrt()
kappa_mu=radial["mu"]*vev/mass["mu"]
K={f:A[f]*mass[f]/vev for f in ("t","b","c")}
sm_quark=sum(K.values())/kappa_mu
sm_four=sm_quark + A["tau"]*mass["tau"]/vev/kappa_mu
assert D("-1.6e-11") < sm_four < D("-1.4e-11")
# In a universal kappa_F model BOTH the external and loop Yukawas scale.
k,d=map(D,P["ATLAS_universal_kappa_F"])
atlas_box=sorted(sm_quark*scale**2 for scale in (k-d,k+d))
# Independent charm projection from a different fit, never combined with the above.
kct=rho*mass["t"]/mass["c"]
kc_lim=D(P["ATLAS_free_charm_upper"])
charm_limit=abs(K["c"])*kc_lim
tc_limit=abs(up)*mass["c"]*kc_lim/(rho*vev)
assert abs(tc_limit-(abs(K["t"])/kct+abs(K["c"]))*kc_lim)<D("1e-60")
# Calculate the weighted shape lever arm and show that shape observables alone
# cannot bound the response over the unrestricted positive candidate family.
shape_check=up*mass["t"]/vev
assert abs(shape_check-(K["t"]+kct*K["c"]))<D("1e-60")
assert abs(kct-one)>D(".01")
# Bound an actual linear functional without assigning quark couplings.
# Rows of F are amplitudes with squares in GeV, columns in order t,c,b.
def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))

flavors=("t","c","b")
pauli=[A[k] for k in flavors]
H=mass["H"]
def qq(f):
    return 3*H/(8*pi)*(1-4*(mass[f]/H)**2)**D("1.5")

dc,db=qq("c"),qq("b")
def triangle(f):
    """3/4 A_1/2, with inverse argument r=4*m^2/H^2 and positive absorptive sign."""
    r=4*(mass[f]/H)**2
    if r>1:
        # asin(1/sqrt(r)) by a positive series for this top mass.
        assert r>4
        term=one/r.sqrt()
        arcsin=term
        for n in range(100):
            term *= (2*n+1)**2/(2*(n+1)*(2*n+3)*r)
            arcsin += term
        assert term/(1-1/r)<D("1e-62")
        re,im=arcsin**2,D(0)
    else:
        L=(((1+(1-r).sqrt())**2)/r).ln()
        re,im=(pi**2-L**2)/4,pi*L/2
    return D("1.5")*r*(1+(1-r)*re),D("1.5")*r*(1-r)*im

tri={k:triangle(k) for k in flavors}
assert 1<tri["t"][0]<D("1.1") and tri["t"][1]==0
assert all(tri[k][0]<0<tri[k][1] for k in ("b","c"))
widths={k:D(w)/1000 for k,w in P["CMS_width_MeV"].items()}
def limits(S):
    return {k:(w*S).sqrt() for k,w in widths.items()}

def action_of(F,x):
    return [dot(row,x) for row in F]

def bound(als):
    ah=one/(1/als+23/(6*pi)*(H/mass["Z"]).ln())
    gain=ah*(H**3/(72*pi**3)).sqrt()
    u,v=[[gain*tri[k][j]/mass[k] for k in flavors] for j in range(2)]
    assert u[0]>0 and v[0]==0
    F=[u,v,[D(0),dc.sqrt(),D(0)],[D(0),D(0),db.sqrt()]]
    # Rotate to y=(Re gg, cc, bb). The remaining Im gg is w.y.
    w=[D(0),v[1]/dc.sqrt(),v[2]/db.sqrt()]
    dt=pauli[0]/u[0]
    d=[dt,(pauli[1]-dt*u[1])/dc.sqrt(),(pauli[2]-dt*u[2])/db.sqrt()]
    ty=dot(d,w)/(1+dot(w,w))
    y=[a-ty*b for a,b in zip(d,w)]
    S=dot(y,d)
    # Dual certificate and a saturating mathematical direction. Neither is a state.
    eta=[y[0],ty,y[1],y[2]]
    g=[D(0),y[1]/dc.sqrt(),y[2]/db.sqrt()]
    g[0]=(y[0]-dot(u,g))/u[0]
    primal=action_of(F,g)
    dual=action_of(list(zip(*F)),eta)
    verify=max([abs(a/b-1) for a,b in zip(dual,pauli)]
        + [abs(a/b-1) for a,b in zip(primal,eta)]
        + [abs(dot(eta,eta)/S-1),abs(dot(g,pauli)/S-1)])
    assert verify < D("1e-55")
    # Independent dense 3x3 calculation with double precision Cholesky.
    FT=[[float(c) for c in r] for r in zip(*F)]
    L=[[0.0]*3 for _ in FT]
    z=[]
    for i in range(3):
        for j in range(i+1):
            a=math.fsum(x*y for x,y in zip(FT[i],FT[j]))
            a-=math.fsum(L[i][k]*L[j][k] for k in range(j))
            L[i][j]=math.sqrt(a) if i==j else a/L[j][j]
        z.append((float(pauli[i])-math.fsum(L[i][k]*z[k] for k in range(i)))/L[i][i])
    cross=abs(math.fsum(t*t for t in z)/float(S)-1)
    assert cross<5e-14
    # Restrict to the frozen charm/top ratio and retain the two-gluon channel.
    fu=action_of(F,[one,rho,D(0)])
    fb=action_of(F,[D(0),D(0),one])
    a,b,c=dot(fu,fu),dot(fu,fb),dot(fb,fb)
    det=a*c-b*b
    assert det>0
    Ss=(c*up**2-2*b*up*down+a*down**2)/det
    assert 0<Ss<=min(S,pair_S)
    # A free extra real gg contact can hide a top change, unless the shape
    # or another constraint is supplied. No such contact is set in the action.
    extended=[row+[one if j==0 else D(0)] for j,row in enumerate(F)]
    n=[one,D(0),D(0),-u[0]]
    assert all(x==0 for x in action_of(extended,n)) and dot(pauli+[D(0)],n)!=0
    return dict(alpha_s_H=ah,complex_gg_real_imag_rows=[u,v],
        certificate_eta=eta,certificate_norm_per_sqrt_GeV=S.sqrt(),
        relative_certificate_residual=verify,relative_cholesky_crosscheck=cross,
        independent_radials_no_other_gg=limits(S),
        family_ratio_and_no_other_gg=limits(Ss),
        unknown_gg_contact_weight_per_sqrt_GeV=dot(eta[:2],eta[:2]).sqrt())

# Eliminate the gluonic channel altogether if charm/top shape transfer holds.
pair_S=(up/rho)**2/dc+down**2/db
assert abs((up/(rho*dc.sqrt()))**2+(down/db.sqrt())**2-pair_S)<D("1e-73")
a0,da=map(D,P["PDG_alpha_s_MZ"])
central=bound(a0)
lo,hi=bound(a0-da),bound(a0+da)
assert lo["independent_radials_no_other_gg"]["direct"]>central["independent_radials_no_other_gg"]["direct"]>hi["independent_radials_no_other_gg"]["direct"]
width_control=dict(
    conditional_only=True, width_units="GeV", width_inputs=widths,
    cc_bb_width_per_radial_squared=[dc,db],
    pair_only_with_family_ratio=limits(pair_S),
    pair_only_with_independent_radials="unbounded along the top direction",
    gluon_triangle_real_imag=tri,
    with_LO_two_gluon_channel=central,
    alpha_s_MZ_minus_plus_input_sensitivity_only=[
        item["independent_radials_no_other_gg"] for item in (lo,hi)],
    unknown_interfering_gg_without_ratio="no finite bound from this width system",
    applicability="Requires positive partial-width budget in stated approximation and common point vertices. No native or total error limit.")

results=dict(
    calibrated_Higgs_width_projection=width_control,
    passed=True,scope="calibrated heavy fermion Higgs kernels at zero transfer",
    source_sha256=hashlib.sha256(ledger.read_bytes()).hexdigest(),
    fixed_muon_radial_coupling=radial["mu"],weak_sin_squared=s,
    rows_per_signed_unit_radial=rows,prior_lepton_check_only=lepton,
    conditional_family_projection=dict(
        rho_charm_top=rho,per_top_radial=up,per_bottom_radial=down,
        one_needed_combination="g_top + bottom_weight * g_bottom",
        bottom_weight=down/up,relative_charm_change=rho*A["c"]/A["t"],
        if_using_kappas_at_pinned_masses_charm_over_top=kct,
        absolute_scale_from_shape=False,finite_uniform_bound_from_shapes=False),
    literal_AE31_bare_direct_quark_trilinear_diagrams=0,
    separate_controls=dict(
        GF_vev_GeV=vev,ratio_fixed_mu_to_SM=kappa_mu,
        fixed_mu_per_kappa=K,SM_top_bottom_charm=sm_quark,
        SM_top_bottom_charm_tau=sm_four,
        ATLAS_universal_quark_only_with_both_vertices_scaled=sm_quark*k*k,
        universal_input_endpoint_images=atlas_box,
        free_charm_fixed_mu_absolute_limit=charm_limit,
        free_charm_plus_shape_fixed_mu_conditional_up_limit=tc_limit,
        caveat="Different assumptions. Endpoint images only. No BHSM confidence statement."),
    guard="2e-10",guard_applied_to_physical_result=False,
    matched_quark_result=None,unchanged_calibrated_subtotal=P["protected_subtotal"],
    physical_anomaly=None,physical_g=None,total_uncertainty=None)
def encode(x):
    if isinstance(x,D):
        return format(x,".18g") if x else "0"
    raise TypeError(str(type(x)))
blob=(json.dumps(results,default=encode,indent=2,sort_keys=True)+"\n").encode()
if len(sys.argv)==1:
    assert blob==(root/"RESULT.json").read_bytes(),"result mismatch"
elif len(sys.argv)==2:
    Path(sys.argv[1]).write_bytes(blob)
else:
    raise SystemExit("expected zero or one output path")
print("PASS",hashlib.sha256(blob).hexdigest())
