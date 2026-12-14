"""Calibrated low-field spin and crossed-level response of a local pole.

Solve the dimensionless magnetic blocks before any SI conversion. This
is a conditional readout of the existing subtotal, without a new Pauli term.
"""
import hashlib
import json
import sys
from decimal import Decimal as D, getcontext
from pathlib import Path

if not (sys.flags.isolated and sys.flags.no_site and __debug__):
    raise SystemExit("run with python -I -S without optimization")
getcontext().prec = 80
root = Path(__file__).resolve().parent
pi = D("3.14159265358979323846264338327950288419716939937510582097494459230781640628620899")


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def close(x, y, tol="1e-53"):
    assert abs(x-y) <= D(tol)*max(abs(x),abs(y),D("1e-60")), (x,y)


raw = (root/"SOURCE_LEDGER.json").read_bytes()
data = json.loads(raw)
records = {}
for name, digest in data["predecessor_sha256"].items():
    blob = (root.parent/name).read_bytes()
    assert sha(blob) == digest
    if name.endswith(".json"):
        records[name] = json.loads(blob)
prev = "operation_muon_uncertainty_20261214/"
scales, budget = records[prev+"SOURCE_LEDGER.json"], records[prev+"RESULT.json"]
readout = records["operation_muon_physical_readout_20261214/RESULT.json"]
probe = records["operation_muon_transverse_probe_20261214/RESULT.json"]
assert all(k["passed"] for k in [budget, readout, probe])
assert not budget["measured_anomaly_used"] and not readout["external_target_used"]
assert budget["physical_anomaly"] is budget["total_uncertainty"] is None
assert probe["physical_guard"] == budget["original_guard"] == "2e-10"
ipath = "artifacts/muon_calibrated_pauli_20261009/inputs.json"
assert scales["local_source_sha256"][ipath] == data["local_source_sha256"][ipath]
assert budget["archived_calibrated_subtotal"] == readout["prior_calibrated_subtotal"]
a0 = D(readout["prior_calibrated_subtotal"]["a"])


def block(n, spin, b, a):
    """Positive root, fixed z spin label, negative charge, longitudinal p=0."""
    orientation = 1 if b > 0 else -1
    j = n+(1+orientation*spin)//2
    offset = spin*a*b/2
    if j == 0:
        return D(1)+offset
    # Diagonalize the dimensionless Dirac block via its characteristic
    # equation. The two components have the same beta Sigma_z eigenvalue.
    h11, h22 = 1+offset, -1+offset
    h12 = (2*j*abs(b)).sqrt()
    det = h11*h22-h12*h12
    tr = h11+h22
    energy = (tr+(tr*tr-4*det).sqrt())/2
    close((energy-h11)*(energy-h22), h12*h12)
    return energy


def split(n, b, a):
    """Return same-orbit spin gap, adjacent orbital gap and crossed gap."""
    sign = 1 if b > 0 else -1
    up, down = block(n,sign,b,a), block(n,-sign,b,a)
    next_down = block(n+1,-sign,b,a)
    s, c, x = up-down, next_down-down, up-next_down
    close(s-c, x)
    close(c, 2*abs(b)/((1+2*n*abs(b)).sqrt()+(1+2*(n+1)*abs(b)).sqrt()))
    close(x, a*abs(b))
    assert c > 0
    return s, c, x


def eliminate_negative(n, s, a):
    """Coefficient of b in the pole shift for x=sqrt(b), D=E-H."""
    # At E=+1 the opposite energy equation has D0=2. Keep the
    # virtual transition through that equation as well as the direct row.
    coupling_squared = D(2*n+1+s)  # exact oscillator matrix element squared
    d2 = -s*a/2
    return -(d2-coupling_squared/2)


def check_blocks():
    """Verify the two orientations and the approach to zero from finite B."""
    checks, errors = 0, []
    for a in (D(0), a0):
        for n in (0, 1, 4):
            u, d, o = [eliminate_negative(k,s,a) for k,s in
                       ((n,1),(n,-1),(n+1,-1))]
            close(u-d, 1+a)
            close(o-d, D(1))
            close(u-o, a)
            close(u-(1+a0)*o+a0*d, (a-a0)*(o-d))
            last = None
            for b in map(D, ("1e-5", "1e-7", "1e-9", "1e-11", "1e-13")):
                s, c, x = split(n, b, a)
                for i in (-1, 1):
                    close(block(n,i,b,a), block(n,-i,-b,a))
                close(block(n,1,-b,a)-block(n,-1,-b,a), -s)
                for q, r in zip(split(n,-b,a), (s,c,x), strict=True):
                    close(q,r)
                err = abs(s/b-(1+a))
                assert err <= b*(2*n+1)/2
                if last is not None:
                    assert D("99.9") < last/err < D("100.1")
                last = err
                if a and n == 0:
                    errors.append(dict(field_over_critical=b,spin_slope_absolute_error=err,
                                       crossed_slope_absolute_error=abs(x/b-a)))
                    close(x/(c*(1+c/2)), a)
                checks += 2
    return dict(orientations_and_levels=checks,zero_field_convergence_n0=errors)


