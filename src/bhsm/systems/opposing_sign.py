"""Which signed first-plane contribution can a reflected charged pair supply?"""
from fractions import Fraction
from math import sqrt

import numpy as np

from .directional_vertices import Rotation
from .gap_metric import require
from .loop_launch import Overlap

# Twice the massless frequencies in the invariant (3,2) polynomial sector.
LEVELS = (-23, -19, -15, 13, 17, 21, 25)


def moment(weights, degree):
    """Integral of a polynomial times y^(5+degree)."""
    return sum(Fraction(value, 6+degree+i) for i, value in enumerate(weights))


def free_series():
    """Exact cos(2k tau) coefficients for the first-plane source at the real launch."""
    # Polynomial order (u0,...,u3,d0,...,d2). Remove the common sqrt(2772).
    h = np.diag([13]*4+[-11]*3).astype(object)
    for j in range(3):
        h[j, 4+j], h[j+1, 4+j] = -4*(6+j), 4*(7+j)
        h[4+j, j+1] = 4*(j+1)
    initial = np.array([1, -3, 3, -1, -1, 2, -1], dtype=object)
    vectors = []
    for e in LEVELS:
        row = initial.copy()
        for p in LEVELS:
            if p != e:
                row = (h@row-p*row)*Fraction(1, e-p)
        require(np.all(h@row == e*row), "free spectral projector")
        vectors.append(row)
    require(np.all(sum(vectors) == initial), "free launch decomposition")
    # Weights after extracting y^5. The lower row carries another sqrt(y(1-y)).
    blocks = [(9, 0, -46, 34), (0, 1, -12, 22, -11), (0, 9, -7, -54, 90, -38)]
    basis = np.empty((7, 7), object)
    for i in range(7):
        for j in range(7):
            basis[i, j] = 2772*moment(blocks[(i >= 4)+(j >= 4)], i % 4+j % 4)
    series = [Fraction(0)]*13
    for e, u in zip(LEVELS, vectors):
        for p, v in zip(LEVELS, vectors):
            series[abs(e-p)//4] += u@basis@v
    return series


def projected(r, state):
    """ZD_phi from a frozen unit n=5 pair. Return the contrast and field bounds too."""
    a = r.a
    x, b, vector, _ = r.unpack(state)
    c = x+1j*b
    require(a.n == 5 and abs(np.vdot(c, c)-1) < 1.e-10, "normalized reflected sector")
    y, w = a.y, a.w
    t = y*(1-y)
    u, d = a.spin(c)
    up, down = a.u@u, a.d@d
    plus, minus = (abs(up)**2).sum(axis=1), (abs(down)**2).sum(axis=1)
    f, s3 = plus+minus, plus-minus
    s2 = 2*(up.conj()*down).sum(axis=1).real
    skew = w@((2*y-1)*(1+3*t)*f)
    direct = 3-5*(w@(t*f))-6*skew+w@(t*(2*y-1)*s3+np.sqrt(t)*(1-11*t)*s2)
    scalar = r.sources(x, b)[0]
    vprime, p = a.dv[:, r.scalar]@scalar, a.p@vector
    df = 9*y*y-8*y
    factor = y*df*p
    em = -(w@(4*t*vprime*(factor+factor[::-1])))/a.lam
    electric = scalar@(r.gauss*scalar)/(2*a.lam)
    magnetic = vector@(r.omega2*vector)/a.lam
    error = 7/4*sqrt(electric*magnetic)
    require(abs(em) <= error+1.e-12, "Gauss residual bound")
    return dict(weighted_contrast=skew, matter=direct, field=em, field_bound=error,
                projection=direct+em, lower=7/8-6*skew-error, upper=31/8-6*skew+error)


def by_vertices(r, state):
    """Combine the three saved shift vertices using the settled first-plane filter."""
    weights = [-8/15, 8*sqrt(1.5)/35, 16/(35*sqrt(2))]
    return sum(3*d*Rotation(r, j).jet(state)[0]/(sqrt(2)*(j+1)**2)
               for j, d in enumerate(weights, 1))


def audit(electron):
    """Only the held-source contribution of plane one. No self-consistent orbit here."""
    r = Overlap(electron, 3)
    z = 18/r.a.lam
    source = r.initial(-1.)
    balanced = projected(r, source)
    c = r.a.seed
    circulating = np.r_[c, 0*c, np.zeros(2*r.a.field_order)]
    bare = projected(r, circulating)
    for state, row in [(source, balanced), (circulating, bare)]:
        require(abs(row["projection"]-by_vertices(r, state)) < 1.e-10, "same shift readout")
    require(abs(bare["projection"]+17/6) < 1.e-10 and bare["upper"] < 0, "free target sign")
    series = free_series()
    half = sum(series[::2])-sum(series[1::2])
    require(sum(series) == Fraction(166, 65) and half < 0 and series[0] < 0,
            "free source sign and mean")
    require(abs(balanced["projection"]-float(sum(series))) < 1.e-10, "real release")
    curvature = sum(-4*k*k*b for k, b in enumerate(series))
    require(curvature == Fraction(5424, 65), "initial angular curvature")
    return dict(
        status="conditional first-plane held-source projection",
        assumptions=["normalized n=5 reflected pair", "stationary angular filter on plane one",
                     "massless free propagation only for the release control"],
        locally_balanced_floor=7/8, scale_z=round(z, 9), free_circulation=-17/6,
        release=dict(start=str(sum(series)), half_period=str(half), period_mean=str(series[0]),
                     cosine_coefficients=[str(v) for v in series],
                     mean_over_z=round(float(series[0])/z, 13)),
        fixed_optical_initial_curvature=str(curvature), includes_other_plane=False, actual_return_history=False, coupled_formation_derived=False,
        physical_prediction=False, empirical_reference=None, relative_error=None)
