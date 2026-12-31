"""Joint moving support on the closed smooth branch at ef8acb2c."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
sys.path.insert(0, str(ROOT))

from scripts import bhsm_electron_integration as previous
from bhsm.systems import deformation, moving_flux, moving_momentum, support_axes
from bhsm.systems.gap_metric import require

BASE = "ef8acb2c75ced1c4558282c0a2a6f202c66511f6"
INPUTS = {**previous.PREVIOUS, **previous.INPUTS,
          "electron_integration": "64fb31c6b0aabff67c88fc03c38e8fdf16cd9ccbe3bcb94397c775aa8a99ef8d"}
OUTPUT = Path("artifacts/systems/moving_support.json")


def inputs():
    raw = previous.inputs()
    data = (ROOT/previous.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(data).hexdigest() == INPUTS["electron_integration"], "electron restart")
    raw["electron_integration"] = json.loads(data)
    require(raw["electron_integration"]["inputs_sha256_lf"] == {**previous.PREVIOUS, **previous.INPUTS},
            "same coupled solution")
    return raw


def current(raw):
    """Evaluate both moving contours on a common slice."""
    fine = raw["deformation"]["results"]["scan"][-1]
    run, sol, _ = deformation.resume(raw, fine)
    normal = moving_flux.measure(run, sol)
    energy = moving_flux.energy_cut(run, sol)
    require(abs(normal["charge_change"]-fine["marker"]["positive_charge"][0]) < 1.e-8,
            "saved integrated occupation")
    require(normal["net"] < 0 and energy["net"] < 0, "outgoing signed current")
    return dict(normal=normal, energy_cut=energy, amplitude=.01,
                charge_at_001=normal["rest_charge"]+.01**2*normal["charge_change"],
                fractional_change_at_001=.01**2*normal["charge_change"]/normal["rest_charge"],
                integrated_rate_at_001=.01**2*normal["net"],
                local_rms_at_001=.01*normal["signed_rms"])


def audit(raw):
    """Compare the same smooth motion in the transport, field and current equations."""
    momentum = moving_momentum.audit(raw)
    axes = support_axes.audit(raw, momentum)
    flux = current(raw)
    row = momentum["scan"][-1]
    sky = raw["electron_integration"]["results"]["sky"]
    reference = row["inventory"][0]/row["base"][0]**.75
    floors = {k: v["normalized_inventory_floor"] for k, v in momentum["launch_test"]["launches"].items()}
    require(abs(reference-sky["archived_inventory"]) < 1.e-9 and reference < min(floors.values()),
            "independent stationary inventory and launch floors")
    return dict(momentum=momentum, axes=axes, flux=flux,
                formation=dict(normalization="common initial optical energy to the three-quarter power",
                               retained_inventory=reference, launch_floors=floors,
                               minimum_excess=min(floors.values())-reference,
                               full_distribution_accessible_from_tested_launches=False,
                               assumption="complete collisionless continuation tending in L1 to the saved population"),
                assumptions=["fixed signed occupation pair, winding five, inherited mass and optical units",
                             "free metric, Maxwell, charged profiles and causal neutral paths",
                             "growing tangent with independent angular origins and amplitudes",
                             "no free higher-order incoming modes or external reservoir",
                             "quadratic mean and cubic first harmonic only, no controlled finite-amplitude remainder"])


def encode():
    report = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1432, additional_trips=0,
                  status="Conditional motion about the previously prepared smooth solution",
                  results=audit(inputs()), empirical_reference=None, relative_error=None,
                  physical_prediction=False, formal_promotion=False, full_nonlinear_solution=False,
                  formation_selected=False, physical_seed_identified=False, stability_proved=False,
                  encapsulation_proved=False, FULL_BHSM_COMPLETE=False)
    return (json.dumps(previous.clean(report), indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = encode()
    if args.write:
        require(result == encode(), "repeat the joint support calculation")
        (ROOT/OUTPUT).write_bytes(result)
    require(result == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "compare moving support")
    print("Verified", OUTPUT.as_posix())


if __name__ == "__main__":
    main()
