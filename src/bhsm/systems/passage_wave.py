"""Free longitudinal wave between the two charged matches and back.

Independent of the matter amplitudes. Integrate real displacements and
velocities in a fixed radial basis with both frequency signs present.
"""
from dataclasses import replace
from math import ceil, log, sqrt

import numpy as np

from .gap_metric import require
from .passage_cycle import schedule
from .passage_modes import Path, radial


def _frame(d, c, beta, inertia):
    """Instantaneous mass-orthonormal frame with a positive first trace."""
    change = np.eye(len(c))+(1/sqrt(1+beta*(c@c))-1)*np.outer(c, c)/(c@c)
    y, basis = np.linalg.eigh(change@((d-3)[:, None]*change))
    frame = (change@basis)/sqrt(inertia)
    if c@frame[:, 0] < 0:
        frame[:, 0] *= -1
    return np.sqrt(3+y), frame


def _march(d, c, beta, inertia, q0, v0, h):
    """Two real initial quadratures. Eliminate the single wall trace per step."""
    q = np.empty((len(beta), len(c), 2))
    v = np.empty_like(q)
    q[0], v[0] = q0, v0
    half = h/2
    stiff = half*d[:, None]
    inverse = 1/(1+half*stiff)
    direction = inverse*c[:, None]
    base = float(c@direction[:, 0])
    for i, ratio in enumerate(inertia[:-1]/inertia[1:]):
        point = q[i]+half*v[i]
        free = inverse*(ratio*(v[i]-stiff*q[i])-stiff*point)
        load = ratio*beta[i]*(c@(v[i]-3*half*q[i]))-3*half*beta[i+1]*(c@point)
        wall = beta[i+1]*(1+3*half**2)
        v[i+1] = free+direction*((load-wall*(c@free))/(1+base*wall))
        q[i+1] = point+half*v[i+1]
    return q, v


def _energy(d, c, scale, beta, inertia, q, v):
    """Two-column proper energies and discrete work on every interval."""
    u, x = c@v, c@q
    bulk = np.sum(v**2+d[None, :, None]*q**2, axis=1)
    wall = u**2+3*x**2
    energy = (bulk+beta[:, None]*wall)*inertia[:, None]/2
    crossed = np.sum(v[:-1]*v[1:] - d[None, :, None]*q[:-1]*q[1:], axis=1)
    bulk_work = -np.diff(inertia)[:, None]*crossed/2
    wall_work = -np.diff(beta*inertia)[:, None]*(u[:-1]*u[1:]-3*x[:-1]*x[1:])/2
    clock = np.diff(1/scale)[:, None]*(energy[:-1]+energy[1:])/2
    proper = energy/scale[:, None]
    factor = (1/scale[:-1]+1/scale[1:])[:, None]/2
    work = np.stack((factor*bulk_work, factor*wall_work, clock), axis=1)
    error = proper[0]+np.cumsum(work.sum(axis=1), axis=0)-proper[1:]
    return proper, work, float(np.max(np.abs(error)))


def _read(d, c, beta, inertia, scale, q, v, first):
    """All-phase energy range, adiabatic comparison and frequency conversion."""
    freq, frame = _frame(d, c, beta, inertia)
    def project(x):
        return inertia*frame.T@(x+beta*c[:, None]*(c@x))
    z = np.sqrt(first/(2*freq[:, None]))*(freq[:, None]*project(q)+1j*project(v))
    positive = (z[:, 0]-1j*z[:, 1])/2
    negative = (z[:, 0]+1j*z[:, 1])/2
    wronskian = np.sum(abs(positive)**2-abs(negative)**2)
    measure = freq/(first*scale)
    gram = (z.conj().T@(measure[:, None]*z)).real
    higher = (z[1:].conj().T@(measure[1:, None]*z[1:])).real
    return dict(phase_extrema=np.linalg.eigvalsh(gram), energies=np.diag(gram),
                higher_mode_max=np.linalg.eigvalsh(higher)[-1],
                adiabatic=measure[0], negative_action=np.sum(abs(negative)**2),
                symplectic_defect=abs(wronskian-1))


