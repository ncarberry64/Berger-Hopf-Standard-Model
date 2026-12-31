"""Unforced motion and the response with its fields prescribed, on the same optical clock."""
import numpy as np
from scipy.integrate import simpson, solve_ivp
from scipy.interpolate import make_interp_spline

from . import channel_impulse as pulse
from . import parent_contact_energy as parent
from .exchange_levels import Levels
from .gap_metric import require
from .preparation_history import errors, history
from .preparation_waves import Waves
from .recirc_loop import T


def match(response, start):
    """Constrain the two total angular inventories and coordinate speed at the cut."""
    layer = response.layer
    state = np.array(start["state"])
    free, rigid = parent.without(layer, state, "coordinate")
    trace = np.array(start["trace"][0])
    w = Waves(layer)

    def read(z, shift):
        return parent.account(layer, response.stress, w, z, trace, start["model"]["eps"], shift)

    occupied, rate = read(state, 0.)
    empty, new_rate = read(free, rigid)
    _, value, derivative, _ = pulse.contact(response, free)
    require(np.linalg.norm(rate-new_rate) < 1.e-11 and value == derivative == 0
            and np.array_equal(pulse.kick(layer, free, .1), free), "empty scalar and matching")
    return dict(occupied=occupied["live"], empty=empty["live"], scalar_empty=value,
                excess=occupied["live"]-empty["live"], excess_rate=occupied["live_rate"]-empty["live_rate"])


def transport(matrices, columns, degree):
    """Advance the unperturbed and rotated columns with exactly the same external fields."""
    count = pulse.CELLS
    grid = np.linspace(0., T, count+1)
    n = columns.shape[1]//2
    c = columns[0]
    legs = np.stack((c, -1j*np.roll(c, n)), axis=1)
    values, error = [], 0.
    for j in range(2):
        cut = slice(j*count, (j+1)*count+1)
        op = make_interp_spline(grid, matrices[cut], k=degree)

        def velocity(t, y):
            return (-1j*(op(t)@y.reshape(-1, 2))).ravel()

        sol = solve_ivp(velocity, (0., T), legs.ravel(), t_eval=grid,
                        method="DOP853", rtol=1.e-11, atol=1.e-14)
        require(sol.success, "prescribed-history transport")
        both = sol.y.T.reshape(len(grid), -1, 2)
        legs = both[-1]
        a, b = both[:, :, 0], both[:, :, 1]
        error = max(error, np.max(np.linalg.norm(a-columns[cut], axis=1)))
        signal = 4*np.real(np.sum(np.roll(a, n, axis=1).conj()*b, axis=1))
        values.extend(signal[j:])
    return np.asarray(values), error


def motion(electron, start, *, samples=None):
    """Continue only the two new returns. Keep unperturbed restarts separate from probes."""
    require(start["turns"] == 1154 and start["model"]["cells"] == pulse.CELLS, "history")
    response = pulse.model(electron, start["model"]["mu"])
    layer = response.layer
    levels = Levels(layer)
    matrices, columns, new = [], [], {}

    def observe(x, src, first, second, strain, *_):
        p = layer.r.unpack(x)[2]
        matrices.append(np.diag(levels.e)+levels.channels(src, p, first, second, strain).sum(axis=0))
        columns.append(levels.amplitudes(x))

    h = history(layer, cycles=2, cells=pulse.CELLS, tol=1.e-10, free_launch=pulse.matched(layer),
                measure=observe, resume=start, save=new)
    checks = errors(layer, h)
    require(max(checks.values()) < 1.e-7 and new["turns"] == 1156, "unforced budget")
    matrices, columns = np.asarray(matrices), np.asarray(columns)
    first, _ = transport(matrices, columns, 5)
    signal, residual = transport(matrices, columns, 7)
    if samples is not None:
        samples.append(signal)
    mix = h["cut"]+h["shear"]
    return dict(contact=match(response, start), checks=checks, reconstruction_error=residual,
                interpolation_change=np.max(abs(signal-first)),
                mixing=mix[-1]-mix[0], minimum_sampled_contrast=h["contrast"].min(),
                integral=simpson(signal, dx=T/pulse.CELLS),
                fixed=signal[::pulse.CELLS//48].tolist()), new


def feedback(fixed, estimates):
    """Cancel the exact rotation factor before subtracting prescribed transport."""
    coarse, fine = [a*(2*h/np.sin(2*h))-fixed
                    for h, a in zip((2*pulse.STEP, pulse.STEP), estimates, strict=True)]
    result = fine+(fine-coarse)/3
    integral = simpson(result, dx=T/pulse.CELLS)
    return dict(peak=max(abs(result)), first_return=result[pulse.CELLS], second_return=result[-1],
                step_change=max(abs(fine-coarse)), integral=integral,
                quadrature_change=abs(integral-simpson(result[::2], dx=2*T/pulse.CELLS)),
                trace=result[::pulse.CELLS//48].tolist())


def audit(electron, starts, samples):
    responses, states = {}, {}
    for name in pulse.FAMILIES:
        fixed = []
        record, end = motion(electron, starts[name], samples=fixed)
        require(max(record["interpolation_change"], record["reconstruction_error"]) < 1.e-8,
                "moving field replay")
        record["reaction"] = feedback(fixed[0], samples[name])
        responses[name] = record
        states[name] = end
    return dict(status="conditional optical response with and without induced fields",
                assumptions=["one added column with its reflected deficit",
                             "fixed incoming history at 1154 with two unforced returns",
                             "feedback includes induced Maxwell, material, stress and flow response",
                             "signed differences near numerical resolution are not resolved"],
                responses=responses, empirical_reference=None,
                relative_error=None, physical_prediction=False), states
