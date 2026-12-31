"""Test directional pressure, differential rotation and outgoing disturbances."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[var] = "1"
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import directional_audit as da
import numpy as np
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/radial_induction.json": "a7323197cd9957505d6ddfb98694d145f9255996d35c0b8be72b2bd8bafe7042",
    "artifacts/systems/loop_charge.json": "95f954027a4db42f5ac93d74a67fdbd3f4f5779d11bb1db127ef264c828d9d24",
    "artifacts/systems/circulation.json": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "artifacts/systems/selection.json": "a5f712ae4f3e82ed9d7f79d587a454b6d08af5f4cc824ccc4f0dbf3678372931",
    "artifacts/systems/electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660"
}
OUTPUT = Path("artifacts/systems/directional_flow.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def histories(electron, energy, workers=3):
    """Each job evolves new data or checks a finer charged cutoff independently."""
    jobs = [(case, electron, energy) for case in da.CASES]
    if workers == 1:
        return dict(zip(da.CASES, map(da.history, jobs)))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return dict(zip(da.CASES, pool.map(da.history, jobs)))


def audit(root=ROOT, workers=3, build=histories):
    radial, loop, circ, selection, electron = [load(root, k)["results"] for k in INPUTS]
    energy = loop["releases"]["trials"]["equal_energy"]["energy"]
    require(energy == circ["moving"]["selected"]["pair_energy"] == radial["stationary_energy"]
            and selection["radial"]["strong"]["mix"] == 1/32, "starting comparison")
    source = {"results": electron}
    runs = build(source, energy, workers)
    core, fine, broad = [da.model(source, name) for name in ("base", "fine", "broad")]
    require(abs(core.p.flux.bath-circ["streams"]["signed_distribution_ceiling"]) < .001 and
            abs(core.p.r.a.contrast(core.p.stationary)-circ["joint"]["charge_contrast"]) < 1.e-8,
            "stationary parent")
    cases = {}
    for name, run in runs.items():
        d = broad if name == "broad" else fine if name.endswith("fine") else core
        start = d.evaluate(da.launch(d, energy, name))
        require(abs(run["total"][0]-start["total"]) < 1.e-9 and len(run["time"]) == 4097 and
                abs(run["time"][-1]-16*np.pi) < 1.e-12, "launch and time span")
        cases[name] = da.measure(d, name, run)
    for a, b in (("base", "fine"), ("push", "push_fine")):
        for key in ("weight", "charge", "h", "u", "shift", "d", "ray_energy"):
            require(np.max(abs(runs[a][key]-runs[b][key])) < 1.e-7, "charged resolution")
    for name in ("matched", "reverse"):
        require(abs(cases[name]["target_difference"]) < 1.e-9, "matched launch")
    old = radial["trials"]["unchanged"]
    require(abs(cases["base"]["initial_scale_energy"]-old["initial_metric_energy"]) < 1.e-7 and
            old["difference_from_target"] < 0 < cases["base"]["target_difference"], "energy correction")
    for d in (core, broad):
        require(da.intensity_margin(d) > 1.e5, "population margin")
    results = dict(cases=cases, radial_only=dict(initial_gap=old["difference_from_target"],
                   peak=old["weight_range"][1], final=old["cycle_weights"][-1]),
                   linear={k: da.linear(d) for k, d in (("base", core), ("fine", fine), ("broad", broad))},
                   matched_matter_energy=round(core.balanced()[1], 10), wider_probe=da.mixed(core),
                   original_angular_growth=radial["saved_angular_growth"],
                   transfer_order=["clock and scale", "differential rotation", "strain", "internal"],
                   optical_cycles=8, intervals_per_cycle=512, trace_stride=8, inner_cut=.75,
                   total_variation_below=1.e-7, work_error_below=1.e-7, norm_error_below=1.e-8,
                   charged_refinement_below=1.e-7, physical_capture_derived=False, full_metric_solved=False)
    return dict(checkpoint="45c733c9e78e126f5b60ef71961a150383a322c7", inputs_sha256_lf=INPUTS,
                status="finite constrained directional test and linear propagation on the optical parent",
                assumptions=["same signed pair and reconstructed parent distribution, no external drive",
                             "fixed mean size, one reflected scalar profile and torus symmetry",
                             "leading isotropic static tensor stiffness, fitted anisotropic ray transport",
                             "full charged dynamics with linear metric vertices, quadratic metric and ray actions",
                             "one shifted phase generator and four strain modes, three and six in the wider test",
                             "signed quadratic local wave and ray work in the optical reference"],
                results=results, physical_prediction=False, empirical_reference=None, relative_error=None,
                FULL_BHSM_COMPLETE=False, formal_promotion=False)


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    raw = encode(audit(workers=args.workers))
    if args.write:
        require(raw == encode(audit(workers=args.workers)), "repeat materialization")
        (ROOT/OUTPUT).write_bytes(raw)
    if args.write or args.check:
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "directional record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