def propagate(path, start, end, resolution=96, ramp=48.):
    """Expand to end then contract immediately. No initial momentum is reset."""
    require(0 < start < end and ramp > 0 and resolution > 0, "ordered wave path")
    d, c = radial(path.order)
    duration = ramp*log(end/start)
    n = ceil(duration*resolution)
    out = np.exp(np.linspace(0, duration/ramp, n+1))
    scale = np.r_[out, out[-2::-1]]
    inertia = scale**(-6)
    beta = path.beta(start)*scale**4
    freq, frame = _frame(d, c, beta[0], inertia[0])
    q0 = sqrt(2)*frame[:, :1]*np.array([1/freq[0], 0])
    v0 = sqrt(2)*frame[:, :1]*np.array([0, 1])
    q, v = _march(d, c, beta, inertia, q0, v0, duration/n)
    proper, work, error = _energy(d, c, scale, beta, inertia, q, v)
    require(max(abs(proper[0]-1)) < 1.e-8, "wave input")
    result = {"work_defect": error}
    for name, i, leg in (("out", n, slice(0, n)), ("back", -1, slice(n, None))):
        row = _read(d, c, beta[i], inertia[i], scale[i], q[i], v[i], freq[0])
        row["work"] = work[leg].sum(axis=0)
        require(max(abs(row["energies"]-proper[i])) < 1.e-7, "modal energy")
        result[name] = row
    return result


def _rounded(x):
    return np.round(np.asarray(x), 6).tolist()


def _control(base, weak):
    plan = schedule(base, weak)
    first, second = [station[1] for station in plan.stations[:2]]
    fine = replace(base, order=24)
    runs = [propagate(model, first, second, resolution=n, ramp=plan.ramp)
            for model, n in ((fine, 384), (base, 384), (fine, 192))]
    result = {"start_vR": _rounded(first), "turn_vR": _rounded(second)}
    require(plan.ramp == 48 and max(run["work_defect"] for run in runs) < 1.e-9,
            "wave trajectory or proper work defect")
    for leg in ("out", "back"):
        row, radial_check, time_check = [run[leg] for run in runs]
        for key in ("phase_extrema", "energies", "higher_mode_max", "adiabatic",
                    "negative_action", "work"):
            require(np.max(abs(row[key]-radial_check[key])) < 1.e-6
                    and np.max(abs(row[key]-time_check[key])) < 3.e-5,
                    "increase radial order or time resolution")
        require(row["phase_extrema"][0] < row["adiabatic"] < row["phase_extrema"][1]
                and row["higher_mode_max"] < .001 and row["symplectic_defect"] < 2.e-6,
                "free wave response")
        result[leg] = {"proper_energy_extrema": _rounded(row["phase_extrema"]),
                       "quadrature_energies": _rounded(row["energies"]),
                       "adiabatic_energy": _rounded(row["adiabatic"]),
                       "higher_energy_max": _rounded(row["higher_mode_max"]),
                       "negative_frequency_action": _rounded(row["negative_action"]),
                       "proper_work_on_leg": _rounded(row["work"])}
    return result


def audit(weak):
    """Independent no-current control, from the field match to the next and back."""
    return {
        "scope": "classical free radial wave on a prescribed moving background",
        "assumptions": ["launch in first positive-energy normal mode at the early crossing",
                        "turn at the first electron equality, no holds, no new matter current",
                        "fixed scalar, alpha proportional to sixth power of radius"],
        "absolute_log_rate_per_conformal_time": "1/48",
        "axes": "heavy species, radius control, outward endpoint or returned endpoint",
        "quadratures": ["pure displacement", "pure velocity"],
        "work_rows": ["bulk coefficient", "trace coefficient", "clock"],
        "unit": "proper energy at the early crossing",
        "checks": {"radial_orders": [16, 24], "steps_per_time_at_least": [192, 384],
                   "absolute_radial_change_below": "1e-6", "absolute_time_change_below": "3e-5",
                   "absolute_work_balance_defect_below": "1e-9",
                   "fine_wronskian_defect_below": "2e-6"},
        "controls": {heavy: {str(unit): _control(Path.saved(weak, heavy, unit), weak)
                             for unit in (1., .1)} for heavy in ("tau", "mu")},
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
