# When does the difference return after a disturbance?

[Study](BHSM_MOVING_BOUNDARY.md) · [Incident paths](boundary_stream.md) · [Recovery calculation](../src/bhsm/systems/boundary_recovery.py) · [Launch](../src/bhsm/systems/boundary_launch.py) · [Independent tests](../tests/test_systems_moving_boundary.py)

## Separate local renewal from return through the parent

Assume stationary injection with the saved reference intensity. A path currently present remains in the population for an additional time $L$ with survival probability $W(a)=\Pr(L>a)$. The remaining time is independent of position, direction, scattering and field perturbations. Departures carry the perturbation away and replacements have the reference distribution. This is a model of local exchange with a reservoir. The [closed comparison](boundary_echo.md) shows what can happen when outgoing histories return.

For example, a fixed total stay $b$ with uniform ages gives $W(a)=(1-a/b)_+$. Memoryless departure at rate $\rho$ gives $W(a)=e^{-\rho a}$. Use $0<T=\int_0^\infty W(a)\,da<\infty$. Each expression below is linear in the perturbation and per unit reflected fraction at fixed residence law. This limit gives no uniform approximation for arbitrarily long residence as the reflection fraction changes.

A contribution created at time $t-a$ survives today with weight $W(a)$. From the [source after flight](boundary_stream.md) and the [previous ray modes](transfer_band.md),
$$
 \begin{aligned}
 U(t)&=(B,P)(t)=\int_0^\infty W(a) S_{\Omega(t-a)}(a)\,da,\\
 r(t)&=-\int_0^\infty W(a)\frac{\sin(Na)}{N}
 \left[C_V^T\omega(t-a)+C_T^T d(t-a)\right]\,da .
 \end{aligned}
$$
Use only the interval since launch for zero prior disturbance and a newly active face. Here $N$ is diagonal with frequencies $2,4,\ldots,2J$ and their retained multiplicities. The sine kernel solves the previously derived free ray oscillator with an impulsive force. Multiplying both histories by the same survival function follows by averaging the surviving cohorts. Prescribed initial perturbations supply separate homogeneous terms. There is no pulse schedule and no matching to a target oscillation phase.

Write $x=(r,d/\sqrt\gamma)$ and define
$$
 H=\begin{pmatrix}N^2+C_V^TA C_V&\sqrt\gamma C_T^T\\
 \sqrt\gamma C_T&\Lambda^2\end{pmatrix},\qquad
 G=\begin{pmatrix}A C_V&0\\0&\sqrt\gamma I\end{pmatrix},\qquad
 O=[A C_V,0] .
$$
Then $(\omega,d)=(AB,0)+Gx$ and $D=c^TAB+z^Tx$ with $z=O^Tc$. The implementation reuses the [same modes](../src/bhsm/systems/transfer_band.py) and checks their free frequencies after removing the shift contribution.

## A steady sign bound without choosing the lifetime

At the [selected speed](boundary_drag.md), let $S_\ell=S_\ell(\Omega_*)$. Write $U_*/T=\sum h_\ell S_\ell$, where $h_\ell=\int W(a)\cos(2\ell a)\,da/T$. Thus $h_0=1$ and $|h_\ell|\le1$. For a constant field the ray compliance at frequency $k$ is
$$
 m_k=\int_0^\infty W(a)\frac{\sin(ka)}k\,da
     =\frac{1-\mathbb E\cos(kL)}{k^2}\in[0,2/k^2].
$$
Replace $N^2$ in $H$ by $\mathrm{diag}(1/m_k)$ to form $H_W$. Remove a ray coordinate if $m_k=0$, equivalently take its stiffness to infinity. The steady solution is $x_*=-H_W^{-1}G^TU_*$. With $P_r$ the projector onto the ray block, the weakest possible stiffness is bounded below by
$$
 H_W\succeq H_{\min}=H-\mathrm{diag}(N^2/2,0).
