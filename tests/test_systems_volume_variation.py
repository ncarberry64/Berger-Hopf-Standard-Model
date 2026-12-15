"""Independent weak variations of the projected canonical action."""
from dataclasses import replace

import mpmath as mp
import pytest

from bhsm.systems import coupled, volume_source as volume


def orbit(x):
    """Nonconstant lapse, radial length and angle in a nonsymmetric interior chart."""
    return volume.Orbit(2-x/3, 1+x*x, (1+x)/4, 1+x/2, 1-x/5,
                        (x*x-1)/7, x/5-x*x/2)


def energy(rows, u, p):
    """Integrate frame coefficients directly before contracting the occupation.

    X Y² is the inverse volume factor of the averaged spatial frame in
    coordinate time. In particular the scalar kinetic term carries the
    inverse of the same common volume as the covariant gradient.
    """
    terms = [(dx*q.radial*mp.sin(q.eta)**2, q) for dx, q in rows]
    norm = sum(mu for mu, _ in terms)
    L = sum(mu*q.lapse for mu, q in terms)/norm
    X = sum(mu*q.lapse*q.c/q.a**2 for mu, q in terms)/norm
    Y = sum(mu*q.lapse/q.c for mu, q in terms)/norm
    W = sum(mu*q.lapse*q.w/q.c for mu, q in terms)/norm
    B = sum(mu*q.lapse*q.b/q.c for mu, q in terms)/norm
    a, d, pa, pd = u[:4]
    inertia = 2*mp.pi**2*p.v0**2*L**3/(X*Y**2)
    scalar = L*(pa**2+pd**2)/(2*inertia)
    scalar += inertia*L*p.v0**2*(a*a+d*d-1)**2/32
    scalar += inertia*(a*a+d*d)*(W-B)**2/(8*L)
    dirac = 0
    for j, mass in zip((4, 7, 10), p.masses, strict=True):
        x, y, z = u[j:j+3]
        dirac += 2*mass*L*(a*x+d*y)+z*(X+2*Y+(W+3*B)/2)
    return scalar+dirac


@pytest.fixture
def state():
    with mp.workdps(50):
        f = mp.mpf
        p = coupled.Parameters(f(1), f(".02"), f("1.3"), (f(2), f(".7"), f(".14")),
                               (6, 10), f(8))
        u = tuple(map(f, (".7", ".4", ".3", "-.5", ".6", 0, ".8",
                          0, ".8", "-.6", "-.8", ".6", 0)))
        rows = [(f(i)/11, orbit(f(j)/10)) for i, j in ((3, 1), (6, 4), (1, 9))]
        norm = sum(dx*q.radial*mp.sin(q.eta)**2 for dx, q in rows)
        obs = volume.project(rows)
        yield rows, u, p, norm, obs, obs.evaluate(u, p)


def close(value, target=0):
    assert abs(value-target) < mp.mpf("1e-40"), (value, target)


def test_all_local_variations_at_fixed_canonical_data(state):
    rows, u, p, norm, obs, matter = state
    close(energy(rows, u, p), obs.lapse*matter["matter"])
    for i, (dx, q) in enumerate(rows):
        local = volume.variation(q, norm, obs, matter)
        expected = {"lapse": local["lapse_energy"], "radial": -local["P_x"],
                    "eta": local["eta_source"], "a": -2*local["P_t"],
                    "c": -local["P_l"], "w": local["D3"], "b": local["DY"]}
        for key, derivative in expected.items():
            def varied(t):
                old = getattr(q, key)
                value = old+t if key in ("eta", "w", "b") else old*mp.exp(t)
                changed = replace(q, **{key: value})
                return energy([*rows[:i], (dx, changed), *rows[i+1:]], u, p)

            assert abs(derivative) > mp.mpf("1e-7")
            close(mp.diff(varied, 0)/dx, derivative)


def test_global_variations_preserve_lapse_and_count_particle_once(state):
    rows, u, p, norm, obs, m = state
    assert obs.lapse > 1
    targets = {"measure": 1, "P_x": 0, "lapse_energy": obs.lapse*m["matter"],
               "P_t": obs.lapse*m["Pt"], "P_l": obs.lapse*m["Pl"],
               "D3": obs.lapse*m["sources"][0], "DY": obs.lapse*m["sources"][1]}
    for name, target in targets.items():
        close(sum(dx*volume.variation(q, norm, obs, m)[name] for dx, q in rows), target)
    # A common radial rescaling or summing both identical caps changes the
    # unnormalized integral while leaving the projected single state intact.
    for sample in (rows+rows, [(dx, replace(q, radial=3*q.radial)) for dx, q in rows]):
        alt = volume.project(sample)
        close(alt.lapse, obs.lapse)
        for value, target in zip(alt.intrinsic(), obs.intrinsic(), strict=True):
            close(value, target)
        close(energy(sample, u, p), obs.lapse*m["matter"])


def test_radial_relabeling_includes_lapse_and_volume_derivatives(state):
    _, _, _, norm, obs, m = state
    for x in map(mp.mpf, (".09", ".32", ".81")):
        q = orbit(x)
        v = volume.variation(q, norm, obs, m)
        # Under x -> x + xi, radial dx varies by (xi * radial)'.
        pressure = mp.diff(lambda y: volume.variation(orbit(y), norm, obs, m)["P_x"], x)
        lapse_term = -v["lapse_energy"]/(3*q.lapse)
        radial_term = -2*x*v["P_x"]/q.radial
        force = (-v["P_t"]/q.a+v["P_l"]/(5*q.c)+v["eta_source"]/4
                 +2*x*v["D3"]/7+(mp.mpf(1)/5-x)*v["DY"])
        close(pressure+force+lapse_term+radial_term)
        assert abs(lapse_term+radial_term) > mp.mpf("1e-6")
