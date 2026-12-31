# What would reveal a change of quark family?

[Weak exchange](BHSM_WEAK.md) · [Saved current](../artifacts/action_extension/BHSM_AE31_C2_COEXACT_SU2L_CHARGED_CURRENT.json) · [Family responses](../artifacts/action_extension/BHSM_AE3_C2_QUARK_RESPONSE_SUM_RULES.json) · [Calculation](../src/bhsm/systems/weak_mixing.py) · [Tests](../tests/test_systems_weak_mixing.py)

**A single joint measurement of the two family responses can rule out a change of family in the aligned case. Four joint traces determine all nine relative strengths in the general three-family case.** This result assumes a common unitary charged current after removing its overall strength. It tells us which information a candidate weak interaction has to supply.

## Which factors cancel?

Consider a weak transition from down slot $j$ to up slot $i$ with the same leptonic current in every comparison. Suppose the amplitude factors into a common exchange coefficient, known external and kinematic factors and the family amplitude $V_{ij}$. Removing the external factors and dividing the squared amplitudes by their sum over a complete up triplet leaves $P_{ij}=|V_{ij}|^2$. The unknown common weak coefficient cancels. Accessible decay channels need not include that whole triplet. A measured branching fraction alone does not implement this division. A momentum-dependent operator that varies by family or leakage into further states would also invalidate the reduction.

On a common preparation let $A,B$ be Hermitian up and down left response operators, with ordered simple spectra $x,y$ and spectral projectors $E_i,F_j$. Let $W$ be the unitary map from the down to the up family space. In their respective eigenbases $V=U_A^\dagger W U_B$. Then

$$
 P_{ij}=\operatorname{Tr}(E_i W F_j W^\dagger),\qquad
 M_{ab}=\operatorname{Tr}(A^a W B^b W^\dagger)
       =\sum_{ij} x_i^a y_j^b P_{ij}.
$$

The projections are independent of eigenvector phases and of separate coordinate changes on the two spaces when $W$ is transformed with them. This uses the [projector formulation](../src/bhsm/interface/master_action/automatic_geometric_lens_theorem.py). Only spectral projectors matter for $P$, so one may choose simple increasing coordinates for the spectra and compute *all* traces in those same coordinates.

For example, hold one lepton current fixed in the [charged exchange calculation](weak_matching.md). Let $c_i$ be its coefficients with the three quark currents in the weak basis after removing the common kinematic factors. A pair of unitary basis changes gives $G=U_A^\dagger\operatorname{diag}(c_i)U_B$. The eigenvalues of $G^\dagger G$ are $|c_i|^2$. Thus one may strip a common nonzero strength to obtain a unitary family map precisely when all three magnitudes coincide and are nonzero. No choice of family bases can equate the magnitudes $32/15$ and $28/15$ in the unequal-source control. Equality for one lepton probe alone leaves universality across other probes open.

## Invert the four traces

For powers from zero to two, both margins $M_{a0},M_{0b}$ are fixed by the spectra since every row and column of $P$ sums to one. In particular $M_{00}=3$. The other entries are $M_{11},M_{12},M_{21},M_{22}$. Form the quadratic polynomials

$$
 L_i(t)=\prod_{k\ne i}\frac{t-x_k}{x_i-x_k}=\sum_a l_{ia}t^a,
 \qquad R_j(t)=\prod_{k\ne j}\frac{t-y_k}{y_j-y_k}=\sum_b r_{jb}t^b.
$$

Then $P_{ij}=\sum_{ab}l_{ia}M_{ab}r_{jb}$ by evaluation at the nodes. Repeated eigenvalues leave their individual projectors unresolved. No ordering by measured quark masses is used.

Check nonnegativity and both sets of sums. There is one more check. Set $t_j=P_{0j}P_{1j}$. Orthogonality of the first two rows requires three complex terms of lengths $\sqrt{t_j}$ to sum to zero. Equivalently,

$$
 J^2=t_0t_1-\tfrac14(t_2-t_0-t_1)^2\ge0.
$$

