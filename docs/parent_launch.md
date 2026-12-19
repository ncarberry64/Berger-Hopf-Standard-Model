# How fast does a parent connection respond at formation?

**An initially empty pair of caps responds one time power earlier than an initially empty local Maxwell mode** if the intrinsic current loads their shared trace. The wave penetrates a layer whose thickness grows with elapsed time. Its boundary value can start linearly while a local spatial coordinate with finite inertia starts quadratically. A constant normalization cannot change these powers. A pre-existing field in the surrounding caps can change the initial data comparison.

[Exact checks](../src/bhsm/systems/parent_launch.py) · [Tests](../tests/test_systems_parent_launch.py) · [Current and finite spatial launch](round_stress.md)

## Which field is varied?

Use proper time on the frozen [reciprocal caps](../theory/ae3_c2_two_sided_calderon_reflection_no_go.md) at $R=R_4$. In each cap $x=R(\pi/2-\rho)$ increases from the interface into the cap, $0\le x\le\pi R/2$. Pull both traces into the same frame. The [parent quadratic term](../theory/ae3_c2_lorentzian_gauge_ghost_hessian.md) uses $\mathrm{Tr}_{16}$ and $K_{F5}/K_{G5}=R_F^2/2$. For a unit-sphere invariant one-form of pointwise norm one, the positive-energy coexact quadratic Lagrangian per cap is

$$
\frac12\int dx\,p(x)\left[u_t^T Z u_t-u_x^T Z u_x-
\frac{4}{R^2\sin^2\rho}u^T Z u\right],\quad
Z=2\pi^2 K_{F5} R\,\mathrm{diag}(2,10/3).
$$

Here $p=W\sin\rho$, $W=1-4\sigma^2$ in the [frozen diagnostic](../theory/ae3_c2_photon_symbol_audit.md), $\sigma=-1/2+\rho/\pi-\sin(2\rho)/(2\pi)$. The angular norm integral gives $2\pi^2$, the volume and inverse metric leave $R\sin\rho$, and the two generators traced over one 16 give one third of the 48-state trace. Any common frozen weight already factored out of the diagnostic belongs in the overall scale. This calculation assumes those two generators have the common parent incidence. No kinetic constant is measured or selected.

The **conditional shared variation** identifies the hatted neutral connections in the [intrinsic lepton and Higgs derivatives](../theory/ae31_c2_intrinsic_m4_lepton_action.md) with the common pullback $a=u_L(t,0)=u_R(t,0)=(w,b)$. Vary this value freely once, keeping the two ordinary bulk variations and the single intrinsic variation. Allow separate one-sided normal derivatives. This requires a sourced transmission domain. It introduces no second matter copy or independent surface kinetic term. The [outer domain audit](../theory/ae31_c2_outer_calderon_action_no_go.md) does not supply a physical realization of this choice.

With $S$ the paired spin-up polarization sum, $F=(J_3,J_Y)/R=(-S,-3S)/(2R)$ and $H$ the integrated [neutral Higgs curvature](../theory/ae31_c2_neutral_connection_hessian.md) in angular coordinates, the intrinsic spatial energy contains $-F^Ta+a^THa/2$. Thus the required variation is

$$
-Z(u_{L,x}+u_{R,x})=f,\qquad f=F-Ha.
$$

The signs follow from the two inward coordinates. On a smooth unsourced join the left side vanishes. If the shared variation is required at $a=0$, the residual is $-F$ even for nonzero smooth incident fields. Keeping just the unsourced parent equation gives zero residual for smooth transmission and supplies no forcing by that intrinsic state. This distinguishes a missing incidence from an improperly normalized one.

## Causal test near the interface

Let $r_i=u_{i,t}+u_{i,x}$ at the interface. These are the incident characteristics including any propagation tails. The exact boundary relation is

$$
2Z\dot a=f+Z(r_L+r_R).
$$

