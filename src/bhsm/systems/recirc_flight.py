"""First return of a regular optical ray to one uniformly rotating meridian."""
from math import pi

import numpy as np

from .gap_metric import require


def _brackets(r, x, radial, w):
    """Choose the earliest sign change of the imaginary coordinate in the face frame."""
    # Orient phi along the rotation. Opposing rays meet the positive half in (pi, 2pi).
    # Co-rotating rays can meet it in (0, pi) or (2pi, 3pi). A slow launch
    # starts behind and necessarily overtakes in the first interval.
    slow = (0 < x) & (x < r*w)
    left = np.where(x < 0, pi, np.where(slow, 0., 2*pi))
    right = left+pi
    rising = x > 0

    # A fast launch can fall behind near a radial maximum. Only u < w can do so.
    candidates = (x > r*w) & (r*x < w)
    a, b, c = r[candidates], x[candidates], radial[candidates]
    mid = (a*a+b*b+c*c)/2
    amp = np.hypot(a*a-mid, a*c)
    width = np.arccos(np.clip((a*b/w-mid)/np.maximum(amp, np.finfo(float).tiny), -1., 1.))
    high = ((np.arctan2(a*c, a*a-mid)-width)/2) % pi
    low = high+width

    def side(t):
        return b*np.sin(t)*np.cos(w*t)-(a*np.cos(t)+c*np.sin(t))*np.sin(w*t)

    early = (width > 0) & (side(low) < 0)
    before_peak = (width > 0) & (side(2*pi+high) > 0)
    left[candidates] = np.where(early, high, 2*pi+np.where(before_peak | (width == 0), 0., low))
    right[candidates] = np.where(early, low, np.where(before_peak, 2*pi+high, 3*pi))
    rising[candidates] = ~early
    return left, right, rising


def first_hit(y, u, v, vr, omega):
    """Return elapsed optical time, latitude Y and radial cosine at next crossing.

    Supply *outgoing* conserved labels u,v and local radial cosine vr. Broadcast
    arrays are allowed. Axis hits, grazing launch and rim coordinates are excluded.
    """
    require(abs(omega) < 1/3, "single-meridian solver requires |omega| < 1/3")
    y, u, v, vr = np.broadcast_arrays(*[np.asarray(a, float) for a in (y, u, v, vr)])
    require(np.all((y > 0) & (y < 1) & (u != 0) & (u != y*omega)), "regular departure")
    require(np.all(abs(u*u/y+v*v/(1-y)+vr*vr-1) < 1.e-8), "unit optical direction")
    if not omega:
        return np.full_like(y, 2*pi), y.copy(), vr.copy()
    shape = y.shape
    r, h = np.sqrt(y.ravel()), np.sqrt(1-y.ravel())
    w, x = abs(omega), np.sign(omega)*u.ravel()/r
    radial = h*vr.ravel()
    left, right, rising = _brackets(r, x, radial, w)
    for _ in range(52):
        t = (left+right)/2
        sin = np.sin(t)
        value = x*sin*np.cos(w*t)-(r*np.cos(t)+radial*sin)*np.sin(w*t)
        advance = (value < 0) == rising
        left = np.where(advance, t, left)
        right = np.where(advance, right, t)
    t = (left+right)/2
    cs, sn = np.cos(t), np.sin(t)
    re, im = r*cs+radial*sn, x*sn
    radius = np.hypot(re, im)
    other = np.hypot(h*cs-r*vr.ravel()*sn, v.ravel()*sn/h)
    require(np.all(re*np.cos(w*t)+im*np.sin(w*t) > 0), "positive half of meridian")
    require(np.all((other > 0) & (radius < 1)), "regular return")
    radial_hit = (re*(radial*cs-r*sn)+im*x*cs)/(radius*other)
    return tuple(a.reshape(shape) for a in (t, radius**2, radial_hit))


