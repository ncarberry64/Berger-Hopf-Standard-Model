# How a charged phase twists the parent and redirects the paths

[Evolving parent](BHSM_EVOLVING_FLOW.md) · [Phase release](formation_phase.md) · [Calculation](../src/bhsm/systems/formation_shear.py) · [Tests](../tests/test_systems_formation_phase.py)

**The smooth charged release forces a change of angle between neighboring circles of the parent.** A degree of freedom absent from a scale and a clock is required immediately. In the leading radiation comparison the paths react to that change, take up part of the disturbance and affect the charged motion again. This resolved component stays bounded and continues oscillating. The charged pattern can repeat while the geometry and the returning pressure still differ.

## What the full initial equations require

Keep the [phase conventions](formation_phase.md) and no change to the initial ray population. The $\psi$ direction is a symmetry. Write its part of the spatial line element as $S^2(1-y)(d\psi+A_i dx^i)^2$, with $i=y,\phi$. Here $A$ describes geometry. We denote electromagnetic fields separately. A shift of the origin of $\psi$ changes $A$ by a gradient. The curl $W=\partial_y A_\phi-\partial_\phi A_y$ is independent of that choice.

Start with $A=\dot A=0$ in the zero-shift frame. Every off-diagonal $i,\psi$ curvature term from the scalar perturbation vanishes, because no scalar varies with $\psi$. The spatial Einstein equation then contributes $(1-y)\ddot A_i/2$. In the [charged stress](circulation_stress.md) the phase change gives a symmetric current times a phase gradient. The unchanged electromagnetic field and passing paths supply no new off-diagonal stress at launch. Consequently

