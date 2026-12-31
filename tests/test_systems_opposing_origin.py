"""Independent checks of the charged source on the first angular plane."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import opposing_origin as origin
from bhsm.systems.directional_vertices import Rotation
from bhsm.systems.loop_launch import Overlap


@pytest.fixture(scope="module")
def electron():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    return json.loads(path.read_bytes())


@pytest.fixture(scope="module")
def record(electron):
    return origin.audit(electron)


def test_opposes_earlier_preparation(record):
    parts = record["contributions"]
    main = np.array(parts["total"]["first_plane"])
    assert main[0] == pytest.approx(5.)
    assert abs(main[1]-7.85268916529) < 1.e-9
    assert max(abs(main+record["initial_sky"])) < 1.e-9
    assert max(abs(main[1:]+24*np.pi*np.array(record["opposing_input"]))) < 1.e-9
    old = Path(__file__).resolve().parents[1]/"artifacts/systems/returning_flow.json"
    closed = json.loads(old.read_bytes())["results"]["closed"]
    assert abs(parts["total"]["differential"]-closed["signal"]) < 1.e-12
    assert not record["physical_prediction"] and not record["independent_preparation_derived"]


def test_no_double_counting(record):
    parts = record["contributions"]

    def row(name):
        return np.array(parts[name]["first_plane"])

    assert max(abs(row("matter")-row("phase")-row("spin")-row("connection"))) < 1.e-9
    assert max(abs(row("total")-row("matter")-row("maxwell"))) < 1.e-9
    assert abs(row("connection")[0]+row("maxwell")[0]) < 1.e-10
    assert row("maxwell")[0] > 0 > row("maxwell")[1]
    assert parts["matter"]["differential"] < 0 < parts["maxwell"]["differential"]
    assert record["total_charge"] == 0 and record["hopf_electric_current"] > 1.99


def test_refine_stationary_branch(electron, record):
    a = origin.Linked(electron, 5, order=18, grid=160)
    fields = origin.response(a, a.lam/3, degree=20)[0]
    direct, maxwell = origin.project(a, fields, 9)
    for name, row in [("total", direct), ("maxwell", maxwell)]:
        assert max(abs(row-record["contributions"][name]["first_plane"])) < 1.e-9
    assert abs(a.w@fields["energy"]-record["pair_plus_field_energy"]) < 1.e-9


def test_nonstationary_vertex_and_phase(electron):
    r = Overlap(electron, 12)
    rng = np.random.default_rng(273)
    a = r.a
    x = r.initial(1j)
    re, im, p, speed = r.unpack(x)
    c = re+1j*im
    zero = origin.components(a, c, potential=a.p@p)
    assert max(abs(zero["maxwell"])) < 1.e-11
    assert zero["total"][1] == pytest.approx(-5.)
    c += .01*(rng.normal(size=len(c))+1j*rng.normal(size=len(c)))
    c /= np.linalg.norm(c)
    p = rng.normal(size=len(p))*.0001
    state = np.r_[c.real, c.imag, p, speed]
    moments = origin.components(a, c, potential=a.p@p)["total"]
    for j in range(10):
        normalization = np.sqrt(2.) if j else 2.
        old = Rotation(r, j).jet(state)[0]
        assert abs(normalization*moments[j]-old) < 1.e-9
    rotated = origin.components(a, c*np.exp(.81j), potential=a.p@p)
    assert max(abs(rotated["total"]-moments)) < 1.e-10
    assert abs(moments[0]-a.n) < 1.e-10


def test_no_angular_inventory_change_on_scaling_field(electron):
    a = origin.Linked(electron, 5)
    c = a.solve()[0]
    p = a.fields(c)[1]
    no_field = origin.components(a, c, potential=np.zeros_like(p))
    full = origin.components(a, c)
    opposite = origin.components(a, c, potential=-p)
    assert max(abs(opposite["total"]+full["total"]-2*no_field["total"])) < 1.e-10
    assert abs(full["total"][0]-no_field["total"][0]) < 1.e-10
    assert abs(full["total"][1]-no_field["total"][1]) > .003
