"""Follow existing parent trajectories from 1174. Every arm carries its own trace."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from .cycle_beat import matched
from .gap_metric import require
from .parent_stationary_energy import model
from .pattern_history import CELLS, LONG
from .preparation_history import history

CUT, COUNT = 1174, 16
ARMS = ("total_plus", "total_minus", "ray_plus", "ray_minus")
ROOT = Path(__file__).resolve().parents[3]
FOLDER = Path("artifacts/systems")
INPUTS = {
    "parent_patterns_history": "fe97b61551c9ce1f7df595653593f0a407dde662ea9b436c2e94b38a39f3466e",
    "parent_patterns": "986aab9449ddeef3ebe2648aa8967f6ac24cf4c761fd0f5554aeb39f57f4dced",
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
}


def load(key, root=ROOT):
    blob = (root/FOLDER/(key+".json")).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(blob).hexdigest() == INPUTS[key], "changed input "+key)
    return json.loads(blob)


def initial(start):
    require(start["turns"] == CUT and start["original_case"] == "e"
            and set(start["comparisons"]) == set(ARMS), "four existing disturbances")
    return {"e": start["trials"]["e"], **start["comparisons"]}


def step(electron, start, block):
    spec = start["model"]
    require(start["turns"] == CUT+LONG*block and spec["cells"] == CELLS and spec["eps"] == .25
            and spec["winding"] == 5 and spec["strains"], "continuation clock")
    l = model(electron, spec["mu"]).layer
    end, states = {}, []
    h = history(l, cycles=LONG, cells=CELLS, tol=1.e-10, free_launch=matched(l),
                resume=start, save=end, record_state=states.append)
    require(np.array_equal(states[0], start["state"]) and np.array_equal(states[-1], end["state"])
            and len(states) == LONG*CELLS+1 and end["turns"] == start["turns"]+LONG, "continuous history")
    return dict(states=np.array(states), h=h, end=end)


def advance(electron, start, count=COUNT):
    yield from sequence(electron, initial(start), 0, count)


def sequence(electron, cuts, first, stop):
    with ProcessPoolExecutor(max_workers=5) as pool:
        for j in range(first, stop):
            jobs = {k: pool.submit(step, electron, cut, j) for k, cut in cuts.items()}
            block = {k: job.result() for k, job in jobs.items()}
            yield block
            cuts = {k: item["end"] for k, item in block.items()}