Indeed the real part of the product of the first such term with the conjugate second term is $(t_2-t_0-t_1)/2$. Its imaginary part is the signed quartet invariant $J$. The condition also suffices. Close the triangle, use its phases for the two rows, and complete the orthonormal pair. Column sums force the last row's moduli. The construction allows zero lengths. Complex conjugation preserves the whole table and all four traces while reversing $J$. A nonzero sign of CP violation requires an oriented quantity such as the imaginary part of $\operatorname{Tr}(E_0 W F_0 W^\dagger E_1 W F_1 W^\dagger)$.

This test proves that a unitary realization of the probabilities exists. To establish that the actual amplitude map is unitary requires its own check. For example, a rank-one matrix with all entries $1/\sqrt3$ and a unitary matrix with entries $\exp(2\pi i\,jk/3)/\sqrt3$ give identical squared moduli.

To see why each mixed entry can matter, start at $P_{ij}=1/3$ and increase just $M_{ab}$ by $1/(12\max_{ij}|l_{ia}r_{jb}|)$ for $a,b>0$. Each reconstructed entry lies between $1/4$ and $5/12$ and at least one moves by $1/12$. All margins are unchanged. Every triangle length lies in that same interval, so the longest is shorter than the sum of the others. The changed table is also realized by a unitary map. The audit verifies four such independent alternatives by forward substitution. These controls are mathematical examples.

## When one trace suffices

Write $\Delta x_a=x_a-x_{a-1}$ and similarly for $y$, with $a=1,2$. Expand $x_i=x_0+\sum_{a\le i}\Delta x_a$ and use the fixed margins. The difference from the aligned value is

$$
 D=\sum_i x_i y_i-M_{11}
  =\sum_{a,b=1,2}\Delta x_a\Delta y_b
   \left[3-\max(a,b)-\sum_{i\ge a,j\ge b}P_{ij}\right].
$$

Every bracket is nonnegative by the row and column sums. Each diagonal bracket counts probability crossing one cut in one direction, which equals the probability crossing the cut in reverse. Their sum is $\tfrac12\sum_{ij}|i-j|P_{ij}$. Thus

$$
 \sum_{i\ne j}P_{ij}
 \le \frac{2D}{\min_{a=1,2}(\Delta x_a\Delta y_a)} .
$$

This constant is sharp. Rotate just the two neighboring slots attaining the minimum. Only their cut contributes and every changed off-diagonal pair is adjacent. In particular $D=0$ forces perfect alignment. This argument uses fixed spectra and also applies to bistochastic tables prior to the triangle test.

## Apply the saved BHSM data

Take the retained heavy, middle and light slots in that order. The [internal generator](../src/bhsm/interface/ae3_c2_hopf_semigroup_transport.py) has costs $k(k+2)+(a^2-1)(k-2j)^2$. The saved family weights are decreasing functions of those costs with identical projectors. Normalize each cost range to $[0,1]$. For the saved decimal shape $a=1.157054135733433$ the middle labels are $(12+36a^2)/(56+64a^2)$ and $48/(64+16a^2)$. They belong to the internal fiber. The round spatial reset is a separate geometry.

The two saved response operators are diagonal in the same slots and the raising current is the identity there. We verify the weights against both saved records. Exact arithmetic on the stored decimal shape gives the following rounded joint readings.

| $M_{11}$ | $M_{12}$ | $M_{21}$ | $M_{22}$ |
|---|---|---|---|
| 1.2387443535 | 1.1341568352 | 1.1014346937 | 1.0569988663 |

The first reaches its maximum exactly. With these coordinates the sum of off-diagonal probabilities is at most $8.378D$. The full inverse recovers the identity table and $J^2=0$. This recovers the canonical response ordering and supplies a sensitivity bound for future changes at fixed spectra.

The physical CKM matrix remains open. The [two actual left mass operators](../theory/ae31_c2_quark_channel_selector_domain.md), a normalized weak current on their common domain and the external state factors must come from the same dynamics. Changing only absolute sector prefactors cannot rotate these projectors. A proposed dressing can first be tested against the one-trace bound, then the full reconstruction and an independent CP-odd trace.
