"""Common rotation and the static scalar response of a central optical tube."""
import numpy as np
from scipy.special import eval_jacobi, roots_legendre

from .gap_metric import require


def response_weight(degree):
    k = degree*(degree+2)
    return 2/(k-3)-.5/(k-6)


def partial(number):
    """Contributions from the gradients of normalized scalar modes at x = pi/4."""
    j = np.arange(1, number+1)
    bend = -np.sqrt(j+1)*(eval_jacobi(j, 0, 1, 0.)+(j+2)*eval_jacobi(j-1, 1, 2, 0.))
    turn = -.5*np.sqrt((2*j+3)*(j+2)/(j+1))*(j+3)*eval_jacobi(j-1, 2, 2, 0.)
    return bend**2*response_weight(2*j+1), turn**2*response_weight(2*j+2)


def derivatives(angle):
    """First and second derivatives in cos(angle), with the dipole removed."""
    s, c = np.sin(angle), np.cos(angle)
    rest = np.pi-angle
    k = np.sqrt(7)
    # Twice the reduced k=2 kernel minus half of the reduced k=sqrt(7) kernel.
    a = np.pi/(4*np.sin(k*np.pi))
    n = rest*np.cos(2*angle)-a*np.sin(k*rest)
    dn = -np.cos(2*angle)-2*rest*np.sin(2*angle)+a*k*np.cos(k*rest)
    ddn = 4*np.sin(2*angle)-4*rest*np.cos(2*angle)+a*k*k*np.sin(k*rest)
    first = -dn/s**2+n*c/s**3-7/6
    second = ddn/s**3-3*dn*c/s**4+n*(1+2*c*c)/s**5
    return first, second


def finite_difference(order):
    """Both triangular halves of [0,pi]^2, averaged by exchange of the angles."""
    t, w = roots_legendre(order)
    v = (1+t)/2
    a = np.pi*v[:, None]
    b = a*v
    p, q = np.sin(a/2)**2, np.sin(b/2)**2
    cosine = 1-p-q
    angle = 2*np.arcsin(np.sqrt((p+q)/2))
    first, second = derivatives(angle)
    mixed = cosine*first+(p-q)**2*second
    # Symmetrize cos(alpha) - cos(alpha)cos(beta) before evaluation.
    return np.sum(np.outer(w, w)*v[:, None]*(p+q-4*p*q)*mixed/2)


def audit():
    coarse, fine = [finite_difference(n) for n in (40, 80)]
    bend, turn = partial(2048)
    degree = np.arange(1, len(bend)+1)*2+1
    sums, smooth = [], []
    for n in (1, 2, 4, 8, 16, 32):
        sums.append(dict(profiles=n, bend=sum(bend[:n]), rotation=sum(turn[:n])))
    for n in (64, 128, 256, 512):
        def average(values, l):
            return np.sum(values*np.exp(-l*(l+2)/n**2))

        x, y = average(bend, degree), average(turn, degree+1)
        smooth.append(dict(scale=n, bend=x, rotation=y, difference=x-y))
    last = 2*smooth[-1]["difference"]-smooth[-2]["difference"]
    require(abs(coarse-fine) < 1.e-8 and abs(last-fine) < 1.e-4, "rotation subtraction checks")
    return dict(raw_sums=sums, common_smoothing=smooth, static_bend_coefficient=fine,
                quadrature_change=abs(coarse-fine), extrapolation=last,
                assumptions=["uniform stationary optical bath in conserved energy",
                             "linear scalar response to the entire surface",
                             "monopole and dipole excluded, first order in surface strength"],
                physical_boundary_selected=False, physical_prediction=False)