$$
The computed minimum eigenvalue of $H_{\min}$ exceeds $1.9$ in every order below. Put $b_\ell=c^TA(S_\ell)_{\rm angular}$. Applying Cauchy–Schwarz in the inverse stiffness norm gives
$$
 \frac{D_*}{T}\le b_0+\sum_{\ell>0}|b_\ell|
 +\sqrt{z^TH_{\min}^{-1}z}
 \sum_{\ell\ge0}\sqrt{(G^TS_\ell)^T H_{\min}^{-1}(G^TS_\ell)} .
$$
The bound uses all allowable survival laws at once. It establishes a sign for the **steady solution** of these finite systems. It gives no general rate of approach.

| Highest degree | Upper bound on $D_*/T$ | $D_*$ for exponential survival with $T=\pi$ | Slowest decay rate at that mean |
|---:|---:|---:|---:|
| 3 | $-2.30596\,10^{-5}$ | $-0.00057184947$ | 0.0008451 |
| 5 | $-2.18690\,10^{-5}$ | $-0.00057184874$ | 0.0005251 |
| 7 | $-2.14975\,10^{-5}$ | $-0.00057184875$ | 0.0003511 |
| 9 | $-2.13348\,10^{-5}$ | $-0.00057184875$ | 0.0002498 |

At degree nine the direct value before field response is $-0.00068938064$. The coupled response reduces its magnitude by about 17%. The small change with degree in the steady diagnostic does not establish a uniform decay rate. All numerical margins refer to ordinary floating point calculations in the [record](../artifacts/systems/moving_boundary.json).

## Recovery with constant replacement probability per unit time

For $W=e^{-\rho a}$ the Laplace transform of the ray kernel is $1/[(s+\rho)^2+k^2]$. Therefore
$$
 x''+2\rho P_rx'+H_\rho x=-G^TU,\qquad H_\rho=H+\rho^2 P_r .
