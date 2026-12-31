"""Resolve only the sixth-order mean in nested field spaces on a fixed history."""
from copy import copy
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b, bhsm_sixth_mean as mean
from bhsm.systems import sixth_numbers as sn
import numpy as np
from scipy import linalg as la


COUNTS = (12, 16, 20, 22, 23, 24)
NAMES = b.tr.df.NAMES


def retained(test, count):
    """Restrict each family separately. The omitted gauge rows stay omitted."""
    basis = b.tr.db.basis((0, 0), count)
    k = len(basis.omega)
    sizes = (count, count, k, len(basis.kappa), count-1, k, k, count-1)
    mask = test.keep.copy()
    for field, n in zip(NAMES, sizes, strict=True):
        block = getattr(test.ix, field)
        b.require(n <= block.stop-block.start, "mean cutoff exceeds archived field basis")
        mask[block][n:] = False
    return mask


def archive(s, order, action_hash, pencil_hash):
    """Use the solved arrays only, without depending on rounded snapshot reports."""
    sky, source = mean.get("optical"+str(order), s)
    pack, doc, _ = b.read("mean"+str(order),s.r.n)
    digest = b.sha256((s.digest+action_hash+source+pencil_hash).encode()).hexdigest()
    b.require(doc["inputs_sha256_lf"] == digest, "solved mean input chain")
    b.require(tuple(tuple(row["key"]) for row in doc["results"]) == b.KEYS, "mean ordering")
    fields = np.stack([pack[f"wave_{i}"] for i in range(len(b.KEYS))])
    return pack, fields, sky, doc["sha256"]


def discrepancy(weight, ix, x, ref):
    """Ratio of weighted sums of coefficient norms, family by family."""
    def norm(a):
        return weight @ la.norm(a, axis=1)
    return {name: norm((x-ref)[:, region])/norm(ref[:, region])
            for name in NAMES for region in [getattr(ix, name)]}


def trial(s, count, action, sky, ref, fields, weight):
    """Solve the reduced equations and retest them on the full mean basis."""
    t = copy(s.zero)
    t.test = copy(t.test)
    full = t.test.keep
    keep = t.test.keep = retained(t.test, count)
    ix = t.test.ix
    slot = slice(ix.h.start, ix.m)
    high = full & ~keep
    n = len(b.KEYS)
    residual = np.empty_like(fields)
    x = np.empty_like(fields)
    y = np.empty((n, len(t.slope)), complex)
    volume = np.empty(n, complex)
    defect = np.empty_like(ref["mean"])
    direct = np.empty(n)
    solve_error = 0.
    for j, key in enumerate(b.KEYS):
        row = b.old.solve(s.r, t, action, sky, j, key)
        x[j], y[j] = row.x, row.y
        volume[j] = sn.volume(s.r.bg, s.fields, key, row.u)
        defect[j] = row.mean+ref["cross"][j].sum(axis=0)
        # Independent full-row evaluation. No new source pays an omitted row.
        op = t.mat(row.z)
        op[slot, slot] += sky["direct"]+np.einsum("k,kij->ij", 1/(row.z-sky["k"]), sky["blocks"])
        force = action[f"loads_{j}"].sum(axis=0)
        force[slot] += sky["load"][j]
        residual[j] = op@row.x+t.c.conj().T@row.y+force
        direct[j] = la.norm(force[full])
        solve_error = max(solve_error, row.checks["scaled"])
    b.require(solve_error < 1.e-12, "retained mean equations")
    missing = abs(residual[:, ~full])
    norm = lambda a: weight @ la.norm(a, axis=1)
    matter = np.stack([ref[f"matter_{j}"] for j in range(n)])
    z = np.array([b.tr.frequency(s.r.zs, p) for p in b.KEYS])
    # The zero-phase inherited launch is real. Weight includes conjugate counts.
    volume_rate = np.real(weight@(-1j*z*volume))
    report = dict(count=count, retained=int(keep.sum()), rechecked=int(high.sum()),
                  scaled_equations=solve_error,
                  omitted_triangle=(weight@missing)/(weight@ref["row_scale"]),
                  omitted_max=np.max(missing/ref["row_scale"], axis=0),
                  number_max=np.max(abs(defect)/(abs(ref["mean"])+abs(ref["cross"]).sum(axis=1)), axis=0),
                  added_row_ratio=norm(residual[:, high])/(weight@direct),
                  fields=discrepancy(weight, ix, x, fields),
                  matter=norm(y-matter)/norm(matter),
                  launch_volume=np.real(weight@volume), launch_volume_rate=volume_rate,
                  launch_uniform=np.real(weight@x[:, 0]))
    # Keep all independent residuals and the spatial mean fields for follow-up.
    output = dict(keep=keep, wave=x, volume=volume, residual=residual, defect=defect,
                  direct_norm=direct)
    if count == s.r.orders[0]:
        for actual, expected in ((x, fields), (y, matter), (volume, ref["volume"]),
                                 (residual[:, ~full], ref["omitted"])):
            b.require(np.array_equal(actual, expected), "full cutoff reproduces mean archive")
    return report, output


