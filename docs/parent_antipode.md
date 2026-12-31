# Balancing the launch across the sphere

[Parent study](BHSM_PARENT_RESPONSE.md) · [First moment condition](parent_dipole.md) · [Calculation](../src/bhsm/systems/parent_antipode.py) · [Tests](../tests/test_systems_parent_antipode.py)

**There is a unique choice of the two missing states as a subspace that cancels the energy dipole in this restricted comparison.** The deficits must be the charge reversals of the occupied modes evaluated at the opposite point. This gives a large charge separation and a smaller, even gravitational source from the electric field. The first-order metric constraints then have an explicit solution at launch. The reaction of the moving parent remains open.

## Work backwards from the gravitational constraint

Keep the [two occupied states](parent_excited.md) fixed. Allow any rank-two orthogonal projector of holes within the four negative-energy states obtained by reversing the two spin partners at **each** of the same two spatial levels. This is a restricted span inside the full eigenspaces. Use the same turning slice, no independent dipole source and zero initial transverse data. None of these choices is a selection principle for the physical vacuum.

Write $t=-w_3$, $S=E_1+E_2$, $b=\alpha_1^\dagger\alpha_2>0$. The normalized sphere average is denoted by brackets. Each diagonal level gives constant density and the cross terms are linear in the embedding coordinates. The signed charge has zero mean, so the Gauss potential is a first harmonic. Its squared gradient has no dipole. Thus only the matter terms need enter the [turning slice condition](parent_dipole.md#insert-the-actual-launch) $D_t=0$.

The two fixed additions contribute $Sb/4$. In the ordered negative basis (level, reversed spin), the physical energy moment **removed from the reference**, including the minus sign on a negative energy, is represented per hole by
$$
 M_t=\frac{Sb}{8}\begin{pmatrix}0&I\\ I&0\end{pmatrix}.
$$
Indeed $\langle t T\rangle=I/4$ in $T=i\sigma_3 W$, and the symmetric energy density weights the cross term by $S/2$. Diagonal terms have zero first moment. A rank-two projector $P$ has $\operatorname{tr}(PM_t)\ge -Sb/4$. Equality requires its entire range in the minimum eigenspace, which has dimension exactly two. Thus
$$
 P=\frac12\begin{pmatrix}I&-I\\-I&I\end{pmatrix}.
$$
This changes the sign of the higher level in **both** deficits. Since $T(-W)=-T(W)$, the result is the antipodal image followed by charge reversal. The sign is fixed by energy balance within the chosen span. No measured input is used.

## Check the local equations

Use $V=2\pi^2R^3$ and the signed number density multiplied by $V$. Occupied and removed densities are $2(1+bt)$ and $2(1-bt)$. Their difference is $4bt$. The physical matter energies in units $1/(RV)$ are $S(1+bt)$ and $S(1-bt)$, so their **sum** is $2S$. The two spins at launch are related by spatial spin reversal in each pair. The spatial momentum changes sign under this reversal because the imaginary spatial derivative and the velocity term in the symmetric tensor each reverse. The real rest amplitudes and the real relative sign are essential here. Thus $j_i=0$ pointwise, including the purely electric Maxwell data. All rotation charges vanish and remain zero by the rotation symmetries of the prescribed metric.

On the unit sphere $-\Delta t=3t$ and $|\nabla t|^2=1-t^2$. Write $\lambda=1/(32\pi^2)$ as in the [Maxwell comparison](parent_slip.md). The Gauss solution for the dimensionless scalar potential is $4\lambda bt/3$. Put $c=\lambda(4b)^2/18$ and $Q=t^2-1/4$. Then
$$
 RV\rho_E=c(1-t^2),\qquad RU_E=3c/4\simeq0.002110858,\qquad
 R\int Q\rho_E\,dV=-c/16 .
$$
Here $\langle Q^2\rangle=1/16$. All four first energy moments vanish. The cost is counted once. It is much larger than the electric energy of the small phase displacement. The total charge still vanishes.

## Solve both metric constraints on the launch slice

Treat this total stress as a first-order source about the homogeneous turning slice in the [four-dimensional comparison](parent_dipole.md). Choose zero change of mixed extrinsic curvature. This solves the momentum constraint because the momentum density vanishes. Write $\delta g=2\psi g$ for the spatial perturbation. The curvature increment is $(-4\Delta-12/R^2)\psi$, with the physical radius in the Laplacian. The constant and $Q$ modes have operator eigenvalues $-12/R^2$ and $20/R^2$. Consequently one solution is
$$
 \boxed{\displaystyle
 \psi=\frac{\kappa R}{V}\left[-\frac{2S+3c/4}{6}-\frac{c}{10}Q\right]} .
$$
Direct substitution gives $\delta\mathcal R=2\kappa(2S+3c/4-cQ)/(RV)$. The first harmonic in the conformal kernel was set to zero. The mean radius is allowed to shift. If the volume must stay fixed, another source must cancel the mean energy change. This calculation prescribes the complete source increment on a single slice. It does not evolve the spinors on that perturbed metric or supply a constitutive law for the background.

## Which symmetries last?

Let $a$ be the antipodal map with a fixed spin lift in the Killing frame and $C=(iY\otimes(-i\sigma_y))$ followed by complex conjugation. Free Dirac evolution commutes with this antiunitary reversal as a time evolution because the Hamiltonian changes sign. The velocity is invariant, so the electromagnetic potential must reverse sign. The four-current of a leg is preserved by $C$ and the symmetric stress changes sign. In particular exchanging additions and deficits while applying $Ca^*$ and sending the potential to $-a^*A$ is a symmetry of the signed equations. The Gauss data and zero transverse data respect it. The [uniqueness argument](parent_transport.md#why-the-full-spatial-estimate-closes) preserves this relation throughout regular evolution on the prescribed sphere. The signed current and Maxwell two-form are odd under pullback. Total stress is even. Odd scalar moments and momentum projections against first harmonic gradients therefore remain zero. Regularity and parity on a dynamically responding parent require separate checks.

## How long is the link controlled with this larger field?

Return to the **prescribed round metric** of the two-level study. For the free comparison use the new sign on both deficits from the start. The free signed density and spatial current each have supremum at most four and degree at most one, since the diagonal terms cancel and each spin contributes twice one interference term. The [spatial estimate](parent_slip.md#compare-all-spatial-modes) applies directly in unscaled errors with $p=2.51$, $w=10$, $N=20.1$. The positive integral series at $T=1/2000$ gives a band error per leg below $0.000014$. This closes the multiplier and feedback ceilings. The two-column perturbation is below $0.046\mu_0$, smaller than the free margin $0.051\mu_0$. Thus the occupied degree remains $-1$ through this short interval.

The free density is $4\Re(\alpha_1^\dagger\alpha_2)t$ because the spin sum takes the trace. The overlap changes at speed at most one by subtracting the rest Hamiltonians. The signed first harmonic root mean square is at least $2(1-\mu_0^2-T)-20.1(0.000014)>1.998$ including feedback. The Gauss energy gives $RU_E>0.0021$ throughout. The earlier four-period bound concerns a different preparation.

At launch the [trace region](parent_location.md) lies within $L=4\mu_0$ of eigenangle $\pi$ by the [two-level shell estimate](parent_excited.md#the-charge-still-occupies-a-much-larger-region-than-the-link). The pointwise absolute signed density there exceeds $4(1-\mu_0^2)(1-L^2/2)>3.99999$. But its volume fraction is at most $2L^3/(3\pi)$. Dividing by $\langle|t|\rangle=4/(3\pi)$ bounds its fraction of integrated absolute charge by $L^3/2<3\times10^{-9}$. The knot lies near a **local maximum** of charge magnitude while enclosing very little of the total. These are different localization tests. The comparison leaves open which distribution the physical environment selects.
