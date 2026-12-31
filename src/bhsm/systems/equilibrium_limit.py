"""Finite arrival and long-time balance. No trajectory integration or branch fitting."""
from fractions import Fraction

import numpy as np

from .cycle_beat import matched
from .exchange_budget import envelope
from .gap_metric import require
from .organize_flow import Response, environment, number
from .preparation_force import Stresses
from .preparation_waves import Waves
from .recirc_loop import T


def first_field():
    """Exact first coefficient times sqrt(Z) at winding five and inertia 1/48."""
    # The two radial densities sum to a Beta(6,6) law.
    y = Fraction(1, 2)
    yz = Fraction(6*6, 12*13)
    angular = 2*(18*y-Fraction(23, 2)-3*yz)
    rigid = 3*(Fraction(6, 5)-Fraction(4, 3))
    inertia = Fraction(1, 48)
    return angular-5*rigid*inertia/(Fraction(1, 6)+inertia)


def onset(layer, eps):
    """Right derivatives at the matched release, including the first shear acceleration."""
    m, s, w = layer.loop, layer.skin, Waves(layer)
    x, left, right, v = matched(layer)
    a, _ = layer.shifted(layer.sources(x)[2], m.bulk@left, m.bulk@right, v)
    exact = first_field()
    require(np.linalg.norm(left-s.u@v) < 1.e-12 and not np.any(m.rot@left)
            and abs(m.scale*a[0]-float(exact)) < 1.e-11, "matched launch and first shift")
    derivative = -m.rot@m.k@a
    pressure = Stresses(layer, subtract_reference=False).evaluate(x, np.zeros(4))[0]
    acceleration = -w.scale*w.split*(w.k@pressure)
    angular = derivative@m.q@derivative
    shear = acceleration@w.q@acceleration
    require(angular > 0 and shear > 0, "first nonvanishing trace terms")
    coefficient = 2*eps*(1-eps)/T
    return dict(first_scaled=str(exact), energy=number(layer.budget((x, left, right, v))),
                angular_derivative=number(np.sqrt(angular)),
                shear_acceleration=number(np.sqrt(shear)),
                cubic_angular_loss=number(coefficient*angular/3),
                quintic_shear_loss=number(coefficient*shear/20))


def windows(rows):
    """Two consecutive trips give a finite test of exact no-mixing motion."""
    require(len(rows) >= 2 and all(b["turn"] == a["turn"]+1 for a, b in zip(rows, rows[1:])),
            "adjacent flights required")
    terms = np.array([[r["contact"], r["shear"]] for r in rows])
    require(np.all(terms >= 0), "nonnegative cut losses")
    pairs = (terms[:-1]+terms[1:]).sum(axis=1)
    i = int(np.argmin(pairs))
    return dict(first=rows[0]["turn"], last=rows[-1]["turn"], count=len(pairs),
                minimum=number(pairs[i]), minimum_ends=rows[i+1]["turn"],
                last_pair=number(pairs[-1]), positive=int(np.sum(pairs > 0.)))


def audit(electron, record):
    """Check the onset coefficients and read the saved windows without extending the run."""
    layer = environment(electron, 5, 7, 10)
    model = record["restart"]["model"]
    eps = model["eps"]
    require((model["winding"], model["degree"], model["radial_order"], model["mass"], eps)
            == (5, 7, 10, layer.mass, .25) and model["strains"] and model["rigid_only"],
            "finite closed model and invertible scattering")
    launch = onset(layer, eps)
    barrier = envelope(layer, Response(layer))["shell_floor"]
    require(launch["energy"] < barrier and record["restart"]["turns"] == 864,
            "matched component and checkpoint")
    return dict(status="conditional closed optical dynamics",
                assumptions=["Continuous flight age with compatible sky and inventory data",
                             "Winding five, degree seven, radial order ten and four raw strains",
                             "Matched rigid release, no added power or change of scattering"],
                multiplier=1-2*eps, launch=launch, radius_nine_energy_floor=barrier,
                saved=windows(record["periods"]), finite_entry_to_exact_zero_mixing=False,
                permanent_separation_proved=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
