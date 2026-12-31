"""Reproduce the instability bounds, phase turns and checks against optical support."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_triad as driver, bhsm_triad_light as light
from bhsm.systems import triad, triad_stability as st, triad_trial as trial
from bhsm.systems.gap_metric import require
import numpy as np

OUTPUT = driver.path(24).with_name("triad_analysis.json")


def cone_check(z,coefficients,bounds):
    """Instantaneous growth of mode +1 throughout the optically allowed cone."""
    ratio = np.array(bounds["ratio"])
    i,j,k = trial.I,trial.J,trial.K
    terms = coefficients[0]
    diagonal = ((k==i)&(j==0)) | ((k==j)&(i==0))
    weight = ratio[i]*ratio[j]*ratio[k]
    penalty = weight*np.where(diagonal,np.maximum(-terms.real,0.),abs(terms))
    total = np.sum(penalty)
    limit = bounds["limit"]
    # Pair azimuths separated by pi. All odd orders disappear, including
    # the as yet unreconstructed third harmonic. Keep all fast terms in the ODE.
    linear = -1j*z
    m = st.CARRIERS
    slow = m[i]+m[j]-m[k]==m[0]
    div = linear[i]+linear[j]+linear[k].conj()-linear[0]
    h = np.where(slow,0.,abs(terms/div))
    hmax = h@weight
    s = (abs(terms)*slow)@weight
    g = abs(coefficients)@weight
    d = h@(weight*(g[i]/ratio[i]+g[j]/ratio[j]+g[k]/ratio[k]))
    u = -1./bounds["gamma"]
    require(u>0 and hmax*u<1, "even optical test")
    rate = z[0].imag
    # Root of rate*(1-H*u) - S*u - D*u**2
    a = s+rate*hmax
    turn = np.sqrt(2*rate/(a+np.sqrt(a*a+4*rate*d)))
    even = dict(light_limit=np.sqrt(u), growth_floor=rate-(s+d*u)*u/(1-hmax*u),
                minimal_turn_amplitude=turn, slow=s, correction=hmax, velocities=g,
                remainder=d, max_relative_change=hmax*u)
    return dict(even=even,penalties=penalty, sum=total, minimal_turn_amplitude=np.sqrt(z[0].imag/total),
                light_limit=limit, growth_floor=z[0].imag-total*limit**2)


def read(path):
    b = path.read_bytes().replace(b"\r\n",b"\n")
    return json.loads(b),sha256(b).hexdigest()


def resolution(n):
    item,source = read(driver.path(n))
    check,digest = read(light.path(n))
    require(check["source_sha256_lf"]==source and item["inputs_sha256_lf"]==driver.INPUTS
            and item["checkpoint"]==driver.BASE and check["n"]==n, "provenance")
    d = item["results"]
    z = np.array(d["z"])@[1.,1j]
    modes = {}
    for name in ("pole","charged","shear"):
        coefficients = trial.tensor(d["cubic"],name)
        c,r = triad.extract(d["cubic"],name)
        a = st.assess(z,c,r)
        a["local"] = trial.local(z,coefficients)
        a["slow_coefficients"] = dict(c=triad.timing_series.pair(c),r=triad.timing_series.pair(r))
        if name == "charged":
            s = trial.section(z,c,r,a)
            a["refined"] = s
            a["cone"] = cone_check(z,coefficients,check["checks"]["cone"])
            if n==24:
                a["unaveraged"] = [trial.fast(z,coefficients,s,t) for t in (2.e-9,2.e-10)]
        modes[name] = a
    return dict(n=n, coefficients_sha256_lf=source, optical_sha256_lf=digest, modes=modes)


def encode():
    driver.inputs()
    record = dict(checkpoint=driver.BASE, turns=1432, additional_trips=0,
                  results=[resolution(n) for n in driver.SETTINGS],
                  status="Conditional dynamics of three cubic approximations. Optical positivity tested separately.",
                  empirical_reference=None, relative_error=None, physical_prediction=False,
                  formal_promotion=False, full_nonlinear_solution=False, formation_selected=False,
                  physical_seed_identified=False, stability_proved=False, encapsulation_proved=False,
                  FULL_BHSM_COMPLETE=False)
    return (json.dumps(driver.clean(st._plain(record)),indent=2,sort_keys=True,allow_nan=False)+"\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check",action="store_true")
    group.add_argument("--write",action="store_true")
    args = parser.parse_args()
    data = encode()
    if args.write:
        OUTPUT.write_bytes(data)
    require(OUTPUT.read_bytes().replace(b"\r\n",b"\n")==data,"saved analysis")
    print("Wrote" if args.write else "Verified",OUTPUT.name)
