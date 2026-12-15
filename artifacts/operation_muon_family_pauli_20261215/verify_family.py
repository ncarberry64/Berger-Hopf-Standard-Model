"""Scale-free C2 local Pauli projection. Isolated standard library only."""
import ast
import hashlib
import json
import math
import sys
from decimal import Decimal as D, getcontext
from pathlib import Path

assert sys.flags.isolated and sys.flags.no_site and __debug__
assert all(Path(p).resolve().is_relative_to(Path(sys.base_prefix).resolve()) for p in sys.path)
sys.dont_write_bytecode = True
getcontext().prec = 65
ROOT = Path(__file__).resolve().parents[2]
PINS = {
    "src/bhsm/interface/ae3_family_harmonic_energy_pullback.py": "3b447b36c3b7852013242a8eb2d6fc6f5e3b6a6ab3f06dd6dede72c331c55c8c",
    "src/bhsm/interface/master_action/topographic_profile_component_selection.py": "9f52cf77dd7d511fa1cc4714990eb789e63fdae908ecf38b16905fc89bad0357",
    "src/bhsm/interface/ae3_c2_hopf_semigroup_transport.py": "472fdd5da9491238cf75f699ddc340e78c4552cb7f98097b910af3015d62db02",
    "src/bhsm/interface/ae31_c2_intrinsic_m4_lepton_action.py": "74279094adab554f53aa288cdd344cc36a187630e721fc39b113e4e68b916d07",
    "src/bhsm/interface/ae31_c2_local_em_ward_identity.py": "16a1c17a91c4f2252a06b4f0f3fc4dfe8352f50b9db538401e3424faa044a42a",
    "src/bhsm/interface/ae31_c2_neutral_connection_hessian.py": "43ee189d7265c598a023d3c69028062b43b11983b55551549b43adb25078d662",
    "artifacts/operation_muon_weak_field_20261214/SOURCE_LEDGER.json": "44eaee685833b076a6a9b1be6148057afc797449c232d28dcb16814431ee43ba",
    "artifacts/operation_muon_inclusive_motion_20261214/RESULT.json": "8d14ec77cfae78e740e660ce8dc1a0f61592f11b2b105cee2a64b354526996fc",
    "src/bhsm/interface/ae31_c2_lepton_composite_mixing_structure.py": "52480771d2d7676af2b064f4c68bcfba2416246e35db9592c897948974aedb24"
}
ONE = D(1)
TWO = D(2)
PI = D("3.141592653589793238462643383279502884197169399375105820974944592307816406")
LOG2 = TWO.ln()


def read(name):
    data = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(data).hexdigest() == PINS[name], name
    return data.decode("utf8")


def assignment(text, key):
    for n in ast.parse(text).body:
        if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == key for t in n.targets):
            return ast.get_source_segment(text,n.value)
    raise ValueError(key)


def family():
    # Read only named constants. No imports of repository code.
    modes,shape,heat,lepton,charge,photon = [read(f) for f in list(PINS)[:6]]
    slots = ast.literal_eval(assignment(modes, "MODE_ASSIGNMENTS"))["charged_lepton"]
    a = D(assignment(shape, "A_SQUASH"))
    assert assignment(heat,"FROZEN_OVERLAP_WIDTH") == "1.0 / (4.0 * pi)"
    assert assignment(lepton,"TRACE_NORMALIZED_YUKAWA_PREFACTOR") == "16.0 * sqrt(2.0 * pi) / 3969.0"
    assert "Q_l=-I4_spinor tensor I3_family" in charge
    assert '"single_Lorentzian_Maxwell_residue_available": False' in photon
    assert slots == ((0,0),(5,2),(9,3))
    costs = [k*(k+2)+(a*a-1)*(k-2*j)**2 for k,j in slots]
    logs = [-e/(4*PI) for e in costs]
    y = [16*(2*PI).sqrt()/3969*l.exp() for l in logs]
    t,u = logs[1]-logs[2], logs[1]-logs[0]
    assert abs(t+8*u+54/PI)<D("1e-59")
    assert abs(y[1]/y[2]-t.exp())<D("1e-57")
    return dict(shape=a,slots=slots,costs=costs,yukawa=y,log_mu_e=t,log_mu_tau=u,
                mu_e=t.exp(),mu_tau=u.exp(),e_tau=(u-t).exp())