def cohorts(flux, gamma, omega, order):
    """Incident (y,u,v,vr,delta,weight), resolving both radial senses and both u zeros."""
    require(abs(omega) < 1/3 and gamma > 0 and order > 1, "regular incident sky")
    x, w = np.polynomial.legendre.leggauss(order)
    r = (x+1)/2
    speed = abs(omega)*r[:, None]
    reverse = 2*speed/(1+speed**2)
    pieces = [(-r**2, w*r)]
    if omega:
        pieces.extend([(speed*r, speed*w/2), (speed+(reverse-speed)*r, (reverse-speed)*w/2)])
    pieces.append((reverse+(1-reverse)*r**2, (1-reverse)*w*r))
    s, sw = [np.hstack([np.broadcast_to(a, (order, order)) for a in row])
             for row in zip(*pieces)]
    if omega < 0:
        s = -s
    relative = s-omega*r[:, None]
    rate = sw*w[:, None]*abs(relative)/(8*pi*order)
    delta = -2*r[:, None]*relative/(1-speed**2)
    az = pi*(np.arange(2*order)+.5)/order
    y = r[:, None, None]**2
    side = np.sqrt(1-s*s)[..., None]
    u = r[:, None, None]*s[..., None]
    v = np.sqrt(1-y)*side*np.cos(az)
    vr = side*np.sin(az)
    weight = (1.5/gamma-flux.signed(u, v))*rate[..., None]
    return tuple(a.ravel() for a in np.broadcast_arrays(y, u, v, vr, delta[..., None], weight))


def _relative_intensity(flux, gamma, omega, z, u, v, incident):
    """Pull reflected launch intensity back from outgoing to incoming labels."""
    delta = -2*(u-omega*z)/(1-omega**2*z)
    beta = 1+omega*delta
    return (1.5/gamma-flux.signed((u+delta)/beta, v/beta))/(incident*beta**4)


def _summary(flux, gamma, omega, order):
    y, u, v, vr, delta, weight = cohorts(flux, gamma, omega, order)
    t, z, _ = first_hit(y, u, v, vr, omega)
    incident = 1.5/gamma-flux.signed(u, v)
    ratio = _relative_intensity(flux, gamma, omega, y, u, v, incident)
    reverse = _relative_intensity(flux, gamma, omega, z, u, v, incident)
    # Reversing time and both angles exchanges endpoints with the same section
    # weight. Antisymmetrize to resolve a small torque among large opposing loads.
    change = weight*(ratio-reverse)/2
    impulse = 2*(u-omega*z)/(1-omega**2*z)
    first = -np.sum(weight*delta)
    moment = -np.sum(weight*y*delta)
    returned = -first+np.sum(change*(impulse+delta))
    returned_moment = -moment+np.sum(change*(z*impulse+y*delta))

    def stats(w, torque, weighted_torque):
        energy = np.sum(w)
        p = w/energy
        return dict(energy=energy, before_pi=np.sum(p[t < pi]),
                    pi_to_2pi=np.sum(p[(t >= pi) & (t < 2*pi)]),
                    after_or_at_2pi=np.sum(p[t >= 2*pi]), mean_time=np.sum(p*t),
                    rms_time_offset=np.sqrt(np.sum(p*(t-2*pi)**2)),
                    mean_hit_y=np.sum(p*z), rms_y_shift=np.sqrt(np.sum(p*(z-y)**2)),
                    phase_cos_2=np.sum(p*np.cos(2*t)), phase_sin_2=np.sum(p*np.sin(2*t)),
                    face_torque=torque, face_power=omega*torque, y_torque=weighted_torque)
    return dict(transmitted=stats(weight, first, moment),
                reflected=stats(weight*ratio, returned, returned_moment))


def audit(flux, gamma, omega):
    """First recross of a unit launch interval at the saved fresh-sky zero."""
    coarse, fine = [_summary(flux, gamma, omega, n) for n in (18, 24)]
    require(abs(fine["transmitted"]["face_torque"]) < 1.e-9, "fresh torque root")
    require(abs(fine["reflected"]["energy"]-fine["transmitted"]["energy"]) < 1.e-8,
            "zero net work at launch")
    for mode, row in fine.items():
        require(abs(row["face_torque"]-coarse[mode]["face_torque"]) < 3.e-8,
                "first return torque refinement")
        require(abs(row["before_pi"]-coarse[mode]["before_pi"]) < 1.e-6, "early crossings")
        require(max(abs(value-coarse[mode][key]) for key, value in row.items()) < .002,
                "return moment refinement")

    def rounded(rows):
        def number(key, value):
            if abs(value) < 1.e-10:
                return 0.
            return float(format(value, ".4g" if key in ("face_torque", "face_power") else ".6g"))
        return {mode: {key: number(key, value)
                       for key, value in row.items()} for mode, row in rows.items()}
    return dict(omega=round(float(omega), 14), orders=[18, 24], coarse=rounded(coarse),
                **rounded(fine), status="conditional", held_speed=True,
                through_first_return_only=True, physical_prediction=False)
