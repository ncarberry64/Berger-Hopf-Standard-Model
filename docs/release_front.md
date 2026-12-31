# When can two edges open at the collision?

[Overview](BHSM_RELEASE.md) · [Incoming solution](capture_collision.md) · [Boundary variation](../theory/bhsm_covariant_bubble_interface_mechanics.md) · [Calculation](../src/bhsm/systems/release_front.py)

**Current interpretation.** Norman specifies that the [skin stays connected and settles](BHSM_CONNECTED_SKIN.md). Free edges are an excluded control. The seed’s attachment can change on the same surface.

## Start at the stored collision

Use the saved strip per transverse width $W$. Distances and times are in units of $L$ and energies in $\gamma WL$, with $\gamma=\alpha_{\rm FSC}/\ell^3$. This action concerns the regular spacetime interface. No metric or material surface is assigned to the pure-energy seed. A free end below is a candidate boundary of that interface. Identifying it with loss of the seed's contact requires a separate boundary condition.

Let $F$ be the [saved even profile](../src/bhsm/systems/capture_collision.py), $C=\cos F$, $S=\sin F$, $(U,V)(r)=\int_0^r(C,S)\,dr$. Before contact

$$
 a=(U,V),\quad b=(U,\epsilon V),\qquad
 X(s,t)=[a(s-t)+b(s+t)]/2 .
$$

Here $\epsilon=-1$ for opposing bends, $+1$ for matching bends. The orthogonal energy coordinates give $X_s\cdot X_t=0$, $|X_s|^2+|X_t|^2=1$. The momentum density including energy is $P=(1,X_t)$ and the flux is $H=(0,-X_s)$. The equation $\partial_tP+\partial_s H=0$ is the interior wave equation. The proper surface measure per width is $|X_s|^2\,ds\,dt$.

## Measure a finite region through time

Take the old $h=0.1$ patch. Hold the **projected** cut $|X_1|\le d=U(h)$ fixed. This strip extending across the other coordinate is a measuring region. Its size comes from the saved test, with no fitted seed size. The label half-length $q$ solves $U(q-t)+U(q+t)=2d$, with

$$
 \dot q=\frac{C(q-t)-C(q+t)}{C(q-t)+C(q+t)},\qquad
 \dot{\mathcal P}=\sum_{\pm}(\dot q,\dot q X_t\pm X_s)|_{s=\pm q}.
$$

The moving-boundary term and tension both matter. Integration gives

$$
 \mathcal P=\big(2q,0,(\epsilon-1)[V(q-t)+V(q+t)]/2\big).
$$

At $t=-5$ both cuts contain 0.0031223012 energy and zero momentum. Each gains 0.1968776988 by $t=0$. Opposing bends reach $(0.2,0,-0.1999562216)$ and a degenerate central element. Matching bends reach $(0.2,0,0)$ and a regular center. This extends the previous equal-input comparison to the same finite measuring region. The old invariant energy of the opposing patch was only 0.00418443. Most of its energy in these coordinates accompanies its motion.

## What the pressure condition permits

A new unsupported, massless end has zero boundary four-force. At an edge $s=q(t)$ on the right, the available flux from the retained exterior is $(\dot q,\dot qX_t+X_s)$. Its vanishing fixes the label and gives $X_s=0$. The end moves at unit speed. For a new end at the origin, characteristic matching without a kink requires $a'(0)=-b'(0)$. This is also sufficient locally for a continuously differentiable free-end continuation. The saved opposing collision satisfies it. The matching collision would require a kink or some additional interaction to start the same opening.

* **Continued surface.** Keep both incoming functions. The wave equation continues weakly through the degenerate point. There is no gap.
* **Two new ends.** In $0<s<t$ reflect the incoming characteristic. The right surface is $X_R=[b(t-s)+b(t+s)]/2$. It obeys $X_s(0^+,t)=0$. Reflect the first spatial coordinate for the left side and leave $|s|\ge t$ unchanged. These data are fixed once free ends are admitted. The spatial gap is $2U(t)=\pi t^3+O(t^5)$ for small positive $t$. This follows from the same profile that focused the impact.

