"""Read the two matched histories and compare both angular momentum balances."""
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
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
from scripts import bhsm_sixth_base as base, bhsm_two_cap_charge as caps
from bhsm.systems import charged_exchange as ce, two_cap_charge as tc
from bhsm.systems.gap_metric import require


BASE = "0717e8fd6afc8189edefe34974d550bacb046268"
TARGET = ROOT/"artifacts"/"systems"/"charged_exchange.json"


def cuts(r, volume, rows, count):
    result = dict(whole=ce.whole(r.bg, r.zs, rows))
    for tag, upper in (("high", True), ("low", False)):
        for prefix, b in (("", caps.CUT), ("wide_", 2*caps.CUT-1)):
            result[prefix+tag] = ce.cap(r.bg, r.zs, volume, rows, b if upper else 1-b, upper, count)
        result["band_"+tag] = ce.subtract(result["wide_"+tag], result[tag])
    result["exterior"] = ce.subtract(result["whole"], result["wide_high"], result["wide_low"])
    return result


def oriented(high, low):
    """The local directions of stationary signed charged rotation are +phi, -psi."""
    output = {}
    for key in tc.KEYS:
        h, l = high[key][:, 0], -low[key][:, 1]
        output[key] = np.stack((h, l, h+l), axis=1)
    return output


def signs(parts, zs, lapse, launch):
    """Test arbitrary nonzero mixtures in the reference/16 box with 1% variation."""
    result = {}
    for j, label in enumerate(("high", "low", "sum")):
        x = {key: v[:, j] for key, v in parts.items()}
        choices = {ce.BUDGET[i]: [i] for i in range(9)}
        choices.update(canonical_transport=[2, 4], kinetic_transport=[3, 5],
                       canonical_torque=[6, 7], kinetic_torque=[6, 8])
        tests = {}
        for tag, subset in choices.items():
            M = tc.sp.matrices({p: v[subset].sum() for p, v in x.items()}, zs, lapse)
            vals = []
            for q in range(3):
                k = tc.fm.SUMS.index((q+1, q+1))
                t = launch[q]/16
                vals.append((M["change_2"][q, q]*t**2+M["change_4"][k, k]*t**4).real)
            test = tests[tag] = dict(pure=vals)
            if min(vals) < 0 < max(vals):
                test["sign"] = "mixed"
            elif min(vals) == max(vals) == 0:
                require(np.max(abs(M["change_2"])) == np.max(abs(M["change_4"])) == 0., "symmetry")
                test["sign"] = "zero"
            else:
                s = 1 if max(vals) > 0 else -1
                forms = [tc.sd.lower_form([(s, M["change_"+str(2*k)])], k, launch, F(1, 100))
                         for k in (1, 2)]
                try:
                    rows = [tc.sd.cover(forms+[{}], i, F(1, 16)) for i in range(3)]
                    test.update(sign="positive" if s > 0 else "negative",
                                floor=min(row["floor"] for row in rows),
                                leaves=sum(row["leaves"] for row in rows))
                except ArithmeticError as exc:
                    test.update(sign="unresolved", reason=str(exc))
        result[label] = tests
    return result


def report(ref, parts, coarse, r, rate, launch):
    marks = ce.marks(parts, r.zs, rate, launch)
    row = tc.assess(parts, r.zs, rate, launch)
    selected = row["cases"]["16"]
    origin = selected["2"]["first"]+selected["4"]["first"]
    delta2 = selected["2"]["change"]
    delta4 = selected["4"]["change"]
    envelope = row["absolute_envelope_2"]+row["absolute_envelope_4"]
    projection = {key: val-coarse[key] for key, val in parts.items()}
    error = sum(tc.instantaneous(projection, r.zs, rate, launch/16, 4*np.pi/rate[()]))
    return dict(stationary=ref, first=origin, change=delta2+delta4, change4=delta4,
                impulses=np.diff(marks, axis=0), projection_max=error.max(),
                residual_envelope=envelope[-2:].max())


