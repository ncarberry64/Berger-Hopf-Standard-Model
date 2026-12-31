"""Joint recurrence checks on complete, successive windows of the same history."""
import numpy as np

from .cycle_beat import beat
from .gap_metric import require
from .organize_flow import array, environment, number
from .recirc_loop import T
from .recurrence_live import column, coordinates, loaded


def geometric_floor(weight):
    """Sign protection from overlap with the unpaired y^(5/2) column."""
    u = max(0., np.sqrt(weight*63/64)-np.sqrt((1-weight)/64))
    return 2*u*u-1


def summary(layer, rows):
    """Keep cumulative transfers, endpoint changes and energy returned separate."""
    def data(name):
        return np.asarray([row[name] for row in rows])
    def limits(name):
        values = data(name)
        return array([min(values), max(values)])
    net = data("net_to_parent")
    loss = data("contact")+data("shear")
    require(np.all(loss > 0), "continued loss")
    mean = data("mean_source").mean(axis=0)
    geom = (layer.l1-layer.susceptibility)@mean/layer.unit/layer.loop.scale
    load = data("mean_load").mean(axis=0)*np.sqrt(6)/layer.loop.scale
    pressure = data("static_residual").mean(axis=0)
    change = data("net_stored").sum()
    require(abs(sum(net)-sum(loss)-change) < 1.e-7, "storage balance")
    return dict(start=rows[0]["turn"], end=rows[-1]["turn"],
                contact=number(sum(data("contact"))), shear=number(sum(data("shear"))),
                net=number(sum(net)), net_storage=number(change), returned_trips=int(sum(net < 0)),
                mean_angular=array(mean), mean_geometric_component=array(geom),
                pressure_residual=array(pressure), relative_mean_residual=number(
                    np.linalg.norm(pressure)/np.linalg.norm(load)),
                contrast_min=number(min(data("contrast")[:, 0])),
                centroid_min=number(min(data("centroid")[:, 0])),
                checks={name: number(max(r["checks"][name] for r in rows))
                        for name in rows[0]["checks"]},
                ranges={name: limits(name) for name in
                        ("contact", "shear", "source_two", "all_second", "shear_two",
                         "shear_four", "diagonal_distance", "ray_change", "positive", "first_tail",
                         "other_block", "geometric_size", "em_change", "corrected_em")})


def charge_screen(layer, rows):
    r = layer.r
    base = beat(layer)[0]
    step = T/192
    output = {}
    for key, matrix in (("contrast", np.eye(r.size)-2*r.mass), ("centroid", r.v[0]/np.sqrt(3))):
        c = base@matrix-matrix@base
        curvature = np.linalg.norm(base@c-c@base, 2)
        allowance = curvature*step**2/8
        estimates = [a[key][0]-allowance-2*a["max_two_step_defect"] for a in rows]
        output[key] = dict(curvature=number(curvature), interpolation=number(allowance),
                           minimum_estimate=number(min(estimates)))
    return output


def audit(electron, history):
    layer = environment(electron, 5, 7, 10)
    early, late = history["early"], history["late"]
    later = late["periods"]
    rows = early["periods"]+later
    require([a["turn"] for a in rows] == list(range(37, 289)), "continuous matched history")
    threshold = (1+np.sqrt(1-(31/32)**2))/2
    protected = [a["turn"] for a in rows if a["occupations"][3] > threshold+1.e-7]
    fourth = 17*np.sqrt(6)/534
    mismatch = [abs(a["cadence_four"][1]-fourth*a["cadence_four"][0]) for a in later]
    for data in (early, late):
        tip = data["restart"]
        last = data["periods"][-1]
        require(tip["turns"] == last["turn"] and
                abs(sum(tip["state"][-5:-3])-last["total_loss"]) < 1.e-7, "matching restart")
        state = loaded(layer, tip)
        c, _ = column(layer, state)
        _, p, band = coordinates(layer)
        occ = abs(p[:, band].T@c[:layer.r.a.m])**2
        require(max(abs(occ-last["occupations"])) < 1.e-8, "recorded occupations")
    return dict(full=summary(layer, rows), late=summary(layer, later),
                last36=summary(layer, rows[-36:]), separation=charge_screen(layer, later),
                last_nonpositive={key: max(a["turn"] for a in rows if a[key][0] <= 0)
                                  for key in ("contrast", "centroid")},
                protected_returns=protected, weight_threshold=number(threshold),
                last_geometric_floor=number(geometric_floor(rows[-1]["occupations"][3])),
                fourth_magnitude_mismatch_min=number(min(mismatch)),
                two_step_max=number(max(a["max_two_step_defect"] for a in later)),
                kicks={key: charge_screen(layer, run["periods"]) for key, run in history["kicks"].items()},
                interval_enclosure=False, self_sustaining_cycle_observed=False,
                alternative_attractor_excluded=False)
