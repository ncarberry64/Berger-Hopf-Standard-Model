"""Compare moving parent energies at matched occupation, action and boundary data."""
import argparse
from hashlib import sha256
import json
from math import pi
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (parent_contact_energy, parent_energy_bound, parent_energy_correction,
                          parent_energy_cycle, parent_energy_motion, parent_energy_stability,
                          parent_energy_supply, parent_stationary_energy)
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "artifacts/systems/lepton_environment.json": "d133bfc54af8367013d3bb61600d5fc49529b6a9b27c7454a16e6575f888c593",
    "artifacts/systems/level_exchange.json": "7fe190f65ca51eea051c0d4d498b2f48180f36bd5fc4930f59791230249f4a5a",
    "artifacts/systems/equilibrium_history.json": "3d4c836461c6fb92b9d8b88d97727284fc898c490939457f6c4de439ad99e62e",
    "artifacts/systems/operation_muon_family_pauli_20261215.json": "27be8933c02a605c0ddc92d5a362f3af00f6da96e057c79fc69a05e78e31b99d"
}
OUTPUT = Path("artifacts/systems/parent_energy.json")


def audit(root=ROOT):
    def load(name):
        path = "artifacts/systems/"+name+".json"
        raw = (root/path).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(raw).hexdigest() == INPUTS[path], "changed input "+path)
        return json.loads(raw)
    electron, muon = load("electron"), load("operation_muon_family_pauli_20261215")
    saved = load("lepton_environment")
    stiffness = float(electron["results"]["hopf"]["local_static"]["kinetic_control_Z"])
    d = 1/(4*pi*pi*stiffness)
    require(abs(saved["results"]["pressure"]["screening"]-d) < 1.e-13, "screening control")
    contact = parent_contact_energy.audit(electron, load("equilibrium_history"), muon)
    stationary = parent_stationary_energy.audit(electron, muon, load("level_exchange"))
    cycles = parent_energy_cycle.audit(saved, muon, d)
    supply = parent_energy_supply.audit(saved, muon, d)
    motion = parent_energy_motion.audit(muon, d, supply)
    response = parent_energy_stability.audit(saved, muon, d)
    bound = parent_energy_bound.audit(electron, muon)
    correction = parent_energy_correction.audit(muon, supply, cycles, stationary)
    results = dict(contact=contact, stationary=stationary, cycles=cycles, supply=supply,
                   motion=motion, stability=response, bound=bound, correction=correction)
    return dict(checkpoint="94730436924ff4ac2bdbd02fd925d34f6eb591ad", inputs_sha256_lf=INPUTS,
                results=results, status="conditional matched comparisons and mass exclusions",
                assumptions=["removal of both occupations and matching compensation",
                             "absolute baseline cancels only for matched histories",
                             "moving meridian and radial controls are separate experiments"],
                empirical_reference="archived Operation Muon post-comparison only",
                relative_error=None, physical_prediction=False, physical_masses_derived=False,
                actual_parent_reference_selected=False, formal_promotion=False,
                physical_muon_lifetime=None, encapsulation_proved=False, FULL_BHSM_COMPLETE=False)


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    raw = encode(audit())
    if args.write:
        require(raw == encode(audit()), "repeat parent energy")
        (ROOT/OUTPUT).write_bytes(raw)
    if args.write or args.check:
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "parent energy")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
