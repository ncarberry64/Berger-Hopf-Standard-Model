"""Bounds on all inputs in the odd comparison. Numerical coefficient checks only."""
import numpy as np
from scipy.linalg import eig, eigvalsh

from . import axial_drive as ad, axial_material as am, return_contact as rc
from .gap_metric import require


def positive(model):
    """Reflect the negative two-plane of the conserved rotating energy."""
    ev, vectors = eig(model.A)
    order = np.argsort(abs(ev))
    u = vectors[:, order[0]]
    slow = np.column_stack([u.real, u.imag])
    coupled = model.K@slow
    pair = slow.T@coupled
    require(np.max(eigvalsh(pair)) < 0 and
            abs(ev[order[0]]) < .04 and abs(ev[order[2]]) > 1., "slow spectral pair")
    q = model.K-2*coupled@np.linalg.solve(pair, coupled.T)
    return (q+q.T)/2, float(abs(ev[order[0]]))


def gain(form, q):
    """Operator norm from ||z||_q to Euclidean norm."""
    return np.sqrt(eigvalsh(form@np.linalg.solve(q, form.T))[-1])


def collar(model, q):
    """Depth-continuous bounds using the two trigonometric polynomial spaces."""
    n, _, size = ad.indices(model)
    grid = np.linspace(0., np.pi/8, 32769)
    half = np.pi/(8*32768*2)
    freq = 2*np.arange(1, n+1)
    design = np.sin(np.outer(model.c.x, freq))
    tr = np.linalg.lstsq(design, model.E, rcond=None)[0]
    require(np.max(abs(design@tr-model.E)) < 1.e-8, "odd sine expansion")
    upper = (np.linalg.norm(np.sin(np.outer(grid, freq))@tr, axis=1).max()
             +half*np.linalg.norm(freq)*np.linalg.norm(tr, ord=2))
    k, coeff = rc.harmonics(model.c)
    data = np.stack([model.fields[0][0][:, 0], model.fields[0][1][:, 1]], axis=1)
    even = coeff@((model.c.basis*model.c.weight)@data)
    lower = (np.cos(np.outer(grid, k))@even).min(axis=0)-half*(k@abs(even))
    eye = np.eye(len(model.K))
    ax = gain(eye[np.arange(n)*3], q)
    vy = gain(eye[np.arange(n)*3+1+size], q)
    require(upper < 6. and lower[0] > .90 and lower[1] > 1.90 and
            ax < .5 and vy < 2.2, "retained angular margins")
    return np.round([upper, *lower, ax, vy], 7).tolist()


def comparison(model, excess):
    q, slow = positive(model)
    low = eigvalsh(q)[0]
    error = np.linalg.norm(model.A.T@q+q@model.A, ord='fro')/low
    energy = eigvalsh(q, model.H)[-1]
    require(low > .004 and error < 1.e-6 and energy < 2.09 and
            excess < .000404, "finite comparison limits")
    # Include residual propagation over two trips, with slack for arithmetic.
    size = np.sqrt(2*.000404*2.10)
    n = len(model.wave)
    first = 3*n+2
    row = model.A[first]@model.A+model.wave[0]*np.eye(len(model.A))[first]
    drive = gain(row[None], q)
    forms = ad.forms(model)
    axial = gain(np.vstack([forms[k+"_axial"] for k in ("common", "neutral")]), q)
    require(drive < 1.2e-5 and axial < 1.03, "axial source bounds")
    reach = np.round([size*1.2e-5, .5*(size*1.03)**2], 12)
    require(reach[0] < 5.e-7 and reach[1] < .00091 and
            .9-size*6*.5 > .77 and 1.9-size*6*2.2 > 1.35, "reported bounds")
    return dict(slow_frequency=round(slow, 8), minimum_eigenvalue=round(low, 8),
                residual_rate_below=1.e-6, energy_ratio=round(energy, 8),
                first_neutral_axial_gain=round(drive, 12), axial_gain=round(axial, 8),
                collar_row_even_position_speed_and_two_gains=collar(model, q),
                first_neutral_drive_below=5.e-7, free_axial_energy_below=.00091,
                potential_component_above=.77, electric_momentum_component_above=1.35,
                time_in_round_trips=2, interval_certified=False)


def targets(model, parent, budget):
    """Project the two imposed pressure targets onto the first odd wave."""
    level = parent["results"]["contact"]["projected_neutral"][2]
    alpha = am.orthogonal(model.c, level)
    targets = [am.target(model.c.x, budget), am.corrected_target(model.c.x, budget, alpha)]
    result = {}
    for name, (freq, amplitude, b, _, force) in zip(("symmetric", "both_poles"), targets):
        desired = model.E.T@(model.c.weight*b*amplitude)
        projected = model.E.T@(model.c.weight*force)
        response = ad.inverse(model, freq, desired)
        require(abs(response[1, 0]-projected[0]) < 1.e-7, "first-mode projection")
        result[name] = dict(frequency=round(freq, 9), necessary_drive=round(projected[0], 10),
                            retained_drive=round(response[1, 0], 10),
                            mean_bare_tensor_energy_floor=response[:, 2].round(9).tolist())
    require(abs(result["both_poles"]["necessary_drive"]) > .0235 and
            abs(result["symmetric"]["necessary_drive"]) > .0037, "two pressure targets")
    return result
