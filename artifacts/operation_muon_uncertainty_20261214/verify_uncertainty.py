"""Shared-source propagation for the documented part of Operation Muon.

No measured anomaly or external comparison value is an input.  All
reported ranges are on marginal standard scales, at fixed included rows.
"""
import sys
if not (sys.flags.isolated and sys.flags.no_site and __debug__):
    raise SystemExit("use python -I -S without optimization")
from pathlib import Path
import json
import hashlib
from decimal import Decimal as D, getcontext
getcontext().prec=80

def sha(blob):
    return hashlib.sha256(blob).hexdigest()
def inner(a,b):
    return sum((x*y for x,y in zip(a,b,strict=True)),D(0))
def l1(a):
    return sum(map(abs,a),D(0))
def close(a,b):
    assert abs(a-b)<=D("5e-15")*max(abs(a),abs(b)),(a,b)
def vec(a):
    return [D(x) for x in a]

root=Path(__file__).resolve().parent
src=(root/"SOURCE_LEDGER.json").read_bytes()
j=json.loads(src)
prior=root.parent/j["previous"]
blob=(prior/"RESULT.json").read_bytes()
assert sha(blob)==j["prior_result_sha256"]
old=json.loads(blob)
assert old["passed"] and not old["external_target_used"]
assert old["physical_anomaly"] is old["physical_g_mu"] is old["total_uncertainty"] is None
assert old["source_sha256"]==sha((prior/"SOURCE_LEDGER.json").read_bytes())
L=json.loads((prior/"SOURCE_LEDGER.json").read_bytes())["local_ledger"]
assert j["native_allowance"] is j["physical_result"] is j["HLbL_exact_gradient"] is None
assert len(old["still_uncomputed"])==2
assert old["original_guard"]=="2e-10"
assert j["local_source_sha256"][L["path"]]==L["sha256"]
names=[row["component"] for row in L["rows"] if row["in_subtotal"]]
assert names[4]=="published connected hadronic four-current projection"
assert j["components"]==names[:4]+names[5:]
assert D(j["HLbL_projected_reference"])==D(L["rows"][4]["a_mu"])
labels=j["primitive_order"]
assert labels[:3]==["alpha_inverse_0","R_infinity_m_minus1","muon_electron_mass_ratio"]
J=list(map(vec,j["jacobian"]))
assert len(J)==7 and len(labels)==9 and all(len(row)==9 for row in J)
gradient=[sum(col) for col in zip(*J,strict=True)]
for a,b in zip(gradient,vec(j["saved_gradient"]),strict=True):
    close(a,b)

# The decay theory source acts once on all three signed weak rows.
gf_deriv=vec(j["GF_response"])
gf=sum(gf_deriv)*D(j["GF_sigma"])
close(gf,D(j["saved_GF_combined"]))
assert abs(gf)<l1(gf_deriv)*D(j["GF_sigma"])
# Invert the archived two-source Cauchy envelope (roundoff checked).
lo,hi=vec(j["hadronic"]["combined_marginal_standard_uncertainty_range"])
vp=(hi+lo)/2
lbl=D(j["hadronic"]["HLbL_publication_standard_uncertainty"])
close(vp-lbl,lo)
close(vp+lbl,hi)
close((hi-lo)/2,lbl)
assert L["HVP_HLbL_cross_covariance"] is None
assert [lo,hi]==vec(L["hadronic_sigma_interval"])

# Each coordinate below already includes its marginal scale. A positive
# semidefinite correlation matrix R acts by variance = w^T R w.
core={"HVP_all_orders_retained":vp,"HLbL_publication":lbl,
      "gamma_Z":D(j["gammaZ"]),"QED_C4_integration":D(j["C4_C5"][0]),
      "QED_C5_integration":D(j["C4_C5"][1])}
core.update({"VVA_"+k:D(v) for k,v in j["VVA"].items()})
est={"GF_decay_common":gf,**{k:D(v) for k,v in j["estimated_only"].items()}}

