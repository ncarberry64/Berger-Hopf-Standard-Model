"""Independently integrate tagged optical work acting on the spatial shear."""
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
from bhsm.systems import replacement_shear
from bhsm.systems.gap_metric import require


def check(start=0):
    raw = driver.inputs()
    results = json.loads((ROOT/driver.OUTPUT).read_bytes())["results"]["resolutions"]
    for row in results[start:]:
        n = row["n"]
        for m in row["modes"]:
            run = driver.mode.linear(raw, m["index"], n)
            current = replacement_shear.measure(run, n+16, 2*n+16)
            previous = m["bulk"]["projections"]["shear"]["optical"]
            err = max(abs(v-current["whole"][k]) for k,v in previous.items())
            print(n, m["index"], "error", err, {k:v["power"] for k,v in current.items()}, flush=True)
            require(err < 1.e-8, "projection onto shear alone")
            del run


if __name__ == "__main__":
    check()
