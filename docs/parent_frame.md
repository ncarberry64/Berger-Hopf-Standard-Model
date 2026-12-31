# Separating common motion from the differential

[Physical result](BHSM_PARENT_FRAME.md) · [Finite field equations](fifth_return.md) · [Earlier scale-only test on a different parent](parent_clock.md) · [Replay](BHSM_CONTINUE.md#continue-with-the-moving-parent)

## One surface and two length comparisons

Use the [inherited finite equations](../src/bhsm/systems/smooth_fields.py) with optical time $t$, lapse $N=sf$, $f=1+h$, shift $\beta$ and spatial metric $s^2 e^Q$ in the unit sphere frame. Write $s=S+u$ and $\mathrm{tr}\,Q=0$. Brackets denote integration with the normalized reference measure. A subscript $V$ denotes the normalized proper-volume average. Define

$$
 V=\langle s^3\rangle,\quad a=(V/V_0)^{1/3},\quad V_0=\langle S^3\rangle,\quad
 H=\frac{\langle s^2\dot s\rangle}{V},\qquad
 \rho=s/a,\qquad \dot\rho=(\dot s-Hs)/a.
$$

For numerical accuracy use $V-V_0=\langle u(3Ss+u^2)\rangle$. The leading uniform coefficient of $u$ and $a-1$ are distinct. On these weak runs they are close. The zero mode is never deleted. In particular a nonuniform axisymmetric distortion stays in $\rho$.

With the sign of the second fundamental form taken positive for expansion,

$$
 \theta=\frac{3(\dot s-\beta\cdot\nabla s)/s-\nabla\cdot\beta}{N},\quad
 H=\frac13\langle N\theta\rangle_V
 =\frac{\langle N\rangle_V\langle\theta\rangle_V+\mathrm{Cov}_V(N,\theta)}{3}.
$$

The integrated shift divergence vanishes on the closed surface. This identity is checked at each sampled time. The canonical density conjugate to $s$ is $\pi_s=-2s^2\theta/\gamma$ in the reference measure. Vary $\log a$ at fixed shape to obtain

$$
 P_{\log a}=\langle s\pi_s\rangle=-2V\langle\theta\rangle_V/\gamma,\qquad
 P_a=P_{\log a}/a.
$$

[Direct variation](../src/bhsm/systems/parent_audit.py) uses the same differentiable site function $\mathcal A=H_{\rm EM}+H_{\rm spin}-L_g$ as the force calculation, independently of the time integrator. The null Hamiltonian in these optical coordinates is invariant under a common dilation. Differentiating with respect to the rate and then the displacement gives

$$
 P_{\log a}=-\langle s\mathcal A_{\dot s}\rangle,\quad
 \dot P_{\log a}=-\langle s\mathcal A_s+\nabla s\cdot\mathcal A_{\nabla s}
                     +\dot s\mathcal A_{\dot s}\rangle.
$$

Subtract the stationary force residual, about $4.8\times10^{-13}$. The direct and geometric momenta agree within $10^{-12}$ at all recorded marks. On the original three-circuit run $P_{\log a}=-0.6665584$ and the direct force is $-0.9428121$ at the last mark. With fourth-order preparation these are $-0.5937026$ and $-0.8397462$. Differentiate the last nine stored momenta by polynomial interpolation, including the extra steps beyond that mark. On the original 21 × 44 run the fractional force error falls from 0.0030590 to 0.0007711 on halving the step. Using seven points gives 0.0030555 and 0.0007713. This check is dominated by the growing mode.

## Comparing shapes, clocks and rays

[Reconstruction](../src/bhsm/systems/parent_frame.py) uses all retained radial coefficients and both charged sidebands in each of $m=0,1,2,3$, with the actual velocities and shift. Replacing $s$ by $\rho$ in the comparison gives $\widehat K=a(K-H\mathbf1/N)$ for the normal rate, including all shift and shear terms. Relative to the stationary reference, the proper-volume weighted signal for density or field $X$ is

$$
 F_X=\rho^{3/2}(a^d X-X_0),\qquad
 d=3\ {\rm for\ charge\ and\ spin\ densities},\quad
 d=2\ {\rm for\ electric\ and\ magnetic\ fields},\quad
 d=0\ {\rm for}\ Q .
$$

Include the square root of the radial quadrature weights. On 33 azimuthal nodes take the discrete Fourier transform. A common rotation multiplies each row by a unit phase. Consequently $\|\,|\widetilde F_t|-|\widetilde F_0|\,\|_2/\|\widetilde F_0\|_2$ is a lower bound for the resolved mismatch under any such rotation. The field pair is concatenated. For norm ratio $r$ and lower bound $b$, the additional unit-norm diagnostic is $\sqrt{[b^2-(r-1)^2]/r}$. Full residuals in the archive use a single rotation determined by the dipole. These diagnostics are conditional on the chosen frame and spatial identification. They do not minimize over arbitrary coordinate changes or temporal shifts.

A circuit marks $2\pi$ in reference optical time. The rays themselves and all field phases evolve freely. For the alternative simultaneous comparison integrate $d\bar\tau=\langle N\rangle_V dt$ by a cubic spline, invert it and interpolate six complete field slices at each target. Using four slices changes the third-circuit relative fields by less than $8.1\times10^{-7}$ on the original 32-step run and $1.1\times10^{-7}$ at 64 steps. These checks quantify interpolation sensitivity only.

[Individual normal observers](../src/bhsm/systems/differential_clocks.py) follow $dx^i/dt=-\beta^i,\ d\tau=Ndt$. Start at $\sin^2\chi=1/4,1/2,3/4$ and four quarter-turn azimuths, with the cyclic coordinate zero. Convert frame shifts to angular speeds with the appropriate polar radii. Interpolate spatial coefficients after factoring endpoint powers, integrate the paths by RK4 with linear endpoint fields and interpolate readings in their own ages. At these events the probes subtract the dilated reference in physical units. The point readings have no volume weighting and are not assembled into a conserved charge.

For a canonical unit ray $v$ set $L=|e^{-Q/2}v|$, $v'=e^{-Q/2}v/L$. Transform the angular measure with $d\Omega'=L^{-3}d\Omega$ and the bolometric intensity with $I_{\rm obs}=I(L/s)^4$. Compare $a^4 I_{\rm obs}$ with $I_0(v')/S^4$ at the same physical direction using the moving volume $\rho^3$. The change in the resulting norm is a necessary return test. This differs from the earlier canonical brightness residual. The complete angular log distribution is recomputed by replay. The archive keeps its diagnostics and the simultaneous spatial coefficients at circuit marks.

## Independent constraint checks

The original masks leave the constant lapse and the two rigid shifts outside the solve, together with one scale dipole. Integrate the full local action variation and add the direct angular terms for the first three. For canonical directions the lapse increment is $\langle IL-I_0\rangle$ and the shift tests weight $-(I-I_0)v$. The stationary constant-lapse residual is about $-4.55\times10^{-13}$. Subtract the stationary rows. The independent results and the stored stage rows agree within $10^{-12}$ at the marks. The dipole remains a separate stage test. The archive also reports the second-order optical difference against the higher-resolution saved beats. No such difference is fed into the equations.

For a trial change $\dot s\mapsto\dot s+\kappa s$ alone, the constant lapse row becomes

$$
 C(\kappa)=C(0)+\kappa\langle s\pi_s/f\rangle
                    -3\kappa^2\langle s^2/f^2\rangle/\gamma .
$$

The maximum is negative at the original 21 × 44 launch. It becomes positive with the fourth-order history on that grid and negative again at 25 × 52. Even if a real root exists it does not also enforce rotation or the dipole. No root was selected.

The [replay](../scripts/bhsm_parent_replay.py) loads 21 independent fourth-order mean columns with their conjugates and 30 second-harmonic columns. Use the actual complex frequencies and all ordered splits of $\log(1+\delta I/I_0)$ through degree four including the negative fourth power divided by four. The fourth spatial harmonic lies outside this finite sector. The retarded columns enter the same reference subtraction and residual evolution as the cubic calculation. The smooth multiplier $I_x(8,8)$ reaches one at zero and stays there. The finite stepper retains the inherited small-strain truncation. It uses 16 spatial azimuths, 112 latitude nodes and radial order 16. All action, flight and step refinements here leave that radial cutoff fixed.

## Scale sensitivity and launch order

With $b=1-1/\sqrt2$, $z=2\pi\sqrt2/n$, the two implicit stages applied to the growing uniform solution give the per-circuit gain

$$
 G_n=\left[\frac{1+(1-2b)z}{(1-bz)^2}\right]^n .
$$

$G_{32}=7427.464$, $G_{64}=7278.033$ and the continuous value is $7228.349$. For the signed controls solve the original uniform response equation for its growing root, and include the associated field velocities, charged response and optical poles and sky. The final difference divided by $2(2^{-51})G_{32}^3$ is 1.000655. This tests sensitivity to the physical uniform direction within the retained equations. It cannot determine the correct cosmological history.

The [launch calculation](../scripts/bhsm_parent_launch.py) evaluates only the retained weak history at zero, before any numerical correction to the reference. Multiply all amplitudes by $x$ relative to 1/64. Reversing all three primary signs is a common half-turn, so a mean residual $C(x)$ has only even powers under this symmetry. Remove the quadratic and quartic parts by two independent algebraic combinations on overlapping sets of strengths,

$$
 D_A=\frac{C(2)-20C(1)+64C(1/2)}{45},\quad
 D_B=\frac{C(3)-6C(2)+15C(1)}{360}.
$$

Both give the coefficient of $x^6$ for a degree-six even polynomial with zero constant term. Apply the same combinations to both rotations. The values below are in units of $10^{-11}$.

| Grid | Energy A / B | First rotation A / B | Second rotation A / B |
|---|---:|---:|---:|
| 21 × 44 | −1.724 / −1.649 | 1.251 / 1.221 | 1.961 / 1.883 |
| 25 × 52 | −1.992 / −1.912 | 0.727 / 0.728 | 2.265 / 2.181 |
| 29 × 60 | −1.883 / −1.782 | 0.258 / 0.259 | 2.153 / 2.049 |

The first rotation is especially sensitive to angular resolution. The other two signs persist. The two estimates mix in different higher orders, share data and sample a truncated history. A genuine sixth-order balance also requires the terms involving the fifth-order primary and the sixth-order mean, plus a check of the action truncation and radial resolution. No measured particle property or return target enters this calculation.
