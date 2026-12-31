# Carrying a charged mode with the parent

[Study](BHSM_PASSAGE.md) · [Moving energy](passage_energy.md) · [Mode calculation](../src/bhsm/systems/passage_modes.py) · [Independent checks](../tests/test_systems_passage_modes.py)

**The residue of the charged response fixes the size and relative signs of the couplings to a normalized field mode.** It also fixes the response of that mode's frequency to the radius. Keeping the mode explicitly requires subtracting its contribution from any remaining interaction.

## Positive modes of the flux

Use conformal time $d\tau=dt/R$, $A=vR$, $m=A^2/4$ and $\beta=\alpha/m$. Here $v$ is real and fixed and $\alpha\propto R^6$ on the [chosen paths](passage_geometry.md). Use the flux $P$ and weight functions $w,p$ of the [moving action](passage_energy.md). Multiply the instantaneous kinetic and stiffness forms by $3\alpha$ and remove the wall terms temporarily. Their bulk parts are
$$
 M_0[P]=\int P^2/w,\qquad
 K_0[P]=\int[(\partial_\rho P)^2/w+3P^2/p] .
$$
The integrals run from the pole to $\pi/2$. Use the regular solution $P\sim\rho^l$ with $l(l-5)=3$, $l=(5+\sqrt{37})/2$, as required by the cubic zero of $W$. With $x=2\rho/\pi$, trial functions $x^l P_k^{(0,2l-6)}(2x-1)$ use Jacobi polynomials. The quadrature removes the leading $x^{2l-6}$ stiffness weight. The natural free boundary gives eigenvalues $\lambda$ and unit mass eigenvectors. Denote their boundary values, chosen positive, by the column $b$.

A unit trace force now gives boundary displacement $b^T(\mathrm{diag}(\lambda)-yI)^{-1}b$. Its inverse equals $3f(y)$ in the [frozen calculation](transition_kernel.md), in the radial limit. Factoring out $\lambda_1-y$ continues the inverse through the free Neumann zero. The loaded system has
$$
 M=I+\beta bb^T,\quad K=\mathrm{diag}(\lambda)+3\beta bb^T,\qquad
 K\phi_j=q_j^2 M\phi_j,\quad \phi_i^TM\phi_j=\delta_{ij}.
$$
The trace signs are again positive. The solver diagonalizes $M^{-1/2}(K-3M)M^{-1/2}$, avoiding cancellation of large boundary terms. For $w_j=\beta|b^T\phi_j|^2$,
$$
 \sum_j w_j=\frac{\beta b^Tb}{1+\beta b^Tb}<1,\qquad
 \frac{d q_j^2}{d\log R}=-4 w_j(q_j^2-3).
$$
These follow from completeness in the finite basis and differentiation of the eigenvalue equation with $d\beta/d\log R=4\beta$. At a simple pole of $3f(y)+\beta(3-y)$ the same weight is $\beta/(\beta-3f'(y))$ using the corresponding compliance. Thus the first mode has the pressure found independently from the pole derivative.

## Normalize the two vertices

Take the positive spatial sign of the heavy state $h$ and negative sign of each outgoing charged lepton $a$. Write
$$
 e_i=\sqrt{9/4+Y_i^2 A^2/2},\quad L_i(s)=(1-s\,3/(2e_i))/2,\quad c=(\pi A)^{-2},
 \qquad d_h=\sqrt{cL_h(+)},\quad d_a=\sqrt{cL_a(-)/2}.
$$
Use one initial spin. Each heavy to spectator scalar matrix element has angular norm squared $1/2$ and there are two spectator spin values. Their sum gives one. Each outgoing spin pair selects the dual harmonic with norm squared $1/2$. The normalized superposition that contracts with the heavy source thus contributes $1/\sqrt2$ at that end. Orthogonal combinations are omitted. The [contact check](weak_levels.md) is $4d_hd_a=c\sqrt{8L_h(+)L_a(-)}$ and $-2d_ad_b=-c\sqrt{L_a(-)L_b(-)}$. These fix the normalization in this projected spin space.

With $s_h=+1$, $s_a=-1$, the signed response at frequency $\Omega$ is
$$
 B_{ik}=1-3s_i s_k-
 \frac{3\beta(1+s_i\Omega)(1+s_k\Omega)}{3f(\Omega^2)+\beta(3-\Omega^2)}.
$$
The residue of $d_i B_{ik}d_k$ at $+q_j$ factors as $V_{ij}V_{kj}$, where
$$
 V_{ij}=d_i(1+s_i q_j)\sqrt{\frac{3 w_j}{2q_j}} .
$$
The two vertices have opposite signs since $q_j>\sqrt3$. Taking the absolute value of both would spoil interference with the regular part.

## One explicit field, one subtraction

Order the states as the heavy particle, each lighter three-particle channel, then the spectator neutrino with one charged quantum in each retained mode. All configurations carry the same total charge. The conformal diagonal is $e_h$, $e_a+3$, $3/2+q_j$ respectively. Couple the first group to the field by $V$ and add the real symmetric matter block
$$
 D_{ik}=d_i d_k B_{ik}(\omega_{ik})+
 2d_h^2\delta_{ih}\delta_{kh}
 -\sum_{j\ \mathrm{kept}}\frac{V_{ij}V_{kj}}{\omega_{ik}-q_j}.
$$
Eliminating the retained modes at each matching frequency recovers the target by construction. The $+2d_h^2$ term removes the local one-body contraction in this normal-ordering convention. It leaves the nonlocal response. A physical self-energy subtraction remains open.

Use $\omega_{hh}=3$, $\omega_{ha}=\omega_{aa}=e_a+3/2$ and the average of the two outgoing frequencies for distinct exits. All anchors are separated from the retained poles. This is an instantaneous approximation to the regular response, tested also with every anchor at 3. It is not unique. In particular it leaves out the time dependence of virtual negative frequencies and omitted modes. The [free wave check](passage_wave.md) tests some effects of that projection separately.

## Transport of the field basis

Put $z=\log(R/R_i)$. For $i\ne j$, differentiating the normalized loaded eigenproblem gives
$$
 C_{ij}=\phi_i^TM\partial_z\phi_j=
 \frac{4\beta(3-q_j^2)(b^T\phi_i)(b^T\phi_j)}{q_j^2-q_i^2}.
$$
Projecting the canonical displacement and momentum onto positive frequencies gives
$$
 G_{ij}=\tfrac12\left(\sqrt{q_i/q_j}\, C_{ij}-\sqrt{q_j/q_i}\, C_{ji}\right)
 =2\sqrt{w_iw_j/(q_iq_j)}\frac{3-q_i q_j}{q_j-q_i},\qquad G_{ii}=0 .
$$
The common kinetic prefactor cancels in this skew part. Extend $G$ by zero on the matter states. Write $h$ for the energy matrix just constructed. Evolution uses $h-i\dot z G$, while proper energy uses $h/R$. The real spinor phases have zero diagonal connection. This projection excludes mixing with negative-energy spinors, pair production, changes of angular profile and the other spatial sign. The full canonical wave can mix the two frequency signs.

Numerical checks compare radial norms by independent integration, frame transport by differentiation of canonical modes, and the boundary response with the saved shooting values. The [cycle](passage_cycle.md) checks the subtracted matrix and sensitivity to the projection.
