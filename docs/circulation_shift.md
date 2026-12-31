# Which part of a circulating current can be carried by a moving field?

[Circulation study](BHSM_CIRCULATION.md) · [Contact and normalization](binding_contact.md) · [Independent clocks](binding_clock.md) · [Angular constraint](axial_tensor.md) · [Calculation](../src/bhsm/systems/circulation_shift.py) · [Checks](../tests/test_systems_circulation_shift.py)

**A turning electromagnetic pattern can sustain the old magnetic amplitude with two causal currents.** A construction below keeps the two charge distributions separated while the compensation moves. The electric field then carries a large angular momentum and almost cancels the old normal pressure. A change of frame alone cannot provide the missing angular momentum or restore the pressure.

This is an inverse Maxwell calculation for two conserved streams. It tests which current and stress the geometry would require. Neither stream has been obtained from a Dirac state or a parent material equation. The prescribed spatial metric and occupations have the same profiles as the first optical comparison at `c04a39e6`. Their axes relative to the magnetic field change in the example. No higher-dimensional gravity coefficient has been imported.

## Project Ampere before choosing a flow

Let $d\nu$ be normalized Haar volume and $K_i$ a unit invariant frame with $\operatorname{curl}K_i=2K_i$, $[K_i,K_j]=-2\epsilon_{ijk}K_k$. Use the local comparison

$$
 ds^2=R^2s^2[-F^2d\tau^2+|dx+w\,d\tau|^2_{S^3}].
$$

Here $F>0$ and $w$ is the spatial shift. Setting $w=0$ recovers the earlier optical metric. A stationary coordinate point moves relative to the normal observers with velocity $u=w/F$. A bound $|u|\le v\le1$ restricts the coordinates following the pattern. Relativity itself does not require every shift to have this property. The normal observers measure the particle velocities separately.

Use $\lambda=1/(2\pi^2 Z)$ from the saved charge convention, and signed density $\rho$ and signed normal current $j$ in optical units. For a pair with opposite unit charges, $|j|,|\rho|\le n$, $\int n\,d\nu=2$ where $n$ sums their absolute densities. In the normal frame write $D,B$ for electric and magnetic fields after the conformal rescaling. Projecting the field tensor onto $\partial_\tau=F n_{\rm unit}+w$ in the metric with $Rs$ removed gives

$$
 E=FD+w\times B,\quad H=FB-w\times D,\quad J=Fj-\rho w .
$$

The evolution equations are $\dot B=-\operatorname{curl}E$, $\lambda J=\operatorname{curl}H-\dot D$, $\operatorname{div}D=\lambda\rho$, $\operatorname{div}B=0$. The continuity equation is $\dot\rho+\operatorname{div}J=0$. These distinguish a current relative to the local observers from transport through a fixed coordinate cut.

Over a forward interval write $\langle X\rangle=\int FX\,d\tau d\nu/\int F\,d\tau d\nu$. Suppose the desired magnetic projection is $-\langle B\cdot K_3\rangle=h>0$. Put $m=\langle n\rangle$ and $e=|\Delta\int D\cdot K_3\,d\nu|/\int F\,d\tau d\nu$. Pair Ampere with $K_3$ and integrate by parts on the closed slice. For $B_*=-hK_3$ this gives

$$
 P_*=\left\langle u\cdot\frac{D\times B_*}{\lambda}\right\rangle
 \ \ge\ \frac{h^2}{\lambda}-\frac h2\left[m(1+v)+\frac e\lambda\right],
 \qquad
 \frac{\langle |D_\perp|^2\rangle}{2\lambda}
 \ \ge\ \frac{\lambda[ P_* ]_+^2}{2 h^2 v^2} .
$$

Here $\perp$ refers to $K_3$, and $v>0$ in the second inequality. For a varying field the first expression is a projection. Replacing $B_*$ by $B$ in it costs at most $v\sqrt{\langle D^2\rangle\langle|B-B_*|^2\rangle}/\lambda$. The endpoint term permits a transient to differ from a complete cycle. A rotating field with zero mean projection falls outside this estimate.

If $B=-3K_3$ stays fixed, Faraday requires $E$ to be a gradient on $S^3$. When $K_3 F=0$, integration gives $\int D\cdot K_3=0$ since the cross term has no $K_3$ component and $\operatorname{div}(K_3/F)=0$. Thus the endpoint term vanishes even on a subinterval. For $F=1$, $m=2$, $v=1$, the required shift projection of the electromagnetic momentum is at least **2,836.45** to the shown precision. Transverse electric energy must be at least **1,415.23**, close to the full magnetic energy **1,421.22**. These are dimensionless optical integrals in the earlier $R H$ normalization.

