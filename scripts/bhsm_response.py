"""Compare identifiable response projections with the saved BHSM research baseline."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bhsm.systems import (boundary_response, lepton_response, metric_response,
                          neutral_response, shared_response)

OUTPUT = Path("artifacts/systems/shared_response.json")
INPUTS = (
    "artifacts/systems/baseline.json",
    "docs/frozen_predictions.json",
    "artifacts/action_extension/BHSM_AE4_CURRENT_C2_TERMINAL_HS_JET_TRANSPORT.json",
    "artifacts/action_extension/BHSM_AE4_CURRENT_C2_FACTORIZED_HS_CALDERON.json",
    "src/neutral_bridge_pmns_source.py",
    "src/bhsm/interface/completion/pair_wake_neutrino_bvp_v14_55.py",
)


def audit(root):
    snapshot = json.loads((root / INPUTS[0]).read_bytes())
    saved = snapshot["results"]
    if (snapshot["milestone"] != "bhsm-systems-2026-12-15"
            or saved["action"] != "BHSM-AE-4.0.0" or saved["event"]["physical_event_blocks"] is not None
            or saved["event"]["physical_terminal_load"] is not None):
        raise ValueError("review the changed milestone before transferring a result")
    # The family calculation reads the historical candidate rule only.
    archive = json.loads((root / INPUTS[1]).read_bytes())
    family = shared_response.family_audit(saved, archive)
    lepton = lepton_response.audit(saved)
    return {
        "baseline": snapshot["milestone"], "action": saved["action"],
        "scope": "conditional projections and controls on their stated domains",
        "physical_prediction": False, "common_physical_state_selected": False,
        "inputs_sha256_lf": {
            path: sha256((root / path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            for path in INPUTS
        },
        "results": {
            "boundary": boundary_response.audit(root, saved),
            "family": family,
            "lepton": lepton,
            "mass_magnetic": shared_response.mass_magnetic_join(family, lepton),
            "neutral": neutral_response.audit(saved),
            "matter_cycle": shared_response.cell_audit(saved),
            "motion_light": metric_response.audit(saved),
        },
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="verify the stored research record")
    group.add_argument("--write", action="store_true", help="update only the response record")
    group.add_argument("--section", help="inspect one response in JSON")
    group.add_argument("--json", action="store_true", help="print all results with provenance")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible response calculation")
        target = ROOT / OUTPUT
        if args.write:
            target.write_bytes(payload.encode("utf-8"))
            print("Wrote", OUTPUT.as_posix())
        elif not target.exists() or target.read_text(encoding="utf-8") != payload:
            raise SystemExit("Response differs. Inspect inputs and assumptions before regenerating.")
        else:
            print("Verified", OUTPUT.as_posix())
    elif args.section is not None:
        if args.section not in report["results"]:
            parser.error("unknown section, choose from " + ", ".join(report["results"]))
        print(encode(report["results"][args.section]), end="")
    elif args.json:
        print(encode(report), end="")
    else:
        print(report["scope"])
        print("Read docs/BHSM_SHARED_RESPONSE.md or select --section", ", ".join(report["results"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
