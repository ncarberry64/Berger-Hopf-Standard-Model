# How the parent shape pushes back on a disturbance

[Restoration](BHSM_RESTORATION.md) · [Weight disturbance](induction_winding.md) · [Moving zeros](induction_node.md) · [Calculation](../src/bhsm/systems/induction_shear.py) · [Tests](../tests/test_systems_induction_shear.py)

**The feedback through an uneven change of shape initially reduces a disturbance of the level weights.** Two thirds of this term comes from the induced vector potential. The effect is a fourth-order change in time. The earlier second-order response to the electric field also occurs on a fixed sphere. A separate test of the spatial zeros is essential before drawing a conclusion about the winding.

## Distinguish motion from feedback

Use the [opposite-side launch](parent_antipode.md) with $s=2p-1$ controlling the lower-level weight $p$. Keep zero initial transverse data, both spin partners, the common field, fixed physical mass and the same positive free rest spinors. Let $L=\sqrt p$, $U=\sqrt{1-p}$, $r=2LU$, $b=\alpha_1^\dagger\alpha_2$, $\omega=E_2-E_1$ and $v=4\lambda br/3$, with $\lambda=1/(32\pi^2)$. The initial scalar potential is $vt$ on the unit sphere, $t=-w_3$. Use the conformal time $\tau$ and dimensionless units of the [induction comparison](BHSM_INDUCTION.md).

Hold the charged launch at $s$ and compare three prescribed variations of the **same** shape component.

1. Suppress the trace-free invariant deformation. This identifies the effect of any such motion.
2. Replay the deformation that would be driven by the undisturbed state $s_d=0$.
3. Allow the disturbed source itself to drive the deformation, $s_d=s$.

The third response minus the second isolates feedback about the moving baseline. Only the third has the actual invariant stress on the right of the linearized shape equation. The other two are controls. Keep scalar corrections common in each subtraction. The calculation isolates one tensor channel at first order in $\gamma=\kappa R_0/V_0$ of the [four-dimensional Einstein comparison](axis_gravity.md). No physical value for this coupling is assumed.

## The angular stress selects the deformation

Take $n=e_3$ and $Q_n=nn^T-I/3$. Let the invariant spatial metric in the negative Killing frame change by $2h$ in fractional units with $h$ traceless. Use unit proper lapse and zero shift. An invariant traceless symmetric tensor is divergence free on the round sphere by the antisymmetry of the frame connection. This component has zero linear scalar-curvature change, and we set $h=h'=0$ at the turning slice. The [scalar part of the launch constraints](induction_phase.md) belongs to a different projection.

The first variation of the dimensionless spatial Dirac operator is $i\sigma_i h_{ij}e_j$ in the volume-normalized spin frame. The scalar spin-connection term has zero first variation by tracelessness. For axial $h$ the two exact spatial eigenvalues in units of the common inverse radius are $-1/C-C/(2A^2)$ and $-2/A-C/(2A^2)$, with fractional transverse and axial lengths $A,C$. These follow by acting on $I,T=i\sigma_3W$ with the scaled derivatives and the invariant spin connection. At round geometry the variations are zero and $-2h_{33}$, respectively.

The high-mode rest expectation of $X$ is $-x_2=-k_2/E_2$. Its signed energy has multiplicity $4U^2$, including the deficits. Differentiating the energy at fixed states thus gives the invariant trace-free pressure
$$
 RV\,P_{\rm inv}^{\rm TF}=-a(s)Q_n,\qquad a(s)=4x_2(1-s).
$$
Equivalently trace the [local doublet stress](induction_phase.md) and remove its mean pressure. The electric dyad has isotropic frame average because $\langle(e_i t)(e_j t)\rangle=\delta_{ij}/4$. A scalar Hessian also has zero pairing with an invariant transverse traceless tensor by parts.

