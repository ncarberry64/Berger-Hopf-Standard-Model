# Response of a material layer on the optical meridian

[Formation study](BHSM_FLOW_PREPARATION.md) · [Previous two-plane equations](opposing_motion.md) · [Calculation](../src/bhsm/systems/preparation_skin.py) · [Tests](../tests/test_systems_preparation_skin.py)

**A moving layer can follow the mean angular flow at each latitude. It cannot follow two different normal speeds at the same point.** This distinction gives a lower bound on mixing for any choice of layer velocity at fixed incidence.

## What carries the load?

The [moving interface](BHSM_AETHER_MOVING_INTERFACE_TRANSFER_V15_12.md) has zero independent inertia if it merely repartitions a smooth solution. The [material variation](BHSM_AETHER_MATERIAL_SKIN_VARIATION_V15_15.md) gives a different possibility. In the thin-profile limit an actual integrated excess stress can supply a curvature traction. Its magnitude must come from the full material profile. No angle or coupling from the [separately normalized folded parent](circulation_material.md) is used here.

Test the leading curvature term with uniform positive excess tension $\tau$ and equal rest energy density, as a conditional optical comparison. This is the area variation giving that constant curvature coefficient. Keep the single meridian and the optical coordinates of the [angular face](boundary_drag.md). For the graph $\phi=\Phi(t,y)$ and angular shift $W_\phi(y,t)$, the normalized area in spacetime is
$$
 \frac{dt\,dy}{2\pi\sqrt y}
 \sqrt{1+4y^2(1-y)(\partial_y\Phi)^2-y(\partial_t\Phi-W_\phi)^2}.
$$
The determinant follows by substituting the graph into $y(d\phi-W_\phi dt)^2$ on the unit reference. The tangential shift in the other direction cancels by reparameterization. The analysis assumes no additional edge torque. A complete material solution must account for the cut ending at the axis.

Use $Z=6/\gamma$ as in the [closed loop](recirc_loop.md), $X=\sqrt Z\,\Phi$ and $K^Tw_1=\sqrt Z W_\phi$ with $K_j=\sqrt{2(j+1)}P_j^{(0,1)}(2y-1)$. At quadratic order the varying part of minus tension times area is
$$
 L_{\rm layer}=\tfrac12\int_0^1\mu(y)
  \left[(\dot X-K^Tw_1)^2-4y(1-y)(\partial_y X)^2\right]dy,\qquad
 \mu(y)=\frac{\tau\sqrt y}{2\pi Z}=\frac32 I\sqrt y,\qquad I=\frac{\tau}{3\pi Z}.
$$
The same coefficient sets the inertia, stiffness and momentum in the angular constraint. The physical canonical momentum per latitude is $\sqrt Z\mu(\dot X-K^Tw_1)$ in these scaled variables. Only its angular perturbation enters here. The static energy and background deformation require a separate inventory.

**Inventory test.** The omitted rest energy is $\tau/\pi=3ZI$. The entire original isotropic reference has energy $Z/4$. At the earlier illustrative equal inertia $I=1/6$, this layer alone would cost twice the reference population. If that population alone had to pay for the layer, even replacing all of it would give at most $I=1/12$. A similar comparison at smaller inertia does not authorize using the same energy twice. The physical source of the rest stress and its compatibility with the reference geometry are open. Neither the total of the isotropic population nor this excess-layer estimate is a bound on the energy of the complete BHSM parent.

## Local motion and recoil

Use the free-end shapes
$$
 e_l=\sqrt{(4l+3)/3}\,P_l^{(0,1/2)}(2y-1),\qquad
 -\mu^{-1}\partial_y[4y(1-y)\mu\partial_y e_l]=\Lambda_l^2 e_l,\qquad
 \Lambda_l^2=4l(l+3/2).
$$
The Jacobi equation gives this identity. Regular solutions have vanishing endpoint flux. The $e_l$ are orthonormal in $\mu\,dy/I$ and $e_0=1$. Define $C_{lj}=\int e_l K_j\mu\,dy/I$, $X=e^T x$ and $\dot X-K^Tw_1=e^Tv$. For the retained degrees $l=0,\ldots,J$ and $j=1,\ldots,J$, $K^T=e^TC$ exactly.

