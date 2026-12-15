# Can a smooth radial distribution reproduce the intrinsic particle?

[Intrinsic state](coupled.md) · [Cap geometry](retarded_caps.md) · [Calculation](../src/bhsm/systems/source_inverse.py) · [Independent checks](../tests/test_systems_source_inverse.py)

**A positive radial profile can match the intrinsic spatial energy by changing the lapse. It then misses the current measured by a regular spatial connection and the corresponding pressure response.** This is a necessary test of a particular lift of the saved state. It leaves open a different parent state, a different coupling, or a new forward solution with different readings.

## Which variation is tested?

The [intrinsic action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) places the lepton and Higgs on $M_4$. The [enclosure transport](../theory/ae4_current_c2_physical_enclosure_state_integration.md) acts on a supplied carrier. Neither specifies the bulk bilinear of the occupied mode. The [historical collar normalization](BHSM_FOUNDATIONAL_DIRAC_SPIN_GLUE_V14_45.md) fixes a unit temporal residue. The [warped spatial residue](BHSM_AETHER_RESET_HESSIAN_MATTER_CONES_V15_93.md) contains an additional factor $(N/N_b)(R_b/r)$. Only the form of this factor is used here. The old proper-cycle numerical ratio concerns a different geometry.

At a fixed time on the round comparison let $x$ denote angular depth from the median, $c=\cos x$, $f=c^2$, $0\le x<\pi/2$. Fold both reflected sides into one probability measure $d\mu$, absorbing the radial Jacobian and mode norm. Assume the same profile for the temporal, spatial and gauge terms of the same polarized occupation. In particular its current has a common sign across depths. Set $n=N/N_b>0$, with $n(0)=1$. Keep $n$ and the normalized profile fixed when varying radius and shape. Require finite $M_0$.

$$
 d\nu=\frac{n}{c}\,d\mu,\qquad M_j=\int f^j\,d\nu,\qquad \int d\mu=1.
$$

This is the tangential Dirac contribution with the same angular spinor, structural charge and occupation. Normal spin transport, scalar adjustments and new sources are outside this test. For a common axial gauge test take $w=b=a f$. The continuation $f\omega^3$ is regular at the shrinking sphere because the unit invariant one-form times the squared radius is a smooth Cartesian rotation form. A constant coefficient of $\omega^3$ gives a different reading and is singular at the pole. A test variation need not solve the wave equation.

The [fixed-volume shape](retarded_caps.md) has $s=\log(C/A)$ at the median and local lengths $Rc\,e^{-sf/3},Rc\,e^{-sf/3},Rc\,e^{2sf/3}$. Insert these in the [lowest tangential Dirac eigenvalue](round_stress.md) and its axial coupling. For $S=\sum z_i$ fixed, the spatial contribution in median time is

$$
 E(s,a)=\frac{2S}{R}
 \int\left[\tfrac12e^{4sf/3}+(1+a f)e^{-2sf/3}\right]d\nu .
$$

The current is read by varying $a$. The integrated trace of the projected spatial pressure is $-\partial_{\log R}E$ and its difference $\Delta P=P_l-P_t$ is $-\tfrac32\partial_s E$. At $s=a=0$ the readings are

| Reading | Value |
|---|---|
| Temporal residue | $1$ |
| Spatial energy and pressure trace | $3S M_0/R$ |
| Integrated electric current $-R\partial_a E$ | $-2S M_1$ |
| Pressure difference | $0$ |
| Pressure response to the connection $\partial_a\Delta P$ | $2S M_2/R$ |
| Free pressure response to shape $\partial_s\Delta P$ | $-4S M_2/R$ |

Thus initial round pressure alone loses the shape test. A common global lapse variation reads the energy, while a local variation can resolve how it is distributed. A mass term with unchanged local amplitude would carry the separate mean $\int n\,d\mu$. These are projected source derivatives. No independent copy of this energy is added to the intrinsic action.

## What the readings force

For the intrinsic occupation all three moments equal one. For any positive lapse and any mass of the probability measure at $x>0$,

$$
 M_0>\int n\,d\mu>M_1>M_2>0.
