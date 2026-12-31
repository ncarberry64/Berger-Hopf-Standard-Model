"""Independent checks of the minima and forward constructions."""
from itertools import permutations, product

import numpy as np
import pytest
from sympy import Symbol

from bhsm.systems import seed_minimum as base, seed_frames as frame, seed_pulse as pulse
from bhsm.systems import seed_orientation as orient
from scripts import bhsm_seed_minimum as driver


@pytest.fixture(scope="module")
def saved():
    return driver.load(driver.ROOT, driver.MAP)["results"]


@pytest.fixture(scope="module")
def record():
    return driver.audit()


def test_scope_and_bytes(record):
    data = (driver.ROOT/driver.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    assert driver.encode(record) == data
    assert record["physical_seed_count"] is None
    assert not any(record[k] for k in ("formal_promotion", "dynamics_selected", "physical_prediction"))


def test_pin(tmp_path):
    p = tmp_path/driver.MAP
    p.parent.mkdir(parents=True)
    p.write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed input"):
        driver.load(tmp_path, driver.MAP)


def test_sector_graph(record):
    for key, count in [("minimal", 3), ("with_neutral_singlet", 4)]:
        data = record["results"]["labels"][key]
        q, l = data["groups"]
        assert (len(q), len(l)) == (12, count)
        assert all((m & 7).bit_count() == 1 for m in q)
        assert all(m & 7 == 7 for m in l)
        assert all(n > 2 for n in data["omitted"].values())
        assert all((i ^ j) == 16 for i, j in data["links"]["scalar"])
        assert all((i ^ j) == 24 and (i & 24) in (8, 16) for i, j in data["links"]["weak"])


def test_minimal_edges():
    for path in [((0, 2), (1, 2)), ((0, 1), (0, 2)), ((0, 1), (1, 2))]:
        assert base.closure([*path, (3, 4)]) == 12
    assert base.closure([(0, 1), (3, 4)]) == 7
    assert base.closure([(0, 1), (1, 2), (2, 3), (3, 4)]) == 24


def test_selector_from_lattice(saved):
    for s, rows in saved["modes"].items():
        c, sign = int(s in "UD"), 1 if s in "NU" else -1
        band = {(0, 0)}
        for k in range(1, 11):
            for j in range(k//2+1):
                omega = (2*c-1)*(k-2*j)+(-2*sign+c*(1-sign))*j
                if omega == 3*(3*c-sign) and k+int(sign == -1) <= 10:
                    band.add((k, j))
        assert band == {(v["k"], v["j"]) for v in rows}


def test_alternative_orientations(saved):
    t = Symbol("t")
    for sector in saved["modes"].values():
        for row in sector:
            for r in range(row["k"]+1):
                p = orient.density(row, r, t).integrate()
                assert p.eval(1)-p.eval(0) == 1
    assert len(orient.audit(saved)["through_origin"]) == 6


def test_all_real_support_minima(saved, record):
    rows = saved["modes"]
    result = record["results"]["pulse"]
    profiles = pulse.minimal_profiles(rows)
    assert len(profiles) == 16 and profiles[0] == result["profile"]
    for keys in profiles:
        for k in keys:
            smaller = [x for x in keys if x != k]
            assert any(sum((r["k"], r["q"]) in smaller for r in row[1:]) == 0
                       for row in rows.values()) or not pulse.overlap(rows["N"], smaller)[1, 2]


def test_both_quartets(saved, record):
    data = record["results"]["pulse"]
    angle = 1.e-4
    for pair, v in pulse.transport(saved["modes"], data["profile"], angle).items():
        j = (v[0, 1]*v[1, 2]*v[0, 2].conj()*v[1, 1].conj()).imag
        expected = 169/6930-2*np.sqrt(11)/165 if pair == "UD" else -np.sqrt(6)/30+np.sqrt(10)/42
        assert j/angle**3 == pytest.approx(expected, rel=2.e-7)
        assert np.min(abs(v)) > 0
        assert np.allclose(v@v.conj().T, np.eye(3), atol=1.e-13, rtol=0)


@pytest.mark.parametrize("stretch", [-.9, -152/233, 0., 1., 3., 15/7, 8.])
def test_mismatch_by_every_permutation(saved, stretch):
    lam = {s: np.array([r["K"]+stretch*r["slope"] for r in row])
           for s, row in saved["modes"].items()}
    best = min(sum((lam[u]-lam[d][list(p)])@(lam[u]-lam[d][list(p)])
                   for (u, d), p in zip(("UD", "NE"), perms))
               for perms in product(permutations(range(3)), repeat=2))
    assert best >= 1740384/233-1.e-9
    assert (abs(best-1740384/233) < 1.e-8) == (stretch == -152/233)


@pytest.mark.parametrize("angles", [(0., 0., 0.), (.21, .75, -.33), (4., np.pi, -7.),
                                    (1.6, 2.4, 3.), (.12, 3.97, -1.8)])
@pytest.mark.parametrize("shared", [False, True])
def test_pointwise_forward_and_reverse(saved, record, angles, shared):
    rows = saved["modes"]
    mix = pulse.transport(rows, record["results"]["pulse"]["profile"], .5)
    r, maps = frame.channels(rows, angles, mix, shared)
    lifts = frame.unitary(rows, angles, mix, shared)
    if shared:
        assert lifts["UD"] is lifts["NE"]
        assert maps["UD"] is maps["NE"]
        assert np.linalg.norm(r["D"].conj().T@r["E"]) < 2.e-12
    for a, b in ("UD", "NE"):
        w, v = maps[a+b], mix[a+b]
        lift = lifts[a+b]
        assert np.linalg.norm(lift.conj().T@lift-np.eye(len(w))) < 2.e-12
        assert np.linalg.norm(lift@r[b]-r[a]@v) < 2.e-12
        assert w.shape == ((30, 30) if shared else (19, 19))
        for s in (a, b):
            assert np.linalg.norm(r[s].conj().T@r[s]-np.eye(3)) < 2.e-12
        assert np.linalg.norm(w@r[b]-r[a]@v) < 2.e-12
        assert np.linalg.norm(w.conj().T@r[a]-r[b]@v.conj().T) < 2.e-12


def test_gram_blind_spots(saved):
    rows = saved["modes"]
    assert frame.blind(rows["D"][1], rows["D"][2]) == [2]
    assert frame.blind(rows["D"][1], rows["D"][1]) == [2, 6, 10]
    assert frame.blind(rows["U"][1], rows["U"][2]) == []
    assert all(not frame.blind(x, y) for x in rows["D"] for y in rows["E"])


@pytest.mark.parametrize("x", [-41/43, -.5, 0., 1., 3.])
def test_least_transport_correction(saved, record, x):
    rows = saved["modes"]
    keys = record["results"]["pulse"]["profile"]
    mix = pulse.transport(rows, keys, .5)
    center, total = [], 0
    for pair in ("UD", "NE"):
        m = mix[pair]
        u, d = [np.diag([r["K"]+x*r["slope"] for r in rows[s]]) for s in pair]
        bu, bd = [np.asarray(pulse.overlap(rows[s], keys), float) for s in pair]
        dot = 1j*(bu@m-m@bd)
        a, b = pulse.least_correction(u, d, m, dot)
        assert np.linalg.norm((u+a)@m-m@(d+b)-1j*dot) < 1.e-10
        center.append((a.trace()-b.trace()).real/3)
        z = np.diag([1., -1., .25])
        norm = lambda v: np.linalg.norm(v)**2
        assert norm(a+m@z@m.conj().T)+norm(b+z) == pytest.approx(norm(a)+norm(b)+2*norm(z))
        diff = u-m@d@m.conj().T
        total += norm(diff-np.eye(3)*diff.trace()/3)
    assert total > 472960/129
    assert center[1] == pytest.approx(104/3)
    assert center[0]-center[1] == pytest.approx(-48-28*x)
    assert abs(center[0]-center[1]) > 20
