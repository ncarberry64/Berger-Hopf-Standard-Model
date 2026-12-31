# Can environmental pressure hold a moving loop of charge?

[Particle identity](BHSM_PARTICLE_IDENTITY.md) · [Calculation](../src/bhsm/systems/identity_pressure.py) · [Checks](../tests/test_systems_identity_pressure.py)

**Pressure that senses only the size can hold the volume while the loop narrows in one place and widens elsewhere.** Those changes lower the area of a regular tube. Even continual expansion and contraction cannot reverse the initial growth of these distortions under a spatially uniform load. The saved charge adds a second condition. In a fixed charge distribution, changing the central dividing surface in either direction loses enclosed charge. An identity-preserving distortion would have to move the charge with it.

This tests a candidate skin on the round optical reference chart. The seed can have a different geometry. The stored histories supply smooth bulk fields, with no independently identified material wall at this cut. The calculation below asks what a new wall would require if it obeyed the [regular BHSM interface law](../theory/bhsm_covariant_bubble_interface_mechanics.md). It leaves the response of the distorted parent to a distorted child open.

## Separate the stress passing through a cut from the force on a skin

Use $y=|z_1|^2=\cos^2 x$ on the unit sphere in two complex coordinates. The region $y\ge a$ is a solid torus around the first circle. Increasing $x$ points outward. Read the [existing matter and Maxwell stresses](sm_surface_flux.md) at both saved endpoints and their four disturbances. At $a=1/2$ the undisturbed cases give the following optical quantities.

| Turn | Maxwell radial stress | Matter radial stress | Sum | Jump | Frozen charge change per $\epsilon^2$ for a cosine |
|---|---:|---:|---:|---:|---:|
| 1174 | 0.00727904 | 0.90958508 | 0.91686412 | 0 | −1.72798322 |
| 1430 | 0.00113024 | −0.33037786 | −0.32924762 | 0 | −0.32477423 |

Each reconstructed radial stress $s(y)$ is a single smooth polynomial across the cut. Its interior and exterior limits coincide. For example, at $a=0.4$ on turn 1174 the contrast $s(a+h)-s(a-h)$ changes from −0.04551 to −0.004510 to −0.0004510 as $h$ decreases from $10^{-2}$ to $10^{-4}$ by decades. A finite difference across a layer of chosen width would depend on that width. The zero limiting jump follows by continuity on every cut. If the entire tensor is smooth, the same argument applies to the wall-frame projection $\gamma^2(T^{rr}-2vT^{tr}+v^2T^{tt})$ in a local orthonormal frame. The table evaluates the spatial component alone. A smooth field may transport energy and momentum through a moving region even with zero jump.

The observed reversal of the bulk stress therefore gives no direct pressure difference for a thin wall. The remaining parent stress, geometric response, finite layer forces and any separate inventory must be derived in their own right.

## Derive the moving normal force

Let $\eta$ be conformal time on a reference sphere of scale $L(\eta)>0$. Write

$$
 ds^2=L^2[-d\eta^2+dx^2+A^2d\phi^2+B^2d\psi^2],
 \quad A=\cos x,\quad B=\sin x,\quad C=AB,\quad
 F=\partial_x\log C=\cot x-\tan x.
$$

Take the positive constant tension $\sigma$ of a regular stratum. Denote the net available outward normal load per physical area by $P$, after separately accounting for any bulk response term in the interface law. Assume no tangential forcing. For a graph $x(\eta,\phi,\psi)$ the skin action density and pressure virtual work density are

$$
 -\sigma L^3 C
 \sqrt{1-x_\eta^2+x_\phi^2/A^2+x_\psi^2/B^2},
 \qquad L^4 P C\,\delta x .
$$

The second expression uses swept spacetime volume. The normal projection of the displacement cancels the induced measure factor. This avoids differentiating a fictitious energy $-P(V)V$ when $P$ changes with volume.

For a uniform moving tube take $v=x_\eta$, $\gamma=(1-v^2)^{-1/2}$ and $D=L^3$. A dot denotes $\partial_\eta$. Varying the action gives

$$
 \frac{d}{d\eta}(D C\gamma v)+D C F/\gamma
   =L^4 C P/\sigma,\qquad
 \frac{LP}{\sigma}=\gamma^3\dot v+\gamma F+3\frac{\dot L}{L}\gamma v .
$$

For constant $L$ the energy check is $d(4\pi^2\sigma L^2 C\gamma)=P\,dV$ along that motion, with $V=2\pi^2L^3\sin^2 x$. At rest on this fixed sphere the common cut $a=1/2$ has $F=0$. Equal pressures are compatible with that stationary cut. Stationarity alone says nothing about recovery.

## Test shape during motion

Perturb $x$ by a Fourier wave of amplitude $u(\eta)$ with angular indices $(m,n)$. In the linearized normal equation the terms proportional to $C_x\dot u$ cancel. The undifferentiated radial coefficient is

$$
 \frac{d}{d\eta}(D C_x\gamma v)+D C_{xx}/\gamma
 - L^4 C_xP/\sigma
 = D C\gamma F_x,\qquad
 F_x=-1/A^2-1/B^2 .
