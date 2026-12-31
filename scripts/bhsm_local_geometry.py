"""What the saved spacetime projection retains about angular loads and paths."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
from scripts import bhsm_nonround as saved
from bhsm.systems.gap_metric import require
from bhsm.systems.nonround_analysis import lift
from bhsm.systems.nonround_source import Source

RECORD = "artifacts/systems/nonround.json"
DIGEST = "bce1fedadaab24e156835a3da607c510b7e04bcfb9f2617d374d1222afc69855"
OUTPUT = ROOT/"artifacts/systems/local_geometry.json"


def split(normal, potential):
    """Integrate two angular profiles against the same test region F>0."""
    require(0 <= potential <= normal and normal > 0, "energy partition")
    ratio = (potential-(normal-potential)/3)/normal
    return dict(normal_bulk=normal, flux_term=potential,
                plus_share=.5+ratio/4, minus_share=.5-ratio/4,
                equal_mixture_share=.5)


def sample(source, vector):
    """Reconstruct just the normal field terms at a stored time, without a step."""
    x = np.array(vector)
    size = 8*source.order+2
    profile = source.evaluate(x[:size], x[size:], profile=True)
    b = profile["block"]
    field = b.grid.value@profile["q"]
    weight = b.grid.weights*b.lapse*b.radial/(b.coupling*b.orbit**3)
    potential = weight@(field*field).sum(axis=1)
    return split(float(sum(profile["normal"])), float(potential))


def passage(s, u, fraction):
    """Planar continuity check in the accessible region. No core coordinates."""
    require(0 <= fraction <= 1, "route control")
    require(s != .5, "take one-sided limits at the tips")
    # Width of a comparison corridor with two facing tips on its boundary.
    w = .5+abs(s-.5)
    slope = np.sign(s-.5)
    amplitude = 1-(1-fraction)*s*s
    psi = 4*u*(1-u)*amplitude
    js = 4*(1-2*u)*amplitude/w
    jy = 8*(1-fraction)*s*u*(1-u)+slope*(u-.5)*js
    return psi, js, jy


def audit(root=ROOT):
    raw = (root/RECORD).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == DIGEST, "changed projection")
    flow = json.loads(raw)["results"]["flow"]
    weak, passage_data, witness = (saved.load(root, key)
                                   for key in (saved.WEAK, saved.PASSAGE, saved.WITNESS))
    seed = np.array(witness["fine_evolution"]["final_state"])
    ref = flow["runs"]["tau_delayed"]
    angular = {}
    for row in [ref, *flow["higher_shape_tests"]]:
        order = row.get("order", 12)
        y = seed if order == 12 else lift(seed, order)
        source = Source(y, weak, passage_data, "tau", "delayed", 24, 96, True, True)
        values = {name: sample(source, row[key+"_vector"])
                  for name, key in (("start", "initial"), ("finish", "terminal"))}
        if order == 12:
            for name, item in values.items():
                require(abs(item["normal_bulk"]-ref[name]["normal_bulk"]) < 1.e-11,
                        "recover the saved normal bulk energy")
        angular[str(order)] = values
    routes = []
    for fraction in (0., .5, 1.):
        incoming = passage(0., .5, fraction)[0]-passage(0., 0., fraction)[0]
        outgoing = passage(1., .5, fraction)[0]-passage(1., 0., fraction)[0]
        routes.append(dict(incoming=incoming, through=outgoing, returning=incoming-outgoing,
                           net_inlet=passage(0., 1., fraction)[0]-passage(0., 0., fraction)[0]))
    return dict(checkpoint="dc1a2260266df11498af308aec1d054f38b84a0a",
                inputs_sha256_lf={RECORD: DIGEST, **{k: saved.INPUTS[k] for k in
                                                   (saved.WEAK, saved.PASSAGE, saved.WITNESS)}},
                scope="conditional spacetime projection and continuity checks",
                assumptions=["delayed tau endpoint radial coefficients held fixed",
                             "two degree-one angular test profiles and a fixed equal-area partition",
                             "independent planar stream functions, unit inlet and prescribed routes"],
                angular=angular, planar=routes, physical_prediction=False,
                empirical_reference=None, relative_error=None, formal_promotion=False)


def encode():
    return (json.dumps(audit(), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = encode()
    if args.check or args.write:
        require(data == encode(), "repeat angular test")
        if args.write:
            OUTPUT.write_bytes(data)
        require(data == OUTPUT.read_bytes().replace(b"\r\n", b"\n"), "saved comparison")
        print("Verified", OUTPUT.relative_to(ROOT))
    else:
        print(data.decode())