For the empty retarded comparison take zero initial data on the open caps. A load turning on with a jump is a finite-energy wave with a corner at formation. It cannot be a smooth solution there. Use the incoming characteristic of $v=\sqrt p\,u$. Since $p(0)=1$ and $p_x(0)=0$, this change preserves both boundary derivatives. The radial equation becomes

$$
v_{tt}-v_{xx}+Qv=0,\quad
Q=\frac{4}{R^2\sin^2\rho}+\frac{(\sqrt p)_{xx}}{\sqrt p},\quad
Q(0)=\frac{7/2-16/\pi^2}{R^2}.
$$

For sufficiently small $t$ the characteristic is confined to a regular collar. Integrating $(\partial_t-\partial_x)(v_t+v_x)=-Qv$ gives $r_i(t)=-\int_{t/2}^t Q(t-s)v_i(s,t-s)\,ds$. Earlier points are ahead of the front. The characteristic integral is bounded by a constant times $t\sup|v|$. Integrating along the opposite characteristic from the wall bounds $\sup|v|$ by $\sup|a|+O(t^2)\sup|v|$ on the short causal triangle. Thus if $F=F_n t^n+O(t^{n+1})$ and $H$ stays bounded, the integrated boundary equation gives $\sup|v|=O(t^{n+1})$ by absorption. The returning term is $O(t^{n+2})$.

For $F_n\ne0$, $a(0)=0$, and a local comparison starting at rest with positive finite inertia $M$, this yields

$$
a_{\rm caps}=\frac{Z^{-1}F_n}{2(n+1)}t^{n+1}+O(t^{n+2}),\qquad
a_{\rm local}=\frac{M^{-1}F_n}{(n+1)(n+2)}t^{n+2}+O(t^{n+3}).
$$

The local equation here is $M\ddot a=F$ to leading order. Finite invertible rescalings leave the difference in powers intact. For **constant net** $f$ and $b_1=(2Z)^{-1}f$, the front has $v=b_1(t-x)_++O(t^3)$. The integral gives $r_i=-Q(0)b_1 t^2/4+O(t^3)$ and a propagation contribution $-Q(0)b_1 t^3/12$ to the trace. The tests recover it directly from the untransformed radial equation. Evolving currents and the Higgs variation add their own terms.

For a nonzero initial $F$, both caps together have electric and radial gradient energies each equal to $t b_1^TZ b_1+O(t^2)$. Their sum cancels the leading interaction energy $-t F^T b_1$. If the volume-preserving shape weights of the [directional stress test](round_stress.md) extend smoothly into the collar, these two field stresses cancel at leading order and the interaction leaves integrated axial minus transverse stress $-t F^T b_1+O(t^2)$. This is a conditional shape derivative. The parent gravitational response and other metric variations remain open.

## Can the surrounding state remove the discrepancy?

For $a=\dot a=0$ at formation, compatible one-sided data require
$u_{L,x}+u_{R,x}=-Z^{-1}f$ and $u_{L,tx}+u_{R,tx}=-Z^{-1}\dot f$. Choose equal second normal derivatives $u_{i,xx}=k$. The frozen equation gives $\ddot a=k$ since $p_x=0$ and $a=0$. Smooth polynomials on each half with a cutoff away from the wall realize these initial derivatives with finite energy and regular poles. In particular $k=M^{-1}F$ can match the local comparison through second order. This demonstrates freedom of the initial derivatives alone. It requires a jump in the global normal derivative for $f\ne0$. If the load jumps across a pre-existing history with continuous incident characteristics, $2Z[\dot a]=[f]$ instead. Smooth incident data through the jump cannot hide that change.

The unit control sets $R=S=1$ and suppresses the common impedance factor. It gives $b_1=(-1/8,-9/40)$ and field work rate $2/5$. These are exact arithmetic controls. Neither an empty launch nor compensating incident data are selected by this test. The calculation supplies no full evolution, physical photon, unique initial state or calibrated scale.