def recovery(parts, zs, lapse, launch):
    """A signed upper bound on replenishment, allowing independent phases."""
    x = {key: v[:, 2] for key, v in parts.items()}
    def series(j):
        return {p: v[j] for p, v in x.items()}
    arrays = {j: tc.sp.matrices(series(j), zs, lapse) for j in (1, 3, 5, 6, 8, 10)}
    early = {}
    # G=frame, R=transport plus Lorentz. With D=G+R+defect,
    # show -(G/10+R+defect) > 0 directly on the separate entries.
    for name, weights in (("frame_loss", {6: -1}),
                          ("net_shortfall", {6: -F(1, 10), 3: -1, 5: -1, 8: -1, 10: -1})):
        forms = [tc.sd.lower_form([(w, arrays[j]["change_"+str(2*k)]) for j, w in weights.items()],
                                  k, launch, F(1, 100)) for k in (1, 2)]
        proof = [tc.sd.cover(forms+[{}], i, F(1, 16)) for i in range(3)]
        early[name] = dict(floor=min(row["floor"] for row in proof),
                           leaves=sum(row["leaves"] for row in proof))
    duration = tc.rw.timing(zs, launch, lapse, F(1, 64), F(1, 16))
    count = int(duration["estimated_intervals"])
    windows = {j: tc.rw.means(series(j), zs, lapse, count, degree=4) for j in (1, 6)}
    later = {}
    for name, weights in (("frame_loss", {6: -1}), ("net_shortfall", {6: F(9, 10), 1: -1})):
        def pair(i):
            forms = []
            for k in (1, 2):
                terms = [(s*w, windows[j][k][t]) for j, w in weights.items()
                         for s, t in ((1, i+1), (-1, i))]
                forms.append(tc.sd.lower_form(terms, k, launch))
            return [tc.sd.cover(forms+[{}], face, F(1, 64)) for face in range(3)]
        result = tc.rw.summarize(count, pair)
        later[name] = dict(pairs=result["pairs"], leaves=sum(result["excess_leaves"]),
                           floors=[r["floor"] for r in result["smallest_excess"]])
    return dict(first=early, extended=later)


def finite(r):
    """Independent Fourier readout of three complete optical circuit marks."""
    from bhsm.systems import parent_frame as pf
    view = pf.Profiles(r)
    bg = r.bg
    radius = np.sqrt(np.column_stack((bg.y, 1-bg.y)))
    out = {}
    for name in ("regions", "refined", "time"):
        pack, meta, digest = base.read("finite_"+name, 24)
        steps = meta["diagnostics"]["parameters"][2]
        marks = []
        for j in range(3):
            state = {q: tuple(pack[f"trip{j}_{k}{q}"] for k in ("w", "v", "y")) for q in range(4)}
            _, psi = view._reconstruct(state)
            A = np.broadcast_to(bg.A, (view.angles, *bg.A.shape)).copy()
            for q, (wave, _, _) in state.items():
                field = tc.tr.df.synthesize(view.sector(q)[0], wave)
                A += (2 if q else 1)*np.multiply.outer(np.exp(1j*q*view.phi), field.A).real
            rho, rot = 0., 0.
            for i, spinor in enumerate(psi):
                pop = (-1)**i*(abs(spinor)**2).sum(axis=(-1, -2))
                rho += pop
                modes = np.fft.fft(spinor, axis=0)/view.angles
                angular = (-1)**i*(abs(modes)**2).sum(axis=(-1, -2))
                m = np.broadcast_to(np.array(bg.ket[i].key)+.5, (view.angles, 2)).copy()
                m[:, 0] += view.frequency
                rot += angular.T@m
            K = rot-radius*(rho[:, :, None]*A[:, :, 1:]).mean(axis=0)
            values = np.stack((rot, K), axis=1)
            readings = []
            for k, row in enumerate(pack["cuts"][steps*j]):
                integral = ce.projection(bg, row[0], k % 2 == 0, 96)[0]
                require(abs(integral@rho.mean(axis=0)-row[1]) < 1.e-12, "same archived moving cut")
                readings.append(np.einsum("i,ijk->jk", integral, values))
            marks.append(readings)
        marks = np.array(marks)
        out[name] = dict(sha256_lf=digest, intervals=np.diff(marks, axis=0),
                         total_change=marks[-1]-marks[0])
    return out


