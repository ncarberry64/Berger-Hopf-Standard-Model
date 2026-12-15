# What reaches the charged lepton from a change of state?

The first separated exchange with two intrinsic Yukawa vertices has a state-dependent projection on the charged positive-energy mode. The neutral scalar partners cancel the term linear in proper delay. At cubic order a scalar mass splitting and a propagation phase both contribute. Two angular channels separate these contributions. Each has two independent relative family directions under the allowed rotations.

This is a **conditional finite-time response**. It provides coefficients of a retarded inverse kernel. A physical pole, magnetic moment and uniform error bound remain open.

## Inputs and scope

Use the [intrinsic AE3.1 action](../theory/ae31_c2_intrinsic_m4_lepton_action.md), its canonical tree kinetic terms, the [C2 chiral domain](../theory/ae31_c2_chiral_green_domain.md), the [round-slice Weyl spectrum](../theory/ae31_c2_lr_susceptibility_factorization.md) and the [admissible covariance rotations](../theory/ae31_c2_state_observable_audit.md). All are in the public repository. The [implementation](../src/bhsm/systems/charged.py) accepts the positive descending action eigenvalues \(Y_\tau,Y_\mu,Y_e\). Fractions in the output refer to the submitted values. No empirical input is supplied to this test.

Work inside one regular history at proper time \(s\), in a spatially homogeneous real background with \(R=R_4(s)>0\) and \(v=v(s)>0\). Both may vary smoothly. Normalize Cauchy data with the slice measure at \(s\), multiplying the later spinor by \((R_4(t)/R)^{3/2}\) to absorb the volume connection. The delay \(d=t-s\) lies inside this development. The construction requires no Fourier time, stationary vacuum or identification of an action coordinate with frequency. The reset transports the covariance and the probes together.

Compute the intrinsic exchange contribution with free internal lines, no gauge vertices and no gauge or composite mixing. This is the canonical scalar–Yukawa sector before gauge completion. Keep the background mass in the free Dirac operator while counting vertices of the fluctuations. The free scalar state is centered and common to both comparisons. Use product data for free fields, without initial mixed correlations. No claim of a gauge-independent particle observable follows from this separation.

Write \(H^0=(v+h+i b)/\sqrt2\), with \(X,Y,Z\) the Pauli matrices in the left/right basis. The positive family action weight \(Y_f\) is a number. Define \(g_f=Y_f/\sqrt2,\ m_f=g_f v\). In the first-order Hamiltonian the neutral vertices are \(g_f X,-g_f Y\), up to the sign convention for \(b\). The potential \(\lambda_H(H^\dagger H-\nu^2)^2\) has neutral curvatures

\[
 \mu_h^2=\lambda_H(3v^2-2\nu^2),\qquad
 \mu_b^2=\lambda_H(v^2-2\nu^2),\qquad
 \mu_h^2-\mu_b^2=2\lambda_Hv^2 .
\]

These are tree coefficients of the field equations. The [four-scalar kinetic pole](../theory/ae31_c2_full_scalar_derivative_pole.md) does not supply a finite interacting scalar propagator. In particular, this calculation does not insert an independently normalized HS field, count a second copy of the interaction or assign a physical mass to \(b\).

## Two states and a causal comparison

Fix a family \(j\). On each left/right pair of one complete two-sign Weyl multiplet \(N\ge0\), compare positive covariances \(C_\pm=(I\pm X)/2\) with \(C_{ab}=\langle\psi_a\psi_b^\dagger\rangle\). These are the phases zero and \(\pi\) of the pure four-mode rotation at angle \(\pi/4\). On the conjugate block use \(I-\overline{C_\pm}\), preserving the self-dual CAR and charge grading. The complex Dirac calculation counts that block once. Hold all other families, the neutrino and the complement fixed.

This uses the [fixed-history state class](../theory/ae31_c2_fixed_history_state_nonuniqueness.md), allowing independent smooth finite-rank rotations in the charged families. A finite-dimensional unitary can map paired reference modes of opposite covariance eigenvalue in the same charge sector to the chosen left/right pair. Extend by conjugation to the other charge and by the identity elsewhere. For smooth modes with smooth images under the reference covariance this changes only a smooth finite-rank part. Taking finitely many orthogonal pairs preserves the same property. A later state or physical gauge constraint can restrict this class.

