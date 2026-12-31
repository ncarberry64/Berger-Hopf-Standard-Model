# How much of the polar force can charge redistribution carry?

[Depth response](BHSM_DEPTH_RESPONSE.md) · [Calculations](../src/bhsm/systems/depth_force.py) · [Independent checks](../tests/test_systems_depth_force.py)

**The independent state moves charge and changes pressure. Its normalization alone supplies no restoring force on the material.** In the local charged comparison, even removing all of the initial radial electric field could cancel only about eight billionths of the extra polar load from the tangential electric impulse. The two tested displacements of the charge increase the load. These are statements about the parent equations at launch. The intrinsic twist is held fixed throughout this test.

## Vary the moving state before counting a force

Use the [independent normal state](redistribution_normal.md), $G=\Lambda u/\|\Lambda u\|_2$, with $\Lambda=1-F^2$. The [earlier tied variation](return_material.md) transported a prescribed probability $(15/8)\Lambda^2 F_x$. That prescription removes independent variations of the profile. Here $G$ can change in both amplitude and phase.

Suppose the only material dependence of the matter action is through $G$ and its derivatives. At fixed bare input $u$ write
$$
 h=\delta\log\Lambda=-2F\delta F/\Lambda,\qquad
 \delta G=(h-\langle h\rangle_G)G,\qquad
 \langle h\rangle_G=\int h|G|^2 .
$$
For several orthonormal columns this becomes $\delta G=hG-G(G^\dagger hG)$, with the products in parentheses integrated over the state space. This chooses zero internal rotation. Differentiating $\delta G$ in space **and time** also differentiates $h$ and the normalization.

In the action integrate those derivatives by parts. For variations compact in time with no spatial boundary term, the induced variation is
$$
 2\operatorname{Re}\int dt\,\langle\delta G,\mathcal E_G\rangle,\qquad
 \mathcal E_G=L_{\bar G}-\partial_t L_{\partial_t\bar G}
                         -\partial_x L_{\partial_x\bar G}.
$$
Here $L$ includes the gauge interaction and any eliminated constraints. At an independent stationary point the residual is normal to the admissible variations, so this term vanishes. The conclusion also holds for a solution of the **time dependent** state equations. For instance the first order action has residual $i\partial_tG-H_G$ up to a normalization multiplier. Differentiating the energy alone would miss the velocity contribution.

Equivalently the bare change $u\mapsto u\Lambda(F)/\Lambda(F+\delta F)$ holds the physical state fixed pointwise. It is admissible when this multiplier preserves the domain. On the identity profile a smooth compact interior variation of the normalized material density gives $\delta F=O(\rho^3)$ at either tip, $\rho$ being distance to that tip, and the ratio extends regularly. The argument requires independent variations in the full domain or an independent finite basis for $G$. It need not hold in a restricted basis for $u$. It also leaves explicit material couplings, moving domain conditions and the direct metric pressure to be varied separately. No stationary solution of the insufficient squared normal cost in [the earlier endpoint test](redistribution_normal.md) is assumed. In particular the local spinors are independent physical half-densities. An angular channel with leading power $\rho^{7/2}$ would leave a bare input of order $\rho^{1/2}$ after division by the cubic carrier, outside the zero-trace $H^1$ domain. The [coupled comparison](depth_local.md) uses $|\lambda|=9/2,11/2$, so both free radial bases clear that threshold.

## The remaining pressure

Fold the reflected caps for symmetric material variations. Use $0\le x\le b=\pi/2$, $c=\cos x$, $F=(2x+\sin 2x)/\pi$, $\tau=F_x$, $p=\Lambda c$. Both caps are included, averaging their densities if they differ. For the [common connection](return_radial.md) in energy $rE$ and time $t/r$, let $U$ be the canonical position profile, $V=\dot U$, $\zeta=R/r$. Define energies per depth
$$
 T=p|V|^2/2,\quad N=p|U_x|^2/(2\zeta^2),\quad
 B=2p|U|^2/(\zeta^2c^2).
$$
In parent units $RE,t/R$ the corresponding canonical field has $\zeta$ replaced by one in these expressions. In radial gauge the additional electrostatic term at fixed signed charge is $T_r=\mathcal D^2/(2C\Lambda c^3)$ in those units. Here $C$ is the gauge normalization and $\mathcal D$ the integrated Gauss displacement, fixed by the charge and the pole condition. Opposite signs can give zero total charge with nonzero $T_r$ inside.

The direct Maxwell radial pressure is $T+N-B-T_r$. Vary $F$ holding the tangential **momentum** $pV$, the position and the Gauss displacement fixed. The electric energies vary inversely with $\Lambda$. The magnetic terms vary proportionally. The material derivative and the coefficient controlling its behavior near the pole are
$$
 H_F=\frac{2F}{\Lambda}(T+T_r-N-B),\qquad
 D=-\int_0^b F H_F\,dx=J_B-J_T-J_r,\quad
 (J_B,J_T,J_r)=2\int_0^b\frac{F^2}{\Lambda}(N+B,T,T_r)\,dx .
$$
All three moments are nonnegative. In the [local calculation](../src/bhsm/systems/depth_local.py), the quadrature includes $c$ in the measure, so the radial integrand uses $\mathcal D^2/(C\Lambda^2 c^4)$ times $F^2$. The signed Gauss displacement is computed before squaring.

