# Does a responding parent reverse the fourfold disturbance?

[Selection study](BHSM_SELECTION.md) · [Charged modes](selection_modes.md) · [Parent transport](selection_rays.md) · [Stationary source](circulation_streams.md) · [Calculation](../src/bhsm/systems/selection_joint.py) · [Independent checks](../tests/test_systems_selection_joint.py)

**In the scalar gravity projection the same fourfold disturbance grows about 8.8% more slowly after the parent is allowed to respond.** There is a signed angular transfer to the parent. It does not reverse the growth. This is a linear calculation with an unsolved vector and tensor gravity sector.

## Keep the coupling in both directions

Start at the saved scale $S$, gravity coefficients $\gamma,\ell$, occupied columns, Maxwell field and distribution of collisionless rays. Use
$$
 ds^2=R^2s^2[-F^2d\tau^2+d\Omega_3^2],\qquad
 s=S+\delta s,\quad F=1+\delta F .
$$
Write $h,u$ for the positive Fourier coefficients of $\delta F,\delta s$ in the orthonormal functions $q_j=e^{4i\phi_1}f_j(y)$, $f_j=y^2$ times the shifted Jacobi polynomials of weight $y^4$. Add the complex conjugates. There is no prescribed driving pulse in this calculation.

After optical spinor rescaling the spatial Dirac term is the anticommutator with $F$ divided by two. The mass is $\mu FsM$. Use canonical electric displacement $\mathcal D$ and minimize the longitudinal constraint by solving Gauss in the reference measure. The full electromagnetic Hamiltonian density before eliminating Gauss is $F(|\mathcal D|^2+|B|^2)/(2\lambda)$. The particle charge multiplies the constraint voltage. The path Hamiltonian is $F|p|$. Thus lapse couples to the local total energy and scale couples to the scalar mass density. A purely conformal change leaves the neutral ray trajectories unchanged.

Use $X=(z,A,P)$ for the signed spinor amplitudes and transverse photon variables of the [fixed-background calculation](selection_modes.md), with $\mathcal D_\perp=iP$ as the positive Fourier coefficient. In the presence of lapse forcing the canonical $P$ need not equal $i\dot A$. Let $G_X$ be the signed metric of the conserved quadratic form and $H_X$ its product with the evolution matrix. Both are Hermitian.

The lapse vertex $V$ has three parts. Inner products below project onto the same azimuthal family.

* For each spin transition the kinetic density is its signed overlap times $(E_{\rm bg}+E_j)/2-V_0(y)$ with $V_0$ the background voltage. This uses the anticommutator in the retained Hamiltonian space. The longitudinal contribution is the projection of $\mathcal D_0\cdot(-\nabla\delta V)/\lambda$ with scalar change $\delta V=\lambda L^{-1}Rz$.
* A transverse displacement $\delta A$ contributes $B_0\cdot\operatorname{curl}\delta A/\lambda-J_0\cdot\delta A$. The second term accounts for the covariant current interaction once.
* The transverse electric term is $\mathcal D_0\cdot iP/\lambda$ in the same vector basis. In particular the radial part of a poloidal wave has an imaginary coefficient before multiplication by $i$.

The scale vertex $M_s$ is the signed spin transition of $\mu M$ and is zero on photons. The same matrices and their adjoints drive the charged system and measure its effect on the metric. This reciprocity is essential to the angular check.

## Let the rays respond rather than reassigning their weights

For each orbital frequency $k$, decompose $q_j$ on a complete ray as in the [fourfold probe](selection_rays.md). The real symmetric residue matrix $B_k$ in the positive Fourier convention is the phase average of
$$
 \overline{q_{i,k}}q_{j,k}
 [k(4I+L_1 I_1+L_2 I_2)-4 I_1] ,
$$
where $I$ is the original intensity and subscripts on $I$ are derivatives in the two conserved angular ratios. The phase factors cancel in each product. Evaluate on the two independent uniform ratios $L_1\pm L_2$. For $N$ radial profiles the frequencies run from $-2N-2$ to $2N+2$ in steps of two. The first residue equals ten times the unnormalized real-probe coefficient, from $f_0=\sqrt5\,y^2$ and the two Fourier signs.

