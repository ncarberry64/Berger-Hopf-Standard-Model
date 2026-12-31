"""Exact sign tests on the three-mode proper-time contrast matrices.

Certify polynomials in archived binary inputs. No estimate of the discretization
or the terms beyond degree six is assumed.
"""
from fractions import Fraction as F
from math import lcm, prod

import numpy as np

from .sixth_contrast import BASES


def lower_form(terms, k, launch, uncertainty=F(0)):
    """Combine Hermitian entries before bounding every unknown phase.

    Optionally vary each original real and imaginary part independently by
    a fraction of its own magnitude. Keep structural zeros fixed.
    """
    labels = BASES[k]
    if not all(M.shape == (len(labels),)*2 and np.array_equal(M, M.conj().T)
               for _, M in terms):
        raise ValueError("expected Hermitian matrices on the signed product basis")
    if uncertainty < 0:
        raise ValueError("negative uncertainty")
    scales = [F(float(x)) for x in launch]
    if len(scales) != 3 or min(scales) <= 0:
        raise ValueError("expected three positive reference amplitudes")
    result = {}
    for i, p in enumerate(labels):
        for j in range(i, len(labels)):
            entries = [(F(c)*F(float(M[i,j].real)), F(c)*F(float(M[i,j].imag)))
                       for c, M in terms]
            re, im = map(sum, zip(*entries))
            loss = uncertainty*sum(abs(a)+abs(b) for a, b in entries)
            coeff = re-loss if i == j else -2*(abs(re)+abs(im)+loss)
            powers = tuple((p+labels[j]).count(m) for m in (1, 2, 3))
            factor = prod(x**e for x, e in zip(scales, powers))
            result[powers] = result.get(powers, F(0))+coeff*factor
    return result


def minimum(a, b, c, end):
    """Minimum of a+b*u+c*u^2 on [0,end] or the nonnegative half-line."""
    if end is None:
        if c < 0 or (c == 0 and b < 0):
            return None
        return a if b >= 0 else a-b*b/(4*c)
    if c > 0 and b < 0 and -b <= 2*c*end:
        return a-b*b/(4*c)
    return min(a, a+end*(b+c*end))


def cover(forms, face, cap=None, max_depth=14):
    """Cover one face of max_i |a_i/a0_i|=1 by exact dyadic rectangles."""
    if face not in (0, 1, 2) or len(forms) != 3 or (cap is not None and cap <= 0):
        raise ValueError("expected a face, three homogeneous forms and a positive cap")
    axes = [i for i in range(3) if i != face]
    polynomials = []
    for degree, form in zip((2, 4, 6), forms):
        denom = lcm(*(v.denominator for v in form.values()))
        terms = []
        for p, v in form.items():
            if sum(p) != degree or min(p) < 0:
                raise ValueError("nonhomogeneous input")
            terms.append((p[axes[0]], p[axes[1]], p[face], int(v*denom)))
        polynomials.append((degree, denom, terms))
    stack = [(0, 0, 0)]
    leaves, deepest, floor = 0, 0, None
    end = None if cap is None else F(cap)**2
    while stack:
        i, j, depth = stack.pop()
        n = 1 << depth
        # Each monomial reaches its lower bound at a corner. The fixed
        # coordinate is n/n, hence one denominator for the entire degree.
        def bound(degree, denom, terms):
            total = sum(c*(i+(c<0))**u*(j+(c<0))**v*n**w for u,v,w,c in terms)
            return F(total, denom*n**degree)
        low = minimum(*(bound(*p) for p in polynomials), end)
        if low is not None and low > 0:
            leaves += 1
            deepest = max(deepest, depth)
            floor = low if floor is None else min(floor, low)
        elif depth == max_depth:
            raise ArithmeticError(f"unresolved face {face+1}, lower corner ({i},{j})/{n}")
        else:
            stack.extend((2*i+x, 2*j+y, depth+1) for x in (0,1) for y in (0,1))
    return dict(face=face+1, leaves=leaves, depth=deepest, floor=float(floor),
                numerator=str(floor.numerator), denominator=str(floor.denominator))


def certify(data, name, launch, ratio, cap=None, uncertainty=F(0)):
    """Check a positive first mean and a positive difference minus ratio times mean."""
    cases = {}
    for task in ("average", "excess"):
        forms = []
        for k in (1,2,3):
            avg = data[f"{name}_average_{2*k}"]
            diff = data[f"{name}_change_{2*k}"]
            terms = [(1, avg)] if task == "average" else [(1, diff), (-F(ratio), avg)]
            forms.append(lower_form(terms, k, launch, uncertainty))
        cases[task] = [cover(forms, face, cap) for face in range(3)]
    return cases


def pure_second(data, launch, strength):
    """Opposite-sign control with only the near minus-three excitation."""
    values = {}
    for name in ("charge", "em", "shear"):
        def coeff(tag, k):
            j = BASES[k].index((2,)*k)
            M = data[f"{name}_{tag}_{2*k}"]
            return F(float(M[j,j].real))*(F(float(launch[1]))*strength)**(2*k)
        a, b = [sum(coeff(tag, k) for k in (1,2,3)) for tag in ("average", "change")]
        values[name] = dict(average=float(a), change=float(b), percent=float(100*b/a),
                            change_terms=[float(coeff("change", k)) for k in (1,2,3)])
    return values