For integrable increments, the [normalized adjoint](material_reaction.md) contributes
$$
 \Delta S(x)=\tau(x)\left[\Delta D+\int_x^b\Delta H_F(z)\,dz\right],
 \qquad \Delta p_{\rm label}=-\Delta S,\qquad
 \Delta h_f=4\tan x\,\Delta S .
$$
Thus $\int\Delta S=0$. With $\rho=b-x$ the label pressure changes by $-4\Delta D\,\rho^2/\pi+o(\rho^2)$ and the material energy gradient by $16\Delta D\,\rho/\pi+o(\rho)$. When only a difference is integrable, form it before taking the moment. The direct join gradient at rest is $O(\rho^5)$ and its inertia $O(\rho^6)$ in the [retained material equation](return_material.md). A nonzero linear term cannot be carried by bounded acceleration. The acceleration required by that term alone would have divergent kinetic norm. A successful joint solution needs another compensating variation if this increment is present.

## What the launches require

At unchanged charge a reciprocal change $(U,V)\mapsto(kU,V/k)$ gives
$$
 \Delta D=(k^2-1)J_B+(1-k^{-2})J_T .
$$
For finite moments and nonzero fields this has the sign of $k-1$ for $k>0$, regardless of how the direction changes with depth. For opposite electric disturbances $V\mapsto V\pm d$ with fixed $U$,
$$
 \tfrac12(\Delta D_++\Delta D_-)=-\int F^2 c|d|^2 dx .
$$
The individual changes differ by the interference term $\mp2\int F^2 c\,V\cdot d\,dx$. In both preparations it vanishes since the velocity is perpendicular to the plane of the kick. Restoring the [saved contact](return_contact.md) at launch only, its projected $\cos^{32}x$ pulse at $rE_*=0.00039589208$ gives $\Delta D=-1.87940637\,10^{-5}$, hence $\Delta h_f/\rho\to-9.57173804\,10^{-5}$. This applies the independent variation to the prepared field. The earlier contact history has fixed material and a projected source.

The separate $j=2$ local calculation uses $RE_*=\zeta\,rE_*$, 12 radial levels, 24 waves and 121 quadrature nodes. Both signs use the same energy.

| Preparation | Changed moment | $\Delta D$ in parent units |
|---|---|---:|
| Tangential velocity, either sign | $J_T$ increases | $-1.99428125\,10^{-5}$ |
| Positive normal displacement | $J_r$ increases | $-2.75123299\,10^{-7}$ |
| Negative normal displacement | $J_r$ increases | $-2.74263175\,10^{-7}$ |

Even if the initial charge could be changed freely at fixed kicked tangential fields, $J_r^{\rm new}\ge0$ implies $\Delta D\le-\Delta J_T+J_r^{\rm old}$. The initial $J_r=1.6828713\,10^{-13}$ permits at most $8.44\,10^{-9}$ of the required correction. The actual velocity preparation leaves $J_r$ unchanged at launch. Redistribution later can change all three moments through the field equations. These numerical values characterize the finite preparations. The inequalities apply to any fields having the stated finite moments.

## Can a magnetic change compensate?

There is a constructive check on what the launch obstruction means. In a **separate** planar [rotating comparison](return_radial.md) keep the even projected current and allow an odd free Maxwell component on the two caps. Put this component on the axis perpendicular to the plane, with data on the positive cap
$$
 b_0=\sin^4\!\left[\tfrac{16}3(x-\tfrac\pi{16})\right],\quad
 v_0=-\zeta^{-1}\sqrt{b_{0x}^2+4b_0^2/c^2}
 \quad(\pi/16<x<\pi/4).
$$
Extend by zero and reflect oddly. The data are $C^3,C^2$ respectively. Multiply both by $a$ with $a^2=rE_*/\int p v_0^2\,dx$. This test uses the same energy and no new response parameter. Orthogonality removes energy interference. Odd parity cancels the integrated cross terms in the angular generator and leaves the even projected reading unchanged. The axial wave stays in the chosen angular curl sector.

Pointwise $\Delta T=\Delta N+\Delta B$, so $\Delta H_F=0$ everywhere initially. Yet at $x=\pi/8$ the extra direct pressure $a^2 p b_{0x}^2/\zeta^2$ is 0.002049527 and the outward power $-a^2 p v_0 b_{0x}/\zeta^2$ is 0.001960839. Energy transport can coexist with zero initial material variation.

With fixed material at rest, the odd acceleration is $A=[b_{0xx}+(p_x/p)b_{0x}-4b_0/c^2]/\zeta^2$. Thus
$$
 \partial_{t/r}\Delta D
 =2a^2\int F^2c\left[
 (b_{0x}v_{0x}+4b_0v_0/c^2)/\zeta^2-v_0 A\right]dx
 \simeq -0.000655939 .
$$
Independent quadratures with and without integration by parts give the same sign and magnitude. This wave loses the cancellation immediately. A lasting balance needs the changing magnetic, electric and material terms to agree throughout the motion. This comparison tests one possible preparation with an even projected source. It supplies neither the full local current nor a dynamical solution for the parent geometry.