def gram_check(w,signs,target):
    # Outer product of +/-1 vector, PSD with diagonal one.
    assert all(x*x==1 for x in signs)
    R=[[x*y for y in signs] for x in signs]
    variance=inner(w,[inner(row,w) for row in R])
    close(variance,target**2)
    # g is not an independent measurement or input in this ledger.
    z=[2*x for x in w]
    close(inner(z,[inner(row,z) for row in R]),4*variance)
    close(inner(z,[inner(row,w) for row in R]),2*variance)

def condition_on_hadronic_correlation(sources):
    # The two spectral loads have fixed inner product rho*vp*lbl.
    # Orient all remaining rows along or against their vector sum.
    tail=l1(list(sources.values()))-vp-lbl
    assert D(0)<tail<lo
    center=(vp*vp+lbl*lbl).sqrt()
    for rho,expected in [(-1,lo),(1,hi),(0,center)]:
        close((vp*vp+lbl*lbl+2*rho*vp*lbl).sqrt(),expected)
    return dict(other_sources_absolute=tail,
        zero_hadronic_correlation_only_a_range=[center-tail,center+tail],
        share_of_free_range_width_from_hadronic_pair=lbl/(lbl+tail))

def budget(sources):
    keys=list(sources)
    w=list(sources.values())
    i=max(range(len(w)),key=lambda k:abs(w[k]))
    assert keys[i]=="HVP_all_orders_retained"
    upper=l1(w)
    lower=2*abs(w[i])-upper
    assert lower>0
    plus=[D(1) if x>=0 else D(-1) for x in w]
    minus=plus.copy()
    minus[i]*=-1
    gram_check(w,plus,upper)
    gram_check(w,minus,lower)
    var=inner(w,w)
    diag=var.sqrt()
    assert lower<diag<upper
    return dict(n_sources=len(w),a_sigma_range=[lower,upper],g_sigma_range=[2*lower,2*upper],
                illustrative_uncorrelated_a=diag,illustrative_uncorrelated_g=2*diag,
                illustrative_HVP_variance_fraction=vp*vp/var,
                conditional=condition_on_hadronic_correlation(sources),
                range_scope="Fixed listed marginal scales. All cross correlations allowed.")

# Conditional local alpha^3 derivative for a fixed connected tensor and
# fixed lepton mass. No change of the published central value is made.
A=D(j["alpha_inverse"])
m=D(j["muon_mass"])
H=D(j["HLbL_projected_reference"])
h_alpha=-3*H/A
dlogm=[x/m for x in vec(j["mass_gradient"])]
close(dlogm[0],2/A)
assert sum(x!=0 for x in dlogm)==3
def missing_row(std):
    # Write dHLbL/d ln(m_mu) = H * eta; eta is not set or fitted.
    explicit=[h_alpha*std[0]]+[D(0)]*8
    slope=[H*x*y for x,y in zip(dlogm,std,strict=True)]
    # Verify direct chain rule against the optical mass's three variables.
    close(slope[0],2*H*std[0]/A)
    close(explicit[0],-3*H*std[0]/A)
    return dict(alpha_cubic_explicit=explicit[0],signed_vector_per_eta=slope,
                worst_norm_per_eta=l1(slope),
                affine_increment_bound="abs(alpha_cubic_explicit) + abs(eta)*worst_norm_per_eta",
                eta=None,included_in_budget=False)

