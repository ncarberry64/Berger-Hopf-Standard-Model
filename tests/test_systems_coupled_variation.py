"""Independent Hamiltonian variations away from the prepared round history."""

import mpmath as mp
import pytest

from bhsm.systems import coupled


def occupation(x, y, z):
    return mp.matrix([[z, x-mp.j*y], [x+mp.j*y, -z]])


def dirac(s, mass):
    A, C, _, _, w, b, _, _, a, d = s[:10]
    lam = 1/C+C/(2*A**2)
    return mp.matrix([[lam+b/C, mass*(a-mp.j*d)],
                      [mass*(a+mp.j*d), -lam-(w+b)/(2*C)]])


def independent(s, p):
    """Trace the two chiral levels and square the orthonormal fields."""
    A, C, h, k, w, b, pw, pb, a, d, pa, pd = s[:12]
    V = 2*mp.pi**2*A**2*C
    W = V*p.v0**2
    matter = (pa**2+pd**2)/(2*W)
    matter += W*p.v0**2*(a*a+d*d-1)**2/32
    matter += W*(a*a+d*d)*((w-b)/(2*C))**2/2
    for i, mass in zip((12, 15, 18), p.masses, strict=True):
        product = dirac(s, mass)*occupation(*s[i:i+3])
        matter += mp.re(product[0, 0]+product[1, 1])

    fields = [(z, -momentum*C/(z*V), 2*q/A**2) for z, momentum, q in
              zip(p.kinetic, (pw, pb), (w, b), strict=True)]
    electric = V*sum(z*E**2 for z, E, _ in fields)/2
    magnetic = V*sum(z*B**2 for z, _, B in fields)/2
    total = matter+electric+magnetic
    return {
        "matter": matter, "electric": electric, "magnetic": magnetic, "energy": total,
        "Q_electric": V*sum(z*E for z, E, _ in fields)**2/(2*sum(p.kinetic)),
        "Q_magnetic": V*sum(z*B for z, _, B in fields)**2/(2*sum(p.kinetic)),
        "inside": total*mp.sin(mp.pi*p.radius/(6*A))**2,
        "constraint": h*h+2*h*k+4/A**2-C**2/A**4-p.kappa*total/V,
        "charge": sum(s[14:21:3])+a*pd-d*pa,
    }


@pytest.fixture
def sample():
    with mp.workdps(55):
        f = mp.mpf
        p = coupled.Parameters(f("1.2"), f("0.1"), f("2.3"),
                               tuple(map(f, ("1.2", ".37", ".08"))), (6, 10), f("3.4"))
        A, C, h = f("1.3"), f("1.1"), f(".4")
        a, d, pa = f(".8"), f(".3"), f(".7")
        spins = (f(2)/3, f(1)/3, f(2)/3, -f(2)/3, f(2)/3, f(1)/3, f(0), -f(4)/5, f(3)/5)
        pd = (d*pa-sum(spins[2::3]))/a
        trial = (A, C, h, f(0), f(".17"), -f(".06"), f(".23"), -f(".18"),
                 a, d, pa, pd, *spins, *(f(0) for _ in coupled.REGISTERS))
        k = -independent(trial, p)["constraint"]/(2*h)
        yield (*trial[:3], k, *trial[4:]), p


def close(x, y=0):
    assert abs(x-y) < mp.mpf("1e-42"), (x, y)


def test_metric_and_canonical_variations(sample):
    s, p = sample
    ds, data = coupled.evaluate(s, p)

    def partial(i, key="energy"):
        return mp.diff(lambda t: independent((*s[:i], t, *s[i+1:]), p)[key], s[i])

    # Vary both transverse lengths together, holding all canonical momenta fixed.
    close(data["Pt"], -s[0]*partial(0)/2)
    close(data["Pl"], -s[1]*partial(1))
    for i, j in ((4, 6), (5, 7), (8, 10), (9, 11)):
        close(ds[i], partial(j))
        close(ds[j], -partial(i))
    for i, source in enumerate(data["sources"], 4):
        close(source, partial(i, "matter"))
    for i, mass in zip((12, 15, 18), p.masses, strict=True):
        H, O = dirac(s, mass), occupation(*s[i:i+3])
        close(mp.norm(occupation(*ds[i:i+3])+mp.j*(H*O-O*H)))


def test_simultaneous_energy_exchange(sample):
    s, p = sample
    ds, data = coupled.evaluate(s, p)
    r = dict(zip(coupled.REGISTERS, ds[21:], strict=True))
    expected = {
        "energy": r["work"],
        "electric": r["electric_work"]+r["matter_to_electric"]+r["magnetic_to_electric"],
        "magnetic": r["magnetic_work"]-r["magnetic_to_electric"],
        "matter": r["work"]-r["electric_work"]-r["magnetic_work"]-r["matter_to_electric"],
        "Q_electric": r["Q_electric_work"]+r["Q_matter_to_electric"]+r["Q_magnetic_to_electric"],
        "Q_magnetic": (s[3]-2*s[2])*data["Q_magnetic"]-r["Q_magnetic_to_electric"],
        "inside": r["inside_work"]-r["outward_sweep"],
    }
    # Use the same tangent for every account, including the moving cut.
    assert all(abs(value) > mp.mpf("1e-10") for value in r.values())
    base = independent(s, p)
    for key, rate in expected.items():
        close(data[key], base[key])
        close(mp.diff(lambda t: independent(tuple(x+t*v for x, v in zip(s, ds)), p)[key], 0), rate)
    close(data["other_neutral"], base["electric"]+base["magnetic"]
          -base["Q_electric"]-base["Q_magnetic"])


@pytest.mark.parametrize("offset", [0, 1])
def test_constraint_transport_on_and_off_shell(sample, offset):
    s, p = sample
    s = (*s[:3], s[3]+offset, *s[4:])
    ds, data = coupled.evaluate(s, p)
    base = independent(s, p)

    def rate(key):
        return mp.diff(lambda t: independent(tuple(x+t*v for x, v in zip(s, ds)), p)[key], 0)

    close(base["charge"])
    close(rate("charge"))
    close(data["axial_momentum"])
    close(base["constraint"], 2*s[2]*offset)
    close(data["constraint"], base["constraint"])
    close(rate("constraint"), -(2*s[2]+s[3])*base["constraint"])
    for i in (12, 15, 18):
        close(sum(q*q for q in s[i:i+3]), 1)
        close(sum(s[j]*ds[j] for j in range(i, i+3)))
