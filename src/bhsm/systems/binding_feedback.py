"""Outward-rounded upper comparison for a driven spinor with induced Maxwell fields."""
import numpy as np

from .binding_contact import EDGE, constants, radial
from .gap_metric import require

UNIT = 10**12


def up(*factors):
    """Ceiling product of positive fixed-point quantities, in units of 1e-12."""
    y = UNIT
    for x in factors:
        y = (y*x+UNIT-1)//UNIT
    return y


def majorant(z):
    """H² spinor, H¹ drive integral, L² error, L² drive integral and H² drive integral."""
    y, h, d, f, j = z
    c, lam = 1283000000000, 3167000000
    b = up(c, y)
    contrast = 2*UNIT+b
    source = up(lam, contrast, y)
    commutator = 2*up(46000000000*c//UNIT+4990000000, y)
    field = (4*source+2)//3+(3*h+1)//2
    jdot = up(lam, contrast, d)
    return (commutator+lam+up(UNIT+4*b, field),
            2*up(lam, UNIT+b, y), lam+(jdot+2)//3+(f+1)//2,
            jdot, up(lam, 2*UNIT+4*b, y))


def enclosure(steps=4096):
    """Monotone comparison on [0,6.284]. All operations until reporting use integers."""
    ceiling = (50000000000, 2000000000, 30000000000, 2000000000, 2000000000)
    h = (6284000000000+steps-1)//steps
    rise = [up(h, x) for x in majorant(ceiling)]
    state = [0]*5
    rows = [state]
    for i in range(steps):
        trial = [x+y for x, y in zip(state, rise)]
        require(all(x < bound for x, bound in zip(trial, ceiling)), "comparison chart")
        state = [x+up(h, rate) for x, rate in zip(state, majorant(trial))]
        if (i+1) % (steps//32) == 0:
            rows.append(state)
    return np.array(rows)/UNIT


def audit(electron):
    _, lam = constants(electron)
    b = 3*EDGE/4
    grad = lam*(.5-b)/np.sqrt(radial(b))
    lap = lam*(1+.5*np.sqrt(20/(7*(EDGE/8))))
    require(.003166 < lam < .003167 and grad < .00499 and lap < .046 and
            np.pi/np.sqrt(6) < 1.283 and 2*np.pi < 6.284, "comparison inputs")
    trace = enclosure()
    y, h, d, f, j = trace[-1]
    require(y < .0345 and d < .0206 and j < .00065, "response bound")
    induced = 1.283*(1.155*2*.003167*(1+1.283*y)*y+j)
    lower = 2*.003166-.00499-induced
    twist = 2*(2*.003166)**2-4*(2*.003167)*j-2*j*j
    require(lower > 0. and twist > 0. and 1-2*EDGE-d > .90, "driven contact")
    return dict(status="finite-time comparison about the supported optical solution",
                assumptions=["prescribed metric and compensating currents, including magnetic support",
                             "incident positive-curl Maxwell mode of amplitude lambda",
                             "same initial charged spinor, full induced Maxwell feedback",
                             "common local vectorlike model, not a new parent action"],
                horizon=6.284, steps=4096, saved_optical_charge=1-2*EDGE,
                bounds=dict(gradient=round(grad, 11), laplacian=round(lap, 11),
                            final_majorants=trace[-1].tolist(), induced_electric_sup=round(induced, 11),
                            contact_projection_lower=round(lower, 11),
                            curl_pairing_lower=round(twist, 11),
                            region_charge_lower=round(1-2*EDGE-d, 10),
                            axial_change_upper=round(y*d, 10),
                            loss_of_reference_weight_upper=round(d*d, 10)),
                time=np.linspace(0., 6.284, 33).round(10).tolist(),
                charge_lower=(1-2*EDGE-trace[:, 2]).round(10).tolist(),
                permanent_binding_derived=False, empirical_reference=None, relative_error=None,
                physical_prediction=False)