At the cut let $F$ be the row of ray basis functions in the [previous history calculation](recirc_loop.md#reversal-sign-protection-and-numerical-checks), $Q=\int F^TFd\nu$, and $FU=u e^T$ with $u=p_\phi/E$. The code obtains $U$ by changing from the polynomial basis $1,K_1,\ldots,K_J$ to $e_l$. The contact weight is $d\nu=dr\,d(s^2)\,d\alpha/(2\pi)$ for $r=\sqrt y$ and folded normal direction cosine $s=|u|/r$. Since the conditional mean of $u^2$ is $y/2$,
$$
 U^TQU=\int_0^1 \tfrac12 r^2 e e^T dr=\mathbf1/6 .
$$
For incoming intensity coefficient $a$, the physical mismatch in the [linear cut rule](recirc_loop.md#follow-one-return) is $F a+uK^Tw_1-u\dot X=F(a-Uv)$. The shift cancels only because $v$ is the relative rate. The layer tilt changes the normal by first order in the perturbation. It reflects the isotropic base into itself and changes the first-order anisotropy only at higher order. Thus the stiffness feels tilt while the linear angular impulse uses the reference cut.

Write $T=2\pi$ and $g=a-Uv$. With fraction $\epsilon$ reflected, $a_+=a-2\epsilon g$. The layer momentum enters the shift with the same sign as the incoming angular momentum. For the paired source $B$ of the [charged model](opposing_motion.md),
$$
 w_1=A(\langle k h_1\rangle+B+I C^T v),\quad
 \dot x=v+Cw_1,\qquad
 \dot v=-\Lambda^2 x+\frac{2\epsilon}{IT}U^TQ g .
$$
The last term is the [local torque](boundary_drag.md#what-the-moving-support-must-do) projected onto the material modes. The uniform component conserves $\langle uh_1\rangle+I v_0$ when combined with the rays. The elastic angular momentum flux in scaled units is $-4y(1-y)\mu\partial_y X$. Its derivative delivers the local internal torque. The constant angle $x_0$ costs no elastic energy.

Add $I(v^Tv+x^T\Lambda^2 x)/2$ to the charged and ray balance in place of the old support kinetic term. The derivative of the constrained angular energy adds $I w_1^TC^T\dot v$. Together the terms on the layer give $2\epsilon\dot x^TU^TQg/T$. The cut contribution from the rays adds the change in the squared norm of $Fa+uK^T w_1$ divided by $2T$. Summing gives exactly $-2\epsilon(1-\epsilon)g^TQg/T$. The change describes organized variation in the angular model. It makes no prediction of physical heat production.

## What velocity could remove?

At each latitude let $h=Fa$ and average over directions with the cut measure. Among all single-valued relative rates $v_{\rm loc}(y)$ the minimum squared mismatch is
$$
 \mathcal F(a)=\int_0^1\left[\mathbb E(h^2\mid r)
     -\frac{\mathbb E(uh\mid r)^2}{\mathbb E(u^2\mid r)}\right]dr .
$$
The minimizing rate is $\mathbb E(uh\mid r)/\mathbb E(u^2\mid r)$ almost everywhere. The subtracted square is the projection onto $\sqrt2 s$ in folded directions. The code computes this Gram matrix using 36 nodes in $r$, 20 in $s^2$ and 24 azimuths. Within the finite layer span the minimizing vector is $v_{\rm opt}=6U^TQa$. Thus
$$
 g^TQg=\min_{\tilde v}\|a-U\tilde v\|_Q^2+\|v-v_{\rm opt}\|^2/6\ \ge\ \mathcal F(a).
$$
For the angular harmonics through degree $J$ the optimal pointwise rate is already a polynomial of degree at most $J$ in $y$. Averaging the propagated polynomial over the two radial signs removes odd powers of the radial sine term. The separately inherited sky can have higher degree. Its full conditional mean is included in the unrestricted calculation.

At the rigid launch the unadjusted value is 0.02638572 and the unrestricted floor is zero. For the inherited sky the corresponding numbers are 0.14884761 and 0.06985114. At least 46.93% of the unadjusted squared mismatch then remains even for the best instantaneous material motion. This is a bound at the specified incidence. Changing an earlier motion changes later incidence.

## Reference equilibrium

For a fixed source $B$ and scaled total first angular inventory $L$, define $s_*$ as the uniform coordinate speed in scaled units. At steady circulation $\ell_1=us_*$, $v=e_0s_*-Cw_1$ where $e_0$ now denotes the first coordinate vector, and the nonuniform displacements vanish. The two linear equations are
$$
 \begin{pmatrix}
 A^{-1}+\mathbf1/3+I C^TC&-I C^T e_0\\
 -I e_0^T C&I+1/6
 \end{pmatrix}
 \binom{w_1}{s_*}=\binom{B}{L}.
$$
The quadratic form is positive since the layer part is $I\|Cw_1-e_0s_*\|^2$ and both remaining diagonal contributions are positive. This is also the minimum over rays and layer at fixed charged source and inventory. With degree nine, $I=1/6$, $L=-5/\sqrt Z$ and the original held moment, the rays carry $-2.65920$ and the layer $-2.34080$ in the original angular normalization. This is a comparison for checking the reaction operator. A moving charged source must be solved together with the changed angular constraint.
