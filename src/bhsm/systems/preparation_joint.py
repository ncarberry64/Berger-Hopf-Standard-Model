"""Most favorable initial overlap curvature at fixed angular, shape and ray budget."""
import numpy as np

from .gap_metric import require
from .preparation_design import maximize
from .preparation_stress import data, derivatives


def joint(layer, waves):
    """Relax the launch to all angular and even tensor profiles at fixed conserved means."""
    original = layer.initial("neutral")
    x = original[0]
    center = layer.prepared(x)
    reserve = layer.budget(original)-layer.budget(center)
    c, target, _, tensor, _, pressure = data(layer)
    a, b = layer.steady_fields(layer.sources(x)[2])
    h = layer.operators(layer.r.unpack(x)[2], *layer.sources(x)[:2], (a-b)/layer.unit)[0]
    angular = np.einsum("jk,jab->kab", layer.root/layer.unit, layer.spin)
    mobile = (abs(waves.rot).sum(axis=0) > 0) | (waves.split > 0)
    free = mobile[:, None]*waves.k
    stiff = np.diag(waves.freq2)-free.T@waves.bulk@free
    inverse = np.linalg.inv(np.linalg.cholesky(stiff).T)
    equilibrium = -waves.scale*np.linalg.solve(stiff, pressure)
    reserve -= .5*waves.scale*(pressure@equilibrium)
    strain = np.einsum("jk,jab->kab", waves.scale*inverse, tensor)
    h = h+np.einsum("j,jab->ab", waves.scale*equilibrium, tensor)
    midpoint, slopes, square = derivatives(c, target, h, np.concatenate((angular, strain)))
    z, bound = maximize(slopes[0], square, np.sqrt(2*reserve))
    choice = layer.prepared(x, np.linalg.solve(layer.root.T, z[:-4]))
    d = equilibrium+inverse@z[-4:]
    wave = -free@d
    cost = layer.budget(choice)+.5*d@stiff@d+waves.scale*pressure@d
    require(abs(cost-layer.budget(original)) < 1.e-10, "joint launch cost")
    op = h+np.einsum("j,jab->ab", z, np.concatenate((angular, strain)))
    curvature = 2*((target@op@c)**2-(target@c)*(target@op@op@c))
    require(abs(curvature-midpoint-bound) < 1.e-10, "matching joint upper bound")
    return choice, d, wave, dict(available=reserve, best=curvature, center=midpoint)