tests = check_blocks()
# A local planar Landau experiment would need both b and l_B^2/R^2
# small. Solve the simultaneous optimization without assigning an SI
# radius or a physical pole mass to the local six-component trial.
mR = D(str(probe["homogeneous_split"]["mR"]))
least_max = 1/mR
assert least_max > 1000 and probe["field_reduction"]["energy_slope_norm"] == 0
close(least_max**2, 1/(mR*mR))
trial = dict(trial_mR=mR, smallest_max_of_B_over_Bc_and_lB2_over_R2=least_max,
             scale_product=least_max**2, trial_mass_identified_with_pole=False,
             planar_weak_field_window_with_local_mass=False)

# Calibrate the SI readout of the dimensionless results only.
si = data["exact_SI"]
e, h, c = [D(si[k]) for k in ("e_C","h_J_s","c_m_s")]
hbar = h/(2*pi)
values = data["calibration"]
A, Ry, ratio, duration_ps = [D(values[k]["value_decimal"]) for k in
    ("alpha_inverse_0","R_infinity","muon_electron_mass_ratio","positive_muon_lifetime")]
m = 2*h*Ry*A*A*ratio/c
close(m*c*c/D(si["one_GeV_J"]), D(scales["muon_mass"]), "3e-15")
Bcrit = m*m*c*c/(e*hbar)
K = e/(2*pi*m)
close(K, m*c*c/(h*Bcrit))
spin = K*(1+a0)
crossed = K*a0
close(spin-K,crossed)
close(crossed/K,a0)
mu_up = -h*spin/2
close(mu_up, -(1+a0)*e*hbar/(2*m))
duration = duration_ps*D("1e-12")
# One tesla is a unit check, not an assumed laboratory field.
S, C, X = [v*m*c*c/h for v in split(0,1/Bcrit,a0)]
close(X,crossed)
close(S-X,C)
close((K-C)/K, D(1)/(2*Bcrit), "1e-13")
scale = dict(optical_mass_kg=m,critical_field_T=Bcrit,orbital_Hz_per_T=K,
             nominal_amplitude_J_per_T_per_unit_a=h*K/2,
             signed_mu_minus_up_J_per_T=mu_up,
             energy_gap_J_per_T=h*spin,energy_gap_eV_per_T=h*spin/e,
             signed_up_minus_down_Hz_per_T=spin,crossed_Hz_per_T=crossed,
             angular_spin_rad_per_s_T=2*pi*spin,angular_crossed_rad_per_s_T=2*pi*crossed,
             spin_phase_rad_per_T_at_reference_duration=2*pi*spin*duration,
             crossed_phase_rad_per_T_at_reference_duration=2*pi*crossed*duration,
             response_Hz_per_T_per_1e_minus_10_a=K*D("1e-10"),
             one_T_point_model_spin_minus_linear_Hz=S-spin,
             one_T_point_model_relative_spin_shift=(S-spin)/spin,
             one_T_point_model_relative_crossed_error=abs(X/crossed-1))

old_si = data["november_subtotal_check_only"]
old_checks = {"mu_minus_J_per_T": mu_up,
              "spin_splitting_magnitude_J_per_T": h*spin,
              "anomalous_precession_magnitude_rad_per_s_per_T": 2*pi*crossed}
reference_error = max(abs(x/D(old_si[k])-1) for k,x in old_checks.items())
assert reference_error < D("1e-15")


def spread(w):
    """Sharp marginal sensitivity with arbitrary PSD correlations."""
    upper = sum(map(abs,w))
    lower = max(D(0),2*max(map(abs,w))-upper)
    diagonal = sum(x*x for x in w).sqrt()
    assert 0 < lower < diagonal < upper
    return dict(low=lower, high=upper, illustrative_diagonal=diagonal)


