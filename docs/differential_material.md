# Can the rotating pattern carry its own material load?

[Main study](BHSM_DIFFERENTIAL.md) · [Tied pattern](renewal_profile.md) · [Material equation](cycle_material.md) · [Calculation](../src/bhsm/systems/differential_material.py) · [Checks](../tests/test_systems_differential_material.py)

**The saved material angle cannot stay stationary under the retained loads.** The previous launch calculation removed the leading *extra* pressure near each tip. Here we test the underlying rotating state itself. Even if another part of the parent cancels its integrated load, the local material equation still requires a specific force. A regular radial electric field is too weak near the tip to supply it.

## A test on the whole rotating pattern

Use the [saved angular balance](renewal_profile.md), with folded coordinate $x$ from the middle, $s=\cos x$, tip distance $\rho=\pi/2-x$, $\tau=F'$, $\Lambda=1-F^2$, $P=15\tau\Lambda^2/8$ and parent radius $R=\zeta r$. The angle $f$ sets $\tau=\sin^2(2f)/\int\sin^2(2f)$. Vary the material at fixed parent metric, clock, wave positions, **canonical** momenta, signed occupation and scalar data. An independent variation of the label can momentarily break local angular cancellation. At axial cancellation the quadratic shift energy has zero first variation.

Write $H_F$ for the derivative of $rH$ through $F$ after integrating $F'$ terms by parts. The [normalized material reaction](material_reaction.md) contributes the angle gradient

$$
 h_{\rm label}=4\cot(2f)\tau\left[D+\int_x^{\pi/2}H_F(z)\,dz\right],
 \qquad D=-\int_0^{\pi/2} F H_F\,dx .
$$

This scalar $D$ measures a material load. It is neither angular momentum nor electric charge. Use [the pressure study](renewal_stress.md) for the wave densities $M,E$ (magnetic including radial gradient, electric, without the factor $p/2$), shear cost $p\,B$ and projected derivative $R_P$ with $p=\Lambda s$. For principal factors $h_i$ and the same two currents $j_C$ as in [the launch test](renewal_launch.md),

$$
 R_P=\frac{\langle T\rangle\sum_i h_i^2}{2\zeta s}
 -\sum_C \frac{(U_C/h)\cdot j_C}{\zeta^2s\sqrt{Cr}} .
$$

The inverse lengths in this expression are fixed physical conversion factors during variation. The three moments are $\int F^2s(M-E)$, $2\int F^2sB$ and $-\tfrac{15}8\int\tau\Lambda(1-5F^2)R_P$. They are invariant under rotation about the axis. Direct variation of the energy with $F\mapsto F-\epsilon F[1-\exp(-(1-F)/\eta)]$ preserves both endpoints and approaches their sum as $\eta\downarrow0$.

| Contribution | 40 wave modes |
|---|---:|
| Both waves | +0.5516193 |
| Angular shear above the undeformed metric | +0.0070360 |
| Occupation and scalar readout | +0.8858839 |
| Sum | +1.4445392 |

These are terms of the reduced calculation. The absolute background metric, independent normal spinor motion and other parent forces remain separate. The [localized join comparison](return_material.md) also has a positive contribution in its own stated normalization. With $R_F=2R$, $V_0=\pi^4R_F^7/2$, $U=\kappa_1 X/2+X^4/8$, $K=\kappa_1+X^3$, $I=V_0\int s^3\Lambda K$, that contribution is $2rV_0\int F^2s^3[U-K/(8I^2)]$. Here $\kappa_1\ge0$, $X\ge m=3/R_F^2$ and $I\ge I_0=V_0m^3\int s^3\Lambda$. Thus $U-K/(8I^2)\ge m^4(1-1/(mI_0^2))/8$. The corresponding numerical lower estimate exceeds 64 in the retained lift. Its absolute normalization is conditional. No comparison to a measured electron or a sum across independent actions is implied.

## Even after removing the integrated load

Assume differentiated powers $f\sim b\rho^u$, $\tau\sim t\rho^{2u}$, $\Lambda\sim l\rho^{2u+1}$ with $l=2t/(2u+1)$. The saved material has $u=(\sqrt{33}-1)/8=0.59307033$. A smooth finite coefficient in a time-dependent leading power is allowed. For any $1/2<u<1$ set $d=4/R_F^2$. The singular part of the existing join law is

$$
 X\sim d(f_\rho^2+3f^2/\rho^2)\sim A\rho^{2u-2},\qquad A=d b^2(u^2+3).
$$

