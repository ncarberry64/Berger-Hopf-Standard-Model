"""Continue the five moving electron histories from trip 1174 and test sustained recovery."""
import argparse
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

import numpy as np

from bhsm.systems import (sustain_feedback, sustain_history as sh, sustain_limit,
                          sustain_read, sustain_score)
from bhsm.systems.gap_metric import require

CHECKPOINT = "2f28603ea988cb282a1e4497f3d512739d3ca02b"
OUTPUT = sh.FOLDER/"sustained_motion.json"
HISTORY = sh.FOLDER/"sustained_motion_history.json"


def clean(x):
    if isinstance(x, np.ndarray):
        return clean(x.tolist())
    if isinstance(x, np.generic):
        return clean(x.item())
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return list(map(clean, x))
    return float(f"{x:.13g}") if isinstance(x, float) else x


def materialize(records, cuts):
    start, old, electron = (sh.load(k) for k in ("parent_patterns_history", "parent_patterns", "electron"))
    require(old["turns"] == sh.CUT and len(records) == sh.COUNT and cuts[0] == sh.initial(start),
            "original comparison windows")
    r = sh.model(electron, cuts[0]["e"]["model"]["mu"])
    for j, row in enumerate(records):
        a = sh.CUT+j*sh.LONG
        require(row["first"] == a+1 and row["last"] == a+sh.LONG, "consecutive blocks")
        if j:
            for key in row["ledger"]:
                require(row["ledger"][key]["live"][0] == records[j-1]["ledger"][key]["live"][-1],
                        "same energy at join")
    last = cuts[sh.COUNT]
    turns = sh.CUT+sh.COUNT*sh.LONG
    require(all(c["turns"] == turns for c in last.values()), "matched terminal histories")
    flags = dict(checkpoint=CHECKPOINT, inputs_sha256_lf=sh.INPUTS, initial_turn=sh.CUT,
                 turns=turns, original_case="e", physical_prediction=False, physical_masses_derived=False,
                 encapsulation_proved=False, stability_proved=False, physical_occupation_selected=False,
                 formal_promotion=False, FULL_BHSM_COMPLETE=False)
    history = dict(**flags, trials={"e": last["e"]}, comparisons={k: last[k] for k in sh.ARMS},
                   preparation="All five electron histories continue from 1174 with no new turn. "
                   "The other family and empty trials remain at 1174 in parent_patterns_history.json.")
    summary = sustain_score.score(r, cuts, records, old["results"]["finite"]["cases"])
    diff = np.subtract(cuts[0]["total_plus"]["state"], cuts[0]["e"]["state"])
    feedback = sustain_feedback.feedback(r.layer, dict(state=diff))
    report = dict(**flags, history=HISTORY.as_posix(), results=summary, blocks=records,
                  threshold=sustain_limit.audit(electron, start), feedback=feedback,
                  status="conditional finite persistence test and transmitting-mode recovery criteria",
                  cells=sh.CELLS, tolerance=1.e-10, comparison_trips=[1159, 1162],
                  assumptions=["same restricted optical equations, same clock, no pulse or mixing reset",
                               "disjoint groups of four trips relative to each test's first four",
                               "second 128 trips added after the first half to span the slow diagonal beat",
                               "modal cancellation conditional on compactness and charged and Maxwell convergence",
                               "phase floors relax each circular shift of one trip independently"],
                  empirical_reference=None, relative_error=None)
    def dump(x, indent):
        return (json.dumps(x, sort_keys=True, indent=indent, allow_nan=False)+"\n").encode()
    return {OUTPUT: dump(clean(report), 2), HISTORY: dump(history, 1)}


def encode():
    electron, start = sh.load("electron"), sh.load("parent_patterns_history")
    r = sh.model(electron, start["trials"]["e"]["model"]["mu"])
    records, cuts = [], [sh.initial(start)]
    for block in sh.advance(electron, start):
        records.append(sustain_read.report(r, block, cuts[-1]))
        cuts.append({k: v["end"] for k, v in block.items()})
        print("Followed all five histories through", records[-1]["last"], flush=True)
    return materialize(records, cuts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat unforced continuation")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
