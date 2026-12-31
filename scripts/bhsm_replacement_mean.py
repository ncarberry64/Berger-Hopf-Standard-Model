"""Check stationary stress work on the driven mean separately from the first harmonic."""
import argparse
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

from scripts import bhsm_replacement_work as driver
from bhsm.systems import replacement_mean
from bhsm.systems.gap_metric import require

OUTPUT = Path("artifacts/systems/replacement_mean.json")


def encode():
    raw = driver.inputs()
    rows = []
    for n in (16, 20):
        for i in (1, 0):
            row = replacement_mean.measure(raw, n, i)
            print(n, i, row["passed"], max(row["checks"].values()), flush=True)
            rows.append(row)
    report = dict(checkpoint=driver.BASE, inputs_sha256_lf=driver.INPUTS, turns=1432, additional_trips=0,
                  status="Stationary stress contributions on driven mean. Add to first harmonic at same cutoff.",
                  results=rows, empirical_reference=None, relative_error=None, physical_prediction=False,
                  formal_promotion=False, full_nonlinear_solution=False, formation_selected=False,
                  physical_seed_identified=False, stability_proved=False, encapsulation_proved=False,
                  FULL_BHSM_COMPLETE=False)
    clean = driver.prior.prior.prior.previous.clean
    return (json.dumps(clean(report), indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = encode()
    if args.write:
        require(data == encode(), "repeat computation")
        (ROOT/OUTPUT).write_bytes(data)
    require(data == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "compare result")
    print("Verified", OUTPUT.as_posix())


if __name__ == "__main__":
    main()