$$
The strains receive no independent damping. At constant $U_*$ put $q=x-x_*$. The positive disturbance energy satisfies
$$
 E_q=\tfrac12(\|q'\|^2+q^TH_\rho q),\qquad
 E_q'=-2\rho\|P_r q'\|^2 .
$$
A mode of nonzero real frequency with no loss would have to be entirely in the strain block. The smallest singular value of the ray to strain coupling exceeds 1.32 in the tested orders, so the ray equation excludes such a mode. Positive stiffness excludes a zero mode. The finite homogeneous system thus decays for every $\rho>0$. With a returning face speed the source tends to its steady value by integrability of $W$. Convolution with the stable finite response then gives the same limit.

For a fixed supply, let $\chi=z^TH_\rho^{-1}z$. Then $|D-D_*|\le\sqrt{2E_q\chi}$. The least energy to reach $D=0$ is $E_0=D_*^2/(2\chi)$. Reverse the measured difference with zero velocity and least displacement energy by taking
$$
 q(0)=-2D_* H_\rho^{-1}z/\chi,\qquad E_q(0)=4E_0 .
$$
For $J=9$, $\rho=1/\pi$, $E_0=0.00932288$ and the reversal costs $0.03729154$ in the quadratic units multiplying $\epsilon^2$. By the sample at $45\pi/64$, $E_q<0.99E_0$. Monotonicity protects the original sign at **all later times** in this test. At $8\pi$ only $2.235\times10^{-7}$ of the disturbance energy remains and $D/D_*=1.0000524$. Removing just $2\rho P_rx'$ leaves this quadratic energy constant. That control keeps $H_\rho$ fixed and isolates the effect of loss.

For a separate refill, start with all changes zero, retain the terminal speed and switch on the contact. Integrate each cosine history exactly with the constant matrix together with the response. At $8\pi$ the ratio is $0.9996409$. The reversal and refill probe different kinds of damage. Neither breaks the seed or interrupts the external supply.

## A finite stay as a second spectral check

With a full stay of $\pi$ and uniform ages, $W=(1-a/\pi)_+$, $T=\pi/2$, $U_*=\pi S_0/2$ and $H_W=H$. At degree nine $D_*=-0.00028182994$. For each retained even frequency,
$$
 \widehat K_k(s)=\frac1{s^2+k^2}-\frac{2s(1-e^{-\pi s})}{\pi(s^2+k^2)^2},\qquad
 -\Im\widehat K_k(i\nu)=\frac{2\nu(1-\cos\pi\nu)}{\pi(k^2-\nu^2)^2}\quad(\nu>0).
$$
The removable value at $\nu=k$ on the right is $\pi/(4k)$. The tests compare the expression with direct sine integration. With $C$ formed by stacking $C_V,C_T$, the homogeneous equation on $(\omega,d)$ has matrix
$$
 M(s)=\mathrm{diag}(-A^{-1},(s^2+\Lambda^2)/\gamma)-C\widehat K(s)C^T .
$$
For $\Re s>0$ the sine inversion formula expresses each transform as the integral of $2\nu[-\Im\widehat K_k(i\nu)]/[\pi(s^2+\nu^2)]$ over positive $\nu$. Hence for nonreal $s$ there the imaginary quadratic form forces $d=0$ and $C^T(\omega,d)=0$, then $\omega=0$. On the positive real axis $0<\widehat K_k(s)\le1/k^2$ by the explicit formula. Eliminating the angular constraint gives at least the positive static stiffness $H$ on the ray and strain variables.

On the imaginary axis away from even frequencies, the same imaginary part forces $C^T(\omega,d)=0$, and full strain coupling rank excludes a free strain. At a positive even frequency the resonant columns of $C$ must have zero projection. All other kernels equal $1/(k^2-\nu^2)$. A solution would lift to an eigenmode of $H$ at frequency $\nu$ with zero resonant ray components. The distance of every computed frequency to the even integers exceeds $0.0002$. Static positivity handles zero. This rules out growing or undamped exponential modes in this finite-stay check. The time-domain recovery figures above use the exponential law.

## Launch, recoil and work

As an additional check let the face itself start from rest with the flow on and no induced perturbation. Use $J=3$, $\rho=1/\pi$ and illustrative constant inertia per reflected fraction $\mathcal I=-\pi F'(\Omega_*)=935.45089$. This choice sets the linear speed relaxation time to $\pi$ for illustration. It has no role in selecting the steady speed. With $\mathcal I\dot\Omega=F(\Omega)$ evolve
$$
 \dot Z_\ell=(-\rho+2i\ell)Z_\ell+S_\ell(\Omega),\qquad
 U=\sum_\ell\Re Z_\ell .
$$
Interpolate the incidence integrals in speed by degree five and compare at four unused speeds. The reference test also integrates the speed directly. At $12\pi$ the speed and signal ratios to their limits are 0.99999386 and 0.99999345.

Track resident angular momentum change $j$ and energy change $e$ with $\dot j=-F-\rho j$, $\dot e=-\Omega F-\rho e$ and cumulative outward rates $\rho j,\rho e$. Then $\mathcal I\Omega+j+j_{\rm out}=0$ and $\mathcal I\Omega^2/2+e+e_{\rm out}=0$ from zero initial changes. These balances are linear in the common reflected fraction. Separately, the effective projected response satisfies
$$
 \mathcal E=\tfrac12(\|x'\|^2+x^TH_\rho x+B^TAB)+x^TG^TU,\qquad
 \dot{\mathcal E}=(\omega,d)^T\dot U-2\rho\|P_r x'\|^2 .
$$
The integrated work and loss coefficients at $12\pi$ are $0.00249636$ and $0.0000292885$. All three balance residuals are below $10^{-10}$ at the saved samples. The response identity is quadratic in the small fraction. A zero first-order steady torque does not pay this cost. A complete solution would have to include the reaction at that order on the moving material, the reservoir and the charged excitation.
