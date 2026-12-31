# Which differences can persist after the visible pattern recovers?

[Study](BHSM_SUSTAINED_MOTION.md) · [Calculation](../src/bhsm/systems/sustain_limit.py) · [Checks](../tests/test_systems_sustain_limit.py) · [Starting histories](../artifacts/systems/parent_patterns_history.json)

**Two parts of the returning flow transmit through the surface without direct dissipation.** The diagonal deformations and the second angular flow can therefore store differences between two motions. A small pressure difference can rotate that stored motion, reinforce it or erase it. Which occurs depends on timing. There is a joint test for the timing required to remove these differences.

## Conditional recovery criterion

Compare a disturbed motion and its undisturbed counterpart in a common optical clock. Write $\Delta$ for disturbed minus undisturbed. Use the retained degree-seven model, positive partial reflection, matching total angular inventories and transmitting orbit means, and zero diagonal means. There must be no independent initial difference in the freely translating rays outside the retained span. All four turns were made with identical incoming histories.

Assume both exact motions have the boundedness, compactness, continuity and finite-loss properties of the [limiting motion argument](equilibrium_limit.md#approach-to-the-full-set-of-balanced-motions). Use compatible continuous transport data. **Suppose** the charged columns converge to each other up to their common phase freedom and the transverse potentials and conjugate momenta converge to each other. Each pressure difference and the full angular source difference then vanish by continuity. This assumption remains to be tested for the moving particle. The following equivalence concerns the remaining parent variables, modulo the cyclic rigid angle and cumulative work counters.

* The contacting angular flow, moving material and shear differences converge to zero under these hypotheses. Indeed, every joint cluster point lies on a pair of complete zero-loss motions. On the entire limiting pair the charged and Maxwell readings agree, so the source differences are identically zero. The first angular and shear equations are linear in these environments at given sources. Their differences are homogeneous and have zero incident mismatch. The [first angular harmonic argument](organize_flow.md#what-a-repeating-flow-must-do) forces all nonconstant harmonics of the first field and material difference to vanish. The stationary homogeneous problem has zero solution at the matched inventory. The [shear pressure rules](cycle_shear.md#uniqueness-and-recovery-with-a-given-source) with zero driving difference likewise force zero shear and associated sky difference. Thus every joint cluster point has zero difference in these components. Compactness gives convergence along the original pair.
* For the other two sectors, form the complex amplitudes $z$ and the real forcing difference $f$ defined below. Each sector has the exact form $\dot z=i\omega z+C f$ with diagonal frequencies. Starting the clock at any cut, **the rest of the environment converges if and only if both sets of moments cancel**,

$$
 \lim_{L\to\infty}\int_0^L e^{-i\omega t} C f(t)\,dt=-z(0).
$$

Indeed $e^{-i\omega L}z(L)$ equals $z(0)$ plus the integral. Rotation preserves norm. This tests 4 complex pressure moments and 28 complex angular moments simultaneously. Vanishing driving differences alone do not give these conditions. Absolute convergence of the integrals is unnecessary. Distinct motions with a sustained time offset may fail a comparison in a common clock.

## What must cancel

For the diagonal sector, use the [existing four real coordinates](recurrence_pressure.md#reduce-the-transparent-pressure-response) $y$ comprising two strains and two visible ray coordinates. With $M=V\omega^2 V^T$ the stiffness matrix there and $s=\sqrt{6}/\mathrm{scale}$,

$$
 z=V^T\Delta\dot y+i\omega V^T\Delta y,\qquad
 C=-sV^T(e_1,e_2),\qquad f=(\Delta\Pi_0,\Delta\Pi_2)^T .
$$

Here the two columns of $C$ are the projections of the two strain axes multiplied by $-s$. Three frequencies share the **same** degree-two pressure history. The squared norm is twice the diagonal difference energy.

For the transmitting angular flow, $b$ is the difference of the nonconstant right sky moments. On that subspace write $G,R,K$ for the bulk Gram, age generator and coupling columns in the [angular equations](../src/bhsm/systems/recirc_loop.py). Let $A$ be the diagonal shift response and $U$ the angular unit. Use the **full** angular source $f=\Delta J$ from the [charged and Gauss terms](../src/bhsm/systems/opposing_pair.py). Then

$$
 \dot b=-RG H b+RGK A f/U,\qquad H=G^{-1}+K A K^T.
$$

The rotating bulk Gram commutes with $R$ by age averaging, $R^T=-R$ and $G$ is positive definite on these mobile columns. Factor $H=S^T S$. The generator $D=-SRG S^T$ is skew and invertible. Choose orthonormal columns $W$ of positive-frequency eigenvectors of $-iD$. There are 28 such columns among 56 real coordinates. Set

$$
 z=\sqrt{2}\,W^\dagger S b,\qquad C=\sqrt{2}\,W^\dagger S R G K A/U .
$$

Conjugation pairs the two halves of the spectrum. Thus $\|z\|^2=b^T H b$, including the contribution of the shift induced by the sky itself. This is the homogeneous angular difference energy times two. When the source also differs it is only a diagnostic norm, without the interaction with $f$. No comparison adds either norm to the physical energy ledger.

## Estimate what a finite interval could remove

For a window of length $L$, let $B(t)$ stack the real and imaginary parts of $e^{-i\omega t}C$ and $\mathcal G_L=\int_0^L B B^T dt$. Products use the elementary integral of $e^{-i(\omega_j\pm\omega_k)t}$, retaining all correlations between frequencies. The two real Grams are positive definite in these tests. For a required integrated change $r$ in stacked coordinates, the least possible real source RMS is

$$
 m_L(r)=\sqrt{r^T\mathcal G_L^{-1}r/L}.
$$

The minimizer is $B^T\mathcal G_L^{-1}r$. Any other source with those moments differs by an orthogonal function. For erasure take $r=-z(0)$ in stacked form. This gives a **necessary lower bound** on the actual pressure or angular source size. Arbitrary real controls are allowed in the bound. The BHSM trajectory has to generate its own sources. A separate necessary bound valid on any future duration, including an infinite tail, is

$$
 \int_0^\infty \|f(t)\|\,dt\ \ge\
 \max\left(\frac{\|z(0)\|}{\|C\|_2},\ \max_j\frac{|z_j(0)|}{\|C_{j,:}\|_2}\right).
$$

For an observed block let $r=e^{-i\omega L}z(L)-z(0)$. The squared fraction $m_L(r)^2/\mathrm{RMS}(f)^2$ measures the share of source power in the tested functions. The direction matters separately. With $a=-\operatorname{Re}(z(0)^\dagger r)/\|z(0)\|^2$ and $u=\|r\|/\|z(0)\|$,

$$
 \frac{\|z(L)\|^2}{\|z(0)\|^2}=1-2a+u^2 .
$$

Even $a>0$ can accompany growth if the response develops further components. The calculation compares this endpoint impulse with direct integration of the entire pressure and angular data by degree-nine splines and by Simpson quadrature.

## Results for the first new interval

Use trip 1174 as the start and trip 1190 as the end. The pressure values refer to the norm of the **two diagonal** load differences, in the existing optical normalization. The minimum column is the RMS needed for exact diagonal cancellation within these sixteen trips.

| Initial turn at 1158 | Observed pressure RMS | Minimum pressure RMS | End / start diagonal norm | End / start angular norm |
|---|---:|---:|---:|---:|
| Returning flow + | $3.159\,10^{-6}$ | $5.078\,10^{-5}$ | 0.99939 | 1.25243 |
| Returning flow − | $3.157\,10^{-6}$ | $5.017\,10^{-5}$ | 0.99926 | 1.25683 |
| Full acceleration + | $2.799\,10^{-6}$ | $2.172\,10^{-5}$ | 1.01098 | 1.24570 |
| Full acceleration − | $2.802\,10^{-6}$ | $2.237\,10^{-5}$ | 1.01072 | 1.24339 |

For the positive full acceleration turn the **angular** source RMS was $3.958\times10^{-6}$, above the unrestricted minimum $2.603\times10^{-6}$. Yet only about 34.3% of its squared norm went into the tested functions. The corresponding $a=0.1630$, $u=0.9369$ increased the angular difference from $2.262\times10^{-7}$ to $2.818\times10^{-7}$. These are small absolute differences. The largest mismatch between the integrated impulses and the endpoints across this table was below $6\times10^{-14}$ with splines and $3.1\times10^{-13}$ with Simpson quadrature.

These measurements constrain **this interval**. A change in the duration changes the Gram and the required RMS. The cancellation requirement can still be fulfilled by later evolution. The sampled histories give no proof of the long-time source convergence assumed in the criterion or of perpetual amplification.