$$

This follows pointwise from $1/c>1>c>c^3$ off the median. Equality requires a measure supported at the median, hence the unit point mass there. In particular a common rescaling cannot restore all the coefficients. For the nonzero polarized source in the saved preparation, the same-state, same-coefficient identification already fails before solving the parent Einstein equations. This does not rule out compensating contributions to the **total** stress.

Two regular connection tests $f$ and $f^2$ agree at the median. Their difference has zero trace and a positive bulk response factor $M_1-M_2$. Its intrinsic response is zero. The same argument works for the pressure test with any fixed nonnegative regular continuation $F$ for which $F\,d\nu$ has positive mass off the median. The response factors for current and mixed pressure then differ by $\int F(1-f)\,d\nu$. Even if only one continuation is physically observed, matching its response would not imply equality of the source variations on all test fields. A point mass that passes these moment tests still requires the sourced gauge and metric transmission laws discussed in [the cap calculation](retarded_caps.md).

### How narrow could a profile be?

At unit lapse, $M_0=\mathbb E_\mu[\sec x]$. The derivative of $\sec\sqrt t$ is $\tfrac12\sec\sqrt t\,\tan\sqrt t/\sqrt t$, increasing for $0\le t<\pi^2/4$. Jensen's inequality gives the sharp bound

$$
 M_0\ge\sec\sqrt{\mathbb E_\mu[x^2]}
 \ge 1+\tfrac12\mathbb E_\mu[x^2].
$$

Equality in the first bound requires one absolute depth. An upper limit $M_0\le1+\epsilon$ implies a root mean square depth at most $\arccos(1/(1+\epsilon))$. With general positive lapse the three readings recover two statistics under the reweighted probability $d\nu/M_0$,

$$
 \mathbb E[\sin^2 x]=1-M_1/M_0,\qquad
 \operatorname{Var}(\sin^2 x)=M_2/M_0-(M_1/M_0)^2.
$$

The variance is nonnegative and vanishes only at a single absolute depth. These statistics alone cannot separate lapse from density.

## Two checks on uniqueness

**Matching one reading.** For the illustrative normalized measure $d\mu=\tfrac32 c^3 dx$ choose $n=1-b\sin^2 x$. Solving $M_0=1$ gives $b=4-32/(3\pi)$, strictly between zero and one. The lapse is smooth and positive. Direct integration yields

$$
 M_1=\tfrac12+\tfrac{3\pi}{32},\qquad M_2=\tfrac5{16}+\tfrac{15\pi}{128}.
$$

The original comparison fixes $n=1$. This change tests the freedom in one reading. No lapse equation selects it.

**Matching several bulk readings.** At unit lapse the distinct positive measures

$$
 d\mu_\pm=\tfrac32 c^3\left(1\pm P(f)/884\right)dx,\quad
 P(f)=4-65f+262f^2-376f^3+176f^4
$$

share normalization and $M_0,M_1,M_2$. They do not have the intrinsic values. The sum of absolute coefficients is 883. The four orthogonality conditions are $\int c^jP(f)\,dx=0$ for $j=3,2,4,6$, verified by reducing cosine powers. The next test $f^3$ distinguishes them since $\int c^8P(f)\,dx=(5/2048)\pi/2$. These examples are densities, with no assertion about a full spinor solution at the tips.

The ambiguity persists if every perturbation must vanish near the median and poles. Place five nonnegative smooth bumps on disjoint interior depth intervals and reflect them. The four linear constraints from $1,c^{-1},c,c^3$ leave a nonzero combination invisible. The fifth test $c^5$ detects it. Otherwise the five by five matrix would also have a left null vector, giving a nonzero polynomial with powers $0,1,2,4,6$ after multiplying by $c$. It would have to vanish somewhere on each interval. Descartes' rule of signs allows at most four positive roots. Small perturbations of either sign preserve positivity wherever the original density is positive on these supports.

In short, exact intrinsic data force the singular limit in this class, while even exact nonintrinsic readings can leave many profiles. Additional normal dynamics, changing profiles in metric variation, different angular states, or a combination of oppositely directed currents would require their own source calculation.
