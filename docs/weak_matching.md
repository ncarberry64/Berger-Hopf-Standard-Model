# When do all charged currents see one weak scale?

[Weak study](BHSM_WEAK.md) · [Calculation](../src/bhsm/systems/weak_matching.py) · [Tests](../tests/test_systems_weak_matching.py)

The [intrinsic AE3.1 action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) contains the scalar gradient and the left lepton current. In a conditional local tree limit these fix the charged exchange strength in units of the scalar amplitude. The same result extends to quark doublets **if** the [retained generators](../src/bhsm/interface/bhsm_standard_model_gauge_vertices.py) couple to the same connection with the same normalization. This extension tests the representation. The AE3.1 lepton term alone supplies no quark dynamics.

## Count the active currents

Use the [retained left-Weyl multiplets](../src/bhsm/interface/particle_chirality_anomaly_normalization.py), including the optional neutral singlet. Lift the weak generator entries to exact half-integers and use the rational hypercharges. In each multiplet
$$
 T_\pm=T_1\pm iT_2,\qquad T_- = T_+^\dagger,\qquad
 [T_+,T_-]=2T_3,\qquad [T_3+Y,T_+]=T_+.
$$
The nonzero elements of $T_+$ have value one. The three colors of the quark doublet and the lepton doublet each supply one such element per family. The conjugate singlets supply none. With three family copies this gives 12 weak-basis currents, each with a conjugate. The trace of $T_3^2$ is six. These counts carry no assertion about the physical generation selection or flavor mixing.

## Vary the same scalar twice

Let $v>0$ be dimensionless in one common system of units. Set $H=v e_2/\sqrt 2$, $e_2=(0,1)^T$. Use unscaled connections in the order $W_1,W_2,W_3,B$, with doublet generators $t=(T_1,T_2,T_3,I/2)$. The positive static quadratic form from $|DH|^2$ has Hessian
$$
 \frac{H_{ab}^{(2)}}{v^2}
 =\operatorname{Re}[(t_a e_2)^\dagger t_b e_2]
 =\frac14\begin{pmatrix}1&0&0&0\\0&1&0&0\\0&0&1&-1\\0&0&-1&1\end{pmatrix}_{ab}.
$$
Only the charged block enters the inverse. The neutral sum is null. Neither a photon residue nor a physical pole follows from this static matrix.

Write $J_a^\mu=\sum_i\bar\psi_i\gamma^\mu P_L T_a\psi_i$ and $J_\pm=J_1\pm iJ_2$, with $P_L=(1-\gamma_5)/2$. Completing the square for the two real charged connections gives the effective Lagrangian in the convention with positive vector mass term
$$
 \mathcal L_{\rm eff}
 =-\frac{J_1^2+J_2^2}{2(v^2/4)}
 =-\frac2{v^2}\,J_+\cdot J_- .
$$
The currents here are even bilinears at tree level. Each of the $12^2$ ordered pairs in the product has coefficient magnitude $P=2/v^2$. The sum counts both orientations of a transition. Adding a second copy of the conjugate would double count. In the convention using $1-\gamma_5$ at each vertex, the magnitude is $P/4=c_F/\sqrt2$. Hence
$$
 \sqrt2\,c_F v^2=1,\qquad c_F^2 v^4=\tfrac12.
$$
This holds in the local zero-momentum limit if the transverse inverse is $v^2/4+K_2 q_E^2$ with finite $K_2>0$ in Euclidean momentum. Rescaling to a canonical connection multiplies the source twice by $1/\sqrt{K_2}$ and the inverse propagator by $1/K_2$. The ratio at zero momentum is unchanged. On a compact carrier a lowest nonzero spatial eigenvalue can leave a kinetic term in the inverse even at zero frequency. Applying the formula there requires a separate limit. Direct contact terms, loops and noncanonical external currents can also change this matching.

## Work backward from a common coefficient

Consider several charged modes after all constraints have been removed. Assume the two real components have identical positive static blocks and identical real source weights. Keep the doublet entry and its unit current coefficient fixed. Write
$$
 A=\frac{H^{(2)}}{v^2}=
 \begin{pmatrix}1/4&b^T\\b&C\end{pmatrix},\qquad
 E=(\mathbf 1,B),
$$
where $\mathbf 1$ is a column of ones and each row of $E$ couples a current to the modes. All entries are in the same physical basis. Set $S=C-4bb^T$ and $R=B-4\mathbf 1 b^T$. Eliminating the first coordinate gives a positive Schur complement $S$ and the exact matrix of coefficients
$$
 v^2 P=\tfrac12 E A^{-1}E^T
 =2\mathbf 1\mathbf 1^T+\tfrac12 R S^{-1} R^T.
$$
Two distinct conditions follow.

* **A common value** for all ordered pairs holds exactly when all source rows agree. Indeed $v^2(P_{ii}+P_{jj}-2P_{ij})$ is half the squared $S^{-1}$ norm of the row difference $B_i-B_j$.
* **The original doublet value** for all pairs holds exactly when $R=0$. Any common nonzero residual raises the common value. The correction is positive semidefinite, so its off-diagonal entries can still be negative.

For a test with $b=1/8$ and $C=1$ we get $S=15/16$. These are exact algebra checks, with no inference of extra physical particles.

| Extra source entries | $v^2P_{11}$ | $v^2P_{22}$ | $v^2P_{12}$ |
|---|---|---|---|
| $1/2,1/2$ | $2$ | $2$ | $2$ |
| $0,0$ | $32/15$ | $32/15$ | $32/15$ |
| $0,1$ | $32/15$ | $32/15$ | $28/15$ |

The last case passes a comparison of self-couplings and fails the transition test. A physical check must use all relevant pairings after accounting for flavor rotations. The proof assumes positive reduced modes and a specific scalar entry. A change of that entry, an unremoved constraint, a direct contact term or a massless charged mode requires a fresh calculation.

The [single dimensional map](../src/bhsm/interface/universal_gf_scale.py) still needs a frozen $c_F$ and a common background. The conditional ratio above fixes neither the dimensionless amplitude $v$ on the physical history nor the matching from the AE3.1 tree sector to the AE2 requirements. No calibration is performed.
