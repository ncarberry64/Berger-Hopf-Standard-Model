# Can normal momentum or a pressure correction finish the balance?

[Parent study](BHSM_PARENT_RESPONSE.md) · [Calculation](../src/bhsm/systems/parent_work.py) · [Checks](../tests/test_systems_parent_work.py)

The [mean inverse solution](finite_balance.md) identified a pressure and the work it must do. Here we test two ways to supply that pressure. Letting the contact store radial momentum without any extra energy leads to cumulative drift. Adding a reversible radial pressure while leaving all angular forces unchanged under nearby deformations violates the equality of mixed work derivatives.

## Allow moving matter at fixed total energy inventory

Use the [mean conservation equations](normal_balance.md) on the round caps, with the same proper clock, $R_p=\zeta R$, $x$ from median to $b=\pi/2$, $H=\dot R/R$. Write $\epsilon,M,p_x$ for energy, radial momentum and radial pressure per depth. In this test retain the projected angular pressure trace $\beta(x)\Pi(t)$, normalized $\int\beta=1$. Include the common intrinsic Maxwell field once. Impose zero net radial energy flux at the two endpoints, zero pole traction and finite stress. No assumption of zero local radial motion is required. The two integrated equations are
$$
 \frac{d}{dt}\int_0^b\epsilon\,dx=-H\left(\Pi+\int_0^b p_x\,dx\right),
 \quad
 \frac{d}{dt}\int_0^b xM\,dx=\int_0^b p_x\,dx-W\Pi,\qquad
 W=\int_0^b x\beta(x)\tan x\,dx .
$$
The second follows by testing $\dot M+p_x'+\beta\Pi\tan x=0$ with $x$. The median term vanishes by its weight. For a moving internal cut one recovers the same result only after reuniting the two faces. The saved [folded profile](material_reaction.md) gives $W\simeq0.13547136$. The replay verifies $W>0.1352$ by a directed lower sum. Divide the cap into 4,096 equal cells. In $15x\sin x(1-F^2)^2/(2\pi\zeta)$ take $x\sin x$ at the left endpoint and the decreasing carrier factor at the right. Drop the final positive cell.

If $\int\epsilon=E$ is exactly the intrinsic budget, $\dot E=-H\Pi$ gives $\int p_x=0$ wherever $H\ne0$. Continuity extends this to isolated turning points of a nonconstant sinusoidal radius. The weighted momentum decreases by $W\int R\Pi\,d\tau$ over an interval in conformal time. In particular

| Controlled initial state | Interval | Lower estimate of the decrease |
|---|---:|---:|
| [Compensated lowest level](parent_recoil.md) | 8 periods | 0.00094 |
| [Positive-energy two levels](parent_excited.md) | 4 periods | 4.319 |

The arithmetic uses $W>0.135$ and the respective trace bounds. These are finite-interval statements about the displaced controls. For indefinite screened motion the same sign forces unbounded drift if this budget is kept. A periodic momentum cannot supply the missing mean work. With **zero momentum rate** the second equation instead requires $\int p_x=W\Pi$. For the positive-energy example this exceeds $1.079/R$. A static radius alone does not constrain the pressure via the first equation. Additional energy, altered angular stress, variable mass or flux through the external boundary changes the test.

## Vary the angle and the normal length independently

Consider a conservative instantaneous response in a neighborhood of the round metric. Fix the canonical state and the material labels during a virtual variation. Let $c=\cos x,s=\sin x$, $B=B_0\exp(u c^2)$ be the normal metric length and $a=a_0 c\exp(y c^2)$ the common angular radius. These probes preserve the pole slope. Take $u=0$ first and vary $y$. The normalized material profile is unchanged on this path. For the conformal spatial energy in the preceding comparisons the angular pressure trace per depth becomes $\Pi\beta e^{-yc^2}$, with $\Pi$ the original integrated trace. This follows from the inverse angular length at fixed canonical data. Only this projection is tested.

If no extra angular pressure or radial momentum rate is present, the required total normal pressure divided by $\Pi$ is
$$
 I_y(x)=\int_x^b\beta(t)l_y(t)\,dt,\qquad
 l_y=e^{-yc^2}\tan x(1+2yc^2).
$$
Indeed the logarithmic derivative of the angular radius is $-\tan x-2ysc$. The projected matter already supplies part of this normal pressure. With $P=\tau g(F)$, $\tau=4c^2/\pi$, $\beta=P/(\zeta c)$, the [normalized material variation](material_reaction.md) gives
$$
 A_y(x)=\tau(x)\left[\int_x^b q_y(t)\,dt-\int_0^b F q_y\,dt\right],
 \qquad q_y=\frac{g(F)}{\zeta c} l_y .
$$
The work coefficient required of the remaining response for the $u$ probe is $\Pi\int c^2(I_y-A_y)$. Reverse the order of integration and use
$$
 \int_0^x c^2\,dt=\pi F/4,\quad
 \int_0^x \tau c^2\,dt-F(x)\int_0^b\tau c^2\,dt=sc^3/\pi .
$$
The two normalized coefficients at $y=0$ are $0.12095551$ and $0.02660991$. Since $\partial_y l_y|_0=sc$, the required derivative of their difference is
$$
 D=\frac1{4\zeta}\int_0^b P s(\pi F-sc)\,dx
   \simeq0.0671029703>0 .
$$
The sign is exact since $\pi F-sc=2x+sc>0$. An independent test perturbs the radial measure, recomputes its normalized cumulative profile and differentiates the projected Hamiltonian.

For a twice differentiable added energy $H_{\rm ret}(u,y)$, pressures are negative derivatives. Equality of mixed derivatives implies
$$
 \left.\partial_u\left(-\partial_y H_{\rm ret}\right)\right|_{0,0}=\Pi D .
$$
Consequently a reversible reaction that supplies the normal pressure under angular changes must change the angular pressure under normal changes. Setting the angular reaction to zero **in the entire neighborhood** contradicts this identity. It may vanish at one geometry. A history-dependent response, extra degrees of freedom or a different metric projection requires its own variation. The calculation determines a required slope without adding a spring or choosing a new material law.