$$

This uses the moving balance itself. The variation of the load, including its change when sampled at the displaced surface, remains on the right. The full linear normal equation is

$$
 \frac{d}{d\eta}(M\dot u)+K_{mn}u
   =L^4 C\,\delta P_{mn}/\sigma,\qquad
 M=D C\gamma^3,\qquad
 K_{mn}=D C\gamma
 \left[\frac{m^2-1}{a}+\frac{n^2-1}{1-a}\right].
$$

Uniform pressure has no nonconstant Fourier coefficient, even when it depends on the volume history. The two waves $(1,0)$ and $(0,1)$ each have a sine and cosine, giving four real directions with $K<0$ throughout $0<a<1$. By comparison, $(1,\pm1)$ have zero stiffness from rotations of the reference sphere. These are distinct from the four growing directions.

There is a direct test for any smooth breathing history. Start a first harmonic at $u_0>0,\ \dot u_0=0$. With a spatially uniform pressure, $w=M\dot u$ obeys $\dot w=|K|u$. Thus $w$ becomes positive and $u$ increases strictly for as long as the regular timelike solution exists. On an interval with $M\le M_+$ and $|K|\ge k_->0$, iterating the two integral inequalities yields

$$
 u(\eta)\ \ge\ u_0\cosh\!\left(
 \sqrt{k_-/M_+}\,(\eta-\eta_0)\right).
$$

This proves linear instability on an indefinitely regular, uniformly bounded branch in conformal time with these bounds. For a finite interval it proves growth of this perturbation. The comparison requires that these shape modes are allowed. An exactly symmetric truncation omits them. A locally varying pressure, even in a material that is isotropic at each point, can have $\delta P_{mn}\ne0$.

## What would restore the loop?

For an instantaneous response acting independently on each mode, define $\delta P_{mn}=-\kappa_{mn}L u$. Even during motion one can ask which load would hold an angular distortion at constant amplitude. Setting $\dot u=0$ gives the equality thresholds

$$
 \frac{L^2}{\sigma}(\kappa_{00},\kappa_{10},\kappa_{01})
  =\gamma\left(\frac{1}{a(1-a)},\frac{1}{1-a},\frac{1}{a}\right).
$$

A response weaker than threshold at all times retains the growing solution for an initially stationary distortion. The table gives the values at rest with fixed $L$. Positive stiffness requires **exceeding** them. Delayed or coupled responses require the actual evolution equation.

| $a$ | Required static $PL/\sigma$ | Size $(0,0)$ | Shape $(1,0)$ | Shape $(0,1)$ | Interior $pL/\sigma$ threshold for size under the null-path law |
|---|---:|---:|---:|---:|---:|
| 0.4 | −0.40825 | 4.16667 | 1.66667 | 2.50000 | 1.91366 |
| 0.5 | 0 | 4 | 2 | 2 | 1.50000 |
| 0.6 | 0.40825 | 4.16667 | 2.50000 | 1.66667 | 1.27578 |

The last column uses the [distinct, redistributed population](sm_surface_response.md) at fixed inventory $I$, with $p=I/(3V^{4/3})$ inside and constant $p_0$ outside. Then $P=p-p_0$ and $\kappa_{00}=8p\cot x/(3L)$. A zero-mean shape wave leaves volume unchanged to first order, giving $\kappa_{10}=\kappa_{01}=0$ from this population. No tension, pressure or inventory has been fitted or identified with the saved charged fields.

## Check charge on an exactly volume-preserving deformation

Use graphs $y=a+\epsilon\cos(m\phi+n\psi)$ with $(m,n)\ne(0,0)$. The angular average fixes the volume exactly because the spatial measure is uniform in $y$. Expanding the actual graph area at rest gives

$$
 \frac{\Delta\mathcal A}{\mathcal A_0}=
 \frac{\epsilon^2}{16a(1-a)}
 \left[\frac{m^2-1}{a}+\frac{n^2-1}{1-a}\right]+O(\epsilon^4).
$$

At $a=1/2$ either first harmonic reduces the area by $\epsilon^2/2$ fractionally to leading order. Let $q(y)$ denote the saved signed occupation per unit $y$, in the positive added-occupation convention. Keeping the field frozen and averaging the integral from the displaced cut to $1$ gives

$$
 \Delta Q=-q'(a)\epsilon^2/4+O(\epsilon^4).
$$

All ten stored cases have $q(1/2)=0$ by reflection and $q'(1/2)>0$. Consequently the central cut is a strict local maximum of frozen enclosed charge even for a general small displacement $f(\phi,\psi)$ in $y$. Its leading change is $-q'(1/2)\langle f^2\rangle/2$. Adjusting the mean radius at second order cannot cancel that term. This is a local statement about the two saved times and their disturbances. Exact conservation with a frozen profile would constrain the allowed modes. A moving field can instead compensate by redistribution.

A decisive follow-up would perturb the charged state and parent together in these two angular sectors. It must account for the missing enclosed charge and calculate the resulting normal load, including its timing. Neither a smooth background stress measured on one side nor an imposed fixed charge determines that load.
