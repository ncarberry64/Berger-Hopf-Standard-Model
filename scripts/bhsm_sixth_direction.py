"""All amplitude ratios and phases at equal elapsed volume-mean normal times."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b
from bhsm.systems import sixth_direction as sd

CASES = (
    ("weak", ("charge","em","shear"), F(19,10000), F(1,16), F(1,100)),
    ("polynomial", ("charge","em"), F(1,1000), None, F(1,1000)),
)


def run():
    data, proper, hd = b.read("proper")
    _, contrast, hc = b.read("contrast")
    primary, raw, _ = b.read("mean50")
    b.require(proper["inputs_sha256_lf"] == hc, "proper contrast history")
    b.require(contrast["inputs_sha256_lf"] == raw["diagnostics"]["raw_fifth"],
              "same charged history and amplitude scale")
    a = primary["launch"]*64
    result = {}
    for tag, names, ratio, cap, delta in CASES:
        tests = {k:sd.certify(data, k, a, ratio, cap, delta) for k in names}
        result[tag] = dict(strict_increment_over_first=str(ratio),
                           max_strength=str(cap) if cap else None,
                           relative_entry_test=str(delta), certificates=tests)
        for k, x in tests.items():
            print(tag, k, "average and excess cells",
                  [sum(c["leaves"] for c in v) for v in x.values()])
    result["second_only"] = {str(x):sd.pure_second(data, a, x) for x in (F(1,4), F(27,100))}
    b.require(result["second_only"]["1/4"]["shear"]["change"] > 0 >
              result["second_only"]["27/100"]["shear"]["change"], "opposite shear control")
    meta = dict(primary_order=16, elapsed_interval="2*pi", launch=a,
                scale="max of the three absolute amplitude fractions",
                assumption="same past-decaying one-axis series in both windows",
                scope="strict rational inequalities on binary contrast matrices only",
                uncertainty="independent relative variations of each real and imaginary part, preserving Hermiticity",
                matrix_uncertainty_is_error_estimate=False, remainder_bound=False,
                excitation_selected=False, mean_npz=raw["sha256"], proper_record=hd)
    chain = b.sha256((hc+hd+raw["sha256"]).encode()).hexdigest()
    return chain, dict(reference=a), result, meta


if __name__ == "__main__":
    args = b.arguments(__doc__)
    b.save("direction", *run(), args.write)
