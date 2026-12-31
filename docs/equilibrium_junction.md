# How can the charge, the parent and the paths balance together?

[Overview](BHSM_JOINT_EQUILIBRIUM.md) · [Response](equilibrium_response.md) · [Calculation](../src/bhsm/systems/equilibrium_junction.py) · [Tests](../tests/test_systems_equilibrium_junction.py) · [Values](../artifacts/systems/joint_equilibrium.json)

**The surface changes the required pressure in both angular directions.** A continuous population of passing paths cannot supply the required jump. With the existing law of perfect reflection, two of the three comparison settings admit positive populations on both sides. More than one population supports exactly the same stress in the reconstruction. This ambiguity matters when the surface moves.

## Solve the background before perturbing it

Keep the [opposed charged pair and its electromagnetic field](circulation_moving.md), the [optical geometry and stress convention](circulation_streams.md) and the [resting surface equations](encapsulation_contact.md#the-stationary-contact-imposes-a-jump). In units of the reference radius the metric is

$$
 S^2(-F^2dt^2+dx^2+\cos^2 x\,d\phi^2+\sin^2 x\,d\psi^2),
 \qquad y=\cos^2 x .
$$

Set the background lapse factor $F=1$. Use normalized volume $dy$ after angular averaging. The central surface $x_0=\pi/4$ has normalized area one. Label the smaller $x$ side by $-$ and the larger by $+$. Write $[A]=A_+-A_-$ and $\{A\}=(A_++A_-)/2$. The scale is continuous and mirror symmetric. The surface is neutral and the charged fields extend across it.

Take $\gamma=\lambda_{\rm EM}/3=0.001055428996274$ from the saved comparison. Below, all path pressures and intensities include this factor. Let $s=S(1/2)$ in the $y$ coordinate and $w=\tau s^3$ for surface coefficient $\tau$. For each saved setting $L=1,4,16$ keep $w=1.5/L$. This labels a comparison by the old reference intensity. The actual intensity now varies with direction and position. Infer $\tau$ and $\ell=\Lambda R^2$ separately for each background and keep them fixed in its dynamics. These examples do not select either parameter physically.

The trace-free paths drop out of the bulk trace. With mass input $\mu$ and scalar bilinear $m$ of the pair, solve

$$
 6(S-\Delta S)-4\ell S^3=\gamma\mu m,\qquad
 \Delta S=4y(1-y)S_{yy}+4(1-2y)S_y .
$$

On $1/2\le y\le1$ impose regularity at the axis, $\langle S\rangle=1$ and $S_y(1/2)=-w/(4s)$. Reflection then gives $[S_x]=-w/(2s)$ and $[F_x]=0$. The two slopes average to zero. The surface has zero mean normal force when the normal pressures agree. Integrating both bulk halves gives the independent check

$$
 6-4\ell\langle S^3\rangle=\gamma\mu\langle m\rangle+3w/s .
$$

Use a Chebyshev series on the half interval, Newton iteration for the trace and normalization, and quadrature split at the contact. Return $S$ to the mass operator of the degree-five pair, solve its charged state and both Maxwell fields, then update $m$. Four passes suffice at the reported accuracy. The checks use the final *recomputed* scalar source. The old smooth solution cannot be reused as the loaded background.

## Determine the stress the paths must supply

Let $a_i$ be the orthonormal Hessian entries of $S$ on the reference sphere. They are $S_{xx},-\tan x\,S_x,\cot x\,S_x$ in radial and angular order. Put $b=S_x^2$. The regular parts of the required total energy and stresses in weighted optical units are

$$
 E=3S^2-2S\Delta S+b-\ell S^4,\qquad
 P_i=-S^2+2S\Delta S-b+\ell S^4-2Sa_i+4b\,{\bf1}_{i=r}.
$$

Total momentum and shear vanish locally. Subtract the [charged and electromagnetic tensor](circulation_stress.md) including its energy flux. Use $P_i,E,J_i,P_{12}$ from here on for the **remaining** path stress. The subtracted stress has equal traces from both sides at the contact. The regular $S_{xx}$ also agrees by symmetry. The slope jump therefore forces

$$
 [E]=[P_r]=0,\qquad [P_\phi]=2s[S_x]=-w,\qquad [P_\psi]=-2s[S_x]=w .
$$

For a common bounded continuous intensity of the two conserved labels $X=\sqrt y\,v_\phi$, $Y=\sqrt{1-y}\,v_\psi$, the limiting angular integrals from the two sides agree. This contradicts the two nonzero jumps whenever $w>0$. The [reflecting surface](forward_tube.md) already conserves $X,Y$ on reflection at rest. It permits distinct populations on the two sides with zero net radial flux. This argument does not exclude every transmitting or distributed interaction.

The radial conservation equation at the center reads $\partial_x P_r=P_\psi-P_\phi$. Hence $[\partial_x P_r]=2w$. Moving the contact by $q$ samples a pressure change $2wq$. This cancels the bare curvature term $-2wq$ of a first angular bend exactly. The [time-dependent calculation](equilibrium_response.md) determines what remains.

## Construct the populations and test them in the forward direction

On the inner half set $x_1=y$, $x_2=1-y$. Following the [path inversion](circulation_streams.md#populate-complete-paths), regard each function below as a function of its own $x_i$. Primes differentiate that argument. Define

$$
 D_i=P_i-P_r,\quad r_i'=D_i/(2x_i),\quad r_i(1/2)=P_r(1/2)/2,
 \quad e_i=3r_i+4D_i+2x_iD_i',
$$
$$
 j_i=J_i/\sqrt{x_i},\quad o_i=3j_i+2x_i j_i',\qquad
 H(x_2)=P_{12}/\sqrt{x_1x_2},\quad
 h=(3+2x_2\partial_{x_2})(5+2x_2\partial_{x_2})H .
$$

Radial conservation gives $r_1+r_2=P_r$. The angular measure is $d\Omega_v/(4\pi)$. Each velocity component is uniform on $[-1,1]$, and conditioning on one component $v$ gives second moment $(1-v^2)/2$ in each other direction. Inverting those integrals gives the expressions above and

$$
 I_-(X,Y)=e_1(X^2)+e_2(Y^2)+Xo_1(X^2)+Yo_2(Y^2)+XY h(Y^2),
 \qquad I_+(X,Y)=I_-(-Y,-X).
$$

The inner half fixes the local inversion of $e_1,o_1$ only for arguments above $1/2$. Below $1/2$ match their values and first derivatives at the join, together with

$$
 \int_0^1(1,v^2)e_1(v^2/2)\,dv=(3r_1+D_1,r_1+D_1),\qquad
 \int_0^1 v^2 o_1(v^2/2)\,dv=j_1
$$

at the contact. These moments suffice at every inner latitude by rescaling the integration variable. For argument $t$ take powers $0,k,k+1,k+2$ of $2t$ in the even continuation, and $0,1,2$ in the odd coefficient. Test $k=1,2,3,4$ before any dynamics. These are trial functions for undetermined path occupations. They have no assigned particle interpretation.

| Setting $L$ | $w$ | $\ell$ | $s$ | $P_r$ | Inner $P_\phi$ | Inner $P_\psi$ | Positive trials |
|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | 1.5 | 0.444699 | 1.067665 | −0.192173 | 1.572741 | 0.072741 | none |
| 4 | 0.375 | 1.223510 | 1.018471 | 0.304380 | 0.776306 | 0.401306 | 3, 4 |
| 16 | 0.09375 | 1.429992 | 1.004734 | 0.449208 | 0.568877 | 0.475127 | 1, 2, 3, 4 |

At setting 1 even the normal moment $\int I v_r^2$ would have to be negative. This excludes any positive ray population for that solved background. At 4 the first two trials are negative at the origin. Lower estimates for trials 3 and 4 are 0.06969 and 0.24703. At 16 all four estimates exceed 0.5377. The estimate covers the larger rectangle $|X|\le1$, $|Y|\le1/\sqrt2$ on the inner side. Split at the join and use 256 intervals per coordinate in each piece. Bound polynomial variation from each midpoint by the half-width in squared argument times the sum of absolute Chebyshev derivative coefficients. This is a numerical bound for the finite polynomials in floating point.

Increasing spin and scale orders from (16, 20) to (22, 24) preserves these decisions. Both viable settings retain charge contrast 0.968722. Integrating the reconstructed populations back to all seven stress components gives maximum sampled errors below $3\times10^{-13}$. The tests also integrate the full angular distribution at selected latitudes. The [saved coefficients](../artifacts/systems/joint_equilibrium.json) permit reuse without a new fit. Whether formation realizes any such distribution is open.
