"""The field phase around a Hopf circle and the work of forming or removing its source."""
import numpy as np
from .gap_metric import require


def weight(t, period, shape):
    """Unit integrals. All protocols run forward, none prescribes an electron trajectory."""
    if shape == "flat":
        return np.ones_like(t)/period
    if shape == "smooth":
        return (1-np.cos(2*np.pi*t/period))/period
    raise ValueError("switching weight")


def source(a, col):
    """Project the actual stationary transverse current onto all available toroidal modes."""
    _, _, _, _, j = a.sources(col)
    omega = 2*np.arange(1, a.field_order+1)
    # Each unit reflected mode has norm one, both phase components included.
    amps = np.sqrt(2)*a.p.T@(a.w*a.y*j)
    energies = a.lam*amps**2/(2*omega**2)
    return omega, amps, energies


def response(omega, period, shape, nodes=192):
    """Complex remaining amplitude at the end of a unit change in the source."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    t = period*(x+1)/2
    measure = w*period/2*weight(t, period, shape)
    require(abs(measure.sum()-1) < 1.e-12 and min(measure) >= 0, "monotone profile")
    return np.exp(1j*np.outer(omega, period-t))@measure


def residual(omega, energies, period, shape, nodes=192):
    transform = response(omega, period, shape, nodes)
    return energies*abs(transform)**2


def loop_history(t, period, shape, nodes=64):
    """Mean loop phase divided by its stationary value during and after assembly."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    h = np.minimum(t, period)[:, None]/2
    s = h*(1+x)
    return (h*weight(s, period, shape)*(1-np.cos(2*(t[:, None]-s))))@w


def audit(a, old):
    c, _, _ = a.solve()
    omega, j, u = source(a, c)
    alpha = np.pi*a.lam/2
    phi = alpha*j[0]
    require(abs(j[0]-old["hopf_current"]) < 1.e-10 and
            abs(phi-2*np.pi*old["hopf_potential"]) < 1.e-10 and
            abs(u.sum()-old["magnetic"]) < 1.e-10, "loop readout and magnetic work")
    static = old["electric"]+old["magnetic"]
    trials = {}
    for name, factor, shape in (("short", .25, "smooth"), ("uniform", 1., "flat"),
                                ("one_period", 1., "smooth"), ("two_period", 2., "smooth")):
        r = response(omega, factor*np.pi, shape)
        by_mode = u*abs(r)**2
        rem = float(sum(by_mode))
        require(rem <= old["magnetic"]+1.e-10, "no added resonant source")
        trials[name] = dict(period_over_pi=factor, profile=shape, residual=round(rem, 13),
                            lowest=round(float(by_mode[0]), 13),
                            work_into_fields_at_formation=round(float(static+rem-2*u@r.real), 13),
                            mean_field_energy_after_formation=round(static+rem, 13),
                            work_returned_to_sources_at_release=round(static-rem, 13))
    require(trials["uniform"]["residual"] == trials["two_period"]["residual"] == 0.
            and abs(trials["one_period"]["residual"]-u[0]/4) < 1.e-12, "switch spectrum")
    time = np.linspace(0, 2, 257)
    return dict(mean_loop_phase=round(float(phi), 12), lowest_energy=round(float(u[0]), 13),
                static_field_energy=round(static, 12),
                maximum_field_fraction_for_monotone_release=round(old["magnetic"]/old["pair_energy"], 12),
                protocols=trials, phase_time_over_pi=time.tolist(),
                phase_fraction={k: loop_history(time*np.pi, row["period_over_pi"]*np.pi,
                                                row["profile"]).round(9).tolist()
                                for k, row in trials.items()})
