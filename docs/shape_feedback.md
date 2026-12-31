# Could a local response remove the growing disturbance?

[Overview](BHSM_SHAPE_RESPONSE.md) · [Frequency test](../src/bhsm/systems/shape_border.py) · [Scalar exchange](../src/bhsm/systems/shape_field.py) · [Independent checks](../tests/test_systems_shape_response.py) · [Saved results](../artifacts/systems/shape_response.json)

A uniform internal parameter cannot couple linearly to the first angular waves of the symmetric state. Its integrated [mass source](shape_trace.md) has no first harmonic after averaging. For a local response, there are two separate issues. How large must a change in the equations be to eliminate growth? How large is one return through the shared scalar field already present in BHSM?

## A frequency disk that lies entirely in the growing region

Use the original finite [constrained pencil](coupled_response.md) $A(z)=zG-H$, including the same scaling of every row and column. Restore the previously identified growing column $w$ at $z_0=-1.000276683971+0.001127600351595i$. Let $\rho=10^{-4}$. Every frequency in $|z-z_0|\le\rho$ has growth at least $0.00102760035$ in optical time. The disk sets a conservative test for persistence. The boundary of the disk is unrelated to the surface of zero charge.

Set $c=\bar w/\|w\|$ and add one row and column,
$$
 B(z)=\begin{pmatrix}A(z)&c\\c^T&0\end{pmatrix},\qquad
 B(z_0)^{-1}=\begin{pmatrix}T&u\\v^T&g\end{pmatrix}.
$$
The pairing is a transpose. The estimates treat the two sides separately. In the matrix 2-norm, using the Frobenius norm as an upper bound where convenient, the numerical checks at the center meet these conservative limits
$$
 \|G\|<1.01,\quad \|T\|<6300,\quad \|u\|,\|v\|<1.01,\quad
 |g|<2\times10^{-6},\quad |v^TGu|>0.62,\quad
 \|TGu\|,\|v^TGT\|<500.
$$

Write $\delta=z-z_0$. The inverse exists throughout this disk because $d=1-\rho\,6300(1.01)=0.3637>0$. From the inverse of $I+\delta TG$ the lower-right entry is
$$
 g(\delta)=g-\delta v^TG(I+\delta TG)^{-1}u .
$$
On the circle the leading term $-\delta v^TGu$ has magnitude at least $0.62\rho$. The rest has magnitude bounded by
$$
 2\times10^{-6}+\rho^2(1.01)^2\,500/d
 <1.603\times10^{-5}<0.62\rho.
$$
Consequently the inverse corner has one zero counting multiplicity, by Rouché's theorem. The cofactor identity $g(\delta)=\det A(z)/\det B(z)$ transfers that count to $A$. The updated off-diagonal blocks of $B^{-1}$ have norm at most $1.01+\rho\,500/d$. Taking the Schur complement of the inverse corner bounds
$$
 \sup_{|\delta|=\rho}\|A^{-1}\|\le
 \frac{6300}{d}+\frac{(1.01+\rho\,500/d)^2}
 {0.62\rho-2\times10^{-6}-\rho^2(1.01)^2\,500/d}<45961 .
$$

For any correction $E(z)$ analytic throughout the closed disk with boundary supremum less than the reciprocal bound, $A+tE$ is invertible on the circle for every $0\le t\le1$. The count of interior zeros remains one. Thus **a correction smaller than $2.1757\times10^{-5}$ cannot remove the growing root** in these coordinates. Exceeding this value need not remove it. A new singularity inside the disk, a change of state space, an independent constraint or a different background can invalidate a proposed use of this result.

The inequalities above give a conditional mathematical implication. The center check uses the saved 2,149-dimensional projection and ordinary double precision. For a computed inverse $Y$ with $\|I-BY\|\le e<1$, its error is at most $\|Y\|e/(1-e)$, with the same bound using a single row norm for that row. The script inflates the measured residual by a floating-point allowance and propagates these estimates before checking the displayed inequalities. This numerical check supplies neither an interval enclosure of the input matrices nor a bound on the discarded harmonics.

## The direct mass channel

Let $L$ be the derivative of the fractional-mass source $J=\mu Fs\,m$ with respect to the scaled first-wave unknowns. With $m$ the signed mass bilinear, its action is
$$
 Lx=\mu S\,\delta m+\mu m_0(u+S h).
