# Charged flux on a changing cap

[Nonround study](BHSM_NONROUND.md) · [Round energy](passage_energy.md) · [Round modes](passage_modes.md) · [Calculation](../src/bhsm/systems/nonround_field.py) · [Tests](../tests/test_systems_nonround_field.py)

**The field exerts a distributed force through the cap and a separate load at the electric contact.** The radial momentum couples to shift, the local energy couples to lapse and the intrinsic trace carries a kinetic term of its own. All three contributions come from the same flux and its canonical momentum. There is no instantaneous choice of a positive-frequency branch during motion.

## Use the quotient geometry at each interior point

The [nonround lift](BHSM_AETHER_POST_CUT_NONROUND_LORENTZIAN_CAP_V15_48.md) has radial length $C$ and two angular radii $A,B$. Completing the square in the [diagonal quotient](BHSM_AETHER_DIAGONAL_SP1_M4_ATTACHMENT_V15_50.md) gives the local fiber and orbit radii
$$
 L=\sqrt{A^2+B^2},\qquad r=AB/L .
$$
This reproduces the [retained N12 boundary](../theory/n12_gate7_affine_basis_mean_value.md#same-family-justification-for-the-retained-endpoint-implementation) at $b=\pi/4$. Write $R_b=r(b)$. In the [lapse and shift convention](BHSM_AETHER_POST_CUT_DIRAC_CONSTRAINT_REDUCTION_V15_49.md), use
$$
 ds^2=N^2dt^2-C^2(d\chi+\beta\,dt)^2-r^2d\Omega_3^2,
 \qquad 0<\chi\le b .
$$
A prime denotes $\partial_\chi$, a dot denotes $\partial_t$. The retained shift $\beta=\beta^\chi$ vanishes at both ends. The wall can expand with the metric while remaining at the same material coordinate. Its proper lapse is $N_b$ and the rate of its conformal clock is $\lambda=N_b/R_b$. A wall crossing the material coordinates at $\chi=b(t)$ would have lapse $\sqrt{N_b^2-C_b^2(\dot b+\beta_b)^2}$ and trace $u_b+\dot b\,a_b$. Such a history would also need the moving-domain terms or a change of chart.

For the real charged generator with trace norm squared two and two reflected, identical faces sharing a trace, the coefficient used by the solver is
$$
 k(\chi)=4K_{F5}W,\qquad K_{F5}=\pi^2\kappa_1 L^5.
$$
This follows from the [fiber integral](BHSM_AETHER_EINSTEIN_CARTAN_JOINT_PUSHFORWARD_V15_75.md). The factor four includes both faces and the generator trace. No extra angular volume multiplies a unit-norm harmonic. The intrinsic term occurs once.

The **choice of weight matters**. The [saved frozen response](transition_kernel.md#compute-the-longitudinal-boundary-response) uses $W=\Lambda=1-4\sigma^2$ with
$$
 \sigma=-1/2+(2\chi-\tfrac12\sin4\chi)/\pi .
$$
The [AE3 action weight](../theory/ae3_c2_lorentzian_gauge_ghost_hessian.md) is $W=\Lambda(1+X_\eta^3)$. With the [retained N12 map](../src/bhsm/interface/aether_jax_full_local_action.py) $f=\chi$,
$$
 X_\eta=C^{-2}+3\cos^2\chi/A^2+3\sin^2\chi/B^2-(\beta/N)^2 .
$$
On the unshifted round lift $X_\eta=7/L^2$. Its uniform factor multiplies the effective field strength there. Away from roundness the factor can vary through the cap, so that a change of lapse or shift also changes $k$. The assembly accepts the complete local coefficient for either comparison. Neither inserts a fresh normalization. With $W=\Lambda$ the frozen round comparison recovers the previous calculation directly.

## Eliminate the constrained potentials

Use a unit degree-one scalar harmonic with gradient norm $\sqrt3$. In the same bulk variables $u,a$ as the [round action](passage_energy.md#a-single-radial-field-and-its-wall-condition), the electric combination uses $u-\beta a$. The Lagrangian for a single real charged direction is
$$
 \begin{aligned}
 \mathcal L_B&=\frac12\int_0^b k\left[
 \frac{r^3}{NC}(u'-\dot a)^2+
 3r\left(\frac C N (u-\beta a)^2-\frac N C a^2\right)\right]d\chi,\\
 \mathcal L_S&=\lambda\left[\frac m2(\Phi^2-X^2)-j_0\Phi-j_X X\right],
 \quad m=(vR_b)^2/4,\qquad u_b=\lambda\Phi+\dot X/\sqrt3 .
 \end{aligned}
$$
Here $j_0,j_X,\Phi,X$ are in the **wall conformal frame**, just as for [the moving round cap](passage_energy.md). In particular the elapsed coordinate time supplies $\lambda$ once. Add the two real charged directions separately. Complex-step differentiation of the real equations uses analytic bilinear products. For physical complex amplitudes use the corresponding real and imaginary contributions with their chosen normalization.

Introduce $P=kr^3(u'-\dot a)/(NC)$ before eliminating the potentials. The first-order term $P(u'-\dot a)$ becomes $-P'u+\dot P a$ plus the boundary term $P_bu_b$ and a total time derivative. At a smooth regular pole $W$ vanishes cubically and the finite-energy branch $P=O(\chi^{(5+\sqrt{37})/2})$ gives zero pole flux. Independent variation gives
$$
 u-\beta a=\frac{N P'}{3krC},\qquad
 a=\frac C{3krN}(\dot P-\beta P'),\qquad
 m\Phi=j_0-P_b,\qquad mX=-j_X-\frac{\dot P_b}{\sqrt3\,\lambda}.
$$
Write $d=C/(3krN)$, $g=N/(3krC)$ and $h=NC/(kr^3)$. The reduced Lagrangian is
$$
 \frac12\int_0^b[d(\dot P-\beta P')^2-gP'^2-hP^2]\,d\chi
 +\frac{(\dot P_b/\sqrt3+\lambda j_X)^2}{2m\lambda}
 -\lambda\frac{(j_0-P_b)^2}{2m}.
$$
In the continuum the bulk canonical momentum $\pi=d(\dot P-\beta P')$ equals $a$. The field and boundary equations read
$$
 \dot P=\pi/d+\beta P',\qquad
 \dot\pi=(gP'+\beta\pi)'-hP,\qquad
 (gP'+\beta\pi)_b=\lambda\Phi+\dot X/\sqrt3 .
$$
Both $\pi$ and the wall momentum $-X/\sqrt3$ are differentiated with their full varying coefficients. The continuum Hamiltonian density is $\pi^2/(2d)+gP'^2/2+hP^2/2+\beta\pi P'$. The last term retains the signed radial flux. Positive lapse gives positive normal energy. Positivity of the coordinate generator for arbitrary free data also requires a causal time direction, $C|\beta|\le N$.

## A finite system with the same wall

Let $P=Fq$ in the fixed radial basis with derivative rows $G$ and trace column $e$. In the equations below brackets include integration or quadrature, for example $\langle d F^TF\rangle=\sum_i w_i d_i F_i^TF_i$. Then
$$
 \begin{aligned}
 M&=\langle d F^TF\rangle+\frac{ee^T}{3m\lambda},\qquad
 D=\langle d\beta F^TG\rangle,\\
 K&=\langle(g-d\beta^2)G^TG+hF^TF\rangle+\frac{\lambda}{m}ee^T,\\
 p&=M\dot q-Dq+\frac{e j_X}{\sqrt3 m},\qquad
 \dot p=-Kq-D^T\dot q+\frac{\lambda e j_0}m.
 \end{aligned}
$$
Projecting the Lagrangian before the Legendre transform explains the $-d\beta^2$ term. Omitting it would change the shift force. For $z=p+Dq-e j_X/(\sqrt3 m)$ the full time generator is
$$
 \mathcal H=\tfrac12 z^TM^{-1}z+\tfrac12 q^TKq
 +\frac{\lambda}{2m}\left[j_0^2-j_X^2-2j_0e^T q\right].
$$
The calculation exposes its symmetric Hessian in $(q,p,j_0,j_X)$. In the notation $y=(q,p)$, $j=(j_0,j_X)$ the three pieces are $\tfrac12 y^TH y+y^T[H_0,H_X]j+\tfrac12 j^T H_{jj}j$. The current block includes the $M^{-1}$ term from the kinetic square. Adding a separate contact interaction to this expression would count the same response twice.

For prescribed currents the derivatives are $\mathcal H_{j_0}=\lambda\Phi$ and $\mathcal H_{j_X}=\lambda X$. The stored field generator including the shift is $\mathcal E=\mathcal H-\lambda j_X X$. Thus
$$
 \dot{\mathcal H}=\sum_a \mathcal H_a\dot a+
     \lambda(\Phi\dot j_0+X\dot j_X),\qquad
 \dot{\mathcal E}=\sum_a \mathcal H_a\dot a+
     \lambda(\Phi\dot j_0-j_X\dot X)-\dot\lambda j_X X .
$$
The sum runs over independent geometry and material coefficients at fixed canonical field and currents. In coupled dynamics the interaction and current work must be accounted for once in the total Hamiltonian.

## Local pressure and signed momentum

Define $T=d(\dot P-\beta P')^2/2$, $U=gP'^2/2$ and $V=hP^2/2$. Varying the Hamiltonian at fixed canonical coordinates is equivalent to varying minus the Lagrangian at fixed $\dot q$. The bulk partial derivatives per $d\chi$ and the intrinsic derivatives are
$$
\begin{aligned}
 \mathcal H_N&=(T+U+V)/N,&\quad
 \mathcal H_\beta&=\pi P',\\
 C\mathcal H_C&=-T-U+V,&
 r\mathcal H_r&=T-U-3V,&
 k\mathcal H_k&=T-U-V,\\
 \mathcal H_\lambda&=m(\Phi^2+X^2)/2+j_X X,&
 \mathcal H_m&=\lambda(X^2-\Phi^2)/2 .
\end{aligned}
$$
The force conjugate to a length is the negative derivative. The code returns the spatial partials with their quadrature weights, and splits $\mathcal H_\lambda$ into $\mathcal H_{N_b}=\mathcal H_\lambda/R_b$ and $\mathcal H_{R_b}=-\lambda\mathcal H_\lambda/R_b$ at fixed $m$. Apply the chain rule through $r,L,W,m$ and through any geometry-dependent currents. In particular a variation of $\log R_b$ at fixed $v$ adds $2m\mathcal H_m$, and
$$
 d\log r=d\log A+d\log B-d\log L,\qquad
 d\log L=(A^2 d\log A+B^2 d\log B)/L^2 .
$$
The full weight adds $3X_\eta^2 dX_\eta/(1+X_\eta^3)$ to $d\log k$ beyond $5d\log L$ at fixed $\Lambda$.

## Returning to the round response

Take $\rho=2\chi$, $C=2R$, $r=R\sin\rho$, $N=\lambda R$, $\beta=0$ and $k=\alpha\Lambda/R$. In the [free Neumann basis](passage_modes.md#positive-modes-of-the-flux) with eigenvalues $\mu_i$ and positive traces $e_i$ this gives
$$
 3\alpha\lambda M=I+(\alpha/m)ee^T,\qquad
 3\alpha K/\lambda=\operatorname{diag}(\mu_i)+3(\alpha/m)ee^T .
$$
The implementation uses the same pole-adapted Jacobi trial space with a separate Gauss–Legendre quadrature on the retained cap. It keeps the full canonical pair for every retained mode. For a frozen frequency $\Omega$ in conformal time, put $\mathbb J=\left(\begin{smallmatrix}0&I\\-I&0\end{smallmatrix}\right)$, $U_j=[H_0,H_X]$ and let $B$ have the two signed columns $(1,\mp i\sqrt3)^T$. Eliminating the canonical pair gives the dimensionless response
$$
 \frac m\lambda B^\dagger
 \left[H_{jj}-U_j^T(H-i\lambda\Omega\,\mathbb J)^{-1}U_j\right]B .
$$
Use this at regular frequencies for comparison only. Time evolution continues through a pole using the canonical equations. To compare with the saved matching matrix, add 2 only to the heavy self entry to remove its local one-body contraction and multiply by the two saved leg factors. All propagating poles are already present in the eliminated response.

At the saved electron equality, the first conformal frequency and trace fraction are $(1.799342,0.968906)$ for tau at initial scale 1 and $(2.280227,0.666495)$ for muon at scale 0.1. The audit compares the first three frequencies and weights within $10^{-8}$, signed response at $\Omega=\pm3.01$ within $10^{-9}$, and leg-weighted matching at every saved anchor within $10^{-16}$ absolute error in those two controls. The tests also check the residues, average round pressure for unit action, both frequency signs, the shifted momentum constraint and an independent energy balance with moving geometry and currents. These numerical checks concern a longitudinal projection with identical reflected faces. They do not establish nonlinear gauge closure, a unique physical weight prescription or a local solution of every gravitational constraint.
