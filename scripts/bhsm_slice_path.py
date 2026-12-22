"""Extract two responses from the saved affine pullback. No path or Weyl solve."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from bhsm.systems import carrier_response as cr
from bhsm.systems.phase_bounds import check
from scripts import materialize_ae4_current_c2_affine72_gauge_calderon_first_jet as archive

OUTPUT = ROOT / "artifacts/systems/slice_path.json"
ENV = ROOT / "artifacts/systems/environment.json"
ENV_SHA = "43f9b48de31dcc0d7f3808c628c131df624c2af85b58f27d969c5b0a258ed754"
OTHER = {
    "src/bhsm/interface/aether_forward_c2_geometry_incidence.py":
        "517ef5751810384347b6c8add9f2f282bc3ef7acecb3b6c15aa7f58ef8f68c0e",
    "src/bhsm/interface/aether_forward_boundary_radius.py":
        "dbeddbce3096e436b126a67145597d01ec2536c71eb945be801eb38cf99d2f7b",
}


def checked(path, digest):
    raw = path.read_bytes()
    if path.suffix != ".npz":
        raw = raw.replace(b"\r\n", b"\n")
    check(sha256(raw).hexdigest() == digest.lower(), "source changed " + path.name)
    return raw


def directions():
    saved = json.loads(checked(ENV, ENV_SHA))
    hashes = saved["inputs_sha256_lf"]
    gauge, part = (json.loads(checked(ROOT / name, hashes[name]), parse_float=str)
                   for name in (cr.GAUGE, cr.PARTICLE))
    for name, digest in {**gauge["inputs"], **OTHER}.items():
        checked(ROOT/name, digest)
    records = cr.channels(gauge, part, hashes[cr.GAUGE])
    full = cr.rows(records, "")
    timing = cr.rows(records, "_duration_part")[0]
    hidden, cert = cr.project(full, timing, Q(9, 16))
    check(cert == saved["results"]["carrier"]["full_rows"], "wrong saved witness")
    visible = cr.transverse(full[0], timing)
    check(cr.dot(visible, hidden) == 0, "nonorthogonal projections")
    return {"hidden": hidden, "visible": visible}


def extract():
    vectors = directions()
    archive.build_affine72_proper_time_carrier.cache_clear()
    data = archive.build_affine72_proper_time_carrier()["pulled"]
    dx = data["log_radius_normalized_proper_time_first_jet"]
    check(dx.shape == (371, 72) and data["numerical_not_interval_authority"],
          "archived branch or normalization changed")
    result = {
        "checkpoint": "09d10312ddd4356a358cc5301a5918037270edb6",
        "scope": "radius terms at fixed normalized proper time, affine diagnostics only",
        "environment_sha256_lf": ENV_SHA, "extra_inputs_sha256_lf": OTHER,
        "duration": str(data["proper_duration"]),
        "u": [format(t, ".16f") for t in data["normalized_proper_times"]],
        "log_radius": [format(x, ".14f") for x in data["log_radius"]],
        "duration_projection_abs_ceiling": "1e-16",
    }
    for name, vec in vectors.items():
        length = math.sqrt(float(cr.dot(vec, vec)))
        unit = [float(x)/length for x in vec]

        def project(row):
            return math.fsum(float(x)*y for x, y in zip(row, unit, strict=True))

        check(abs(project(data["proper_duration_first_jet"])) < 1e-16,
              "fixed-duration interpretation failed")
        result[name] = [format(project(row), ".14f") for row in dx]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args()
    obj = extract()
    text = json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if args.write:
        check(text == json.dumps(extract(), sort_keys=True, indent=2, allow_nan=False) + "\n",
              "non-reproducible extraction")
        OUTPUT.write_bytes(text.encode())
        print("Wrote", OUTPUT.name)
        return
    stored = json.loads(OUTPUT.read_bytes())
    # Floating interpolation can change the last place across BLAS builds.
    for key in ("log_radius", "hidden", "visible", "u"):
        error = max(abs(Q(x)-Q(y)) for x, y in zip(obj.pop(key), stored.pop(key), strict=True))
        check(error <= Q("2e-13"), "archive mismatch in " + key)
    check(obj == stored, "archive metadata mismatch")
    print("Verified archive extraction on all 371 nodes")


if __name__ == "__main__":
    main()
