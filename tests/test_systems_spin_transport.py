"""Independent complex time evolution, source derivatives and record provenance."""
from fractions import Fraction as Q
import json
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.systems.spin_transport import kernel, propagate
from scripts import bhsm_state as study

ROOT = Path(__file__).resolve().parents[1]


def number(v):
    return mp.mpf(v.numerator)/v.denominator


def matrix(q):
    a, x, y, z = q
    return mp.matrix([[a-mp.j*z, -y-mp.j*x], [y-mp.j*x, a+mp.j*z]])


def test_segment_order_motion_and_retarded_jump():
    with mp.workdps(65):
        segments = [[mp.mpf(x)/7 for x in row]
                    for row in ((2, 5, 4, 3, -1, 2), (3, 2, -5, 1, 4, -1))]
        u, du = map(matrix, kernel(segments))

        def direct(t):
            answer = mp.eye(2)
            for dt, m, p, dm, dp, ddt in segments:
                h = mp.matrix([[p+t*dp, m+t*dm], [m+t*dm, -p-t*dp]])
                answer = mp.expm(-mp.j*(dt+t*ddt)*h)*answer
            return answer
        h = mp.mpf("1e-20")
        assert mp.norm(u-direct(0)) < mp.mpf("1e-60")
        assert mp.norm(du-(direct(h)-direct(-h))/(2*h)) < mp.mpf("1e-37")
        assert mp.norm(du.H*u+u.H*du) < mp.mpf("1e-60")
        assert matrix(kernel([])[0]) == mp.eye(2)
        assert mp.norm(u-matrix(kernel(reversed(segments))[0])) > mp.mpf("0.1")


def load():
    return json.loads((ROOT/study.SYSTEMS/"slice_path.json").read_bytes())


@pytest.mark.parametrize("direction", ["hidden", "visible"])
def test_whole_path_with_independent_spinors(direction):
    path = load()
    run = propagate(path, direction, Q(1))
    with mp.workdps(65):
        u, x, r = [tuple(map(mp.mpf, path[key][1:-1])) for key in ("u", "log_radius", direction)]
        m = mp.mpf("1.5")*mp.exp(-x[0])

        def direct(t, move_input):
            p = [mp.mpf("1.5")*mp.exp(-l-t*d) for l, d in zip(x, r)]
            initial = p[0] if move_input else m
            a, b = initial+mp.hypot(initial, m), m
            a, b = a/mp.hypot(a, b), b/mp.hypot(a, b)
            for k in range(1, len(u)):
                q = mp.sqrt(p[k-1]*p[k])
                e = mp.hypot(q, m)
                phase = e*mp.mpf(path["duration"])*(u[k]-u[k-1])
                c, s = mp.cos(phase), -mp.j*mp.sin(phase)/e
                a, b = c*a+s*(q*a+m*b), c*b+s*(m*a-q*b)
            ab = a.conjugate()*b
            return 2*ab.real, 2*ab.imag, abs(a)**2-abs(b)**2

        h = mp.mpf("1e-16")
        for key, moving in (("tangent", True), ("fixed_input", False)):
            plus, minus = direct(h, moving), direct(-h, moving)
            for l, v, expected in zip(plus, minus, run[key]):
                assert abs((l-v)/(2*h)-number(expected)) < mp.mpf("1e-30")
        assert run["fixed_input"][2]*run["fresh_dz"] > 0
        assert (run["tangent"][2]*run["fresh_dz"] < 0) == (direction == "hidden")
        assert sum(x*x for x in run["bloch"]) == 1
        assert sum(x*y for x, y in zip(run["bloch"], run["tangent"])) == 0


def test_all_families_and_conditioning():
    result = study.audit(ROOT)
    assert study.encode(result) == (ROOT/study.OUTPUT).read_text(encoding="utf-8")
    assert not result["physical_prediction"] and not result["common_physical_state_selected"]
    cases = result["results"]["transport"]["branches"]
    for name, rows in cases.items():
        assert set(rows) == {"tau", "mu", "e"}
        for row in rows.values():
            pair = row["pair"]
            assert Q(pair["charge"]) == Q(pair["flux"]) == Q(row["recovered_d_log_mass"]) == 0
            assert Q(pair["d_current"]) < 0 and Q(row["d_bloch"][2]) > 0
            sign = -1 if name == "hidden" else 1
            assert sign*Q(pair["d_trace"]) > 0 and sign*Q(pair["d_energy"]) > 0
            assert sign*Q(pair["V_d_current_density"]) < 0
            assert row["exact_chart_inverse_checked"]


def test_input_check_and_unsupported_path(tmp_path):
    for key in study.PINNED:
        path = study.SYSTEMS/(key+".json")
        copy = tmp_path/path
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes((ROOT/path).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    with (tmp_path/study.SYSTEMS/"slice_path.json").open("ab") as f:
        f.write(b" ")
    with pytest.raises(ValueError, match="checkpoint"):
        study.audit(tmp_path)
    with pytest.raises(ValueError, match="positive mass"):
        propagate(load(), "hidden", -1)
    with pytest.raises(ValueError, match="direction"):
        propagate(load(), "wrong", 1)
