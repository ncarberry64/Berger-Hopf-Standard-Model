"""Test joint initial occupations against both charge regions before replay."""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for var in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
        os.environ[var] = "1"
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_electron_integration as old, bhsm_sixth_base as base
from bhsm.systems import coupled_response as cp, overlap_budget as budget
from bhsm.systems.gap_metric import require

INPUTS = {
    "loop_charge":"95f954027a4db42f5ac93d74a67fdbd3f4f5779d11bb1db127ef264c828d9d24",
    "electron_integration":"64fb31c6b0aabff67c88fc03c38e8fdf16cd9ccbe3bcb94397c775aa8a99ef8d",
    "formation_flow":"2fc6aa60ce02bffeda00ba5b0683df35ef73519f7bdf98caac78405c20967a44",
}
OUTPUT = old.ROOT/old.FOLDER/"overlap_budget.json"


def encode():
    inputs = {}
    for k,h in INPUTS.items():
        data = (OUTPUT.parent/(k+".json")).read_bytes().replace(b"\r\n",b"\n")
        require(sha256(data).hexdigest()==h,k)
        inputs[k] = json.loads(data)["results"]
    previous = old.inputs()
    a,state = cp.fp.ec.build(previous["electron"],previous["circulation"])
    trials = inputs["loop_charge"]["releases"]["trials"]
    cut = inputs["electron_integration"]["profile"]["markers"]["flow"]["y"]
    result = budget.compare(a,state,cut,trials)
    out = dict(checkpoint=base.BASE, inputs_sha256_lf=INPUTS, results=result,
               assumptions=["initial round unit slice with zero extrinsic curvature",
                            "inherited charge phases, reflected vacancy and zero Maxwell data",
                            "monopole and dipole compensate pair energy and momentum",
                            "optional normalized harmonic cubic, preserving the first three angular moments",
                            "complete homogeneous transport or nondecreasing three-quarter inventory",
                            "both integrated regional targets, same total passing energy and proper volume"],
               empirical_reference=None, relative_error=None, formation_selected=False,
               physical_prediction=False, stability_proved=False, full_nonlinear_solution=False,
               FULL_BHSM_COMPLETE=False, status="Conditional initial constraints and inventory bound")
    return (json.dumps(old.clean(out),sort_keys=True,allow_nan=False,indent=2)+"\n").encode()


if __name__ == "__main__":
    args = base.arguments(__doc__)
    data = encode()
    if args.write:
        require(data==encode(), "repeatability")
        OUTPUT.write_bytes(data)
    require(OUTPUT.read_bytes().replace(b"\r\n",b"\n")==data,"launch result")
    print("Verified",OUTPUT.name)