sides={}
for side,stdstr in j["sigma"].items():
    std=vec(stdstr)
    coordinates=[g*u for g,u in zip(gradient,std,strict=True)]
    close(l1(coordinates),D(j["saved_marginals"][side]["absolute"]))
    close(inner(coordinates,coordinates).sqrt(),D(j["saved_marginals"][side]["independent"]))
    # Cross-check: sum the contributions by component and by input.
    column_norms=[l1([row[k]*std[k] for row in J]) for k in range(9)]
    assert sum(column_norms)>l1(coordinates)
    shared=dict(zip(labels,coordinates,strict=True))
    all_known=budget({**core,**shared})
    extended=budget({**core,**shared,**est})
    assert all_known["a_sigma_range"][0]>extended["a_sigma_range"][0]
    assert all_known["a_sigma_range"][1]<extended["a_sigma_range"][1]
    sides[side]=dict(primitive_signed_loads=shared,merged_absolute=l1(coordinates),
        separate_absolute_before_cancellation=sum(column_norms),
        listed_marginals=all_known,including_three_estimated_scales_only=extended,
        excluded_HLbL_gradient_at_reference=missing_row(std))

# A derivative can be invisible even with a fixed central soft value.
# Work exactly in the ring of first jets.  Probe and gap motions are
# symbolic.  The inherited rational mode N has N(0)=1 and N(a)=N(b)=0.
# For a first jet eps with eps^2=0, eps*N(z) depends only on N's value
# at the unperturbed argument.  No pole location is assigned to BHSM.
test=old["soft_test"]
assert test["exact_probe_null"] and test["zero_transfer_change_per_unit"]==1
assert test["inverse_power_coefficients_cancelled"]==2
assert test["physical_spectral_norm"] is None
a,b=test["dimensionless_nodes"]
assert 0<a<b
def jet_product(x,y):
    return x[0]*y[0],x[0]*y[1]+x[1]*y[0]
for z,expected in [(0,1),(a,0),(b,0)]:
    numerator=(a-z)*(b-z)
    assert numerator==a*b*expected
    # Check the constant and arbitrary slope coefficients separately.
    assert jet_product((0,1),(expected,0))==(0,expected)
    assert jet_product((0,1),(0,1))==(0,0)
idx=labels.index("muon_electron_mass_ratio")
u_ratio=D(j["sigma"]["plus"][idx])
assert D(j["sigma"]["minus"][idx])==u_ratio>0
# Added derivative d/du where u=(mass ratio - central ratio)/u_ratio.
# For an identity input correlation, variance changes by 2*w*d+d^2.
w_ratio=gradient[idx]*u_ratio
evidence=dict(soft_central_shift=0,soft_slope_per_unit=1,
              probe_value_and_slope_shifts=[[0,0],[0,0]],
              input_coordinate=labels[idx],coordinate_unit=u_ratio,
              listed_variance_increment_linear_coefficient=2*w_ratio,
              listed_variance_increment_quadratic_coefficient=1,
              applies_to="Probe information only. No physical slope assigned.",
              physical_slope=None)
# Unknown native and finite weak corrections are absent from these scales.
# A numerical error bar is not identifiable for the completed quantity.
output=dict(passed=True,source_sha256=sha(src),scope="Partial first-order covariance only",
    archived_calibrated_subtotal=old["prior_calibrated_subtotal"],
    primitive_order=labels,combined_gradient=gradient,non_primitive_marginals=core,
    model_estimates_separate=est,source_responses=sides,
    assumed_complete_covariance=False,new_central_terms_added=0,
    conditional_first_jet_information_test=evidence,
    original_guard=old["original_guard"],physical_guard_tested=False,
    unresolved=old["still_uncomputed"],measured_anomaly_used=False,
    physical_anomaly=None,physical_g_mu=None,total_uncertainty=None)
def encode(x):
    if isinstance(x,D):
        return format(x,".16g")
    raise TypeError(type(x))
raw=(json.dumps(output,default=encode,sort_keys=True,indent=2)+"\n").encode()
if len(sys.argv)==1:
    assert (root/"RESULT.json").read_bytes()==raw
elif len(sys.argv)==2:
    Path(sys.argv[1]).write_bytes(raw)
else:
    raise SystemExit("expected an optional output path")
print("PASS",sha(raw))