The difference at \(s\) is \(X\otimes\Pi_N\), with \(\Pi_N\) the spinor projector onto both Weyl signs. Its diagonal is \(\rho I_{\rm spin}\). Homogeneity and spin isotropy give the scalar form. Integrating its trace, using two spin components and multiplicity \((N+1)(N+2)\) for each sign, gives

\[
 \rho=\frac{(N+1)(N+2)}{2\pi^2R^3}.
\]

No angular cutoff or infinite sum is taken. Use the same \(N\) for comparisons between families. The signed angular momenta are spatial eigenvalues, separate from the family labels.

## Amputation and the relative kernel

Use \(G^R=-i\theta(t-s)\langle\{\psi(t),\psi^\dagger(s)\}\rangle\) and \((G^R)^{-1}=D_0-\Sigma^R\), with \(D_0=i\partial_t-H_0\). In the field equation \(D_0\psi=J\), the neutral part of \(J\) is \(g_f(hX-bY)\psi\). Acting on both ends of \(G^R\) with the free equations gives the free inverse, equal-time terms and the separated force anticommutator \(-i\langle\{J(t),J^\dagger(s)\}\rangle\). The centered fields give no one-vertex propagator correction, so at two fluctuation vertices the amputated correction equals the self-energy insertion. Derivatives of the time step, local mean-field shifts and contact subtractions have support at equal times. The test below excludes that support. It does not assert their absence from a full pole calculation.

For a real scalar \(a\) set \(D_a(t,s)=i\langle[a(t),a(s)]\rangle\) at \(t>s\). In the product of free lines the greater fermion variation is \(W=U_f(t,s)\delta C_f\), the lesser variation is \(-W\), since occupation is \(I-C\). Their sum in the force anticommutator leaves the scalar commutator, including the sign \((-i)(-i)=-1\). The charged scalar returns to an external charged lepton through a neutrino. Its relative contribution vanishes with the neutrino data held fixed. For \(f=j\) the remaining relative kernel is

\[
 \delta\Sigma^R_f=-g_f^2\left[D_h\, X W X + D_b\, Y W Y\right].
\]

For \(f\ne j\) it vanishes in this exchange term. Products here are at the same two spacetime arguments, **not** compositions of spatial operators. The varied fermion line is smooth, allowing it to multiply the scalar distribution. The common scalar covariance and the absolute ultraviolet coincidence value are unnecessary in the relative calculation.

## Proper-delay expansion

On the round slice the canonical scalar fundamental solution has \(D_a(s,s)=0,\ \partial_t D_a(s,s)=I\), using the spatial delta for the measure at \(s\). The linearized equation has common friction \(3\dot R_4/R_4\) and spatial operator, and potential \(\mu_a^2\). Differentiating gives, against smooth spatial data,

\[
 D_a=d I+c_2 d^2 I+d^3(\mathcal C_3-\mu_a^2 I/6)+O(d^4).
\]

The real \(c_2=-3\dot R_4(s)/(2R)\) and the spatial differential term \(\mathcal C_3\) are common. For each signed internal mode \(q=\pm(N+3/2)/R\), the Hamiltonian \(H_0=qZ+m_f X\) gives the left/right factor of \(W\)

\[
 X+(qY-i m_f I)d+
 \tfrac12[-(q^2+m_f^2)X+\dot qY-i\dot m_f I]d^2+O(d^3).
\]

Conjugations by \(X\) and \(Y\) cancel both off-diagonal Pauli directions in the common scalar terms. In particular, the spatial derivatives in \(\mathcal C_3\) multiply the same leading \(X\) in both terms and cancel before spatial evaluation. The surviving local terms use \(\Pi_N(x,x)=\rho I_{\rm spin}\). As a kernel tested on smooth external modes,

\[
 \frac{\delta\Sigma^R_f}{\rho g_f^2}
 = 2 i m_f I\,d^2+
 \left[\frac{\mu_h^2-\mu_b^2}{6}X+i(\dot m_f+2c_2m_f)I\right]d^3+O(d^4).
\]

