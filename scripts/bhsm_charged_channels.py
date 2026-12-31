"""Reproduce the two charged scalar channels from the existing optical checkpoint."""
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

from bhsm.systems import (channel_covariance, channel_impulse, channel_joint, channel_moments,
                          channel_reaction, channel_source, channel_transport)
from bhsm.systems.gap_metric import require
from bhsm.systems.lepton_optical import scales

CHECKPOINT = "54c66813a421be67dc753501b1ee72a49cefffab"
BASE = Path("artifacts/systems")
OUTPUT = BASE/"charged_channels.json"
HISTORY = BASE/"charged_channels_history.json"
ACTION = "artifacts/action_extension/BHSM_AE31_C2_INTRINSIC_M4_LEPTON_ACTION.json"
OLD = "docs/BHSM_COMPLETION_GAP_CLOSURE_V2.json"
ARCHIVE = "theory/mass_scheme_audit.json"
MUON = "operation_muon_family_pauli_20261215"
INPUTS = {
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    MUON: "27be8933c02a605c0ddc92d5a362f3af00f6da96e057c79fc69a05e78e31b99d",
    "encapsulation_response": "58a8a57e2983a74c42fddda9da2924d7df0a5ee0cdb6c10c4af51d4fc7b68dff",
    "encapsulation_history": "69762beff0fd953c0b4f0f3d803fe603dbc17b548573100c563174ecc003824a",
    "parent_energy": "d2cd3940dd339c3c06756759f2e7a06fbf2ec4ffa17d847d48508ccb2e71bd70",
    ACTION: "c0e851100fcaa04c1968081a3940d938b7c64c857fe416f7f7795974a9053850",
    OLD: "0aef688863f132241175c2338b6277cce23606bbabc060e4f0f27e3d98d1012f",
    ARCHIVE: "8452ba3750fff5ab0efc0736f2d4cf48750744f5cfc460e31049cf8865263b4e",
}


def load(key, root=ROOT):
    path = Path(key) if key.endswith(".json") else BASE/(key+".json")
    data = (root/path).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(data).hexdigest() == INPUTS[key], "changed input "+key)
    return json.loads(data)


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return list(map(clean, x))
    return float(f"{x:.13g}") if isinstance(x, float) else x


def audit():
    electron, muon = load("electron"), load(MUON)
    family, reference = muon["family"], muon["post_comparison"]
    start = load("encapsulation_history")
    trials = start["trials"]
    xs = scales(electron, muon)
    require(start["original_case"] == "e" and start["turns"] == 1154 and
            all(trials[k]["model"]["mu"] == xs[k] for k in xs), "original inputs")
    channels = load("encapsulation_response")["results"]["channels"]
    stationary = load("parent_energy")["results"]["stationary"]
    force = channel_source.audit(electron, stationary)
    covariance = channel_covariance.audit(electron, family, trials["e"], xs["tau"])
    moments = channel_moments.audit(electron, family, trials["e"], xs["tau"])
    samples = {}
    impulse = channel_impulse.audit(electron, family, reference, trials, samples=samples)
    transport, ends = channel_transport.audit(electron, trials, samples)
    centers = {"static": channels["returned_center"], "trace": channels["equal_trace_center"],
               "two_return": impulse["before_comparison"]["center"]}
    joint = channel_joint.audit(family, reference, channels)
    reaction = channel_reaction.audit(
        family, reference, stationary, force, load(OLD)["lepton_eta"]["preferred_candidate"],
        load(ACTION)["conditional_tree_mass_operator"],
        load(ARCHIVE)["schemes"]["MIXED_DEFAULT"], centers)
    results = dict(covariance=covariance, moments=moments, impulse=impulse, transport=transport,
                   source=force, joint=joint, reaction=reaction)
    flags = dict(checkpoint=CHECKPOINT, inputs_sha256_lf=INPUTS, physical_prediction=False,
                 formal_promotion=False, physical_masses_derived=False, FULL_BHSM_COMPLETE=False)
    saved = dict(**flags, original_case="e", initial_turn=1154, turns=1156, trials=ends,
                 preparation="Unforced continuations only. Muon and tau are alternate preparations "
                             "from 1152. No perturbed column is the new reference.")
    report = dict(**flags, status="conditional charged scalar responses and exclusions",
                  assumptions=["real homogeneous scalar probes, common spatial winding",
                               "independent preparation per family, inherited charge anchor",
                               "optical dynamics, static scalar closure and rest pole tests kept separate"],
                  history=HISTORY.as_posix(), results=results,
                  empirical_reference="frozen on-shell comparison only", relative_error=None,
                  physical_occupation_selected=False, encapsulation_proved=False)
    return clean(report), saved


def encode():
    result, saved = audit()
    def dump(x, indent):
        return (json.dumps(x, sort_keys=True, indent=indent, allow_nan=False)+"\n").encode()
    return {OUTPUT: dump(result, 2), HISTORY: dump(saved, 1)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat charged channels and unforced history")
        for name, raw in outputs.items():
            (ROOT/name).write_bytes(raw)
    for name, raw in outputs.items():
        require(raw == (ROOT/name).read_bytes().replace(b"\r\n", b"\n"), "check "+str(name))
        print("Verified", name.as_posix())


if __name__ == "__main__":
    main()