def rule(n):
    """Gauss nodes/weights on [-1,1] with high-precision Newton refinement."""
    out = []
    assert n%2==0
    for j in range(1,n//2+1):
        x = D(str(math.cos(math.pi*(j-.25)/(n+.5))))
        for _ in range(10):
            a,b = ONE,x
            for l in range(2,n+1):
                a,b = b,((2*l-1)*x*b-(l-1)*a)/l
            der = n*(a-x*b)/(1-x*x)
            if abs(b)<D("1e-44"):
                break
            x -= b/der
        assert abs(b)<D("1e-44")
        w = 2/((1-x*x)*der*der)
        out.extend([(-x,w),(x,w)])
    for i in range(0,2*n,2):
        assert abs(sum(w*(x**i) for x,w in out)-TWO/(i+1))<D("1e-41")
    return out


def vp(k):
    """Thomson-subtracted bubble and derivative in log mass ratio."""
    assert k>0
    if k<ONE/4:
        term = k/15
        value = slope = D(0)
        for i in range(1,60):
            value += term
            slope += 2*i*term
            term *= -k*i*(i+2)**2/((i+1)*(2*i+5)*(2*i+4))
            if abs(term)<D("1e-48"):
                break
        assert abs(term)<D("1e-48")
        return value,slope
    v = (1+4/k).sqrt()
    log = ((v+1)**2*k/4).ln()
    return 4/(3*k)-D(5)/9+(1-2/k)*v*log/3, TWO/3-4/k+8*log/(k*k*v)


def at_order(t,u,n,bits):
    # All four masses here are ratios. Unit argument is an equal-mass check.
    masses = [(2*l).exp() for l in (t,u,-t,u-t,D(0))]
    gl = rule(n)
    out = [D(0)]*8
    for i in range(2,bits+1):
        a = TWO**(-i)
        for j in (0,1):
            for z,w in gl:
                x0 = a*(5+2*j+z)/4
                for x in (x0,1-x0):
                    values = [vp(r2*x*x/(1-x)) for r2 in masses]
                    col = [v[0] for v in values]
                    col.extend([values[0][1],values[1][1],2*col[0]*col[1]])
                    weight = w*a/4*(1-x)
                    out = [p+weight*q for p,q in zip(out,col)]
    # Analytic quadrature and endpoint estimates, excluding roundoff.
    delta = TWO**(-bits)
    R2 = max(masses)
    cap = ((1+D(9)*R2/(8*delta)).ln()+PI/2)/3
    M = max(TWO,3*cap**2)
    q = D(2)/5
    gauss = 2*M*q**(2*n)/(1-q)
    b = (1+R2/(4*delta)).ln()
    high = delta**2*max(ONE/3,b/6+ONE/12,(b*b+b+ONE/2)/9)
    low = max(2*R2*delta**3/45,2*R2**2*delta**5/(1125*(1-delta)))
    err = high+low+gauss
    assert abs(out[4]-(D(119)/36-PI**2/3))<err
    return out,dict(order=n,collar_power=bits,gauss=gauss,lower=low,upper=high,
                    total_per_integral=err)


def zeta(s):
    # Euler transform of the alternating series at positive integer s.
    a = [ONE/i**s for i in range(1,226)]
    result = D(0)
    w = ONE/2
    while a:
        result += w*a[0]
        a = [b-c for b,c in zip(a,a[1:])]
        w /= 2
    return result/(1-TWO**(1-s))


def sixth_order(t,u):
    """Mass expansions in WP20 6.15 and 6.16, no reference-mass offset."""
    L,p,z = LOG2,PI,zeta(3)
    a4 = sum(TWO**(-i)/i**4 for i in range(1,221))
    universal = (83*p*p*z/72-215*zeta(5)/24+100*a4/3+25*L**4/18
                 -25*p*p*L*L/18-239*p**4/2160+139*z/18-298*p*p*L/9
                 +17101*p*p/810+D(28259)/5184)
    x,l = (-t).exp(),-t
    e0 = (2*l*l/9-(z-2*p*p*L/3+7*p*p/9+D(31)/27)*l
          +97*p**4/360-2*p*p*L*L/9-8*a4/3-L**4/9-6*z+5*p*p*L/3
          -85*p*p/18+D(1219)/216)
    e1 = x*(-4*p*p*l/3-604*p*p*L/9+54079*p*p/1080-13*p**3/18)
    e2 = x*x*(2*l**3/3+(p*p/9-D(10)/3)*l*l+
              (16*p**4/135+4*z-32*p*p/9+D(194)/9)*l+4*z*p*p/3
              -61*p**4/270+z+197*p*p/36-D(2809)/108-14*p*p*L/3)
    r,l = u.exp(),-u
    t2 = r*r*(-23*l/135-D(74957)/97200-2*p*p/45+3*z/2)
    t4 = r**4*(-4337*l*l/22680-209891*l/476280-D(451205689)/533433600
               -1919*p*p/68040+1811*z/2304)
    return dict(universal=universal,electron=[e0,e1,e2],tau=[t2,t4])


def dilog_real(x):
    """Real part on the cut. Invert first so the series is rapidly convergent."""
    if abs(x)>1:
        c = PI**2/3 if x>0 else -PI**2/6
        return c-abs(x).ln()**2/2-dilog_real(1/x)
    assert abs(x)<D("0.061")
    return sum(x**i/i**2 for i in range(1,60))


def closed(rlog):
    """Independent fourth-order check using WP20 Eq. (6.10)."""
    x = (-rlog).exp()
    l = -rlog
    p = PI**2
    first = p/2-l*(abs(1-x)/(1+x)).ln()-dilog_real(x)+dilog_real(-x)
    second = p/3-2*l*abs(1/x-x).ln()-dilog_real(x*x)
    return -D(25)/36-l/3+x*x*(4+3*l)+x*(1-5*x*x)*first/2+x**4*second


def on_shell(log_scale):
    """One photon, common scale. Integrate polynomial and log moments."""
    # Integral of y**n and y**n log y from zero to one.
    m = [ONE/(n+1) for n in range(2)]
    ml = [-ONE/(n+1)**2 for n in range(2)]
    return (2*sum(m)*log_scale-4*sum(ml)-2*m[1])/4


def family_directions(f,response,x):
    """Only the real, aligned linear span of the two owned LR vertices."""
    mix = read(list(PINS)[8])
    assert "V_intrinsic\": \"sigma1_LR_tensor_Y_l" in mix
    assert "V_HS\": \"sigma1_LR_tensor_I3" in mix
    assert '"finite_chi_f_selected": False' in mix
    # Absolute mass and an additive scalar response are removed together.
    h,m,l = ONE,f["mu_tau"],f["e_tau"]
    assert h>m>l>0
    ratio = (m-l)/(h-m)
    annihilator = (-ratio,ONE+ratio,-ONE)
    assert abs(sum(annihilator))<D("1e-61")
    assert abs(sum(i*j for i,j in zip(annihilator,f["yukawa"])))<D("1e-61")

    def divided(a,b):
        return (a*a.ln()-b*b.ln())/(a-b)
    gap = divided(h,m)-divided(m,l)
    assert gap>0
    correction = 3*x*ratio*gap/2
    # Independent check via the on-shell Feynman-parameter moments.
    for scale in (-PI, TWO, PI):
        delta = [x*v*on_shell(scale-2*v.ln()) for v in (h,m,l)]
        check = sum(i*j for i,j in zip(annihilator,delta))/(h-m)
        assert abs(check-correction)<D("1e-60")
    # Coordinate is a universal additive mass increment divided by m_mu.
    eta_t,eta_u = 1-f["mu_e"],1-f["mu_tau"]
    susceptibility = response[0]*eta_t+response[1]*eta_u
    assert susceptibility<0
    # Recompute by varying both arguments of the independent closed form.
    def pair(delta):
        return (closed(((1+delta)/(1/f["mu_e"]+delta)).ln())
               +closed(((1+delta)/(1/f["mu_tau"]+delta)).ln()))
    d = D("1e-16")
    fd = x*x*(pair(d)-pair(-d))/(2*d)
    assert abs(fd-susceptibility)<D("1e-22")
    return dict(tree_spacing_ratio=ratio,affine_annihilator_tau_mu_e=annihilator,
                one_loop_spacing_increment_at_tree=correction,
                spacing_through_one_loop_at_tree=ratio+correction,
                universal_additive_mass_over_mu_tangent=[eta_t,eta_u],
                universal_additive_sensitivity_a2=susceptibility,
                additive_sensitivity_crosscheck=abs(fd-susceptibility),
                additive_amplitude_selected=False)


def independent_comparison(directions,inv):
    # Frozen repository comparison only, after all branch calculations.
    # Source and git blob recorded in SOURCE_LEDGER.json. No feedback.
    m,l = D("0.05946353426831603"),D("0.0002875853753250115")
    ratio = (m-l)/(1-m)
    rinv = l.ln()-9*m.ln()-54/PI
    tree = directions["tree_spacing_ratio"]
    dressed = directions["spacing_through_one_loop_at_tree"]
    return dict(mu_tau=m,e_tau=l,R_ref=rinv,spacing_ref=ratio,
                R_em_minus_ref=inv-rinv,relative_R_em=(inv-rinv)/rinv,
                relative_spacing_tree=tree/ratio-1,
                relative_spacing_through_one_loop_at_tree=dressed/ratio-1,
                spacing_ref_below_tree=ratio<tree,inputs_to_projection=False)


def serialize(v):
    if isinstance(v, D):
        return format(v, ".28g")
    if isinstance(v, (list,tuple)):
        return [serialize(x) for x in v]
    if isinstance(v, dict):
        return {k:serialize(x) for k,x in v.items()}
    return v


def main():
    f = family()
    t,u = f["log_mu_e"],f["log_mu_tau"]
    a,e = at_order(t,u,20,28)
    b,h = at_order(t,u,28,36)
    spread = max(abs(i-j) for i,j in zip(a,b))
    assert spread<e["total_per_integral"]+h["total_per_integral"]
    eps = h["total_per_integral"]
    checks = dict()
    offsets = (t,u,-t,u-t)
    checks["four_closed_forms"] = max(abs(closed(r)-v) for r,v in zip(offsets,b))
    checks["equal_mass"] = abs(b[4]-(D(119)/36-PI**2/3))
    d = D("1e-13")
    checks["two_log_derivatives"] = max(abs((closed(r+d)-closed(r-d))/(2*d)-s)
                                         for r,s in zip((t,u),b[5:7]))
    assert max(checks.values())<eps
    j = sixth_order(t,u)
    universal = D(197)/144+PI**2/12+3*zeta(3)/4-PI**2*LOG2/2
    assert abs(j["universal"]-D("1.181241456587200"))<D("1e-15")
    assert abs(universal+D("0.328478965579193"))<D("1e-15")
    c2,ce = universal+b[0]+b[1],universal+b[2]+b[3]
    # One common mass-independent subtraction scale. No pole-mass data.
    dt,du = -3*t/2,-3*u/2
    for scale in (-PI,TWO,PI):
        assert on_shell(0)==1
        assert abs(on_shell(scale)-on_shell(scale+2*t)-dt)<D("1e-60")
        assert abs(on_shell(scale)-on_shell(scale+2*u)-du)<D("1e-60")
    assert abs(-dt-8*du+81/PI)<D("1e-60")
    mass_term = dt*b[5]+du*b[6]
    loop = j["universal"]+sum(j["electron"])+sum(j["tau"])+b[7]
    c3 = loop+mass_term
    cal = json.loads(read(list(PINS)[6]),parse_float=D)["calibration"]["alpha_inverse_0"]
    assert cal["source"]=="Rb2020"
    A,unc = D(cal["value_decimal"]),cal["standard_uncertainty"]
    x = 1/(PI*A)
    def evaluate(inv,c):
        y = 1/(PI*inv)
        return y/2+y**2*c2+y**3*c

    def series(c):
        m = evaluate(A,c)
        s = x*unc/A*abs(ONE/2+2*x*c2+3*x*x*c)
        chk = abs(evaluate(A-unc,c)-evaluate(A+unc,c))/2
        assert abs(chk-s)<D("1e-31")
        return dict(a=m,g=2+2*m,alpha_only_sigma_a=s,alpha_only_sigma_g=2*s)
    second,third = series(D(0)),series(c3)
    assert abs(third["a"]-second["a"]-x**3*c3)<D("1e-60")
    response = [x*x*v for v in b[5:7]]
    along = 8*response[0]-response[1]
    assert b[5]>b[6]>eps and along>9*x*x*eps
    assert abs(response[0]*dt*x+response[1]*du*x-mass_term*x**3)<D("1e-60")
    flight = json.loads(read(list(PINS)[7]),parse_float=D)["local_negative_lepton_control"]
    assert len(flight)==9 and all(0<r["velocity"]<1 for r in flight)
    checks["moving_extraction"] = max(abs(
        (r["local"]+r["frame"]+record["a"]-r["orbital"])/(r["gamma"]*r["orbital"])
        -record["a"]) for r in flight for record in (second,third))
    assert checks["moving_extraction"]<D("5e-15")
    result = dict(
        passed=True,scope="Frozen C2 local lepton sector, projected moving branch only",
        family=f,calibration=cal,alpha_over_pi=x,measured_lepton_mass_input_to_projection=False,
        anomaly_input=False,older_subtotal_used=False,
        integrals=dict(zip(("mu_e","mu_tau","e_mu","e_tau","equal","D_mu_e","D_mu_tau",
                            "mixed_e_tau"),b)),
        coefficients=dict(universal_two=universal,C2_mu=c2,C2_e=ce,
            leading_charge_eliminated_difference=c2-ce,three_terms=j,
            C3_fixed_ratios_truncated=loop,C3_common_scale_shift=mass_term,
            C3_common_scale_truncated=c3),
        conditional_local=dict(two_loop=second,three_loop_expansion_common_scale=third,
            leading=x/2,second_increment=c2*x*x,third_fixed_ratios_increment=loop*x**3,
            common_scale_increment=mass_term*x**3,
            last_e_term_x3=j["electron"][-1]*x**3,last_tau_term_x3=j["tau"][-1]*x**3),
        matching=dict(one_loop_log_ratio_shifts=[dt*x,du*x],
                      invariant_change=-81*x/PI,log_ratio_weights_a=response,
                      invariant_preserving_8_minus_1_sensitivity=along),
        quadrature=dict(coarse=e,fine=h,max_difference=spread,
                        absolute_a2_quadrature_bound=2*x*x*eps,
                        absolute_a3_quadrature_bound=(2*x*x+x**3*(1+abs(dt)+abs(du)))*eps,
                        excludes="roundoff, series truncation and physical matching"),
        checks=checks,moving_controls=len(flight),physical_anomaly=None,physical_g_mu=None,
        total_uncertainty=None,physical_guard_tested=False,guard="2e-10")
    result["family_directions"] = family_directions(f,response,x)
    result["post_comparison"] = independent_comparison(result["family_directions"],-81*x/PI)
    payload = json.dumps(serialize(result),sort_keys=True,indent=2)+"\n"
    Path(sys.argv[1]).write_bytes(payload.encode("utf8"))
    print("Local projection checks passed",hashlib.sha256(payload.encode()).hexdigest())


if __name__=="__main__":
    main()
