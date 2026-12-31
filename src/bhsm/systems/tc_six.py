"""Sixth-order moving-cut composition, transport and proper-time bounds."""
import numpy as np
from . import two_cap_charge as tc, triad as tr


def moving(edge, total, zs, upper):
    """Solve the fixed-volume condition through third order in the displacement."""
    sign = -1 if upper else 1
    ref, face, slope, bend = edge[()]
    fraction = ref[0]/total[()]
    shift, parts, flow, defect, speed = {}, {}, {}, {}, {}
    for p in sorted((p for p in edge if p), key=len):
        pairs = [(a, b) for a, b in tc.fm.splits(p) if a in shift and b in shift]
        triples = [(a, b, c) for a, bc in pairs for b, c in tc.fm.splits(bc)
                   if b in shift and c in shift]
        sweep = sum((edge[a][1]+.5*slope*shift[a])*shift[b] for a, b in pairs)
        sweep += sum((.5*edge[a][2]+bend*shift[a]/6)*shift[b]*shift[c]
                     for a, b, c in triples)
        interior = edge[p][0] + sign*sweep
        shift[p] = (fraction*total[p]-interior[0])/(sign*face[0])
        contents = interior + sign*face*shift[p]
        parts[p] = np.array((shift[p], *contents[1:3]))
        rate = -1j*tr.frequency(zs, p)
        speed[p] = rate*shift[p]
        # Independent flux in increasing y, stationary radial component zero.
        radial = edge[p][1, 3] + sum(edge[a][2, 3]*shift[b] for a, b in pairs)
        radial += sum(.5*edge[a][3, 3]*shift[b]*shift[c] for a, b, c in triples)
        swept = face[1]*speed[p] + sum((edge[a][1, 1]+slope[1]*shift[a])*speed[b]
                                       for a, b in pairs)
        swept += sum((edge[a][2, 1]+.5*bend[1]*shift[a])*shift[b]*speed[c]
                     for a, b, c in triples)
        flow[p] = sign*(swept-radial)
        defect[p] = rate*contents[1]-flow[p]
    return fraction, ref[1:3].real, parts, flow, defect


def sixth_envelope(parts, zs, rate, cap, time):
    """Absolute coefficient bound after proper-time inversion through degree six."""
    def bound(data, degree):
        return tc.envelope(data, zs, cap, time, degree)
    d1 = {p: -1j*tr.frequency(zs, p)*v for p, v in parts.items() if len(p) < 6}
    d2 = {p: -1j*tr.frequency(zs, p)*v for p, v in d1.items() if len(p) == 2}
    shift2 = time*bound(rate, 2)/rate[()]
    shift4 = (time*bound(rate, 4) + shift2*bound(rate, 2))/rate[()]
    return (bound(parts, 6) + shift2*bound(d1, 4) + shift4*bound(d1, 2)
            + .5*shift2**2*bound(d2, 2))
