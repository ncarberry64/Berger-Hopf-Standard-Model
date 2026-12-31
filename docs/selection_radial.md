# A radial disturbance can return without restoring the original state

[Selection study](BHSM_SELECTION.md) · [Stationary charged paths](circulation_moving.md) · [Electric handedness](selection_twist.md) · [Calculation](../src/bhsm/systems/selection_radial.py) · [Checks](../tests/test_systems_selection_radial.py)

**After a small broadening, the net charge stays concentrated and the moving pair excites a transverse electric field. Its handedness changes sign. At the end of the comparison the state almost repeats the initial disturbance. It stays about as far from the stationary state as when it started.**

The background uses the [existing stationary reconstruction](circulation_streams.md), including its conformal scale and neutral streams. These are held fixed throughout this test. We do not reconstruct new streams after perturbing the charge. The changed stress does not in general satisfy the old gravitational constraints. This tests the matter and electromagnetic response at fixed geometry, without gravitational recovery or angular exchange with the parent.

## Keep the same angular paths and allow the density to move

Use $n=5$ and the same spatial basis. Allow complex amplitudes in the added column $c$. For the vacancy, conjugate **the basis coefficients**, keep the basis phases, exchange the two angular planes, and apply $Y\otimes\sigma_3$ as in the stationary solution. This choice follows the negative-energy partner in forward time. The reduced charge Hamiltonian is real. Plane exchange and the constant spinor transformation change the sign of the spatial and mass terms and exchange the sign of the odd scalar potential. Thus if $i\dot c=Hc$, the transformed conjugate obeys its own forward equation. The added and subtracted columns remain orthogonal by their angular dependence.

Let $U,D$ denote the two mass columns of the upper and lower amplitudes, with the explicit angular factors and the lower component's $i$ stripped off. The density is $f=U^\dagger U+D^\dagger D$. In [the angular current formula](circulation_moving.md), replace each real bilinear by the real part of its Hermitian extension. Radial motion becomes possible through

$$
 j_r=2\operatorname{Im}(U^\dagger Z D),\qquad
 J_r(y)=j_r(y)+j_r(1-y),\qquad \rho=f(y)-f(1-y).
$$

The radial unit vector points toward increasing $y$. The added state's angular current and the vacancy's reversed motion add with their respective charge signs. The total second angular component is the reflection of the first. The scalar potential $V$ is odd about $y=1/2$. The angular vector potential is
$A=y p(y)\,d\phi_1+(1-y)p(1-y)\,d\phi_2$.

Write $H_b$ for the charged Hamiltonian with the fixed mass profile and zero electromagnetic potentials. Let $V_k$ and $P_k$ denote its matrix derivatives with respect to one scalar and one angular expansion coefficient. Use the real orthonormal basis with weights $1$ for the scalar and $y$ for $p$. Then in the phase frame of the stationary eigenvalue $E_0$,

$$
 \begin{aligned}
 \rho_k&=2c^\dagger V_k c,\qquad v_k=\lambda\rho_k/[4k(k+1)]\quad(k\ \text{odd}),\\
 j_k&=-c^\dagger P_k c,\qquad \ddot p_k+4(k+1)^2p_k=\lambda j_k,\\
 i\dot c&=\left[H_b+\sum v_k V_k+\sum p_kP_k-E_0\right]c .
 \end{aligned}
$$

The scalar factor two accounts for the odd reflected source. The reflected vector coefficient is already included in $P_k$. These equations carry the wave history and recompute Gauss's field from the changing charge. The time derivative of the longitudinal field is checked directly against $-\lambda J_r$.

## Compare two preparations and a frozen control

Diagonalize the stationary one-particle operator. Above the selected eigenvalue, choose the eigenvector $c_1$ with largest overlap with the first excited **upper** Jacobi basis vector. Its squared overlap is 0.87495 and its energy gap is 2.00004392047. The first excited label refers to the upper polynomial degree. Another mass and spin combination lies closer in energy. Choose the sign that moves more of the added density into $y<1/2$. Start at

$$
 c(0)=\sqrt{1-\epsilon^2}\,c_0+\epsilon c_1,\qquad
 p(0)=p_{\rm stationary},\qquad \dot p(0)=0 .
$$

Set $V(0)$ by the new Gauss constraint. No incoming transverse electric wave is supplied. The two amplitudes $1/32$ and $1/64$ test the same broadening at two sizes. The energy increases by 0.00390720 and 0.00097680 respectively. No preparation mechanism is claimed.

For the control keep both potentials at their stationary values. In that auxiliary calculation the same launch has exact solution $\sqrt{1-\epsilon^2}\,c_0+\epsilon e^{-i(E_1-E_0)t}c_1$. This control suppresses the response including the instantaneous change of Gauss's field. It does not satisfy the changing Maxwell source. Since the gap is close to two, the control nearly repeats after $2\pi$ even in the absence of feedback.

For normalized vectors use the ray distance $\min_{|\zeta|=1}\|c-\zeta b\|_2$. The charge column below is the excess of the added charge over its compensation in $y>1/2$. The dipole is $\int(y-1/2)\rho\,dy$.

