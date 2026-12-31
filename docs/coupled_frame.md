# How the signed spin couples to a changing spatial frame

[Coupled response](BHSM_COUPLED_RESPONSE.md) · [Transverse shift](coupled_shift.md) · [First tensor](formation_shear.md) · [Calculation](../src/bhsm/systems/coupled_frame.py) · [Tests](../tests/test_systems_coupled_frame.py)

A changing tensor deformation can rotate the orthonormal frame even when the deformation itself is symmetric. This rotation contributes to the spinor time derivative and to its coupling with a transverse shift. The calculation retains cross terms between different tensor profiles and the two angular polarizations.

## Spin rotation

Use frame indices $r,\phi,\psi$ with $\epsilon_{r\phi\psi}=1$. Let $\Sigma$ be the signed stationary Pauli spin density of both columns, using the same sign convention as the [momentum generator](coupled_shift.md#momentum-from-both-charged-columns). Set $E_{bc}=\epsilon_{bcd}\Sigma_d$. The spin pairing with the antisymmetric rotation of the coframe is one quarter of its contraction with $E$. This convention gives the positive spin-curl term of the shift in the Lagrangian.

Write $h$ for the real symmetric trace-free tensor perturbation with spatial metric $S^2\exp(h)$ in the reference frame. The symmetric coframe deformation is $U=\exp(h/2)$. In $\dot U U^{-1}$ the first antisymmetric contribution is $[h,\dot h]/8$. For $D_{bc}=\nabla_c\beta_b$, the shift contribution $-UDU^{-1}$ produces a mixed antisymmetric term $-[h,L_\beta]/4$, where $L_\beta=D+D^T$ is the metric Lie derivative. Indeed the commutator of a symmetric and an antisymmetric matrix is symmetric. Terms from the advection of $h$ alone are also symmetric to this order. Thus the two new real terms are

$$
 L_{\rm rotation}=\tfrac1{32}\langle E:[h,\dot h]\rangle,\qquad
 H_{\rm rotation,shift}=\tfrac1{16}\langle E:[h,L_\beta]\rangle .
$$

In these formulas brackets between matrices denote the commutator. The opposite sign of the shift term in the Hamiltonian follows by moving it out of the Lagrangian.

Write $h=\sum_k q_k T_k e^{i\phi}+\mathrm{c.c.}$ with the [two tensor families](../src/bhsm/systems/coupled_geometry.py). Write the positive shift coefficient as $\sum_l\beta_l B_l$ with [both transverse families](coupled_shift.md#shift-convention-and-the-two-polarizations). Integrating over the angles gives the time term $\mathrm{Re}(i q^\dagger G\dot q)$ and the Hamiltonian term $2\mathrm{Re}(q^\dagger H\beta)$, where

$$
 G_{kl}=-\frac{i}{8}\int E_{bc}\overline{T_{k,bi}}T_{l,ci}\,dy,\qquad
 H_{kl}=\frac18\int E_{bc}\overline{T_{k,bi}}(L_{B_l})_{ci}\,dy .
$$

Antisymmetry of $E$ makes $G$ Hermitian. With the retained Fourier phase convention both matrices are real. For the first tensor $T_{r\psi}=-ia$ and $T_{\phi\psi}=b$, one recovers $G_{00}=\int ab\,\Sigma_\psi\,dy/4$. The tests compare that entry and both first shift rows to the component formulas, and independently average the real commutators for complex superpositions of eight tensor profiles and twelve shift profiles.

## Geometric motion induced by a transverse shift

Before division by the tensor mass matrix the kinetic projection is

$$
 R_{kl}=-\frac{i}{4\gamma}\int S^2\overline{T_{k,bi}}(L_{B_l})_{bi}\,dy
       =\frac{i}{\gamma}\int S(\partial_r S)\overline{T_{k,ri}}B_{l,i}\,dy .
$$

The reference divergence of $T_k$ vanishes, so integration by parts leaves only the derivative of $S^2$. This form removes cancellation of the nearly uniform spatial factor. It vanishes exactly for uniform $S$. The code returns $R$ in this normalization. Subtracting the shift contribution from the tensor speed and eliminating the constrained shift also requires the gravitational kinetic matrix.

The checks integrate the original expression with both tensor polarizations on the uniform scale and a synthetic variable profile, agreeing with the derivative form to within $10^{-10}$. These are checks of the retained finite action. They imply no independent stability or physical spin prediction.
