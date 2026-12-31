# When an opening supports a circulating route

[Study](BHSM_SPIKES.md) · [Through and around](spike_flow.md) · [Traction](spike_skin.md) · [Calculation](../src/bhsm/systems/spike_period.py) · [Tests](../tests/test_systems_spikes.py)

**The same two openings can carry different flows if the parent supplies a circulation.** A circulation around one blocked section can remove the concentration at its inner end, but that choice increases the concentration at its outer end. This comparison locates the missing physical input precisely. The paths alone do not determine the circulation.

## Release just one condition

Keep the [strip calculation](spike_flow.md) at unit incident current and $0<a<b<1$. The two cuts are inaccessible segments on the spacetime side. The position variables describe only this test domain. Write $k=\pi/2$, $S=\sinh^2(kz)$, $A=\sin^2(ka)$, $B=\sin^2(kb)$, $s=\sin^2(ky)$. The passive solution has numerator $S+C_0$. Now keep the same divergence, local curl, wall conditions, reflection and drive, but allow circulation $\Gamma$ counterclockwise around the upper cut and $-\Gamma$ around its partner. Add a real constant $H$ to the numerator. This does not make the potential single-valued when the period is nonzero.

Put
$$
 I=\int_0^a\frac{dy}{\sqrt{(A-s)(B-s)}},\qquad
 J=\int_a^b\frac{dy}{\sqrt{(s-A)(B-s)}}.
$$
The extra term has the same value of $j_x$ at $y$ and $-y$ inside the opening. Its $j_y$ traces on opposite faces of the upper cut have opposite signs. Integrating around that cut and across the opening gives
$$
 \Gamma=2HJ,\qquad q-q_0=2HI,\qquad
 \boxed{q=q_0+\frac{I}{J}\Gamma}.
$$
Here $q$ is **signed** throughflow, $q_0$ its passive value, and $2-q$ goes around. Zero $q$ permits opposed streams in the opening. This calculation uses separated cuts. When a passage closes, one must recompute which independent circuits survive. A return path exists only when its consecutive sections can actually connect.

## Which choice costs energy?

The decaying added current is orthogonal in the energy integral to the gradient of the single-valued passive solution. Integrate by parts using zero divergence, no normal current on solid boundaries and exponential decay. Its stream function, chosen zero on the center line and walls, has values $\pm HI$ on the two cuts. Green's identity on this stream function gives half the sum of its two boundary values times the corresponding circulations. Therefore
$$
 E(q)=E_0+\frac{J}{2I}(q-q_0)^2,\qquad \partial_q E=\Gamma .
$$
The passive split is the unique minimizer in this family. A nonzero period has a positive excess energy even though a stationary circulation need not consume power. Reversing this period changes the split at the same cost. The computation supplies neither a drive for the period nor an electron spin or winding number.

At fixed signed flux the stream function has fixed differences between the walls and cuts. Its Dirichlet energy gives the same tip derivatives $E_a=-2\pi D_a$, $E_b=2\pi D_b$ as the passive solution with $C=C_0+H$ in the tip coefficients. This follows by the same boundary variation using the gradient rotated by a right angle and fixed Dirichlet values instead of fixed incident flux. When $q$ changes, include $\Gamma\,dq$ as well. Direct numerical differentiation checks all three derivatives.

| Unit incident current, $a=1/4$, $b=5/8$ | Upper period | Signed throughflow | Excess energy |
|---|---:|---:|---:|
| Single-valued potential | 0 | 0.862394 | 0.117756 |
| Opposite periods, first sense | −1 | 0.269885 | 0.414011 |
| Opposite periods, second sense | +1 | 1.454903 | 0.414011 |
| Remove inner singularity | −1.143548 | 0.184832 | 0.505169 |
| Remove outer singularity | +1.298734 | 1.631906 | 0.617452 |

## What survives sharpening?

Canceling one end requires $C=A$ or $C=B$. Both cannot hold for $A<B$. At a canceled end the local current falls as $\sqrt r$ in place of the $1/\sqrt r$ growth. At every other end the leading circular intensity contours remain. To avoid arbitrarily large intensity everywhere, this family would need a finite end profile, a changed near-end equation or other fields. Even a global period gives a locally closed current one-form. The [charged return test](spike_knot.md) explains why electrical twist asks for more.

## Which quantities can be inherited?

The [environmental selection rule](../theory/bhsm_environmental_child_compatibility_selection.md) tests admissibility, and the [discrete data at reconstruction](BHSM_N3_FIREWALL_CORE_CHILD_OWNERSHIP_V17_98.md) include orientation and incidence. Neither supplies $a$, $b$, $U$ or $\Gamma$. For example, the two signed-period rows preserve the available connections, all normal boundary data and the energy, while transferring different amounts. An independent relation to the parent state is needed to choose between them.

The [reciprocal join coordinate](../theory/ae3_reciprocal_join_localization_enclosure.md) offers a useful consistency check. It is defined on **one oriented orbit** with $d\sigma=W_J\,d\ell/Z_J$ and unit total rise. Extending that same formula to a network of paths would require every oriented sum of increments around a circuit to vanish, because $\sigma$ is single-valued. An everywhere positive increment on a directed loop fails this test. Two forward paths between the same ends must have equal integrals. Even if identical, dividing each by their combined integral gives a rise of only one half along either path. The original depth variable can continue to label material layers. Simply following it along branching or returning flow lines cannot establish the route law.