def run(s):
    """Separate angular load refinement from nested mean-only radial restrictions."""
    action, ha = mean.get("action", s)
    n = s.r.n
    counts = COUNTS if n==16 else (16,20,24,26,28,29,30)
    matched, flight = s.r.orders[2:]
    columns = b.f.fc.path(f"columns_{n}.json").read_bytes().replace(b"\r\n", b"\n")
    pencil, _, hp = b.old.load(n, "optical", b.sha256(columns).hexdigest())
    ref, fields, sky, digest = archive(s, matched, ha, hp)
    sky.update({k: pencil[k] for k in ("k", "direct", "blocks")})
    b.require(s.r.orders[0] == counts[-1], "full mean cutoff")
    b.require(np.all(s.a > 0) and np.array_equal(s.a/64, ref["launch"]), "positive launch")
    weights = np.array([(1 if p == b.tr.reverse(p) else 2)*mean.weight(p, s.r.zs, s.a/64, 0.).real
                        for p in b.KEYS])
    payload = dict(weight=weights, row_scale=ref["row_scale"], zs=s.r.zs)
    hashes = {f"mean{matched}": digest}
    angular = {}
    for order in ((21, 25, 29, 37) if n==16 else ()):
        _, shifted, _, raw = archive(s, order, ha, hp)
        hashes["mean"+str(order)] = raw
        angular[str(order)] = discrepancy(weights, s.zero.test.ix, shifted, fields)
    rows = []
    for count in counts:
        result, arrays = trial(s, count, action, sky, ref, fields, weights)
        rows.append(result)
        payload.update({f"{key}_{count}": value for key, value in arrays.items()})
        print(count, "scale", result["fields"]["u"], "shear", result["fields"]["q"],
              "extra rows", result["added_row_ratio"], flush=True)
    info = dict(primary_order=n, reference_orders=s.r.orders, latitude_nodes=len(s.r.bg.w),
                mean_npz_sha256=hashes, keys=b.KEYS,
                assumptions=["Retarded three-mode history held fixed through fifth order",
                             "Nested sixth-order spatial mean fields only, full matter space",
                             f"Fixed angular pencil and {matched} by {flight} load for radial tests",
                             "Launch at 1/64 with zero phases, optical time zero"],
                comparison="Sum of weighted block norms of differences divided by sum of weighted reference norms",
                added_row_ratio="Weighted norms of residuals in dropped rows over full direct field drives",
                volume_rate="Optical-time derivative of the sixth-order V/V0 contribution",
                continuum_convergence_established=False, full_history_refined=False)
    info[f"angular_vs_{matched}"] = angular
    chain = b.sha256((s.digest+ha+hp+"".join(hashes.values())).encode()).hexdigest()
    return chain, payload, rows, info


if __name__ == "__main__":
    args = b.arguments(__doc__)
    b.save("radial", *run(b.inputs(args.primary)), args.write,args.primary)