In the opening branch the proper measure factor on the right is $\sin^2[(F(t-s)-F(t+s))/2]$. In the connected branch it is $\cos^2[(F(t-s)+F(t+s))/2]$. Both are positive in the open part of this early cone for $0<s<t<1/2$. The free boundary is null and treated by the limiting flux. These are candidate weak continuations on different domains. There is no added line tension, edge mass or imposed burst. An actual end on a closed parent would need a boundary or reconnection law consistent with that parent.

For **either** branch the total in $|s|\le t$ is $(2t,0,-V(2t))$. Reflection cancels the in-plane angular momentum about the event. The two ends carry zero work away from the interface. The disturbance reaches the measuring cut at $U(2t)=2d$, or $t=0.06307567$. Subsequently the open branch has $U(t-q)+U(t+q)=2d$ until $t=h$, when the tips exit and the region is empty. The cut can sweep labels faster than a signal. It does not describe a propagating tear. The energy in the region has simply traveled out on the two arms.

Thus conservation and the smooth onset condition allow opening and continued connection for the same incoming data. The constant area coefficient scales the energies and cancels from the unforced boundary equation. Its value alone cannot pick the domain. The [field test](release_band.md) asks what could leave the moving arms as radiation.

## How much charge can pass before the opening?

The regular [material transmission law](BHSM_NORMAN_CORE_SURFACE_AMENDMENT_20261022.md) identifies field traces and balances opposite canonical fluxes. A constant area term has zero variation with respect to the gauge potential at fixed geometry. By itself it contains no charged current on a new rim. To see what a proposed surface current would have to do, allow one as a **conditional transport test**.

Write $l=|X_s|$ for the local length factor, distinct from the environmental scale $\ell$. The induced strip metric has time and longitudinal factors $-l^2,l^2$ and transverse factor one. Let $\rho,I$ be the proper charge and longitudinal current in the orthonormal surface frame. With uniform transverse direction, charge continuity including signed bulk inflow $b$ per coordinate measure reads

$$
 \partial_t(l\rho)+\partial_s(l I)=b.
$$

This follows from $\sqrt{-h_{\rm ind}}=l^2$ and contravariant components $(\rho/l,I/l)$. Equivalently integrate the gauge variation by parts. At a new end the boundary combination $l(I-\dot q\rho)$ must be balanced by an edge source or vanish. For the free ends $q=0$ and $l\to0$. Bounded proper currents then transfer zero charge through the tips. With no bulk or remote flux each half thereafter keeps its signed charge. Neutrality of the sum alone cannot discharge the two separate halves.

Before the pinch $l(0,t)=C(t)$ for opposing bends and one for matching bends. If $|I|\le I_0$, the charge that can cross the center during $-h<t<0$ is bounded by $I_0 U(h)$ versus $I_0h$. For $|\rho|\le\rho_0$ the opposing strip $|s|\le h$ at contact contains at most $2\rho_0 U(h)$ absolute charge. In particular $U(h)\sim\pi h^3/2$. These are per-width bounds in the strip units, with no identification of a unit sheet charge with an electron.

One case is solvable exactly. For a right-going null stream with $I=\rho$, no bulk injection and $0\le I\le I_0$, continuity gives $l I=f(s-t)$. A characteristic $u=s-t\in(0,h)$ crosses the center at $t=-u$. During the incoming interval its smallest length factor occurs earlier at $s+t=0$, since $F$ is maximal there. Thus
$$
 0\le f(u)\le I_0\sin[(\pi/2-F(u))/2].
$$
Taking equality on the interval realizes the supremum for bounded streams, or approach it with smooth cutoffs. This bound scales after integration as $I_0\pi h^3/4$. At $h=0.1$ the general crossing bound per $I_0$ is **0.00156115**, the null stream can carry **0.000780667**, and the matching control allows **0.1**. The same geometry that focuses energy limits late transport. A finite uncompensated remainder needs earlier redistribution, bulk exchange, a surviving carrier or failure of the bounded-current hypothesis. This test does not impose a material current on the electromagnetic seed.