## Why the direction of the motion matters

For the rest of this Maxwell test take $F=1$ and the held $B=-3K_3$. Split $W=w\times B$ into gradient and divergence-free parts $W_L,W_T$. Write $D_\rho$ for the gradient solving Gauss. Faraday fixes $D=D_\rho-W_T$. On each slice,

$$
 \lambda P_*=\|W_T\|_2^2-\int D_\rho\cdot W\,d\nu
 \le 9v^2+\tfrac14\|D_\rho\|_2^2 .
$$

The last step completes the square in $W_L$. For the [saved tubes](binding_contact.md) the launch electric energy bounds the gradient contribution throughout the cycle, since increasing the inner edge decreases the magnitude of the flux pointwise. Combining with the first inequality above requires a maximum drift of at least **0.99894** of local light speed in a frame holding this field fixed.

Even if both distributions are free, the gradient of the unit Green function has $L^1$ norm $\pi/2$. Indeed in radial angle $r$, let $y=(r-\sin r\cos r)/\pi$. The absolute derivative is $(1-y)/y'$, so integration gives $\int_0^\pi(1-y)\,dr=\pi/2$. Hence $\|D_\rho\|_1\le\pi\lambda$ for two unit occupations. The bound $\lambda P_*\le9v^2+3\pi\lambda v$ gives $v\ge0.99728$ with arbitrary smooth placement. This bound does not require a rigid shift.

If the two angular components of $w$ depend only on the tube coordinate $y$ and are tangent to the original tori with $K_3$ also tangent, $W$ is radial and a gradient. Then $W_T=0$ for arbitrary differential rotation of those two angles. Its potential varies by at most $3v\pi/2$, using the radial length between the two axes. Integrating against the two unit charges gives $P_*\le3v\pi/2$, far below the required value. One must change the relative orientation or let the pattern vary.

## A transverse construction with separate charge conservation

Choose a unit invariant field $L$ of the opposite handedness, commuting with the $K_i$. Let $x_i=K_i\cdot L$, so $x$ is uniform on $S^2$ with $K_i x=2e_i\times x$. Orient the return tubes around $K_1$ by taking $y=(1+x_1)/2$. Define $k=4y(1-y)$ and $\nu_y=\nabla y/\sqrt k=(x_3K_2-x_2K_3)/\sqrt k$. Use exactly the saved $Q(\tau,y)$, $g=1-Q'$, $s(\tau,y)$ and the signed reflection of $Q$ across the midpoint. Let

$$
 D_\rho=d\nu_y,\qquad d=\lambda Q/\sqrt k,\qquad
 U=\dot Q\,\nu_y/\sqrt k,\qquad \rho=1-g .
$$

Both vector fields vanish near the axes. $D_\rho$ is a gradient, $\dot D_\rho=\lambda U$ and $\dot g+\operatorname{div}U=0$. Choose an illustrative family of shifts

$$
 0<\delta\le\lambda/48,\qquad f_0=1-2\delta,\qquad
 f=f_0+\delta x_2,\qquad w=fK_1,\qquad D=D_\rho-3fK_2.
$$

The small range is chosen to guarantee the sufficient speed bounds below, without fitting a measured observable. The record uses its upper endpoint. Since $K_2f=0$, the new term in $D$ has zero divergence. Also $E=D_\rho$, so Gauss and Faraday are exact. Now $H=-3(1-f^2)K_3-w\times D_\rho$. In Ampere the term $-w\operatorname{div}D_\rho$ cancels the density transport in $J$. The Lie bracket $[K_1,D_\rho]$ vanishes. Thus with $j=j_+-j_-$ one obtains

$$
 \begin{aligned}
 j_B &=6\{f\nabla f\times K_3-(1-f^2)K_3\}/\lambda,\\
 j_c &=\{D_\rho K_1(f)-K_1(D_\rho\cdot\nabla f)\}/\lambda,\\
 j_+ &= j_B+j_c+(f-f_0)gK_1,\qquad j_- = U+(f-f_0)gK_1 .
 \end{aligned}
$$

In the $j_c$ expression the last $K_1$ is the vector times a scalar. The coordinate return current is $j_--gw=U-f_0gK_1$, so its continuity holds separately. Taking the divergence of Ampere then proves the same for the child with density one.

