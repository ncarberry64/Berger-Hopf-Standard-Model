# First return to a rotating face

[Study](BHSM_RETURNING_FLOW.md) · [Launch law](boundary_stream.md) · [Closed comparison](boundary_echo.md) · [Calculation](../src/bhsm/systems/recirc_flight.py) · [Tests](../tests/test_systems_recirc_flight.py)

**The reflected paths return close to their launch latitudes and reverse the dominant spatial moment of the load.** The total torque is far smaller than this local rearrangement. These are first encounters of a launch cohort, with fixed geometry and fixed rotation. The calculation gives no steady supply law.

## Finding the earliest crossing

Keep the [single meridian](boundary_drag.md), open on the opposite half, and the saved rate $\Omega=-0.00534498578044$. Use optical time. On either outgoing branch let $r=\sqrt y$, $h=\sqrt{1-y}$, $w=|\Omega|$, $x=\operatorname{sgn}(\Omega)u/r$ and $c=h v_r$. Orient the first angle along the rotation. The coordinates along a free great circle, with the launch angles removed, are

$$
 z_1=r\cos t+(c+i x)\sin t,\qquad
 z_2=h\cos t+(-r v_r+i v/h)\sin t .
$$

A hit requires $e^{-iwt}z_1$ **positive real**. The return latitude is $Y=|z_1|^2$ and the returning radial cosine is $\Re(\bar z_1\dot z_1)/|z_1 z_2|$. The two angular labels and energy are constant along the flight. Static regular departures return at $2\pi$. Exclude exact axis, rim and tangency events, whose interaction law is unspecified.

For $0<w<1/3$ the moving face has positive imaginary coordinate through $3\pi$. An opposing ray has strictly decreasing relative angle and crosses once in $(\pi,2\pi)$. Co-rotating rays can cross in $(0,\pi)$ and $(2\pi,3\pi)$. Within either interval the sign of the imaginary coordinate in the face frame gives the side of the face. The relative angle has derivative $rx/|z_1|^2-w$. Write

$$
 |z_1|^2=m+(r^2-m)\cos 2t+rc\sin 2t,\qquad
 m=(r^2+c^2+x^2)/2 .
$$

This gives at most one relative maximum and minimum per interval. A slow launch $0<x<rw$ starts behind and must overtake before $\pi$. For $x>rw$ check the first minimum. If it lies behind, the first crossing is between the maximum and minimum, even when another crossing occurs before $\pi$. Otherwise start at $2\pi$ and check the next maximum. If ahead there, bracket the crossing before that maximum. Otherwise use the final rising part through $3\pi$. Monotone cases use the full interval. This selection avoids losing close pairs of crossings on a time grid.

## Moving the intensity and resolving the net impulse

Use the incident energy measure $d\mu$ from the launch law. The transmitted measure is invariant under the next-hit map since its intensity $I(u,v)$ depends only on constants of free flight and the section weight counts relative crossing flux. For reflection define the support impulse per incident energy at latitude $z$ by
$$
 g(z)=2(u-\Omega z)/(1-\Omega^2z).
$$
In *outgoing* labels the inverse reflection has incoming energy ratio $\beta_z=1-\Omega g(z)$. As in the [echo calculation](boundary_echo.md), invariance of phase occupation gives the outgoing density relative to transmission
$$
 R(z)=\frac{I((u-g(z))/\beta_z,v/\beta_z)}{I(u,v)\beta_z^4}.
$$
Thus $R(y)d\mu$ propagates the reflected branch with the same free map. Tests also launch forward using the actual energy change and deflected directions.

Time reversal with both angular coordinates reversed exchanges $y,Y$, preserving $u,v$ and $d\mu$. For $f(z)=g(z)$ or $zg(z)$, inverse reflection at launch gives $\int R(y)f(y)d\mu=-\int f(y)d\mu$ since a second reflection there would undo the first. Exchange the endpoints in half the difference to obtain
$$
 \int R(y)f(Y)d\mu=-\int f(y)d\mu+
 \tfrac12\int [R(y)-R(Y)][f(Y)-f(y)]d\mu .
$$
The first term is the opposite launch load. The second resolves a small difference without subtracting two large independently sampled torque totals. Each returned ray is counted once. These are integrated impulses per unit launch time assuming reflection at return. For a fractional interaction multiply by the launch branch fraction and the probability of reflection at the next hit. The corresponding power on the face is $\Omega$ times the torque.

## What the first return carries

| Energy-weighted quantity | Transmitted | Reflected |
|---|---:|---:|
| Energy per unit launch time | 224.125 | 224.125 |
| Fraction before $\pi$ | 0.0000096 | 0.0000096 |
| Fraction between $\pi$ and $2\pi$ | 0.5016 | 0.4966 |
| Fraction at or after $2\pi$ | 0.4984 | 0.5034 |
| Mean time | 6.2832 | 6.2835 |
| RMS offset from $2\pi$ | 0.066 | 0.066 |
| Mean $Y$ | 0.3321 | 0.3321 |
| RMS $Y-y$ | 0.030 | 0.030 |
| Mean $\cos(2t)$ | 0.9939 | 0.9939 |
| Mean $\sin(2t)$ | −0.00017 | +0.00049 |
| Integrated face torque | 0 | about $+4.8\times10^{-7}$ |
| Integrated power | 0 | about $-2.5\times10^{-9}$ |
| Integrated torque weighted by $Y$ | −0.55724 | +0.55724 |

The last three rows are totals. The frequency two phase measures the first free radial harmonic. It does not test the phase of an electron. The weighted torque is a continuous measure of how the load shifts along the face. The sign reversal survives a near-zero total torque.

The quadrature uses both radial signs, Gaussian nodes in $r$ and the normal cosine with splits at relative grazing and both angular momentum zeros. The outer intervals cluster toward these splits. Orders 18 and 24 give reflected torques $4.79$ and $4.75$ in units of $10^{-7}$. The early fractions differ by less than $10^{-7}$ and the RMS time offsets by less than $0.0005$. These differences measure sampled refinement, without a rigorous error bound. No measured target enters. Later contacts, a changing support, the full field response and sustained recovery remain separate questions.
