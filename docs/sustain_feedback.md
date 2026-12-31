# Can the parent keep a difference hidden from the electromagnetic field?

[Overview](BHSM_SUSTAINED_MOTION.md) · [Transmitting modes](sustain_limit.md) · [Calculation](../src/bhsm/systems/sustain_feedback.py) · [Checks](../tests/test_systems_sustained_motion.py)

**There is a conditional way to close the feedback argument.** If the charged wave and Maxwell variables genuinely converge in a common clock, the remaining parent motion must converge too, provided the limiting motion continues to couple to both kinds of transmitted disturbance. Here is an explicit test of that proviso. Its numerical verification on a finite interval cannot guarantee its validity on every limiting motion.

## Read the parent through the two Maxwell equations

Consider a complete pair of limiting motions under the hypotheses of the [conditional recovery criterion](sustain_limit.md#conditional-recovery-criterion). On the pair, assume equal charged rays (up to column phase), Maxwell potentials $p$ and canonical momenta $v$ at every time. The first angular flow, material response modulo rigid angle and shear then agree by the zero-loss argument. The full pressure and angular sources agree. The diagonal and second angular differences therefore follow their **homogeneous** finite equations. Their coordinates are analytic functions of time.

Suppose the following two matrices each have full column rank somewhere along each such complete limiting pair, possibly at different times. Write $d=s q$ for the scaled strains, $\rho$ for Gauss charge and $C_{jkl}$ for the fixed angular coupling from [the pair equations](../src/bhsm/systems/opposing_pair.py).

1. $L(v)=[W_0v,\ W_2v]$ uses the degree-zero and degree-two diagonal kinetic stress matrices. The difference of the two potential equations reads $0=L(v)\Delta d_{\rm diagonal}$. Rank two implies zero displacement difference on an open interval by continuity. Analyticity extends that equality to the entire diagonal trajectory.
2. $R(\rho)_{\ell j}=\sum_k C_{jk\ell}\rho_k$. After the strain differences vanish, subtract the momentum equations. The only remaining term is $0=-(\lambda/2)R(\rho)\Delta\mathrm{shift}$. Rank seven implies zero shift difference on an open interval. The common source and equal first angular flow leave only the second angular contribution $A K^T b/U$, up to a sign, where $b$ is the difference of its mobile moments. This contribution is analytic, hence vanishes for the entire trajectory.

These are subtractions of the **equations** on complete limiting motions. No differentiation of a claim about a decaying numerical error is used.

## Why these observations cover the stored modes

In either sector write $\dot z=i\omega z+C f$ in the [modal coordinates](sustain_limit.md#what-must-cancel). Here $C$ denotes the modal source matrix. For $f=0$ the observation $\mathrm{Re}(C^\dagger z)$ is the time derivative of the displacement or shift just shown to vanish.

* For the diagonal sector the observation is $-s\Delta\dot q_{\rm diagonal}$ by direct substitution.
* For the second angular sector it is $A K^T\dot b/U$. Indeed the energy norm is $b^T H b$, the input map in $b$ is $R G K A/U$ and the homogeneous equation is $\dot b=-R G H b$. Here $R$ is the skew rotation matrix of the rays. Its commutation with the bulk Gram $G$ gives $(R G K A/U)^T H b=A K^T\dot b/U$.

For any initial modal vector represented by its stacked real and imaginary parts $x$, the integral of the squared observation over duration $L$ is $x^T\mathcal G_L x$. This is the same real Gram used to bound the [least forcing needed for cancellation](sustain_limit.md#estimate-what-a-finite-interval-could-remove). Positive distinct frequencies and a nonzero drive row for every mode give independence of the sine and cosine terms. The Gram is positive definite. Hence no nonzero homogeneous difference is invisible on an open interval. The least RMS observation per unit initial modal norm over sixteen trips is about 0.000635 for the diagonal sector and 0.000155 for the angular sector.

The remaining homogeneous differences thus vanish on every limiting pair under the stated hypotheses. Compactness then implies convergence of the original parent differences modulo the rigid angle. In particular, the 32 complex cancellations are necessary consequences of such joint recovery. This narrows the question to actual convergence of the charged and Maxwell patterns and persistence of their coupling. Losing a rank test would remove this argument, without proving a hidden excitation exists.

## Scope of the numerical check

We sampled both matrices on the undisturbed continuation at every stored phase of every trip, using the canonical momentum and actual odd Gauss density. The [record](../artifacts/systems/sustained_motion.json) stores each block's smallest singular value and largest condition number. The drive Gram uses a continuous integral. The time-varying rank check is sampled. Neither check puts a lower bound on coupling at infinite time. A stationary Maxwell potential with $v=0$, for example, fails the first rank test.