Factor each $B_k=C_k^*\Sigma_k C_k$ by its nonzero eigenvalues and their signs. The corresponding ray variables obey $i\dot r_k=kr_k+\Sigma_k C_k h$ and feed $C_k^*r_k$ into the lapse equation. This realizes the retarded response $B_k/(\omega-k)$ on a growing mode, for which the perturbation tends to zero toward the remote past. The background population remains the original one.

## Gravitational equations and constraints

Up to boundary terms the Einstein action restricted to this metric has integrand
$$
 [6Fs^2+6F|\nabla s|^2+4s\nabla s\cdot\nabla F
 -6\dot s^2/F-2\ell Fs^4]/(2\gamma) .
$$
Write $b=6/\gamma$, $K_{ij}=\langle6\nabla q_i^*\cdot\nabla q_j+(6-12\ell S^2)q_i^*q_j\rangle/\gamma$. Using the stationary trace equation to cancel the explicit mass term, the mixed block with scale index first is
$$
 D_{ij}=\frac1\gamma\left\langle
 4\Delta S\,q_i^*q_j+2S\nabla q_i^*\cdot\nabla q_j+
 4q_j\nabla S\cdot\nabla q_i^*\right\rangle .
$$
The last term matters even though the scale variation is very small.

With $Y=i\dot u$, the symmetric equations for a frequency $\omega$ are
$$
 \begin{aligned}
 \omega G_X X &= H_X X+V h+M_s u,\\
 \omega \Sigma_k r_k &= k\Sigma_k r_k+C_k h,\\
 D^*u &= V^*X+\sum C_k^* r_k,\\
 \omega u&=Y,\qquad b\omega Y=K u+D h-M_s^* X .
 \end{aligned}
$$
The lapse is a constraint variable. It carries no kinetic term. Equivalently solve a symmetric generalized eigenvalue problem with scale block $-b\begin{pmatrix}0&I\\ I&0\end{pmatrix}$ in the time form. Only finite eigenvalues near four are used. A bordered residual correction improves cancellation between opposite signs. The equal-time Poisson bracket of the projected lapse constraints vanishes to the numerical tolerance when all populations and enough spin modes are included. This check detects an incorrectly normalized photon basis. It does not enforce the unprojected gravitational momentum equation.

## Results and limits

| Model | Real frequency | Growth rate |
|---|---:|---:|
| Fixed stationary geometry | 4.000362586 | 0.000173040 |
| One radial metric profile | 4.000360747 | 0.000161167 |
| Four profiles | 4.000356960 | 0.000157749 |
| Eight profiles | 4.000356968 | 0.000157748 |
| Ten profiles with higher matter and wave resolution | 4.000356968 | 0.000157748 |

The scalar result implies a linear doubling time of about 4,394 optical units. This extrapolates an infinitesimal mode. It is not a nonlinear lifetime. The eight-profile result uses spin order 15 and 38 rows per polarization. The refinement uses spin order 19, 45 rows and 44 nodes per conserved ray ratio. Only the scalar radial projection and these matter and photon approximations are tested for convergence.

Normalize the sum of the squared positive and conjugated negative side amplitudes of both signed columns to one. The first angular change per squared mode amplitude is four times the signed time form. It splits as follows.

| Contribution | Change |
|---|---:|
| Signed matter | −0.15643357 |
| Electromagnetic field | +0.00025528 |
| Parent paths | +0.15617864 |
| Scalar metric | −0.00000035 |

The total is zero within $10^{-8}$ before display rounding. The quadratic energy including interactions vanishes to the same tolerance on the growing vector. The second angular number does not change. The angular interpretation follows from the phase rotation generator $m=4$ acting on all retained harmonics. The ray part also follows by integrating the actual fourfold torque from zero amplitude with the retarded kernel. This is a transfer in the perturbation theory, not a new angular quantum.

The charge density varies around the loop, but its first-order change integrates to zero over a whole phase. This explains why a half-volume measurement alone misses the instability. Against the stationary longitudinal electric field, the first-order handedness is $\mathcal D_{0r}(\operatorname{curl}\delta\mathcal D)_r$. The coefficient of the positive harmonic peaks near $6.42\times10^{-6}$ in the chosen normalization. It takes opposite signs at different azimuths in the real field. This does not establish the sign of any intrinsic twist of the seed.

This variation omits the independent shift, transverse stress and tensor gravity equations. In particular a density disturbance can have transverse momentum and shear. A solution of the restricted action need not solve those missing constraints. It therefore tests the direction and size of a specific feedback channel and cannot establish instability or recovery of the complete parent.