$$
 \ddot A_i=\frac{\gamma}{S^2}\left(j_2(y)\partial_i\alpha_1+
                 j_1(1-y)\partial_i\alpha_2\right),\qquad
 \ddot W=\gamma\left[(j_2/S^2)'H_1+
      (j_1(1-y)/S^2)'H_2\right]e^{i\phi}.
$$

In the last equation only the positive harmonic is shown. The numerical $L^2(dy)$ norm of its coefficient is 0.00256425 per unit perturbation in optical coordinates. The weighted projection below gives source 0.07388021 with the finite stationary columns. Thus fixing $A=0$ throughout would discard a required part of the initial acceleration.

There is a simple underlying reason. In the free massless limit $f_1=6y^5$, $f_2=6(1-y)^5$ and the two current coefficients here equal $f_1,f_2$. The momentum constraint imposes $f_1'H_1=f_2'H_2$, while zero curl acceleration would require $f_1'H_1=-f_2'H_2$. Both derivatives are nonzero in the interior. Within the phase-only releases with initially isotropic extrinsic curvature and unperturbed paths, the only simultaneous solution is zero. This conclusion does not require a preferred normalization or a growth fit.

## A propagating component of the missing shape

To follow a component through an entire circuit, take the leading comparison about the uniform [radiation sphere](formation_gravity.md). Keep $\gamma I_0=3/2$ and set $S=1$ in the leading operators. Expand the changing metric to first order in the release and gravitational coupling, neglect the small dimensionless mass and electromagnetic corrections to the driving columns, and keep the induced path stress at this order. The large uniform intensity makes this reaction the same order as the seed source. No anisotropic resting population is needed for the **linear response coefficient** in this limit. The stationary charged stress still needs its own compensating background at order $\gamma$.

On the unit sphere use the complex tensor $T$ with only $T_{i\psi}=T_{\psi i}=(1-y)a_i e^{i\phi}$ nonzero, where

$$
 a_y=-i/(4\sqrt y),\qquad a_\phi=\sqrt y(1-5y)/2 .
$$

It has zero trace. The divergence equation $\partial_y(4y(1-y)^2a_y)+i(1-y)a_\phi/y=0$ holds and $\langle T^*:T\rangle=N=5/8$. The spatial operator in this sector can be obtained by writing the $\psi$ circle as a fiber. With $G^{ij}=\operatorname{diag}(4y(1-y),1/y)$ the quadratic curvature term is proportional to $-(1-y)G^{ik}G^{jl}(\partial_i A_j-\partial_j A_i)(\partial_k A_l-\partial_l A_k)/4$ in normalized volume. The time term is $(1-y)G^{ij}\dot A_i\dot A_j/2$. For this mode $a_\phi'-ia_y=-15\sqrt y/4$. Applying the negative divergence of the weighted curl gives $15(1-y)G^{ij}a_j$. The component therefore has squared frequency 15 before coupling to radiation.

For a unit direction $v$, let $X=y\dot\phi$, $Y=(1-y)\dot\psi$ and $z_1=\sqrt y e^{i\phi}$. The contraction along a reference path is

$$
 H=T(v,v)=Y(-i\dot z_1-5Xz_1).
$$

Both labels are constant and $z_1$ follows a unit-frequency great circle. Thus $D^2 H=-H$ along a ray. The expression in regular coordinates also verifies smoothness at the axes. The isotropic fourth moment gives $\langle |H|^2\rangle=2N/15$. The lagged correlation is $(2N/15)\cos t$ by velocity reversal. This correlation returns to the same tensor component. Equivalently, the directional average of $v_iv_j DH$ vanishes at every point, and the fourth moment acting on $H$ gives $2T_{ij}/15$.

Write the spatial perturbation as $\gamma Q(t)T$ plus conjugate. Geodesic redshift gives $\dot P_{\rm local}/P_{\rm local}=-\gamma\dot Q H/2$ at first order. The integrated intensity has four powers of momentum. Its change in gravitational units therefore satisfies $(\partial_t+D)\delta I=-3\gamma\dot Q H$. Initially $\delta I=0$. In units of $\gamma$, the projected stress is $-2U/5$ where

$$
 U(t)=\int_0^t\cos(t-s)\dot Q(s)\,ds,\qquad
 V(t)=\int_0^t\sin(t-s)\dot Q(s)\,ds .
$$

These are the two parts of the pressure history generated by the seed. No relaxation time or attenuation factor enters. The projected coupled equation, with the charge forcing $P_c=\langle T^*:\delta P_{\rm charged}\rangle/N$, becomes

$$
 \ddot Q+15Q+\tfrac45 U=2P_c(t),\qquad
 \dot U=\dot Q-V,\qquad \dot V=U .
$$

All four initial data $Q,\dot Q,U,V$ vanish.

## Derive the source and return the force

In the free limit the two dipole equations for $g=\sqrt y\,p(y)$ impose orthogonality of $p$ to $1$ and $y$ with weight $y^5(1-y)^4$. This follows by substituting $H_1=f_2'g$, $H_2=f_1'g$ in the energy and speed integrals. The lowest allowed choice is $p=P_2^{(4,5)}(2y-1)$, normalized as in the [charged phase release](formation_phase.md). No frequency has been specified.

Use the [angular spinor sectors](selection_modes.md) for background upper rows $\sqrt6\,y^{5/2}$ and $\sqrt6(1-y)^{5/2}$. Diagonalize the free chiral operator in each of the two sidebands of each column. Write $x_j(0)$ for the phase overlap, $\eta_j$ for occupation sign times sideband sign and $\omega_j$ for the signed transition frequency. Let $v_j$ be its stress coefficient in $P_c$. In the integrated [mechanical vertex](circulation_stress.md) move the derivative onto the background by parts. The divergence of $T$ vanishes. Symmetry and zero trace remove the spin connection contraction. The sign of the occupied or missing column cancels the sign of its free chirality in the stress.

With $P_c=\sum_j v_j x_j(0)e^{-i\omega_j t}$, the computed nonzero frequency sums in this finite polynomial release are

| $\omega_j$ | Projected coefficient |
|---:|---:|
| −15 | −0.14773477585 |
| +15 | +0.22160216377 |

The sum 0.07386738792 agrees with the direct initial pressure projection $-\langle\sqrt y(1-y)^2(f_1'H_1+f_2'H_2)\rangle/N$. This separately checks the sign and normalization using the initial phase gradient. Raising spin order and quadrature from (10, 48) to (13, 64) changes each sum by less than $10^{-12}$.

The free shear and flow obey $\omega^4-(84/5)\omega^2+15=0$, giving frequencies 0.972698 and 3.981690. Both are real and distinct from the drive frequencies. The response is bounded at this order. The returning paths preserve memory, with no dissipation term. Evaluate the driven system by its constant coefficient modes and check the endpoint by direct integration.

The stress variation of the Hamiltonian is $-\gamma N\,\mathrm{Re}(\bar Q P_c)$. It fixes the first change of the charged amplitudes from this tensor alone,

$$
 \frac{\delta x_j(t)}{\gamma}=\frac{iN}{2}\eta_jv_j e^{-i\omega_j t}
        \int_0^t e^{i\omega_j s} Q(s)\,ds .
$$

The time integral is evaluated by a continuous sinc formula including equal frequencies. The free signed density has central derivative 3.75. At $2\pi$ the change of its zero from this tensor, divided by $\gamma$, is $-0.000002205+0.001004084i$. This is an isolated contribution to the charged motion. The scalar and tensor calculations use different orders of approximation, so we do not add their endpoints as a new trajectory.

## Check work, angular exchange and return

Let $c=4/5$. The real work and signed rotation balances use

$$
 E=\frac{|\dot Q|^2+15|Q|^2+c(|U|^2+|V|^2)}2,\qquad
 J=\operatorname{Im}\left[\bar Q(\dot Q+cV)+c\bar V U\right].
$$

Differentiation gives $\dot E=2\mathrm{Re}(\overline{\dot Q}P_c)$ and $\dot J=2\mathrm{Im}(\bar Q P_c)$. The change in the charged frequency form $\sum\eta_j\omega_j |x_j|^2$ including interaction energy is $-\gamma NE/2$ to first order. The change in its signed angular form $\sum\eta_j |x_j|^2$ is $+\gamma NJ/2$. The computed work and angular identities agree to within $3\times10^{-12}$ in normalized units.

At $2\pi$ the free source has repeated. The absolute shear coefficient $|Q|$ is 0.00155316. The shape part of $E$ is $1.82059\times10^{-5}$ and the path part is $4.61256\times10^{-7}$. The parent retains both shape and directional motion. A perfect one-circuit return fails, although bounded oscillation remains possible. These are coefficients of an infinitesimal response. This calculation omits the remaining tensor modes, the vector constraint during evolution, finite-coupling corrections and the nonlinear formation of the background. It establishes neither a physical instability nor stable encapsulation.
