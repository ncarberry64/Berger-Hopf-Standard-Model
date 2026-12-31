# What a full turn of the differential measures

[Persistent differential](BHSM_DIFFERENTIAL.md) · [Stationary solution](renewal_profile.md) · [Earlier rotation test](rotor_selection.md) · [Calculation](../src/bhsm/systems/differential_spin.py) · [Checks](../tests/test_systems_differential_spin.py)

**The electric and magnetic directions supply a rotating frame.** Its lifted orientation distinguishes one turn from two, even though every measured vector has returned after one turn. Assigning the lifted sign to a quantum state is an additional choice. The charged spinors used to build the earlier solution already make this choice. Their particle–hole combination has even rotation parity.

## Read the frame from the fields

Use the [canonical energy](renewal_stress.md) of the 40-mode reference at `9039c482`. In the positive curl convention write $s=\cos x$, $p=s\Lambda$, $h_i=\exp[(-1,-1,2)_i q]$, $\Pi=pV$ and $\zeta=R/r$. For the common connection in the invariant triad take the scaled angular magnetic and normal electric components

$$
 b_i=2h_iU_i/(\zeta s),\qquad e_i=-h_i V_i,\qquad
 D=\left[\int P b\,dx,\ \int P e\,dx\right].
$$

Here $P$ is the normalized depth distribution shared with the earlier material. Read $V$ from canonical momentum. A coordinate time derivative in a turning or shifted frame includes frame motion. The angular electric and magnetic squares contribute $\int p(|e|^2+|b|^2)/2$ in $rH$ units. The radial gradient is accounted for separately.

Orthogonalize the two ordered columns of $D$ and complete them by the cross product. The resulting oriented frame depends continuously on the state while the columns are independent. All rotations are judged in the same external triad. A comparison that identifies configurations related by arbitrary rotations, averages away the directions, or admits a rank loss needs its own topology.

The singular values are 1.84108084 and 1.73763336. Let $N=\int P^2/p=1.66891818$. At fixed material and shape, Cauchy gives

$$
 \|\delta D\|_F^2\ \le\ N\int p(|\delta b|^2+|\delta e|^2)\,dx .
$$

A rank loss requires $\|\delta D\|_F\ge\sigma_{\min}(D)$, by testing a unit direction annihilated by the new matrix. Thus the positive wave **difference** energy would need to reach at least $\sigma_{\min}^2/(2N)=0.90458889$ at a rank loss. The bound is sharp for freely varying column profiles when the radial cost is omitted. Interference with the original wave can make the change of total energy very different. No bound on lifetime follows from comparing the injected energy alone to this number.

For the rotating solution the matrix is $D(\theta)=R_z(\theta)D(0)$, $\theta=\Omega\tau$. The orthonormal frame follows the same rotation. Its continuous lift from the identity to unit quaternions is $\cos(\theta/2)+{\bf k}\sin(\theta/2)$. It ends at $-1$ for $2\pi$ and $+1$ for $4\pi$. The code recovers those endpoints from the field columns by taking the nearer lift on each short arc of the reference. A general sampled disturbance would need a step-size or path bound to exclude extra turns between samples.

A contraction of the one-turn loop through rank-two configurations would project to a contraction of this loop of frames in $SO(3)$, impossible by its lifted endpoint. This gives a specific possible sign cover on the restricted pattern space. Two turns close on that cover. The frame argument alone gives no contraction of an arbitrary twice-traversed loop of *full* configurations.

A wavefunction on this cover can be even or odd under exchange of the two lifts. Odd parity permits every half-integer spin. Even parity permits integer spins. The [historical Finkelstein–Rubinstein line](BHSM_PATH_B_PHYSICAL_TOPOLOGY_AND_FR_GATE_V14_32.md) and the [full preimage](BHSM_HOPF_SMASH_TOPOLOGICAL_TRANSGRESSION_V14_33.md) have different configuration spaces. Identifying their character with that of this frame requires a map of physical loops. No further minus sign should be multiplied into a spinor already on the odd lift.

## Which state actually changes sign?

Take the [adopted charged block](mixed_induction.md), $S_i=I\otimes\sigma_i$, and the signed change $\Delta=|u\rangle\langle u|-|v\rangle\langle v|$ from the rotating solution. $u$ is added and $v$ removed. Each *column* transforms by $\exp(-i\theta S_z/2)$, with $\sum(S_i/2)^2=3I/4$. A $2\pi$ rotation changes either column's sign. The projector and the relative transition $X=|u\rangle\langle v|$ are unchanged because the sign of the bra changes as well.

