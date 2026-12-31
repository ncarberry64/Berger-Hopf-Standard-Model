# Fourth-order mean on one hypersphere

[Physical interpretation](BHSM_FOURTH_MEAN.md) · [Replay](BHSM_CONTINUE.md#continue-with-the-fourth-order-mean) · [Previous finite launch](even_response.md)

## Population conservation from the operator

Use the densitized matter convention of [the deformation solve](deformation_solve.md). The two signed occupations enter the sources with opposite signs. For each dynamical column the sign multiplies both sides of its equation and cancels. In its rotating frame write $i\dot\chi=H\chi$, $H_0\chi_0=0$. The inner product uses the reference measure because the moving volume factor is already absorbed. Equivalently the conserved number is the integral of the future-normal current on the closed slice, with orientation chosen for a positive norm. A local region exchanging flow need not have constant contents. For a real regular geometry the symmetrized Hamiltonian with its time connection is self-adjoint. Thus $\dot N=2\operatorname{Im}\langle\chi,H\chi\rangle=0$ even for a time-varying Hamiltonian. No constraint on the relative phases of the fields enters that result.

Expand $\chi=\sum_j\epsilon^j\chi_j$ and $H=\sum_j\epsilon^j H_j$. Here $H_j$ is the full coefficient including geometric cross terms. The fourth-order mean overlap $M=2\Re\langle\chi_0,\chi_{4,0}\rangle$ obeys

$$
\dot M=2\Im\langle\chi_0,H_1\chi_3+H_2\chi_2+H_3\chi_1\rangle .
$$

The $H_0$ term vanishes against the stationary state. The expectation of $H_4$ on that state is real. This last fact removes the unknown fourth-order field from **this projection only**. It does not determine the shape or phase of $\chi_4$. Calculate the displayed expression before computing the independent test $M+\|\chi_2\|^2+2\Re\langle\chi_1,\chi_3\rangle$. Its retarded value should be zero. On a finite launch subtract the initial total at the same order.

## Computation of the spatial mean

Use the single-axis, winding-five preparation of [the earlier calculation](triad_response.md), no incoming homogeneous motion, and the inherited 1432-trip history. Spatial zero means independent of the two azimuths. Latitude dependence and temporal beats remain. The ordered carrier labels are $(+1,-3,-1)$. Use signed temporal indices, with $z_{-i}=-\bar z_i$ and the negative partner of a physical field obtained by conjugation and exchange of the matter slots. Frequencies are measured on the optical slicing. A surface normal has $d\tau=Rs(1+h)\,dt$ in these units. A moving observer needs the corresponding boost. No core time is involved.

1. Reuse all twelve previously stored quadratic fields. Restore all eighteen cubic combinations $(-k,i,j)$, retaining the solved shapes, both Maxwell constraints and the four matter sidebands. The six combinations away from carrier matching still return to the spatial mean. Third spatial harmonics cannot sum with one fundamental to give zero. The cubic response norms agree with their archive within $3\times10^{-12}$ relative.
2. There are six unsigned pairs with repetition and therefore 36 ordered fourth-order mean products, 21 independent up to conjugation. Include partitions $1+3$, $2+2$, $1+1+2$ and $1+1+1+1$. Divide mixed derivatives by factorials of identical fields. With $Z_p=\sum_{j\in p}z_j$, the retarded coefficient of $M$ is the sum of the ket drives minus the corresponding bra drives divided by $Z_p$. No number is normalized after the solve. Check both the residual and its product with frequency because the divisor is small for some beats.
3. In a separate calculation use the action gradient through four input waves. The spin operator needs five variations including the field test. The kinetic term requires the cubic inverse lapse. Compute the optical length from $L^2=v^T\exp(-Q)v$ and the ray Hamiltonian from $(1+h)L-\beta\cdot v$. At every signed subproduct use its own complex frequency for the past-decaying brightness inverse. The optical stress inserts the strain test in each possible slot of the exponential. The relative trace error is below $10^{-14}$. The linear response to fourth-order fields enters once, in the mean pencil.
4. With the same gauge masks as before, solve
$$
\begin{aligned}
[M_g(Z)+E^T(D_0+\sum_l R_l/(Z-l))E]x+C^\dagger y&=-f,\\
d(Z)y+Cx&=-c .
\end{aligned}
$$
Here $f$ includes the local gravitational, electromagnetic and charged field rows and direct optical load. $c$ is the charged drive. $M_g$ includes the original fixed-spin and Maxwell field terms. Eliminate $y$, solve for $x$, and restore $y$ with both stationary spin directions retained. The overlap read from this solution is the second determination of $M$. The maximum ratio of absolute number residual to the sum of magnitudes of the mean and the three lower-order products is $1.97\times10^{-8}$ across these two resolutions. The scale of the independent operator check is the sum of absolute drive and interference contributions. Its maximum relative defect is $4.32\times10^{-10}$.

The proper-volume correction relative to the reference volume is the integral of $3S^2u_4+6Su_1u_3+3Su_2^2+3u_1^2u_2$ divided by the integral of $S^3$. The fourth-order coefficients at the reference section are $3.71\times10^{-10}$ and $3.39\times10^{-10}$ at the two resolutions. The corresponding quadratic coefficients are $-4.96\times10^{-11}$ and $-4.74\times10^{-11}$. This is another warning about truncation at full reference amplitude. The free dilation in the [preceding study](even_response.md) has not been eliminated from the operator.

## What the initial displacement changes

The earlier positive canonical displacement and the retarded particular solution are different histories. To compare them at the same perturbative order, expand the canonical auxiliary displacement in intensity. Write $I_1$ for the linear brightness, $v_1$ for the three primary vertices in rotating coordinates and $\mathcal A$ for the existing bilinear transport operator. With the earlier displacement generator $P=i v_1(0)/(z-K)$, initialize $I_2=\mathcal A(I_1,P)/2$ and the direct cubic brightness $I_{3d}=\mathcal A(I_2,P)/3$. Advance their source terms $\mathcal A(I_1,v_1)$ and $\mathcal A(I_2,v_1)$. The primary field contribution to the cubic brightness is already in the pencil.

The quadratic particular fields are unchanged to this order by the original projected preparation. Start the cubic pencil correction at zero. Subtract the known retarded particular solution and integrate the remaining linear system. The difference in optical forcing is the canonical cubic stress less its retarded resonant counterpart. The other direct and mixed cubic terms are retained in the particular solution. The second-order optical preparation of the even field drives still follows the old convention. This is a test of that approximation through fourth order, not an all-order initialization of one physical distribution.

For each physical cubic shape change $\delta x_3$, compute the change of the mean drive from $H_1\delta\chi_3+H'[\delta x_3]\chi_1$, including the signed sidebands and linear Gauss response. All other lower shapes cancel in the difference. Compare the original projected update, the full mean drive on those projected shapes, and the full drive including the six extra cubic responses. The original projected update computes the change of the pair drive due to the diagonal least-squares readings of the cubic charged columns. At order 16 and time 2 the old projection gives $(-16.89,4.342)\times10^{-6}$ at step 0.125. The previous finite launch at one eighth, divided by the fourth power of its fraction, gave $(-16.84,4.332)\times10^{-6}$.

The abrupt cubic start violates the nonlinear initial constraints. In direct time quadrature the initial layer leaves an apparent error that does not disappear with the tested step refinements. At order 24, step 1/64, the ordinary integral has the residual $(8.89\times10^{-6},-1.01\times10^{-7})$. The peak norm of the transient stage coefficients increases from about 0.69 to 41 across refinements. The initial layer cannot be interpreted as a regular physical pulse.

An independent integration advances the products with each conjugate primary factor already included. For $iG\dot x=Hx+f$ and $X_i=e^{i\bar z_i t}x$ the operator is $H-\bar z_iG$ and the drive is $e^{i\bar z_i t}f$. Contract those solutions directly with the stationary matrix elements. No endpoint norm appears in this integral. The order-24 number residual falls to $(3.24\times10^{-9},-1.10\times10^{-10})$ at step 1/64. Checking only the interval 0.5 to 2, the ordinary integral has errors below $3\times10^{-11}$ at this step. A smooth constraint-compatible preparation remains necessary. All steps and both quadratures are stored.

## Shape changes and phase bounds

Compare averages over $[0,2\pi]$ and $[2\pi,4\pi]$. Integrate the squared shear $\operatorname{tr}Q^2$, the squared departure of signed proper charge density $\rho_{\rm can}/s^3$ and the squared change of the normal-frame fields $s^{-2}\exp(Q/2)(D,B)$ in the same symmetric coframe. Use $s^3d\mu$ for each integral and the prepared configuration as reference. These are contrasts on identified slices. The electromagnetic contrast is not the energy of the entire system.

Writing $a$ for the three complex initial amplitudes and $U_{ij}=a_i a_j$ for the six unordered pairs, each average or difference has the form
$$
a^\dagger G a+U^\dagger J U+O(\|a\|^6).
$$
A product of frequency $Z$ carries the averaging factor $(e^{-2\pi iZ}-1)/(-2\pi i Z)$ and a further $e^{-2\pi i Z}-1$ for the difference. Odd powers cannot contribute to the integrated spatial mean. The local contrast starts at first order, so only the first three field orders enter its square through order four. The mean response just computed can first drive the primary amplitudes at fifth order. The contrast test is an independent test on the same lower-order solution.

For all complex mixtures, lift $G$ to a six-dimensional matrix with $U^\dagger \mathcal L(G) U=\|a\|^2 a^\dagger G a$. The minimum eigenvalue of $J$ relative to $\mathcal L(G)$ bounds the quartic correction. All three circuit differences in the truncation are positive for any nonzero mixture of norm at most 0.005 times the reference norm at both orders. This conservative bound enlarges the space of pair products. The quadratic charge and shear results reproduce the [earlier circuit calculation](replacement_balance.md).

For the surrounding mixtures put $|a|=s_0(b_1,v b_2,w b_3)$ componentwise with positive reference magnitudes $b$. Take $0.68\le v\le1.04$, $0.55\le w\le1.21$, enclosing even the combinations of separate extrema of the sampled older orbit. Split each axis into 60, then 120 intervals. In every cell bound each diagonal term by its sign and the smallest and largest squared magnitude. Bound the off-diagonal terms by twice the sum of their absolute values times the maximum product magnitudes. This covers the continuous cells and all phases, including relative motion of the harmonics. The bounds use floating-point coefficients with no continuum error certification.

Call the resulting quadratic and quartic bounds $g_\pm,j_\pm$. For shear $g_->0$, $j_+<0$. An equal adjacent average requires $s_0^2\le g_+/(-j_+)$. For either other measure the fractional change remaining relative to its own positive quadratic growth is at least
$$
1+\frac{g_{+,\rm shear}}{-j_{+,\rm shear}}\frac{\min(0,j_{-,\rm other})}{g_{-,\rm other}}.
$$
The 120-interval lower bounds for charge and electromagnetism are respectively 3.59% and 2.95% at order 16, 4.77% and 4.33% at order 24, rounded down. Both coarser bounds are also positive. The conclusion concerns adjacent circuit averages on this history. An oscillation that exchanges strength across many circuits need not satisfy this condition.

## Limits of the solve

The retained field equations have maximum componentwise scaled residual below $3\times10^{-15}$, using the sum of absolute contributions with floor one. Absolute residuals on individual unweighted coefficients can be substantial. At order 24 the largest retained residual is 0.00298, Maxwell residual $1.50\times10^{-5}$ and matter residual $1.05\times10^{-8}$. The omitted uniform lapse and rotation checks reach 67.33, 1.34 and 51.39 at unit monomial weight. At the reference section their summed residuals have magnitudes below $6\times10^{-11}$ due to small amplitude factors and cancellations. The weighted fourth-order coefficient of relative optical inventory is about $6.33\times10^{-16}$ there. The linear induced angular brightness of the spatial mean has vanishing orbit average, so only the direct optical terms enter this inventory check. Unweighted optical inventory errors remain in the records. The weak independent dipole row near $-3$ persists.

These diagnostics leave the continuum limit, independent longitudinal equations at fourth order, regular constrained formation, full energy and angular momentum balance, the other axis and a nonperturbative positive finite return open. Conservation of two prescribed matter norms cannot verify the physical identification of the seed or establish the Standard Model.
