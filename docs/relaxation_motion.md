# A forward test of whether the spacetime settles

[Overview](BHSM_RELAXATION.md) · [Pressure](relaxation_pressure.md) · [Frame](relaxation_spin.md) · [Transverse waves](relaxation_transverse.md) · [Motion](../src/bhsm/systems/relaxation_motion.py) · [Frame operator](../src/bhsm/systems/relaxation_frame.py) · [Tests](../tests/test_systems_relaxation_motion.py)

## Time and energy accounting

Follow the two angular columns in the [previous study](localization_motion.md) from $\tau=0$ to $2\pi$, with $\tau$ equal to elapsed proper time divided by $r$. The inverse calculation asks which pressure could supply the initial force. The forward equations receive no future position, final phase or target charge. The new transverse field starts at zero. A real response can overshoot and energy can re-enter the child region at a later time. No time reversal is required.

Use the saved positive carrier $\Lambda$ and the following changes to that comparison.

* Let $f=f_0+a\sin(2x)/2$, $q=q_0+b\cos^2x$ with $h=(e^{-q},e^{-q},e^{2q})$. Recompute $F,\Lambda,P$ at every width. A common depth motion advects both columns. The corresponding radial transport speed in the label chart is $-\partial_\tau F/F_x$. This follows by differentiating the common cumulative probability. There is no relative depth current in this trial. The total charge remains zero. The largest separable charge remains $\tfrac12\int||u_-|^2-|u_+|^2|d\mu$ even as the common depth changes.
* Use the quadratic velocity inertia of the [join](return_material.md) for $a$. The [axial geometry](renewal_stress.md) has potential $\pi^2r\int w[6s^2q_x^2+6-8e^{2q}+2e^{8q}]dx$ and mass $12\pi^2 r\zeta^2\int w s^6dx$ for $b$, with $w=s\Lambda$. Use $V_{\rm join}+V_{\rm shape}-W$ and both canonical kinetic energies. The inverse pressure jump is fixed in space and present throughout. This is a conditional lift of the earlier join normalization to $R_F=2\zeta r$. The full background Einstein action, lapse equation and radial scale are outside this lift.
* Give the common homogeneous field a canonical position $y$ and momentum $v$, each with three components. Let $U,\Psi$ be its saved transverse position and momentum shapes rescaled so that $\int w_0U\Psi=1$. Hold the canonical density shape $w_0\Psi$ fixed while $w$ moves. The diagonal inverse inertia, stiffness and coupling are
$$
 M_i^{-1}=\int (w_0\Psi)^2 h_i^2/w,\qquad
 D_i=\zeta^{-2}\int w\left(U_x^2/h_i^2+4h_i^2 U^2/s^2\right),\qquad
 g_i=\int\frac{P U}{\zeta^2s h_i\sqrt{Cr}} .
$$
Here $C=64\pi^2/3$. Include $(v^TM^{-1}v+y^TDy)/2$ and the signed Hamiltonian expectation of $g_i y_i Q_i$. The original axial common component of order $10^{-15}$ remains in the reference block. The small neutral connection and scalar remain at their saved readings. Update the two principal angular speeds, spin connection and Gauss operator using the same $P,w,h$. Use twelve depth functions in the Gauss inverse.
* Evolve the [extra tangential waves](relaxation_transverse.md) from the actual currents. Their linear frequencies and couplings retain the reference geometry and depth. These additional waves can exchange energy with the spinors. Their direct material force and their contribution to the local shift source are omitted. The monopole common field above is excluded from the extra modes.

## Angular adjustment and pressure

Use the [axial adjustment](relaxation_spin.md) about the initial child axis. Project onto the first six nonconstant Legendre polynomials of $t=\operatorname{Re}z$, each shifted by a constant to remove its averaged one-form source. The rigid rotation is kept separately. With $n=(\operatorname{Im}y,\operatorname{Re}y,\operatorname{Im}z)$ in the Hopf chart and $w_K=|n|^2e_z-n_z n-t(n\times e_z)$, the charged vertex in the invariant frame is