def propagate(side):
    """Apply the mass derivative to the same nine input coordinates once."""
    record = budget["source_responses"][side]
    names = budget["primitive_order"]
    assert names[:3] == ["alpha_inverse_0","R_infinity_m_minus1","muon_electron_mass_ratio"]
    loads = [D(record["primitive_signed_loads"][name]) for name in names]
    loads += list(map(D,budget["non_primitive_marginals"].values()))
    assert len(loads)==17
    std = list(map(D,scales["sigma"][side]))
    actual = [D(str(values[k]["standard_uncertainty"])) for k in
              ("alpha_inverse_0","R_infinity","muon_electron_mass_ratio","positive_muon_lifetime")]
    assert actual == std[:4]
    dm = [2*std[0]/A, std[1]/Ry, std[2]/ratio]+[D(0)]*14
    for k,(x,y) in enumerate(zip(dm[:9],map(D,scales["mass_gradient"]),strict=True)):
        close(x,y*std[k]/D(scales["muon_mass"]), "2e-14")
    orbital = [-K*u for u in dm]
    spin_load = [K*v+(1+a0)*p for v,p in zip(loads,orbital,strict=True)]
    x_load = [K*v+a0*p for v,p in zip(loads,orbital,strict=True)]
    recovered = []
    for z,y,p in zip(spin_load,x_load,orbital,strict=True):
        close(z-p,y)
        recovered.append((y-a0*p)/K)
    for x,y in zip(recovered,loads,strict=True):
        close(x,y)
    summary = spread(recovered)
    for k,t in zip(("low","high"),record["listed_marginals"]["a_sigma_range"],strict=True):
        close(summary[k],D(t),"2e-14")
    return dict(spin_Hz_per_T=spread(spin_load),crossed_Hz_per_T=spread(x_load),
                orbital_Hz_per_T=spread(orbital),crossed_over_orbital=summary,
                spin_mass_ratio_lane=spin_load[2],crossed_mass_ratio_lane=x_load[2])


def finite_time_readout():
    """Pole log-derivative, checked on all independent nuisance directions."""
    # Each signal j has unknown complex normalization Z_j(B) and an
    # independent inverse lifetime G_j(B). Work with first log derivatives.
    # Columns are d ln|Z|, d arg Z, dG, d(E/h), each per tesla.
    def phase_rate(t):
        return [D(0),D(1),D(0),-2*pi*t]
    def log_magnitude(t):
        return [D(1),D(0),-t/2,D(0)]
    def subtract(x,y):
        return [p-q for p,q in zip(x,y,strict=True)]
    phase = subtract(phase_rate(duration), phase_rate(D(0)))
    mag = subtract(log_magnitude(duration), log_magnitude(D(0)))
    assert mag == [0,0,-duration/2,0]
    assert phase[:3] == [0,0,0]
    close(-phase[-1]/(2*pi*duration),D(1))
    # Ordered as n up, n+1 down, n down. Unknown common offsets are allowed.
    X, C = [1,-1,0], [0,1,-1]
    assert sum(X)==sum(C)==0
    row = [D(i)-a0*j for i,j in zip(X,C,strict=True)]
    # From the n=0 positive-field slopes; verify from a second clock
    # observable too. Spin, anomaly and orbital phases share the same t.
    slopes = [K*(1+a0/2), K*(1-a0/2), -K*a0/2]
    def apply(weights):
        return -phase[-1]*sum(i*v for i,v in zip(weights,slopes,strict=True))
    cal_phase = apply(C)
    close(cal_phase, 2*pi*duration*K)
    close(apply(X)/cal_phase, a0)
    close(apply(X)+cal_phase, 2*pi*duration*spin)
    assert abs(apply(row)) < D("1e-70")
    # Uniform error L on each of the three phase changes, differentiated
    # with respect to the field. Worst ratio error is attained by signs
    # (+,-,+) for a0>0. Solve the inequality for L; no L is assumed.
    target = D("1e-10")
    norm = sum(map(abs,row))
    limit = target*cal_phase/(norm+2*target)
    close((apply(X)+2*limit)/(cal_phase-2*limit)-a0,target)
    return dict(reference_duration_s=duration, phase_difference_rad_per_T_per_unit_a=cal_phase,
                sensitivity_example_delta_a=target,
                corresponding_crossed_phase_change_rad_per_T=target*cal_phase,
                max_per_signal_phase_slope_error_for_example_rad_per_T=limit,
                actual_per_signal_error_bound=None,
                uses_width_as_magnetic_splitting=False,
                independent_pair_propagators_supplied=False)


result = dict(passed=True,source_sha256=sha(raw),dimensionless_checks=tests,
              pole_phase_test=finite_time_readout(),
              prior_SI_max_relative_difference=reference_error,
              scope="Local rest-frame Dirac-Pauli calculation with externally calibrated subtotal",
              calibrated_readout=scale,trial_scale_test=trial,
              retained_uncertainty_only={k:propagate(k) for k in ("plus","minus")},
              missing=budget["unresolved"],measured_moment_used=False,
              original_guard=budget["original_guard"],physical_guard_tested=False,
              physical_anomaly=None,physical_g_mu=None,physical_spin_slope=None,total_uncertainty=None)
out = (json.dumps(result,indent=2,sort_keys=True,default=lambda x:format(x,".17g"))+"\n").encode()
if len(sys.argv)==1:
    assert out==(root/"RESULT.json").read_bytes()
elif len(sys.argv)==2:
    Path(sys.argv[1]).write_bytes(out)
else:
    raise SystemExit("expected an optional output path")
print("PASS",sha(out))
