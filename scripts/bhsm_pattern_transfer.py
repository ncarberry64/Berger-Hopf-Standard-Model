"""Follow geometry-dependent transfer and retention on the saved BHSM flow comparisons."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import transfer_band, transfer_gap, transfer_rays, transfer_standing
from bhsm.systems.gap_metric import require

MAP = "artifacts/systems/seed_patterns.json"
ROUTES = "artifacts/systems/seed_routes.json"
INDUCTION = "artifacts/systems/seed_induction.json"
SPIKES = "artifacts/systems/spikes.json"
ELECTRON = "artifacts/systems/electron.json"
INPUTS = {
    MAP: "bf3ec425953d5a97a662345d9ba3caf601b197d14af52b7b782b7a4a6bc3a249",
    ROUTES: "52dc2af45eb42b23cf15964c0c6ba1ac91309ebd932a3650d8b473f5655ef09b",
    INDUCTION: "47857fc52ec6c96c0acf324a356779bd8e6253bd2e9d80bb1233faa4d2417b0e",
    SPIKES: "d3888a564033650d82d671eca0beacc3e85fd1e28b3b60a6ebcfd5e4d8bbe252",
    ELECTRON: "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
}
OUTPUT = Path("artifacts/systems/pattern_transfer.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    rows = load(root, MAP)["results"]["modes"]
    routes = load(root, ROUTES)["results"]
    last = load(root, INDUCTION)["results"]
    base = load(root, SPIKES)["results"]["period"]["cases"]["passive"]
    electron = load(root, ELECTRON)
    x = routes["pressure"]["radial_at_rest"]["archived"]["x"]
    eta = last["forward"]["eta"]
    require(eta == float(routes["distributed"]["stiffness"])/2, "unit comparison")
    prepared = transfer_rays.stationary(electron)
    waves = transfer_standing.audit(rows, x, eta)
    for name, row in waves["cases"].items():
        require(row["target"] == last["beats"]["cases"][name]["target"], "same saved targets")
    results = dict(gap=transfer_gap.audit(base), rays=transfer_rays.audit(electron, eta, prepared=prepared),
                   band=transfer_band.audit(electron, prepared=prepared), standing=waves,
                   reference_field=last["forward"]["reference_field"])
    return dict(checkpoint="541cbe203795bd9175245cf4a362420026575562", inputs_sha256_lf=INPUTS,
                assumptions=["conserved periods between ideal reflecting contacts in the slit test",
                             "fixed cut length and a slow change of the gap for the work test",
                             "projected passing flux and odd shape response at linear order",
                             "selective angular redirection is a trial incidence condition",
                             "standing pressure phase test uses the earlier unit conversion",
                             "separate comparisons without a physical conversion between them"],
                results=results, status="conditional geometry and pattern retention",
                physical_flow_derived=False, physical_seed_geometry_derived=False,
                correction_selected=False, empirical_reference=None, relative_error=None,
                physical_prediction=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)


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
        require(raw == encode(audit()), "repeat materialization")
        (ROOT/OUTPUT).write_bytes(raw)
    if args.write or args.check:
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "pattern transfer record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