$$
 V_\beta=\beta(J_3-m+S_3/2)
 +\frac{\beta'}4 S\cdot\int P[(-n/h)\times(h w_K)]\,dx .
$$

Here $y$ in the chart is a complex coordinate distinct from the common wave amplitude. Multiplication is projected using the exact Fourier selection of the two phases and Gauss quadrature in $|z|^2$. This retains the derivative of local rotation on the spinor. For each weight take the difference of the two expectations, giving source $j$. The shift cost is $j^TD^{-1}j/2$ with $D$ the positive frame form. If $\chi=D^{-1}j$, the spinor sees $\sum\chi_i V_i$ and each moving surface coordinate contributes
$$
 \partial H_{\rm shift}=\chi^T\partial j-\chi^T(\partial D)\chi/2 .
$$
Both the depth average in the vertex and the frame inertia change with the geometry. The depth-independent axial trial omits general shifts and the local source from longitudinal electric momentum. The rigid one-form average vanishes in the chosen test space. There is no second seed spin.

The rotating energy subtracts $\Omega$ times the signed spin plus orbital generator, the common $v\cdot(e_z\times y)$ and the new wave angular momentum. Use one signed matter variation, the scalar Gauss energy once and the transverse interaction once. The same real potential acts on both columns because the missing column has a reversed symplectic sign. The evolution includes neither a friction coefficient nor external work beyond the prescribed pressure difference.

## What the calculation resolves

The [material chart](../src/bhsm/systems/relaxation_material.py) evaluates one polynomial energy and its derivatives. It uses 14 by 8 Chebyshev nodes on $-.28<a<.06$, $|b|<.06$. The test compares interpolation against direct complex derivatives. Propagate the free angular blocks and the free transverse waves exactly between stages of a fourth-order interaction-picture Runge–Kutta method. The other terms act at each stage. The base run takes 128 steps per $\pi$ and samples every $\pi/32$.

| Calculation | Largest isolatable charge at $\pi/2$ |
|---|---:|
| Saved held geometry and fixed background fields | 0.45316 |
| Moving parent, pressure inferred at launch, degree six | 0.44621 |
| Same state with doubled diagnostic sampling in each angular coordinate | 0.44561 |
| Twice as many time steps | 0.44621 |
| Ten frame directions | 0.44620 |
| Spinor degree eight | 0.44909 |
| Uniform pressure jump inferred from the original unlocalized reference | 0.44622 |
| Same launch pressure with frame feedback removed | 0.45033 |

The reference row uses the existing record. The uniform-pressure control starts at the original material and strain with the jump required for the original pair's projected width force, about 1.999 in the trial units. Its launch force changes when the pair is localized. All other comparisons use the same inferred spatial pressure and initial coordinates unless a disturbance is specified. A shift in discretization can change initial force balance. The two older analytic charge ceilings on fixed backgrounds do not bound these histories.

The rotating energy range in the main run is below $2\,10^{-8}$ and its sampled net axial angular momentum stays within $3\,10^{-10}$ of zero. The common electric connection never vanishes in the samples. The first mixing gives signed axial readings of about −0.24588 in spin and −0.25397 in orbital motion of the added column. The missing column still contributes through subtraction. A second mixing gives charge contrast about 0.439. The computed quantity is the relative charge of a region. No fractional elementary charge has been inferred.

## A disturbance with the same persistent pressure

Give the balanced width a small extra displacement $\delta a(0)=\sqrt{2E_*/K}$, using the saved larger impulse as the scale and the calculated stiffness $K$. Hold the pressure, all initial canonical momenta and charged states identical. The actual increase in energy is 0.000403919. The width force changes from near zero to −5.26. Compare the two subsequent trajectories at the same forward time. With $m_0$ the initial width mass, the diagnostic
$$
 \mathcal D(\tau)=\frac{\delta a(\tau)^2+\delta p_a(\tau)^2/(K m_0)}
                       {\delta a(0)^2}
$$
stays between 0.99960 and 1.00014 over $2\pi$. This measures a local quadratic displacement and momentum difference. It is not a separately conserved energy. The displacement passes through zero with nonzero relative momentum. The energy associated with the disturbance remains available for later oscillations. This tests a restoring force, with no evidence of settling over the interval.

## Why positive pressure stiffness still leaves a binding problem

At fixed depth profile and homogeneous fields, broaden both real angular densities toward the uniform distribution using the parameter $\lambda$ of the [frame test](relaxation_spin.md). This path is in the unrestricted angular trial space. Signed charge and frame source shrink linearly. The pure depth work stays fixed. With zero initial extra waves the only varying terms on that path are $C(a,b)\lambda^2$, $C>0$. The initial degree-six electric and shift costs sum to about 0.1173 in the projected test. Even if the material minimizes over nearby $a,b$ at each $\lambda$, its stationary first derivative contributes zero along a differentiable branch. The derivative at $\lambda=1$ remains $2C$. More generally an infimum of such nondecreasing energies cannot favor stronger concentration.

This identifies what the environment would have to distinguish. A force depending only on the common depth does not prefer the concentrated child. A force sensitive to the angular distribution, the allowed state space of the knot, or exchange with further charged degrees of freedom could change the conclusion. External pressure cannot be specified by requiring the desired trajectory and then used as evidence for it.
