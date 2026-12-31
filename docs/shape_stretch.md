# Can any local spatial direction supply the needed change in shape?

[Overview](BHSM_SHAPE_RESPONSE.md) · [Harmonics](deformation_basis.md) · [Calculation](../src/bhsm/systems/shape_stretch.py) · [Checks](../tests/test_systems_shape_response.py) · [History bounds](shape_history.md)

The earlier [Berger check](BHSM_BERGER_HOPF.md) left 78.56% of the squared second-order shear outside the homogeneous spaces. Here we include that remainder and the first waves. The question is whether the internal change $h=\log(a_B/a_*)$ could simply equal the change in a ratio of lengths along **any** two local spatial directions. We use the same time slice as the saved calculation. This is a necessary test of that identification.

## From harmonic coefficients to a bound at every point

In the reference orthonormal frame the spatial metric is $R^2s^2\exp Q$. For two unit reference vectors at the same point the common scale cancels. Each log length after removing the scale lies between half the least and half the greatest eigenvalue of $Q$. For their log ratio,
$$
 |\Delta\log(L_1/L_2)|\le(\lambda_{\max}-\lambda_{\min})/2
 \le \|Q\|_F/\sqrt2.
$$
The last inequality is Cauchy–Schwarz on the two extreme eigenvalues. Both direction choices may vary with position and time. Length ratios involving different points, gradients and nonlocal transport are outside the test.

Use the orthonormal reference harmonics with the normalized volume measure. At signed tensor curl $c$, the full family has dimension $d_c=c^2-4$. For any orthonormal basis $T_j$ of that family, the matrix $\sum_j T_j(x)T_j(x)^\dagger$ acts on the five-dimensional symmetric trace-free tensor space, with tensors treated as columns. Orientation-preserving isometries preserve curl. The sum is independent of the choice of basis, extends equivariantly from one point to all others and is invariant under the rotations fixing that point. A rotation-invariant fourth-rank tensor symmetric in each pair is a linear combination of the identity on symmetric tensors and the trace operation. The trace-free restriction leaves only the identity. Integrating the matrix trace gives $d_c$, so the matrix is $(d_c/5)I$ pointwise. The same evaluation norm bounds every subset of that family.

Let $E_{jc}$ be the squared norm of the coefficient vector at perturbation order $j$ and signed curl $c$. Project the saved profiles onto the two curl signs, counting each nonzero Fourier coefficient and its conjugate. Reconstruction on the original radial grid agrees to within $4\times10^{-14}$. The second-order sum agrees with the [saved squared strain](../artifacts/systems/berger_hopf.json). The tests separately evaluate the full addition matrix for both orientations and $|c|=3,4,5,6$.

On the retained field $Q=\epsilon Q_1+\epsilon^2 Q_2$ the triangle inequality gives
$$
 |h| \le \sum_{j=1}^2|\epsilon|^j\sum_c\sqrt{(c^2-4)E_{jc}/10}.
$$

| Order | Squared norm | Coefficient in the log-ratio bound |
|---|---:|---:|
| First | $5.36257\times10^{-7}$ | 0.00898220 |
| Second | 0.001319357 | 0.325318 |

The bound is 0.000053044 for amplitudes through 0.005 and 0.000122354 through 0.010. At the latter value any direct copying rule would permit only about a 0.01224% increase in a local length ratio. In contrast, the smallest symmetric log interval in the original [positive-average mass comparison](shape_history.md) extends from 0.83012 to 1.20464 times the historical internal ratio. Only the extremal mixture needs both endpoints. Broader intervals can distribute their weights differently.

The record stores the sums under `results.stretch`. The ratios of the necessary peak to the spatial bound are about 1,522 and 892 for the two specified comparisons. The argument bounds the retained polynomial at every point. It does not bound missing orders, establish a universal relation between the geometries or limit a separately evolving internal field.