$$
Here $u,h$ denote the scale and lapse variations. Use the normalized radial quadrature for the signal norm. Both angular signs of both charged columns enter $\delta m$. Reconstructing the first harmonic from $Lw$ agrees with the independent product expansion to relative error below $10^{-12}$. The norm of this matrix is 0.00153755. Multiplying by the [internal logarithmic slope](shape_trace.md) gives 0.00294848 for $L_b$.

If a local change of the log internal shape acted only through this vertex, its reciprocal correction would have the form $\pm L_b^T C(z)L_b$ in orthonormal profile coordinates. $C$ maps conjugate force to shape. For an analytic response and unchanged background, eliminating the root through this channel alone would require $\sup\|C\|\ge 2.50$ in the chosen normalization. For a fractional mass response directly, the corresponding necessary value is 9.20. These values change with coordinate scaling and do not specify a physical stiffness. Use them to test an independently derived response.

## One exchange through the radial Higgs field

The [intrinsic lepton action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) has a shared neutral radial degree of freedom. Use the [earlier comparison normalization](shared_higgs.md) $H^0=v(1+\chi)/\sqrt2$, $vR=1.5\sqrt2/Y_\tau$, $W=2\pi^2(vR)^2$, $M^2=2\lambda_H(vR)^2$. The example reuses the existing $\lambda_H=1/8$ control. It describes only a real radial variation. The neutral phase, additional gauge responses, loop effects and formation are outside this exchange.

In the [moving optical metric](deformation_gravity.md) the quadratic radial action with linear source is
$$
 \frac W2\int\left[
 \frac{s^2}{F}(\dot\chi-\beta\cdot\nabla\chi)^2
 -Fs^2\nabla\chi^T e^{-Q}\nabla\chi
 -Fs^4M^2\chi^2\right]-\int J\chi .
$$
Use the original unit spatial measure and optical time. The fields are the previously calculated ones, with no added current. In a scalar harmonic basis define $P(z)$ by the weak form
$$
 \langle f,P(z)x\rangle=\int S^2\nabla\bar f\cdot\nabla x+
 (M^2 S^4-z^2 S^2)\bar f x .
$$
The first angular sector has $-\Delta\ge3$ on the reference sphere. Therefore the real part of $P$ is bounded below by $3\min S^2-\sup|z|^2\max S^2>1.999$ there even if the positive mass term is dropped. For **only** the direct $L$ coupling this bounds the correction by $1.36\times10^{-12}$ for all positive quartics in this normalization.

To include the response of the scalar equation itself to a moving geometry, solve the static equation $P(0)X_0=-J_0$ in the mean sector with $X_0=W\chi_0$. Keep the tiny displacement separate from one. Use the angular vertex $V(z)x=Lx+\delta P(x)X_0$, with the extra terms given by
$$
 \int\bar f\left[iz S^2\beta\cdot\nabla X_0
     +M^2(S^4h+4S^3u) X_0\right]
 +\nabla\bar f\cdot[(S^2h+2Su)I-S^2Q]\nabla X_0 .
$$
The sign of the shift term follows from the $+iz$ derivative of the test. The opposite angular sector and opposite test frequency give the transpose in the chosen real radial basis. Solve $WP(z_0)\chi_1=-V(z_0)w$. The returned source is $V(z_0)^T\chi_1$. The matrix added to $A$ by this exchange is $V^T P^{-1}V/W$.

Across the disk use $\|V(z_0)\|_F+\rho\|V'\|_F$ for the vertex bound and $\lambda_{\min}(K+M^2D)-(|z_0|+\rho)^2\|U\|$ for the scalar lower bound, with $K,D,U$ the gradient, fourth-power and second-power scale forms in $P$. At 46 radial functions the static mean fractional response is $-6.386\times10^{-18}$, the first harmonic has norm $3.798\times10^{-18}$ per unit amplitude and the matrix correction is at most $3.27\times10^{-15}$. Multiplication by the resolvent bound gives less than $1.51\times10^{-10}$. The 24, 34 and 46 profile checks are stored in `results.scalar.example.scan`.

This example measures the reciprocal exchange term on the existing state. A fully changed stationary solution would also alter the occupied columns, other second variations of the action, gravity, constraints and the passing population. Those changes are excluded from this estimate. The conclusion about a growing root applies to the retained pencil and the stated analytic addition. Any physical extension still has to satisfy the [unused spatial equation](deformation_return.md), conservation laws and the new equilibrium conditions.