| Sampled over $0\le t\le2\pi$ | $1/32$ | $1/64$ |
|---|---:|---:|
| Net charge range | 0.962086 to 0.974746 | 0.965479 to 0.971812 |
| Minimum dipole | 0.699471 | 0.706917 |
| Distance to stationary ray at launch | 0.03125381633 | 0.01562547689 |
| Distance to stationary ray at end | 0.03125381632 | 0.01562547689 |
| End distance to disturbed launch | $9.708\times10^{-6}$ | $4.856\times10^{-6}$ |
| Same distance with frozen fields | $8.620\times10^{-6}$ | $4.311\times10^{-6}$ |
| Largest distance between live and frozen rays | $3.466\times10^{-6}$ | $1.704\times10^{-6}$ |
| Largest absolute difference in net charge | $6.51\times10^{-7}$ | $3.50\times10^{-7}$ |

The larger disturbance falls slightly below 0.70 in dipole. The [conditional duration bound](selection_twist.md) uses a continuous dipole floor and a specified angular direction sector. Sampled dipoles alone do not verify those assumptions.

## Follow the transfers

The conserved energy in the fixed optical comparison is

$$
 \mathcal H=2c^\dagger(H_b+\sum p_kP_k)c+
 \frac{\sum 4k(k+1)v_k^2}{2\lambda}
 +\frac{\sum(\dot p_k^2+4(k+1)^2 p_k^2)}{\lambda}.
$$

The longitudinal energy includes Gauss's interaction once. The transverse energy contains both reflected angular components. Its derivative is $2\sum j_k\dot p_k$. At the larger disturbance the transverse energy varies by $-2.865\times10^{-5}$ to $+2.661\times10^{-5}$ relative to launch and ends within $1.2\times10^{-11}$ of its initial value. The transverse electric energy peaks near $1.325\times10^{-6}$. The projected current stays between 1.99950 and 1.99952. The field transfers energy back and forth while the added energy remains in the system.

The first mechanical angular inventory of the pair is $n\|c\|^2-\int yp\rho\,dy$. Its field contribution from the Poynting flux is $-\int 2\sqrt{y(1-y)} E_r (yp)'dy/\lambda$. Gauss and integration by parts make this equal to $+\int yp\rho\,dy$. At the larger disturbance the field contribution ranges between 0.001323 and 0.001406. The total remains five and the reflected total remains minus five. Both numbers are angular sector labels. This test excludes paths that change them.

## A generated electric response with changing handedness

The angular electric coefficients are $a=-\dot p$ and $b(y)=a(1-y)$. The electric component along the surviving phase at $y=1$ takes both signs. On that circle the remaining components vanish by symmetry, so a sign change crosses zero. The integrated electric curl pairing also takes both signs. The following two samples of the larger disturbance check the **full spatial profile** in greater detail.

| Optical time | Sign of $E\cdot\operatorname{curl}E$ everywhere | Lower bound on its magnitude | Change of angular direction from $y=0$ to $1$ |
|---|---:|---:|---:|
| $\pi/4$ | Positive | $3.10\times10^{-8}$ | $5\pi/2$ |
| $23\pi/64$ | Negative | $5.79\times10^{-11}$ | $-3\pi/2$ |

Use the [contact identity](selection_twist.md#a-local-measurement) for $f_e=ya$ and $g_e=(1-y)b$. For each numerical sample, freeze the represented binary amplitudes multiplying the angular Jacobi basis. Evaluate $2(g_e f_e'-f_e g_e')$ as a rational polynomial. By reflection its sign on the first two quarters determines its sign everywhere. The Bernstein coefficients after restriction to those quarters give the displayed floors. This is an exact spatial check of two finite trial fields at numerical times.

To count direction changes use the continuous argument of $g_e+i f_e$. Its derivative has the sign of the pairing. The angular coefficient $a$ has two interior roots at the first sample and one at the second. For the lower bound count opposite signs between consecutive values at $0,1/2,1$. For the upper bound the Bernstein sign variations count possible positive roots after substituting $y=x/(1+x)$ and clearing the denominator. The two counts agree. Each interior root crosses a multiple of $\pi$ in the argument. The endpoint axes contribute another $\pi/2$. This count describes the electric field, independently of the unchanged phase power five. Neither sample lies in the simple $+\pi/2$ sector.

## Scope and resolution

The primary calculation uses degree 12 for the upper Jacobi series, 11 for the lower and 31 angular potential coefficients. DOP853 advances the canonical system with relative tolerance $10^{-10}$, absolute tolerance $10^{-14}$ and 1,025 reported times. Energy, norm, total angular and longitudinal Ampere discrepancies stay below $10^{-9}$ on these samples. Increasing the upper degree to 16 and tightening tolerances by ten changes the monitored larger-disturbance histories by less than $10^{-9}$ at matching times. These checks do not enclose the exact time-dependent solution. The small recurrence error and the change of electric hand describe a finite experiment with two angular symmetries. They do not establish stability against other perturbations or a mechanism that selects this state.