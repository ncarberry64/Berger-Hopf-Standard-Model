# Release the two angular occupations and the electromagnetic field

[Selection study](BHSM_SELECTION.md) · [Stationary conventions](circulation_moving.md) · [Metric response](selection_joint.md) · [Calculation](../src/bhsm/systems/selection_modes.py) · [Independent checks](../tests/test_systems_selection_modes.py)

The charge perturbation with four peaks around the first loop can grow even with the electromagnetic field reacting. It is a mode of the linearized equations. A mode with time factor $\exp(-i\omega\tau)$ grows for $\operatorname{Im}\omega>0$. All clocks advance. The imaginary part is an amplitude growth rate in optical time.

## Resolve both signs and both polarizations

Let $y=|z_1|^2$, $x=\sqrt y$, $z=\sqrt{1-y}$ as in the moving study. In a sector with upper phases $(r,s)$ the lower phases are $(r+1,s+1)$, with the extra $i$ in the lower spin row. The upper and lower radial powers are regular for either sign of the new angular indices. Use $y^{|r|/2}(1-y)^{|s|/2}$ times its weighted Jacobi polynomials for the upper row and the shifted powers for the lower. Cut both at equal scalar harmonic degree. In the free spatial operator the diagonal is $(r+s+3/2,-r-s-1/2)$ and the upper-to-lower operation is
$$
 2xz\partial_y-rz/x+sx/z .
$$
The other entry is the adjoint. Apply the mass and electromagnetic operators from the stationary solution.

Relative to each background column with signed occupation $w=+1,-1$, take the two sectors shifted by $\sigma m$ in the first phase only, $\sigma=\pm1$. Use the amplitude on side $+$ and the conjugated amplitude on side $-$. In the combined vector $u$, let
$$
 D_j=\sigma(E_j-E_{\rm bg}),\qquad \eta_j=w\sigma .
$$
The eigenvalues are those of the *same* stationary Hamiltonian in the shifted sector. The two weight signs matter for the indefinite energy. For the positive Fourier harmonic use the bilinear between the background and the upper side, or the lower side and background, respectively. For real radial mass rows $(U,D),(V,W)$ the charge and current coefficients before weighting are
$$
 \rho=U^TV+D^TW,\quad j_r=i(D^TTV-U^TTW),\quad
 j_1=xj_3-zj_b,\quad j_2=zj_3+xj_b ,
$$
where $T$ is the mass-leg Pauli matrix, $j_3=U^TTV-D^TTW$ and $j_b=U^TTW+D^TTV$. Superscript $T$ means transpose. The additional $T$ between two vectors acts on the mass index.