This comparison keeps the [join kinetic and potential terms](cycle_material.md). The static density $s^3\Lambda X^4$ is integrable. The inertia density in proper time is asymptotic to $V_0lA^3\rho^{8u-2}$. When $D\ne0$ the gradient starts at order $\rho^u$, precluding stationarity with these direct forces. Now grant $D=0$ exactly, with no extra singular tail.

The direct variation of $rV_0s^3\Lambda X^4/8$ gives the leading terms $rV_0d[3s^3\Lambda X^3 f/\rho^2-\partial_\rho(s^3\Lambda X^3 f_\rho)]$. The same energy has $H_F\sim-rV_0 A^4\rho^{8u-5}/4$. Substitution gives

$$
 h_{\rm direct}+h_{\rm label}\sim rV_0 d b t A^3\,C(u)\rho^{9u-4},\qquad
 C(u)=\frac{2[3-u(9u-3)]}{2u+1}-\frac{u^2+3}{2(8u-4)} .
$$

The linear term in $X$ and the inverse inertia correction are lower order. For the saved powers the other retained terms have $H_F=O(\rho^{4u-1})$ for the waves, $O(\rho^{8u-3})$ for the shear and $O(\rho^{4u})$ for the projected reading. Each is smaller than the quartic tail. No added singular radial or constraint force has been assumed.

The coefficient is strictly negative throughout $1/2<u<1$. Multiply $-C$ by $8(2u-1)(2u+1)$ and set $z=u-5/8$. The result is $561/256-29z/32+(1219/4+290z)z^2$. The quadratic coefficient exceeds 268, which proves positivity by completing the square. Thus adjusting the fractional exponent alone cannot cancel the quartic comparison while the stated lower-order assumptions hold.

On the saved branch the direct and label coefficients are $1.47622636$ and $-2.25080618$. The residual is $(1067-203\sqrt{33})/128$. Dividing by the material inertia, in parent time $t_{\rm proper}/R$ the required relative acceleration is

$$
 \frac{f_{tt}}{f}\sim-\frac{(2u+1)C(u)}{2\rho^2}
 =\frac{0.84667022}{\rho^2}.
$$

The nonzero coefficient excludes stationarity. A smooth change of leading amplitude on a common time scale also cannot supply that acceleration. A boundary region evolving on a shrinking time scale, an independent material motion or an additional force could change the test.

## What electric pressure would have to do

Use an independently fixed [radial Gauss displacement](depth_force.md) $Q$ with electric energy $\int Q^2/(2\zeta N\Lambda s^3)$, $N=(64\pi^2/3)R$, in the folded normalization. It contributes a **negative** moment $D$ and a **positive** tail $H_F=FQ^2/(\zeta N\Lambda^2s^3)$. Grant the integrated cancellation again. For this electric term alone to supply the missing local gradient, its $H_F$ must have order $\rho^{8u-5}$ and the right coefficient. Therefore

$$
 Q\sim Q_0\rho^{6u},\qquad
 \frac{|Q_0|}{l A^2\sqrt{\zeta N rV_0}}
 =\sqrt{\frac{-C(u)(8u-4)}{2(u^2+3)}}=0.29331485 .
$$

This number is a dimensionless pressure requirement. Either sign gives identical work. A compact variation of $\Lambda$ on a rescaled annulus checks the result independently. The required electric field scales as $\rho^{4u-4}$, divergent even though its energy integral is finite. Additional changes to the current, metric and angular constraints would also need to be included in an actual charged solution.

With no point charge at a tip the required exponent is $6u=3.55842$. Several source classes cannot supply it.

- Charge density per depth bounded in magnitude by a constant times $P$ gives $Q=O(\rho^{6u+3})$.
- For any finite set of [independent normal half-densities](normal_domain.md) $G=\Lambda v$ with $v\in H^1_0$, $|v(\rho)|\le\sqrt{\rho}\,\|v'\|_{L^2(0,\rho)}=o(\sqrt{\rho})$. Bounded charge bilinears then give $Q=o(\rho^{2a+2})$ with $a=2u+1$, so the exponent is 6.37228. This uses actual half-densities, with no additional angular volume factor.
- A bounded charge density in ordinary local volume gives $Q=O(\rho^4)$. A bounded physical radial electric field gives $Q=O(\rho^{a+3})$.
- A smooth radial vector current vanishes at least linearly at the shrinking orbit, so its flux is $O(\rho^4)$ per unit proper time. Uniform smoothness over a finite time cannot create the required leading power from regular initial data. Boundedness of the radial component alone gives only $O(\rho^3)$ flux. It does not exclude a nonsmooth current.

These exclusions concern this material comparison and the claimed compensation by radial electric pressure alone. They leave a moving radial geometry, extra boundary terms and independent singular stresses open.
