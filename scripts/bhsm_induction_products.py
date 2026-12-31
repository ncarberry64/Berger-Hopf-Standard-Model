"""Test the incoming signed harmonic products for free relative phases and averaging windows."""
from hashlib import sha256
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_induction_passage as driver
from bhsm.systems import replacement_work as work
from bhsm.systems.gap_metric import require
import numpy as np
from scipy.linalg import eigvalsh

OUTPUT = driver.path(24).with_name("induction_products.json")


def window(z,width,lag=np.pi):
    lam = 1j*(z.conj()[:,None]-z[None,:])
    g = work.interval(lam,width)/width
    return eigvalsh(g*np.expm1(lam*lag),g)


def bound(z,width,target):
    """Off-diagonal envelope after normalizing by the positive diagonal."""
    s = z.imag
    lam = 1j*(z.conj()[:,None]-z[None,:])
    diff = np.expm1(lam*np.pi)-target
    diag = diff.diagonal().real*np.expm1(2*s*width)/(2*s)
    require(min(diag)>0,"positive diagonal")
    envelope = abs(diff/lam)*(1+np.exp(lam.real*width))/np.sqrt(np.outer(diag,diag))
    np.fill_diagonal(envelope,0.)
    return dict(minimum_width=width,goal=target,envelope=envelope,
                spectral_radius=eigvalsh(envelope)[-1])


def signed(rows,z):
    """Combine incoming readings in the same state, with each ray's last leg distinguished."""
    lam = 1j*(z.conj()[:,None]-z[None,:])
    avg = work.interval(lam,2*np.pi)/(2*np.pi)
    ratio = -np.exp(1j*np.pi*z)
    report = {}
    for name in ("triple_flux","triple_pressure"):
        def vectors(key):
            return np.array([[complex(*row["fine"]["in"][name][tag][key]) for row in rows]
                             for tag in ("(0, 5)","(6, 1)")])
        full,last = vectors("history"),vectors("last")
        def norm(x):
            return work.hermitian(x.conj().T@x*avg)
        present = norm(full)
        prior = norm(full-last)
        previous = norm(full*ratio)
        report[name] = dict(last_contribution=work.pair(last),now=work.pair(full),
                            single_leg_difference=eigvalsh(present-prior,prior),
                            entry_to_entry_difference=eigvalsh(present-previous,previous),
                            last_vs_whole_change=np.sqrt(eigvalsh(norm(last),norm(full*(1-ratio)))))
    return report


def encode():
    report = []
    for n in driver.CUTOFFS:
        data = driver.path(n).read_bytes().replace(b"\r\n",b"\n")
        row = json.loads(data)
        require(row["checkpoint"]==driver.BASE and row["inputs_sha256_lf"]==driver.INPUTS,"input chain")
        rows = row["results"]["modes"]
        z = np.array([complex(*r["z"]) for r in rows])
        report.append(dict(n=n,source_sha256_lf=sha256(data).hexdigest(),
                           signed=signed(rows,z),bounds=[bound(z,3.,.0004),bound(z,6.,.0009)],
                           windows=[dict(width=t,gains=window(z,t)) for t in (np.pi/2,np.pi,6.,2*np.pi,10.)]))
    out = dict(checkpoint=driver.BASE,results=report,physical_prediction=False,stability_proved=False,
               formal_promotion=False,full_nonlinear_solution=False,physical_seed_identified=False)
    return (json.dumps(driver.prev.prev.driver.clean(driver.prev.triad_stability._plain(out)),
                       indent=2,sort_keys=True,allow_nan=False)+"\n").encode()


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check",action="store_true")
    action.add_argument("--write",action="store_true")
    args = parser.parse_args()
    data = encode()
    if args.write:
        OUTPUT.write_bytes(data)
    require(OUTPUT.read_bytes().replace(b"\r\n",b"\n")==data,"saved product response")
    print("Wrote" if args.write else "Verified",OUTPUT.name)