At frequency $m$ in $\phi_1$, scalar harmonics have radial coefficient $g=y^{m/2}$ times a Jacobi polynomial of weight $y^m$. Their Laplacian eigenvalues are $L_k=(m+2k)(m+2k+2)$. For the transverse modes let $f=y^{m/2}$ times a polynomial of weight $y^m(1-y)$ with unit weighted norm. Take the one-form $(1-y)f\,d\phi_2$ and its curl divided by $\Omega_k=m+2k+2$. In the orthonormal frame the components, suppressing the phase, are
$$
 (0,0,zf),\qquad
 \Omega_k^{-1}(imzf/x,-2x[(1-y)f]',0).
$$
The angular metric factor $z$ appears exactly once in the first polarization. Direct curl gives the opposite polarization times $\Omega_k$. The remaining longitudinal part is fixed by Gauss. Completeness follows by expanding the second phase component in the first family and the divergence-free radial and first phase components through their stream function in the second family. For $m>0$ there is no additional constant potential.

Denote the weighted projections of the density and transverse current by $R,B$, respectively, each including $w$. Put $P=i\dot A$ on the fixed background. In optical units,
$$
 i\partial_\tau\begin{pmatrix}u\\ A\\ P\end{pmatrix}=
 \begin{pmatrix}
 D+\lambda\eta R^*L^{-1}R&-\eta B^*&0\\
 0&0&I\\
 -\lambda B&\Omega^2&0
 \end{pmatrix}
 \begin{pmatrix}u\\ A\\ P\end{pmatrix}.
$$
The charge constraint is instantaneous in Coulomb gauge. The magnetic field is a wave with its own momentum. The preserved quadratic form is $u^*\eta u+2\operatorname{Re}(A^*P)/\lambda$. The first angular change is $m$ times this form and the second is zero. A growing eigenvector has zero total form since a conserved nonzero value cannot grow exponentially.

## What is resolved

For the saved stationary scale the near-resonant rates for $m=1,2,3,4$ are about 0.0001770, 0.0001746, 0.0002014 and 0.0001730. There is no resolved growing root in the small window about $m=5$. This scan does not classify other frequencies. Four is chosen to follow the explicit [finite angular deformation](selection_escape.md). The held-metric frequency there is approximately $4.000362586+0.000173040 i$. The [coupled calculation](selection_joint.md) allows clock and scale perturbations to feed back.

## Does the fourfold pole depend on the last retained row?

Here is a separate tail check on the **unit-scale** optical solution. It uses analytic norm bounds with floating-point inputs for a finite block. It is conditional on the reported finite margins, without interval certification. It does not extend the metric truncation in the gravity calculation.

Eliminate the transverse field off its poles. The reduced matrix is
$$
 M(\omega)=D+\lambda\eta[R^*L^{-1}R-B^*(\Omega^2-\omega^2)^{-1}B] .
$$
For $m=4$ the first photon frequency is six. In the free limit only three states are within 0.1 of four. They have shifted upper phases $(9,0),(1,0),(-4,5)$ in the first, second and fourth signed sectors. The other free frequencies differ from four by more than 0.999 from the integer spacing of the free spatial levels and the small mass. Write $P_0$ for this free rank-three projection and $Q_0=1-P_0$.

1. Use a polynomial stationary column of order ten. The full stationary residual tested by extending the products is below $10^{-9}$. Its complementary component relative to the free state lies inside the [contraction ball](circulation_moving.md#existence-without-the-angular-cutoff-for-the-fixed-optical-metric). For instance the free inverse bound times the stationary residual plus the action of the computed potential on the column bounds its weighted distance. The residual in the fixed point equation is below $2.1\times10^{-9}$ after dividing by the free overlap, projecting out the scalar shift and applying the free inverse. The contraction therefore gives an error below $4\times10^{-9}$ in the weighted norm, and below $4\times10^{-8}$ in $L^4$ for the normalized column.
2. The squared norm of the polynomial state is bounded by 6.25 using the absolute Chebyshev coefficient sum. Thus $\|R\|\le5$, $\|B\|\le5\sqrt3$ on the four copies. At $|\omega-4|<.00050$ the variation from the photon denominator is bounded by $.00050(9)(.003167)(75)/19^2$. The background error adds less than $10^{-7}$. For this last estimate one can work from $L^2$ to $H^{-1}$ for the bilinear maps. Their norms are at most $2(1.134)\|\psi\|_4$ and $\sqrt3$ times this, with the same estimates for differences. The two inverse field maps from $H^{-1}$ to $H^1$ cost at most 1.1 and 3, using $\Omega\ge6$ and $(n+1)/|\operatorname{curl}|\le7/6$ in this family. The stationary potential and level change are bounded by the earlier Lipschitz estimates. Together the changes meet the stated allowance.
3. The two stationary level and potential shifts together cost less than .05, and the induced part less than $.003167(25/24+75/19)+10^{-7}$. Hence the exterior inverse on $Q_0$ has norm below $1/.90$ on this disk. The blocks touching $P_0$ at $\omega=4$ on the polynomial background are finite products. The state has scalar degree at most 25 and the free resonant vectors at most 9. A first product reaches at most 34, the transverse inverse preserves component degree in the invariant frame, and the second product reaches at most 59. The stationary potential times a resonant vector has the same bound. Orders 40 and 46 for the spin and photon polynomials cover these degrees. Both off-diagonal norms are below .0016.
4. The three-state block $P_0M(4)P_0$ has an eigenvalue near $4.000362497+0.000173066i$ with eigenbasis condition number below two. The circle of radius .000080 around it lies inside the disk above and separates it from the other two roots. The least singular value of the centered pencil on that circle is above .000040. If $d$ denotes the changes in step 2, the Schur complement correction costs at most $d+(.0016+d)^2/.90<.000006$. The determinant cannot vanish on the boundary during continuous introduction of that correction. Thus the enclosed zero persists, with imaginary part above .000093 given these margins.

The direct larger solves and this estimate answer different questions. The estimate locates a growing electromagnetic direction on a fixed optical background. The numerical gravity study tests how far a dynamical scalar response moves it.