def compute(n, archive):
    r, fields, _, launch, _, h = base.f.fa.inputs(n)
    mean, _, m = base.old.load(n, "mean", h)
    base.f.attach(r, fields, base.f.sector(r, 0), tc.fm.QUARTETS, mean)
    rate = tc.sp.lapse(r.bg, fields)
    volume, rows = ce.profiles(r.bg, fields)
    fine, coarse = [cuts(r, volume, rows, k) for k in (96, 68)]
    regions = {}
    archive[f"zs_{n}"] = r.zs
    archive[f"launch_{n}"] = launch
    archive[f"lapse_{n}"] = np.array([rate[p] for p in tc.MEANS])
    for label, (ref, parts) in fine.items():
        archive[f"{label}_{n}"] = np.stack([parts[p] for p in tc.KEYS])
        regions[label] = report(ref, parts, coarse[label][1], r, rate, launch)
    checks, ratios = {}, {}
    for prefix in ("", "wide_", "band_"):
        p = oriented(fine[prefix+"high"][1], fine[prefix+"low"][1])
        checks[prefix[:-1] or "narrow"] = signs(p, r.zs, rate, launch)
        if prefix != "band_":
            ratios[prefix[:-1] or "narrow"] = recovery(p, r.zs, rate, launch)
    result = dict(columns_sha256_lf=h, mean_sha256_lf=m, settings=r.orders,
                  regions=regions, signs=checks, recovery=ratios)
    if n == 24:
        result["finite"] = finite(r)
        optical = {key: float(key == ()) for key in tc.MEANS}
        traces = [ce.marks(fine[tag][1], r.zs, optical, launch)[:, :2]
                  for tag in ("high", "low", "wide_high", "wide_low")]
        result["optical_marks_change"] = np.stack([v[-1]-v[0] for v in traces])
    return result


def results():
    archive = {}
    reports = {str(n): compute(n, archive) for n in (16, 24)}
    buf = BytesIO()
    np.savez_compressed(buf, **archive)
    payload = buf.getvalue()
    data = dict(checkpoint=BASE, sha256=sha256(payload).hexdigest(),
                status="Conditional signed matter exchange through fourth degree",
                assumptions=["Retarded charged columns on the same moving surface",
                             "Two latitude widths at fixed instantaneous proper volume shares",
                             "Mean lapse endpoints for two successive proper intervals of 2 pi",
                             "Launch at one sixteenth of each reference with phases (0.4,-0.7,1)",
                             "Sign tests allow independent 1% changes of Hermitian components",
                             "Kinetic denotes potential-subtracted rotation without stress improvement"],
                axes=["phi", "psi"], components=ce.BUDGET, keys=tc.KEYS, lapse_keys=tc.MEANS,
                first="First mean of the excess, with impulses integrated from the retarded past",
                change="Second mean minus first for the excess and cumulative impulses",
                change4="Fourth-degree contribution to change",
                impulses="Direct endpoint differences for intervals one and two",
                signs="High phi, negative low psi, and their oriented sum on each pair",
                finite_order=["high", "low", "wide_high", "wide_low"],
                finite_clock="Optical times 0, 2 pi, 4 pi. Raw canonical and potential-subtracted.",
                recovery="Shortfall requires change of K to fall below 0.9 times change from frame",
                empirical_reference=None, relative_error=None, physical_prediction=False,
                full_nonlinear_solution=False, formation_selected=False, stability_proved=False,
                encapsulation_proved=False, FULL_BHSM_COMPLETE=False,
                results=reports)
    return base.f.fc.ref.plain(data), payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--write", action="store_true")
    actions.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc, payload = results()
    for path, data in ((TARGET.with_suffix(".npz"), payload), (TARGET, doc)):
        if args.write:
            path.write_bytes(data)
        raw = path.read_bytes()
        require((raw.replace(b"\r\n", b"\n") if path == TARGET else raw) == data, path.name)
        print("Wrote" if args.write else "Verified", path.name)