The speed check uses $|\nabla f|\le2\delta$, $1-f^2\le6\delta$, $a=1/32$, $r_0=\sqrt{k(3a/4)}$ and $g\le1+7.5/a$ from the previous quintic ramp. The two orthogonal terms in $j_B$ give $|j_B|\le6\sqrt{40}\delta/\lambda$. The correction is at most $\delta/r_0$ by $D_\rho\perp K_1$ and $|Q|\le1/2$. Thus

$$
 |j_+|\le6\sqrt{40}\delta/\lambda+\delta/r_0+\delta(1+7.5/a)<0.807,
 \qquad |j_-|/g\le\sqrt{\delta^2+[a/(16r_0)]^2}<0.00646 .
$$

Where $g=0$, $j_-=0$. Both currents are causal through the entire prescribed cycle. The region between the two tubes still contains 0.9375 of a charge unit **by construction**. The calculation does not evolve a spinor into these densities.

The shift speed runs from 0.999802 to 0.999934. Its large constant part can be removed by pulling the fields back along the $K_1$ isometry at rate $-f_0$. Then the residual shift is at most $\delta$ and the magnetic direction rotates at angular speed $2f_0$. The large apparent relief of the conduction current is displacement current in this frame. Changing coordinates cannot generate a physical source.

## Follow the pressure and angular momentum

The electric energy increases by $9(f_0^2+\delta^2/3)/(2\lambda)=1420.8481$. Let $p_y$ denote the normal Maxwell stress across a face of constant $y$, in the units of the [earlier field stress](binding_contact.md). Average over that face. At fixed $y$, $(x_2,x_3)$ is uniform on a circle of radius $\sqrt k$. With $c=x_3/\sqrt k$,

$$
 2\lambda s^4 p_y=9(1-f^2)(2c^2-1)-d^2+6fcd,
 \qquad
 s^4\overline p_y=\frac{9\delta^2 k/4-d^2}{2\lambda}.
$$

At $y=a$, the old scaled mean normal stress **1,421.22** becomes **−0.00287**. The sign and scale are both wrong for preserving the old pressure. Normal Poynting flux vanishes since $D\times B$ is parallel to $K_1$. This refers to the local normal observers. Pressure in the return region can still vary with $d$ and $s$.

The actual $K_1$ projection of the optical field momentum is $9f_0/\lambda=2842.0711$ because a gradient has zero integrated component along $K_2$. $K_1$ is Killing for the spatial metric $s^2\gamma$ on each slice. The compact Einstein momentum constraint therefore requires the total projection to vanish. Indeed its geometric left hand side is the divergence of a symmetric tensor, whose pairing with any Killing field integrates to zero. The conformal volume, direction length and stress weights cancel in this angular integral.

For scale only, model the two currents as positive cold carriers of the same saved mass $\mu$. Their total optical energy is bounded by $\mu s_{\max}(\gamma_++\gamma_-)$ using the speed ceilings and unit integrated densities. The maximum spatial scale occurs at launch. The resulting **0.00247** is also an upper bound on their absolute $K_1$ momentum. A parent in this comparison still owes at least **2,842.06** of opposite angular momentum. This cold comparison is no bound on an arbitrary matter action or on a signed vacuum subtraction.

## A gravity test independent of this construction

Return separately to the [independent clock collar](binding_clock.md) with static unit spatial metric and lapse $F=N$. Denote expansion and shear of the normal congruence by $\theta,\sigma$ in unit-radius variables, and $n=(\partial_\tau-w)/F$. The normal Ricci component is $-n(\theta)-\theta^2/3-|\sigma|^2+\Delta F/F$. The Hamiltonian component is $3+\theta^2/3-|\sigma|^2/2$. Taking two thirds of their sum gives the mean null contraction in the previous normalization,

$$
 2+\tfrac23\Delta F/F-|\sigma|^2-\tfrac23 n(\theta).
$$

Any shift with zero spatial divergence throughout the collar has $\theta=0$ and only worsens the saved negative mean if it produces shear. A compressible flow would need $n(\theta)\le-812.70-3|\sigma|^2/2$ at the old collar midpoint to pass even this averaged condition. This is an instantaneous requirement on that particular clock profile. The transverse construction above uses the other spatial scale and does not repair its own earlier negative central energy. At its central minimum $s$ is stationary and $K_1s=0$. The additional extrinsic-curvature combination is proportional to $(K_1 f)^2-|\nabla f|^2\le0$.

A viable continuation needs a dynamical source of the rotating field and counter-momentum, with the measured normal stress recalculated for the same state. Maxwell compatibility alone does not establish their common origin.