| Reading | Axial generator | Electric charge in the supplied units |
|---|---:|---:|
| Added leg | −0.49927511 | −1 |
| Hole including its subtraction | −0.49927511 | +1 |
| Signed excitation | −0.99855022 | 0 |
| Both waves together | +0.99855022 | 0 |

The signed row is the sum of the first two. Only the last two rows enter the total angular balance. The two terms describe angular motion of the differential with no extra mechanical rotation assigned to the seed.

In the lepton and neutral boson sector alone, the central rotation on each represented factor equals $\exp(i\pi Q)$ with the [adopted electric generator](slice_current.md). This parity survives products and duals. It leaves the sign of the charge undetermined and presupposes its unit. The operation here is the rotation action on states, distinct from the dynamical phase of a transported column.

A separate test resolves the transition into integer-spin components. Its unit Hilbert–Schmidt norm has triplet fraction $\frac12\sum_i\|[S_i/2,X]\|_F^2=0.99855127$, since the rotation Casimir on the operator space has eigenvalues 0 and 2. The rest is singlet. These are representation weights for the relative transition. They give no population for an individual electron in a charged sector.

## Does the changed material select a physical half-spin channel?

Apply the [first-order depth test](depth_domain.md) conditionally at a spherically limiting end. This uses its regular indicial equation and leading coefficients. The new strain vanishes as a positive power of tip distance $\rho$ but has a singular derivative. Existence of a full coupled spinor with these endpoint powers on that material is still open.

With $\Lambda\sim\rho^a$ and $\ell=|\lambda|$, the bare input scales as $\rho^{\ell-a}$. Square integrability requires $\ell>a-1/2$, and $H^1_0$ requires $\ell>a+1/2$. For $n>0$ the two angular magnitudes are $n+3/2,n+1/2$. Thus a complete block for the stronger condition requires **$n>a$**. For $a=2.18614066$, the projected $n=0$ doublet fails even the bare integrability test if given that separated interpretation. At $n=2$ the aligned channel passes but its companion fails the derivative test. Both would pass for $a<2$.

The active generator $F=J+\sigma/2$ uses orbital $j=n/2$. Its spins are $j\pm1/2$. The fixed-$n$ vector coupling can mix these two. For an aligned vector $u$ of norm one and companion projector $P_-$,

$$
 \sum_i\|P_- \sigma_i u\|^2=3-\frac{4(j+1/2)(j+3/2)}{(n+1)^2}=\frac{2n}{n+1}.
$$

This follows by projecting the Pauli matrices onto the aligned irrep, where they are $2F_i/(n+1)$. At $n=2$ the result is $4/3$. Discarding the companion for arbitrary directions therefore requires additional justification. A special alignment or suppressed leading component is a separate boundary problem.

For physical rotations fixing a point on the spherical orbit, use the diagonal subgroup of the two rotation factors. The spectator of spin $j$ then rotates too. Under the diagonal group $F\otimes j$ contains spins $1/2,3/2,\ldots,F+j$, each once. Its central sign is always $(-1)^{2F+2j}=-1$ on a single leg.

| First complete blocks | Active spins, aligned and companion | Spectator | Physical half-spin fraction, aligned and companion |
|---|---|---:|---|
| $n=3$ | 2 and 1 | 3/2 | 1/10 and 1/6 |
| $n=4$ | 5/2 and 3/2 | 2 | 1/15 and 1/10 |

The fractions assume the spectator is independent and uniformly diluted as in the earlier depth calculation. Tracing the diagonal half-spin projector over the spectator gives a scalar on the active irrep by rotational symmetry, with trace two. This yields $2/[(2F+1)(2j+1)]$ for any normalized active state within that branch. Correlations or a further physical selection can change the fractions. The $n=3$ active generator is integer even though the point-fixing sign is odd.

Finally, identifying $P$ itself with a single separated spinor probability would require $\ell=(3a-1)/2=2.77921099$, between the available half-integer powers. No separated mode or finite positive mixture of those regular modes with nonzero leading coefficients gives this exponent. A signed cancellation or independent normal dynamics would need a new test. Passing the bare input test of the tied profile and realizing that profile as a physical charged spinor are different conditions.