The [difference of the two spatial Einstein equations](axis_gravity.md#evolve-the-geometry-and-test-the-constraint-separately) gives the curvature term $8h$ at unit radius. For the initial response only the source survives since both initial tensor data vanish. With no additional invariant stress increment,
$$
 h=\gamma h_2\tau^2+O(\gamma\tau^3),\qquad
 h_2=-a(s_d)Q_n/2,\qquad d=-2(h_2)_{33}=2a(s_d)/3 .
$$
The shape contribution to the conformal energy change is $-\gamma a(s)a(s_d)\tau^2/3$ by pressure work. For the actual source the tensor kinetic term $\operatorname{tr}(h'^2)/(2\gamma)$ receives $+\gamma a(s)^2\tau^2/3$ in the same normalization. This checks the early exchange. It leaves the scalar and depth work separate.

## Follow the common field

Use the round Coulomb gauge for the perturbation. The electric displacement in the perturbed coordinates contains the inverse metric $I-2h$ acting on $-A'-\nabla\Phi$. Its change is zero through order two by the conformal Maxwell evolution with the same initial data. In particular the current has no initial spatial value and its first derivative is the same in both histories. Since $\nabla_i\nabla_j t=-t g_{ij}$, $h_2\nabla t$ is transverse. Thus the change in scalar potential vanishes through second order and the vector potential gains
$$
 \Delta A=\gamma\,\frac{2v}{3} h_2\nabla t\,\tau^3+O(\gamma\tau^4).
$$
These and the following expansions display only the linear term in $\gamma$. The scalar potential also has a common evolution. It cancels in the subtraction through the orders used here.

## Read out the two weights without closing the spatial equations

The leading Hamiltonian correction on the high doublet is $\gamma d X\tau^2$ and on the low one it vanishes. The corresponding high-state change is $-i\gamma d X U\alpha_2\tau^3/3$. Projecting the current between the two spatial levels gives
$$
 \langle t T\rangle=I/4,\quad
 \langle\sigma\cdot(h_2\nabla t)T\rangle=i d I/4,\quad
 \alpha_1^\dagger X\alpha_2=-\omega b .
$$
The second identity follows by averaging the four linear coordinates in $T$. The third follows by subtracting the two rest Hamiltonians.

Use $s_{\rm obs}=(P_1-P_2)/(P_1+P_2)$ from the [weight test](induction_winding.md). The shape derivative of the free Dirac operator preserves these two doublets separately and is Hermitian. It gives no direct probability flux to their complement. At order three the flux change in $P_1'$ comes from the high-state change in the original potential $vt$ and from the new interaction $-X\sigma\cdot\Delta A$. The latter has low-to-high block $-i\gamma vd X\tau^3/6$. The changes in $P_1',P_2'$ are opposite at this order. Integrating yields
$$
 \Delta s_{\rm obs}=\gamma rvd\omega b\left(\frac1{24}+\frac1{12}\right)\tau^4+O(\gamma\tau^5).
$$
The two fractions are the state and vector-potential terms respectively. The independent check differentiates the spatial polynomials before projection, allowing the scalar field to populate other modes. The charge moment $\langle t\rho\rangle$ also changes by $\gamma r d b(1+3\omega^2)\tau^4/12$ at leading order. This follows by varying $i[H,t]$ and its state as in the earlier induction test. The scalar and vector potentials commute with multiplication by $t$.

Subtracting the undisturbed replay from the live response at **the same disturbed launch** now gives
$$
 \boxed{\displaystyle s_{\rm live}-s_{\rm replay}
 =-\gamma\,\frac{4\lambda b^2 x_2\omega}{9}\,s(1-s^2)\tau^4+O(\gamma\tau^5).}
$$
At the saved scale the positive factor is about $0.00140724$. For either sign of $s$ the leading feedback opposes the disturbance. Replacing the shape by a common imposed history removes this term. The weight is a fixed-frame, gauge-fixed diagnostic. The [moving zero calculation](induction_node.md) tests rank independently. Neither the expansion nor the work exchange implies damping, long-time stability, or a selected electron.