Keeping only the radial vertex would leave a spurious order-\(d\) exchange in this scalar-doublet comparison.

## What survives the normalized external projection

For signed external momentum \(p_n=\pm(n+3/2)/R\) take the unit positive-energy eigenmode \(u\) of \(p_nZ+m_fX\) at \(s\), with \(E_{fn}=\sqrt{p_n^2+m_f^2}\). Transport the frame by the fixed Cauchy identification. The eigenprojector gives \(u^\dagger X u=m_f/E_{fn}\) for either sign. The canonical kinetic derivative is one. In this slice symbol a change of the mass parameter changes the energy by \(m_f/E_{fn}\) times that change. Accordingly use the following dimensionless, log-mass normalized test of the separated kernel,

\[
 B_{fj,n}(L)=\int_{L/2}^L
 \frac{E_{fn}}{m_f^2}\Re\left[e^{iE_{fn}d}
 \langle u,\delta_j\Sigma^R_f(s+d,s)u\rangle\right]\,{\rm d}d .
\]

The phase is a specified probe at the slice energy. It is not a global solution on the time-dependent background. The finite angular projection of the relative kernel is smooth at these short positive delays, so this window can be used directly. Smooth windows supported away from zero replace its third moment by the corresponding integral. The imaginary order-\(d^2\) term contributes to the real part through the phase. Dropping it would give the wrong dependence on \(E_{fn}\). Since \(\int_{L/2}^L d^3\,{\rm d}d=15L^4/64\), one obtains

\[
 B_{fj,n}=\delta_{fj}K Y_f
 \left[\lambda_Hv^2/3-2E_{fn}^2\right]+O(L^5),\qquad
 K=\frac{15\rho L^4}{64\sqrt2\,v}.
\]

Thus two independent tests are available on **the same** state contrast. Since \(E_{f1}^2-E_{f0}^2=4/R^2\),

\[
 \begin{aligned}
 B_{fj,1}-B_{fj,0}
   &=-\delta_{fj}\,(8K/R^2)\,Y_f+O(L^5),\\
 \frac{E_{f1}^2B_{fj,0}-E_{f0}^2B_{fj,1}}{E_{f1}^2-E_{f0}^2}
   &=\delta_{fj}\,K(\lambda_Hv^2/3)\,Y_f+O(L^5).
 \end{aligned}
\]

The first difference rejects every common mass-like contribution and exposes a dependence on external motion. The second cancels the energy-squared term. Neither is an extrapolation to a nonexistent zero spatial Weyl mode. Both leading scales are strictly positive for the stated background.

The program removes each displayed scale. In high-to-low order the scalar-filter matrix is then \(\operatorname{diag}(Y_\tau,Y_\mu,Y_e)\), and the motion difference gives its negative. Apply the two difference rows \((0,1,-1)\), \((-1,1,0)\) to test the log-ratio directions \(t,u\). The muon–electron minor is \(Y_\mu Y_e>0\) in either case. The [pole invariant](../theory/ae31_charged_lepton_pole_dressing_invariant.md) has the additional covector \(-t-8u\). Here these are contractions of **kernel tests**, not values of mass ratios. The rank means that no nonzero linear combination of the two difference rows cancels all three independently allowed state comparisons in this term. It cannot rule out cancellations with other terms or imply a physical spectrum.

## Integration limits and replay

The charged response still needs a common interacting state and clock, gauge and scalar completion, local terms, other self-energy contributions, normalization on the actual external legs and a controlled remainder. Even a normalized longitudinal charge from the [local Ward identity](../theory/ae31_c2_local_em_ward_identity.md) would leave the transverse magnetic vertex open. Do not pass these finite-time coefficients to a dressed-pole consumer. No numerical time window or error bound has been selected.

Run `python -B -m pytest -q tests/test_systems_charged.py` from the repository root. The [tests](../tests/test_systems_charged.py) check the CAR convention using fermion creation matrices, the doublet Hessian, the unchanged neutrino return, the projected moving-mode jets, both energy filters and deterministic output for the action eigenvalues.
