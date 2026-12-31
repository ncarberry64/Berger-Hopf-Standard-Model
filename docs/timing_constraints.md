# Which disturbances can respect the closed parent budgets?

[Timing](BHSM_TIMING.md) · [Saved linear comparison](coupled_response.md) · [Calculation](../src/bhsm/systems/timing_constraints.py) · [Checks](../tests/test_systems_timing_constraints.py)

**The simple phase release and its growing component have different compatibility conditions.** The original phase change passes the first-order equations. Under closed, fixed-inventory assumptions it fails the integrated constraints at the next order. The growing component by itself passes these particular checks. The distinction matters when choosing data for a nonlinear calculation.

## Conditional test on a compact slice

Use the [smooth stationary comparison](circulation_streams.md) with the following assumptions.

- The complete spatial slice is closed. The time and two axial generators are integrated constraints, with no boundary charges. Keep the gravitational and mass constants fixed.
- Keep each charged norm fixed. Solve Gauss's law. Allow only canonical transport of the existing ray population, with no change of inventory. The phase-space distribution is stationary and invariant under both rotations.
- Use the second variation represented by the [saved finite action](coupled_response.md#constraint-and-launch). The test of numerical profiles concerns this projection. It does not establish that an exact continuum background realizes every premise.

For each generator $F$, the constraint gives $F=0$ on any admissible family. At the equilibrium its derivative on the specified leaf vanishes. The metric and Maxwell data are stationary and axially invariant. The two [charged columns](circulation_moving.md) evolve under each generator by constant phase rotations. Subtracting the respective frequency times each signed norm removes those rotations without changing any constrained variation. For the rays, a tangent is a Poisson bracket $\{b,f_0\}$ with a canonical generator $b$. Integration against the time or rotation Hamiltonian $K$ gives $\int b\{f_0,K\}=0$ by phase-volume integration by parts. This argument assumes regular data and vanishing endpoint terms in momentum. The time constraint uses the stationary lapse. A change of its smearing at first order multiplies the already satisfied linear constraints.

In coordinates on that leaf, write the data as $X_0+\epsilon v+\epsilon^2 u+\cdots$. At order two,

$$
 0=DF[u]+\tfrac12 D^2F[v,v]=\tfrac12D^2F[v,v].
$$

Consequently a mean adjustment first appearing at order two cannot on its own cancel a nonzero quadratic budget. A different leaf or boundary flux would require a fresh balance. For the first positive $\phi$ harmonic plus its real image the two relevant quadratic coefficients in the [solver convention](coupled_response.md#how-the-angular-transfer-balances) are $E=x^\dagger H x$ and $J_\phi=x^\dagger G x$, with $H$ after shift elimination. The angular generator follows from phase translation of all first harmonics. The time generator is the quadratic Hamiltonian after removing the stationary phase rotations. The path term here uses the signed response of the transported population. At the launches used below the path perturbation vanishes, so the result for these data does not require any continuation of the residue variables to nonlinear order.

## Check the original preparation

The [corrected launch](coupled_shift.md#correct-the-phase-launch) multiplies each column by a local phase. Its contribution to mechanical energy and angular momentum is linear in the phase gradient because the charged operator is first order. The density and mass bilinears are unchanged, so the scale coupling supplies no mixed term. The canonical electromagnetic data, paths and initial shear are unchanged. At zero initial shift the independent metric calculation therefore gives, with $u$ the scale coefficient and $Y=i\dot u$,

$$
 E=-\frac6\gamma\left\langle |\nabla u|^2+
       (1-2\ell S^2)|u|^2+|Y|^2\right\rangle,\qquad
 J_\phi=-\frac{12}{\gamma}\operatorname{Re}\langle\bar u Y\rangle .
$$

The [scalar action](selection_joint.md#gravitational-equations-and-constraints) fixes both signs. Even the first allowed non-dipole scale harmonic has Laplacian eigenvalue 15, while the local coefficient is close to $-2$. This sign rules out compensation by changing the relative scale phase alone.

The metric calculation and full quadratic forms agree within $10^{-12}$. Per unit original launch, $E=-9.38391104\times10^{-5}$ and $J_\phi=1.64205931\times10^{-7}$. In the equal two-axis preparation the energy is unchanged, while the two angular entries are $+8.21030\times10^{-8}$ and $-8.21030\times10^{-8}$. These are constraints for different generators. Their sum cannot replace the two separate tests.

Conversely the isolated growing column $v$ satisfies $Hv=\omega Gv$ when tested on the constrained space. A nonreal frequency and Hermitian forms require both signed quadratic values to vanish. In the restored column they vanish within $8\times10^{-12}$ per unit squared solver norm. This is a necessary check, without a sufficiency claim.

## Can first-order shear pay the difference?

Keep the phase weights, charged motion, canonical fields and path data fixed at launch. Let all tensor positions and conjugate speeds vary. For each added column solve the linear constraints for the induced scale and speed, with the dipole fixed. Write the resulting dynamical data as $x=x_0+B y$. The finest grid gives 64 complex tensor coefficients including speeds. Reconstruct the lapse and shift when testing the original equations.

A simple example uses just the first odd tensor and its speed. Four distinct real solutions of $E=J_\phi=0$ give these data in the scaled solver basis. The last column compares the magnitude of the isolated growing contribution to that in the saved launch.

| Tensor | Speed | Relative projection |
|---:|---:|---:|
| 0.00256047 | −0.00003186 | 1.00646 |
| −0.00232019 | 0.00003516 | 0.99417 |
| −0.00000848 | 0.00968534 | 0.97634 |
| 0.00000847 | −0.00968866 | 1.02433 |

Thus satisfying the integrated conditions can leave the growing motion almost unchanged. Exchange the axes and use equal weights to obtain the paired examples. Angular orthogonality eliminates cross terms in these integrated tests.

## Which relative phases matter?

Set $Q=B^T H B$, $y_c=-Q^{-1}B^THx_0$ and $r^2=y_c^T Q y_c-E(x_0)$. In this numerical projection $Q$ is positive definite. The energy constraint becomes

$$
 (y-y_c)^\dagger Q(y-y_c)=r^2,\qquad r^2=9.55315\times10^{-5}.
$$

Using the transpose pairing with the restored growing column gives the relative complex projection $1+p y$ with $p=v^T G B/(v^T Gx_0)$. Here $v$ denotes the dynamical entries. The observable factor of the mode cancels in the ratio.

For coefficients **real in the launch Fourier convention**, put $L=(\operatorname{Re}p,\operatorname{Im}p)^T$ as two rows, $d=(1,0)^T+L y_c$, $W=LQ^{-1}L^T$, $b=W^{-1}d$. The least squared distance in the $Q$ norm needed to cancel the projection is $b^Td$, by constrained minimization. It is $6.57448\,r^2$. Taking a component along $b$ and using Cauchy–Schwarz yields

$$
 |1+p y|\ \ge\ \frac{b^Td-r\sqrt{b^Td}}{\|b\|}\ \simeq\ 0.58826 .
$$

The angular constraint can only restrict this set further. The bound assumes the stated phase convention for all tensor coefficients relative to the charged launch. A common translation does not alter it.

With **independent relative phases**, real physical fields still include their conjugate harmonics. The nearest complex cancellation point is

$$
 y_* = y_c-Q^{-1}p^\dagger\frac{1+p y_c}{p Q^{-1}p^\dagger}.
$$

It uses $0.17830\,r^2$. The remaining energy radius can be spent in $\ker p$. Take two $Q$-orthonormal directions there with extremal generalized angular eigenvalues and connect them by a circular arc centered at $y_*$. Along this arc cancellation and the energy budget persist. The angular form takes opposite signs at the tested ends, about $-1.90\times10^{-5}$ and $+2.16\times10^{-5}$. Its zero gives a deliberately selected cancellation example. The code checks the original linear constraints, energy, angular form, unchanged matter and vanishing leading projection directly.

This freedom concerns preparation. None of these budget equations selects a phase dynamically. Cancelling one projection at launch leaves other modes untested and does not prove bounded evolution. Extending a tangent requires the remaining nonlinear constraints and subsequent motion.
