# One return through the magnetic reversals

[Grounding study](BHSM_GROUNDING.md) · [Starting field](field_reconnection.md) · [Calculation](../src/bhsm/systems/grounding_cycle.py) · [Tests](../tests/test_systems_grounding_cycle.py) · [Values](../artifacts/systems/grounding.json)

**We can separate a change in magnetic pattern from a change in magnetic strength, then measure the work each contributes to a disturbed parent.** The pattern contribution changes sign with the disturbance direction. Both signs occur with the same four central reversals.

Continue the [five departures at trip 1431](../artifacts/systems/particle_identity_history.json) with each state's own incoming trace. One optical flight lasts $2\pi$. The reference here is the original occupied trial. At 1158 the other four histories received opposite small turns based on either the full acceleration or its returning-ray part. They have since evolved under identical equations. No force is switched off. Use the [original strain convention](grounding_parent.md) for global energies, and the [reference Maxwell convention](grounding_local.md) for local transport. These are complementary balances and cannot be added together.

## What changes at a reversal

Use $A=H(y)d\phi+H(1-y)d\psi$ and $H(y)=y p(y)$ as in the [previous connection test](field_reconnection.md). The magnetic direction in angular coordinates is proportional to

$$
 K=(H'(1-y),H'(y)).
$$

At $y=1/2$ write $g=H'(1/2)$. When $g=0$ the field vanishes on the entire central torus. At that instant $\partial_t K=\dot g(1,1)$ but $\partial_y K=H''(1/2)(-1,1)$. Any smooth ideal transport of the magnetic two-form would require $\partial_t K+V^y\partial_y K=0$ there. Terms involving derivatives of the velocity, volume changes and finite rescaling multiply the vanished field. **No such velocity can cancel a nonzero $\dot g$.** This is a local obstruction at a simple crossing. All lines away from nulls still lie on tori or axes. The calculation does not identify two flux tubes exchanging endpoints, a reconnection outflow or a change to the underlying spacetime topology.

The field has equal angular components at the center and so does the tangential electric field. The radial Poynting flux is zero there throughout the trip, including at every null. A reversal therefore gives no direct radial export at that surface. At the instant of a null the reported voltage follows the fixed diagonal loop, which loses its preferred magnetic direction at that instant.

| Fraction of trip | $\dot g$ | Loop voltage | Total power to parent before losses | Direct magnetic pressure power |
|---:|---:|---:|---:|---:|
| 0.334779 | −0.005653 | +0.019748 | +0.008292 | $-2.64\times10^{-8}$ |
| 0.485485 | +0.004243 | −0.021221 | −0.001899 | $+3.70\times10^{-7}$ |
| 0.834261 | −0.005640 | +0.019608 | +0.002693 | $-1.65\times10^{-8}$ |
| 0.984790 | +0.004206 | −0.021142 | −0.000203 | $+1.65\times10^{-7}$ |

The last two columns are **global**. Both pressure and power can be nonzero elsewhere when the central field vanishes. We bracket sign changes on the sampled trajectory and interpolate within each bracket. All five histories give the same sequence of signs. Twelve further brackets for $H'(0)$ concern the axes. The earlier line-turn ratio $H'(1)/H'(0)$ is singular there. These counts do not exclude unsampled roots.

## Strength, helicity and shape

Write $p_j$ for the 27 retained coefficients. Differentiation gives $(yP_j^{(0,1)}(2y-1))'=(j+1)P_j^{(1,0)}(2y-1)$. Reflection gives a curl eigenvalue $c_j=2(j+1)(-1)^j$ for each paired potential in the chosen orientation. With $C=\mathrm{diag}(c_j)$ the reference energy and helicity satisfy

$$
 U_B=\|Cp\|^2/\lambda,\qquad
 \mathcal H=2p^TCp,\qquad
 \dot{\mathcal H}=4\dot p^TCp=-2\int E\cdot B .
$$

The factor of two in the potential norm counts the two angular components. Because $|c_j|\ge2$, $|\mathcal H|\le\lambda U_B$. The gap above this fixed-helicity lower bound increases from 0.00023881 to 0.00024121. Helicity varies, so this gap gives no available energy budget for grounding.

