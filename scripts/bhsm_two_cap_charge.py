"""Measure the charged circulation on moving cuts at primary orders 16 and 24."""
from fractions import Fraction
from pathlib import Path
import argparse
import os
import sys

if __name__ == "__main__":
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

import numpy as np
from scripts import bhsm_sixth_base as base
from bhsm.systems import resolution_windows as rw, two_cap_charge as tc, sixth_proper as sp
from bhsm.systems.gap_metric import require

BASE = "97edf50f7aabfa1dac24ab6f60a6d8849a253c5c"
TARGET = ROOT/"artifacts"/"systems"/"two_cap_charge.json"
CUT = .900052642116


def compute(n):
    r, fields, _, a, _, digest = base.f.fa.inputs(n)
    mean, _, mean_hash = base.old.load(n, "mean", digest)
    base.f.attach(r, fields, base.f.sector(r, 0), tc.fm.QUARTETS, mean)
    report = analyze(r, fields, a)
    return dict(columns_sha256_lf=digest, mean_sha256_lf=mean_hash, **report)


def analyze(r, fields, a, sextets=()):
    from bhsm.systems import tc_six
    bg = r.bg
    means = tuple(dict.fromkeys((*tc.MEANS, *sextets, *map(tc.tr.reverse, sextets))))
    rows = tc.profiles(bg, fields, means)
    total = {p: bg.w @ v[:, 0] for p, v in rows.items()}
    charge = {p: bg.w @ v[:, 1] for p, v in rows.items()}
    rate = sp.lapse(bg, fields)
    time = 4*np.pi/rate[()]
    timing = rw.timing(r.zs, a, rate, Fraction(1, 64), Fraction(1, 16))
    count = int(timing["estimated_intervals"])
    end = count*2*np.pi/rate[()]
    def bound(values):
        orders = (2, 4, 6) if sextets else (2, 4)
        return sum(tc.envelope(values, r.zs, a/16, time, k) for k in orders)
    require(np.max(abs(rows[()][:, 2:4]-bg.J[:, 1:])) < 1.e-12, "stationary current")
    volume = {p: v[:, 0] for p, v in rows.items()}
    report = dict(launch=a, extended_intervals=count,
                  frequency=np.column_stack((r.zs.real, r.zs.imag)),
                  settings=r.orders, nodes=len(bg.y), lapse=rate[()],
                  lapse_deviation_through_four=bound(rate),
                  volume_density_lower_nodes=np.min(volume[()].real-bound(volume)),
                  total_signed_charge_defect=abs(charge[()])+bound(charge))
    for label, edge in (("narrow", CUT), ("wide", 2*CUT-1)):
        pair = {}
        profiles = []
        for upper, tag in ((True, "high"), (False, "low")):
            cut = edge if upper else 1-edge
            def measure(count):
                data = tc.project(bg, rows, cut, upper, count, curvature=bool(sextets))
                return (tc_six if sextets else tc).moving(data, total, r.zs, upper)
            frac, ref, parts, flow, defect = measure(96)
            _, other, check, _, _ = measure(68)
            profiles.append(parts)
            row = tc.assess(parts, r.zs, rate, a, sextets)
            limit = sum(tc.instantaneous(parts, r.zs, rate, a/64, end))
            if sextets:
                row["absolute_envelope_6"] = tc_six.sixth_envelope(parts, r.zs, rate, a/16, time)
                limit += tc_six.sixth_envelope(parts, r.zs, rate, a/64, end)
                row["continuity_6"] = tc.envelope(defect, r.zs, a/16, time, 6)
                row["flux_6"] = tc.envelope(flow, r.zs, a/16, time, 6)
            row.update(cut=cut, volume_fraction=frac.real, stationary=ref,
                       extended_absolute_envelope=limit,
                       projection_stationary_difference=abs(ref-other),
                       projection_optical_difference=bound({p: u-check[p] for p, u in parts.items()}),
                       flux_optical_envelope=bound(flow), continuity_optical_envelope=bound(defect))
            pair[tag] = row
        pair["loss_tests"] = tc.direction(*profiles, r.zs, rate, a, sextets)
        pair["extended_losses"] = tc.sequence(*profiles, r.zs, rate, a, count, sextets)
        report[label] = pair
    return report


def encode(results, degree):
    data = dict(checkpoint=BASE, orders=list(map(int, results)),
                status=f"Conditional {degree}-degree charged transport on the occupied retarded history",
                assumptions=[
                    "One-axis response with three independently phased growing modes",
                    "Fixed enclosed fraction of the instantaneous proper volume",
                    "Slice-normal signed occupation and current along the positive unit angular tangent",
                    "Two adjacent intervals of volume-averaged normal proper time of length 2 pi",
                    "Two-interval bounds for each starting magnitude at most its reference divided by 16",
                    "Two-interval loss tests vary real and imaginary matrix entries by up to one percent",
                    "Extended comparison starts at up to one sixty-fourth per mode without entry variation",
                    "No external source, no extrapolation of the overlap release to this occupied state"],
                vector_order=["latitude shift", "signed charge excess", "axial current excess"],
                stationary_order=["signed charge", "axial current"],
                empirical_reference=None, relative_error=None, physical_prediction=False,
                full_nonlinear_solution=False, formation_selected=False, stability_proved=False,
                encapsulation_proved=False, FULL_BHSM_COMPLETE=False,
                results=results)
    return base.f.fc.ref.plain(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--write", action="store_true")
    actions.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raw = encode({str(n): compute(n) for n in (16, 24)}, "fourth")
    if args.write:
        TARGET.write_bytes(raw)
    require(TARGET.read_bytes().replace(b"\r\n", b"\n") == raw, TARGET.name)
    print("Wrote" if args.write else "Verified", TARGET.name)
