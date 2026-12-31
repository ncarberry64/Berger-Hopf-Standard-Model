# Can material polarization preserve the winding and give back its charge?

[Joint result](BHSM_CLOSURE.md) · [Moving geometry](closure_motion.md) · [Calculation](../src/bhsm/systems/closure_response.py) · [Checks](../tests/test_systems_closure_response.py)

**Yes in a conditional field calculation, with an important limitation.** A common positive kinetic coefficient can keep the occupied winding defined for a complete breathing period and return all the polarization charge. The original charged states finish in a different distribution. The sufficient response is extreme, and no material equation has selected it.

## Take one variation for pressure and current

Use the [local neutral kinetic terms](coupled.md#local-gauge-variation) and allow their common scale $z$ to change with the surroundings. The weights are $6z,10z$, hence $16z$ on the photon and $(60/16)z$ on the difference field. This tests an evolving coefficient in the local reduction. The full cap can act differently on electric and magnetic energy. No additional free current is prescribed.

On the conformal round sphere write $D=zE$, $H=zB$, $E=-A'$ in photon temporal gauge. With $\lambda=1/(32\pi^2)$ the equations give
$$
 D'=\operatorname{curl}H-\lambda j,\qquad B'=-\operatorname{curl}E,\qquad
 \operatorname{div}D=\lambda\rho.
$$
Here $(\rho,j)$ is the signed four-leg source. Relative to unit kinetic weight the same field has the extra apparent source
$$
 \rho_{\rm pol}=\operatorname{div}(E-D)/\lambda,\qquad
 j_{\rm pol}=[(D-E)'+\operatorname{curl}(B-H)]/\lambda .
$$
Its continuity equation is an identity. In particular $\rho_{\rm pol}=(1/z-1)\rho$ for homogeneous $z$. When $z$ returns to one with zero slope, the polarization density and current vanish pointwise, whatever the final charged state. The integrated signed charge is zero throughout. One cannot add the apparent source on the right of the equation for $D$ a second time.

For either direction let $k$ be its coupling, $\lambda$ or $\kappa=2/(15\pi^2)$. For that direction the kinetic Hamiltonian at fixed displacement and magnetic field is
$$
 T+U=\frac{\langle|D|^2\rangle}{2kz}+\frac{z\langle|B|^2\rangle}{2k}.
$$
The generalized force from changing $z$ along a coordinate $u$ is $(T-U)\partial_u\log z$. The work on the gauge field is $-(T-U)(\log z)'$ in addition to its current work. Sum both directions once. A material history must supply the opposite work. Even a coefficient returning to its initial value can exchange net energy.

## Follow a class of histories

Retain the [initial data and neutral equations](redistribution_neutral.md), $|s|\le\mu_0/30$, and $r=1+\epsilon\sin^2\pi\tau$ with $0\le\epsilon\le1/128$. Use a positive differentiable $z$ rising from one, possibly remaining constant, and falling to one with zero endpoint slopes. Let
$$
 I=\int_0^1 z^{-1}d\tau,\quad M=\max z,\qquad I\le1/8000,\qquad MI\le5/4 .
$$
These inequalities describe a sufficient class only. They imply $M\ge8000$ **within that class**. An example has $M=10000$ with two ramps of length $10^{-5}$ and interpolation $3x^2-2x^3$ across each ramp. The estimate uses only the inequalities. The example shows they are consistent. Neither the peak nor the duration is proposed as a physical value.

## Control the coupled evolution

Use the [spatial band norm](recovery_margin.md#analytic-budget) at constant radius of analyticity 1.01. All metric and kinetic coefficients in this comparison are spatially homogeneous. Bootstrap each charged leg's error from the massive free comparison by $e=0.000020$, the scalar modulus error and its radial energy norm by $\eta=10^{-7}$ and the sum of neutral potential norms by $P=0.0000074$. Include every unit combination of the two occupied columns. The signed free current is $-4d\omega\sin(\omega\tau)v$, and the difference current is one eighth of it. Adding the four-leg error $(20+12e)e$ and $3/8$ times that error respectively gives analytic current bounds $8,1.01$ and spatial RMS bounds $3.47,0.435$. The free density and initial displacement are unchanged.

In the photon wave subtract $(E_i/z,0)$, where $E_i$ is the initial longitudinal field. It is curl free. For the remaining $(E,B)$ the unforced norm growth rate is at most $[-(\log z)']_+$ since the curls cancel. The gain from $s$ to $t\ge s$ is at most $M/z(t)$ by the single rise and fall. The source at $s$ costs $\lambda |j(s)|_*/z(s)$. Integrating over the triangle yields
$$
 \sup|A|_*\le\int_0^1 |E|_*\,d\tau\le0.0084 I+8\lambda M I^2/2<0.0000031 .
$$
Here and below the integrated field includes the removed longitudinal part.

For the neutral direction let $W$ be the scalar inertia in the saved units, $m^2=\kappa Wr^2/4$, $\nu=m/\sqrt z$, and $h=r'/r$. Use potentials $N,\Phi$, modulus $a$ and $E_n=-N'-\nabla\Phi$. In the [earlier equations](redistribution_neutral.md#separate-the-photon-and-the-difference-field) replace the neutral displacement by $zE_n$ and the curl term by $z\operatorname{curl}B_n$. Gauss uses $\operatorname{div}(z E_n)$. The scalar radial and phase equations are unchanged since the divergence of the curl vanishes. Remove the exact spatial mean comparison $\Phi_*=-4x/(Wr^2)$ from the potential and the free initial gradient $E_{ni}/z$ from the field. The comparison mean solves $\Phi_*'=-2h\Phi_*$. It has no spatial gradient.

Bound the joint norm $R$ of
$$
 (E_n-E_{ni}/z,\ B_n,\ \nu N,\ \nu(\Phi-\Phi_*)).
$$
The mass terms from $E_n'$ and $N'$ cancel in the quadratic energy, as do curl and the gradient-divergence pair. Growth is at most $|h|+[-(\log z)']_+$ before the remaining sources. The signs follow from $\nu'/\nu=h-(\log z)'/2$. For $K=0.01353>\kappa$, define
$$
 f=1.01K+3(56)^2(2\eta+3\eta^2)P,\qquad
 k_a=\frac{6\eta P+K\mu_0(1+\epsilon)67/(2\cdot53^2)}{1-3\eta}.
$$
The vector forcing costs $f/z$, including the difference between $a^2$ and one. The nonlinear phase remainder costs $k_a$ before multiplication by $\nu$, using the analytic series for $1/a$. The scalar source estimate from the earlier radial energy calculation is
$$
 (1.016)^2[3P^2(1+3\eta)/4+67\mu_0/W+(9/2)\eta^2(1+\eta)]<\eta.
$$
The constant $1.016$ bounds $\exp\int|h|$. By the triangular integral and $\int z^{-1/2}\le\sqrt I$,
$$
 \int R\le1.016\,MI(fI/2+56 k_a\sqrt I).
$$
Dividing by the small $\nu$ would lose precision. Instead use the symmetric first-order equations for $(N,\Phi-\Phi_*)$ with forcing $-E_n$ and the phase remainder. Their norm grows at rate at most $2|h|$. Including the mean and the initial gradient gives
$$
 |\Phi|_*+|N|_*\le4/W+1.415(1.016)^2[0.0045 I+\int R+k_a]<P .
$$
Finally the leg error is below
$$
 2.51\left[\sup |A|_*+\mu_0(\epsilon/2+(1+\epsilon)\eta)+3P/8\right]<0.000019 .
$$
The multiplier includes the leg error itself. These strict bounds close the trials. As in the [earlier continuation proof](redistribution_neutral.md#return-to-the-existing-rank-test), finite lifted prefixes close, products respect grade, spatial derivatives cancel in each joint energy, and convergence at a smaller radius identifies the smooth solution. There is no angular cutoff.

The [free block gaps](induction_winding.md) exceed $0.00044[0.266-(2+0.00090)/30]/(4\cdot1.001)$. The calculation subtracts the unrounded error for an arbitrary unit spin combination. The two minimum singular values exceed **0.0000025** throughout. Continuity preserves winding −1. At time one the dipole differs from its free value by at most $4(e+e^2)$ and is below **0.542**. Thus even though the apparent material charge vanishes, the original field has not returned.

## Can that same term carry the radial load?

Repeat the wave estimate in RMS. The photon pair multiplied by $z$ has norm at most $0.00367+3.47\lambda MI$. For the difference pair the bound on $z$ times the norm is
$$
 0.00196+1.016M[(0.435 K+3(56)^2(2\eta+3\eta^2)P)I+56 k_a\sqrt I] .
$$
Multiply each bound by $\sqrt I$ before squaring and dividing by twice its coupling. The sum bounds the integrated conformal gauge kinetic energy by **0.000007**. The force conjugate to $\log z$ cannot exceed this amount in absolute time integral.

For a separate radial work test retain exactly the [two previous pressure terms](cycle_transfer.md), angular profile and tip ratio. Assume only the explicit dependence of $z$ on radial length can add pressure. At fixed $z$ the conformal angular trace exceeds 7.9. The free fermion part exceeds $8-2\mu_0/30-2\mu_0^2$. Per leg the kinetic expectation error is at most $4e+1.5e^2$ since the spatial generator has band norm to RMS bound $(n+1.5)/c_n\le1.5$. Subtract the potential bounds and the possible negative scalar gradient and potential pressures bounded by $W r^2[\eta^2+(1+\eta)^2P^2+3\eta^2(1+\eta)^2]$. The scalar kinetic and gauge traces are nonnegative. Proper time weighting cancels the conversion from conformal energy to physical pressure.

The earlier deficit exceeds $0.0027$ times this integrated trace. Consequently the supremum of the absolute logarithmic derivative of $z$ with respect to radial length would have to **exceed 3000**. This condition concerns the extra coefficient pressure alone. If changing geometry also alters angular loading, the radial operator or the carrier variation, the [full balance](redistribution_geometry.md) must be used. The assumed history supplies no physical explanation for this large sensitivity.