Decompose $\dot p=\gamma p+b$ with $\gamma=(Cp)^TC\dot p/\|Cp\|^2$. Then $(Cp)^TCb=0$. The direction change $b$ contributes zero instantaneously to $\dot U_B$ but can change $\mathcal H/(\lambda U_B)$ and the magnetic pressure pattern. A pure rescaling can induce a loop voltage while preserving the line directions. The global Hamiltonian below includes strain as well as $U_B$.

## Energy and momentum reaching the parent

Count positive work out of the charged system. Let $D$ denote physical strain, $P$ its charged pressure vertex, $s$ differential rotation and $J$ improved angular momentum. The [reciprocal equations](grounding_parent.md#where-the-work-goes) give

$$
 -\Delta H_{\rm charged}=\int(s^T\dot J-\dot D^TP)\,dt
 =\Delta H_{\rm parent}+\Delta L_{\rm contact}+\Delta L_{\rm shear}.
$$

Here the charged system includes the matter, electromagnetic fields and their interactions. For the original trial the positive and negative sampled increments of the left side separately sum to about 0.01207 and −0.00701 on the finer grid. The cumulative transfer falls as low as −0.00278. The net before losses is +0.005060404. The parent retains +0.004473618. Angular contact and shear record 0.000583577 and 0.000003209 in losses. Their microscopic destination remains unspecified. Within the parent, traveling rays gain 0.004633130, the material loses 0.000003363 and the other stores together lose 0.000156149. A stored departing wave can return.

| Contribution to parent work | Optical energy |
|---|---:|
| Differential rotation from matter, including the charge rate in the connection | +0.005215374 |
| Differential rotation from the potential rate | +0.000036288 |
| Matter deformation including the current interaction | −0.000191753 |
| Electric pressure | +0.000000169 |
| Magnetic pressure | +0.000000325 |

The magnetic Hamiltonian **gains** $5.82110\times10^{-6}$. Electric conversion supplies $6.14650\times10^{-6}$ and magnetic pressure transfers $3.25402\times10^{-7}$ to deformation. This split uses the actual coupled trajectory. It cannot establish the result of removing a field from the equations.

The first angular field momentum gains $3.14518\times10^{-5}$ from matter. The reflected plane has opposite signs. The first parent rays independently give $2.48764\times10^{-4}$ to material rotation. The second ray inventory stays fixed. There is **no net rigid torque between the charged sector and the parent** on these histories. Work from differential rotation is compatible with this restriction.

For the four shape coordinates $d$ with $D=\sigma d$ and ray moment $m$, integrate the actual momentum equation

$$
 \Delta\dot d=\int(-\sigma P_{\rm magnetic}-\sigma P_{\rm electric}
 -\sigma P_{\rm matter}-\omega^2 d-K_{\rm ray}^Tm)\,dt .
$$

In the saved order of diagonal and shear modes at indices 0 and 2, magnetic pressure contributes $(6.040,-7.623,1.303,-0.398)\times10^{-4}$. Including all forces gives $(-7.288,2.645,-1.394,2.967)\times10^{-4}$. These are generalized impulses on the parent. The dominant matter and elastic terms nearly cancel. This is different from assigning the impulse of an isolated particle in flat space.

## The local and global signs differ

Reconstruct the same [moving occupation markers](grounding_local.md#energy-in-a-moving-tube) from the evolving state. The pressure fluxes below include motion of the markers. They are integrals over one trip in the reference optical frame.

| Enclosed occupation | Net EM energy out | Stored EM change | Radial momentum out | First angular momentum out | Second angular momentum out |
|---:|---:|---:|---:|---:|---:|
| 0.25 | −0.000250764 | +0.000004468 | 0.013921 | 0.000011297 | 0.000000122 |
| 0.50 | −0.000299756 | +0.000006666 | 0.019086 | 0.000036356 | 0.000002460 |
| 0.75 | −0.000336830 | +0.000002881 | 0.022705 | 0.000226121 | 0.000062097 |

The half-occupation marker sends energy outward at departure. Over the trip it admits 0.000157906 by the instantaneous Poynting flux plus 0.000141850 by sweeping over the field. The stored increase leaves a net integrated source of −0.000293090 inside, including the correction to the electric energy convention. This last value is inferred by subtraction. The signed charge inside stays between 0.49310 and 0.49996 on the refined grid. The three regions are nested. The momentum fluxes require bulk reactions and the radial frame term. No marker defines a separate physical wall or a surface where energy must enter the parent.

## Which disturbance is reduced

Use $\delta$ for disturbed minus original at the same time. Three comparisons answer different questions.

1. **Signed excess.** Both minus histories initially have more charged energy than the original. During the trip their excess grows by $4.65\times10^{-7}$ and $5.41\times10^{-7}$ for the ray and full turns. Both plus histories have a deficit that grows in magnitude. Although each parent gains energy, the histories with an excess give less to the parent than the original does. The signed transfer alone does not preferentially remove that excess.
2. **Field differences.** Use the positive reference energy
   $E_\delta=(\|C\delta p\|^2+\|\delta v\|^2)/\lambda+\lambda\,\delta\rho^Tg^{-1}\delta\rho/2$,
   where $g$ now denotes the positive Gauss matrix and $v$ the canonical electric variable. Differentiate it using the two actual histories. The free curl terms cancel. The remaining terms are the current, rotation, magnetic force and interaction corrections to $\dot v$, the velocity correction $\delta(\dot p-v)$ and the charge rate. This is a squared distance, distinct from a difference of Hamiltonians.
3. **Mechanical differences.** For $E_d=(\|\delta\dot d\|^2+\|\omega\delta d\|^2)/2$ the elastic work cancels. Each remaining force contributes $\int\delta\dot d^T\delta F\,dt$. Write magnetic force as $F_B=U_B n$, with $n$ the force pattern per magnetic energy. The exact finite difference
   $\delta F_B=\overline n\,\delta U_B+\overline{U_B}\,\delta n$
   uses arithmetic means of the two endpoints at each time. The second term measures the effect of a changed stress pattern at fixed strength. This term includes every change of pattern, so it cannot single out reconnection.

| Initial turn at 1158 | Change in $E_\delta$ | Change in magnetic difference energy | Change in $E_d$ | Magnetic strength work | Magnetic pattern work |
|---|---:|---:|---:|---:|---:|
| Full − | −0.916% | −0.201% | −0.00766% | +0.748 | +3.404 |
| Full + | −0.910% | −0.188% | −0.00801% | +0.766 | +3.295 |
| Rays − | +0.820% | +1.638% | −0.17526% | −3.046 | −2.790 |
| Rays + | +0.833% | +1.655% | −0.17058% | −2.971 | −2.841 |

The last two columns use $10^{-15}$ optical energy for the small differences. For full turns, matter pressure removes more mechanical difference energy than the rays add. For ray turns the largest reduction comes from the rays. Magnetic pressure is small on both comparisons. The squared charge-density difference changes by about +11% for the full turns and −16% for the ray turns. The two returned force patterns therefore do not show joint contraction of all these measures. No claim of long-time growth follows from one return either.

## Resolution and scope

The [driver](../scripts/bhsm_grounding.py) checks the hashes of five inputs. It joins every state exactly, checks the initial powers and fluxes independently, then saves the five new [restart traces](../artifacts/systems/grounding_history.json) at 384 intervals with full floating-point precision. The report gives ranges in the order start, end, minimum, maximum. The second run subdivides the same departure splines into 768 intervals and tightens the integration tolerance. Tables use the refined values. Across all five cases the central crossing times move by less than $3.1\times10^{-10}$ of one flight, the sampled endpoint coordinates differ by less than $3.0\times10^{-11}$ and the field-energy ratios change by less than $1.3\times10^{-7}$. The integrated local fluxes are less precise, with net energy changes up to $6.2\times10^{-8}$ between resolutions. The refined work and impulse residuals stay below $1.7\times10^{-10}$.

This checks the new time integration. The spatial truncation, previous history and angular symmetries remain fixed. The two angular directions of the unstable [distorted loop](grounding_stability.md) are absent from these axisymmetric histories. Transferring the observed powers to that loop as a prescribed force would assume the very coupling under test.
