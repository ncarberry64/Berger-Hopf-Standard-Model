# Which internal response could distinguish the families?

[Encapsulation study](BHSM_ENCAPSULATION_RESPONSE.md) · [Calculation](../src/bhsm/systems/encapsulation_mass.py) · [Saved results](../artifacts/systems/encapsulation_response.json) · [Tests](../tests/test_systems_encapsulation_response.py)

## What is fixed before comparing masses?

The [action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) uses $K=k(k+2)$, $q_H=k-2j$ and the tree weight $t=\exp[-(K+(a^2-1)q_H^2)/(4\pi)]$. The common historical shape is $a=1.157054135733433$. Here $q_H$ is internal. The electric charge is the same on all three charged-lepton slots. The [transport of the internal operator](../theory/ae3_c2_hopf_semigroup_transport.md) preserves the projectors. Moving the surface by itself does not provide an equation for varying $a$.

Two descriptions of a possible additional logarithmic reduction are $XK+Yq_H^2$ and $Aq_H^2+Bj^2$. On the three retained charged leptons, $K=3q_H^2+8j^2$ exactly. Hence $A=3X+Y$ and $B=8X$ make all three responses identical. Ratios alone cannot establish whether a change came from the geometry of the tree operator or separate suppression in two directions.

| Retained sector | Heavy, middle, light labels $(k,j)$ | $K-3q_H^2-8j^2$ in that order |
|---|---|---|
| Charged leptons | (0,0), (5,2), (9,3) | 0, 0, 0 |
| Up quarks | (0,0), (6,0), (10,1) | 0, −60, −80 |
| Down quarks | (0,0), (6,3), (8,2) | 0, −24, 0 |

These are [saved labels](../artifacts/systems/baseline.json). If the action supplies a universal change with $X\ne0$, the alternatives disagree by $X$ times the last column. This gives an independent test with no measured quark mass input. Transfer between sectors still needs [a common dynamical law](BHSM_SHARED_RESPONSE.md) and compatible mass definitions.

## What would the two directions have to produce?

For the [saved comparison](parent_mass_reference.md) set $L_i=\log(t_i/p_i)$. The two projections follow by inverting the fixed charge and index weights,

$$
 L_e=9A+9B,\qquad L_\mu=A+4B,\qquad
 A=(4L_e-9L_\mu)/27,\quad B=(9L_\mu-L_e)/27.
$$

The comparison gives $A=0.001510078730$, $B=0.002177910211$. Relative to the [historical equal coefficients](bhsm_eta_projection_no_overfit.md) the first would have to decrease 26.863% while the second increases 5.482%. The [pole invariant](../theory/ae31_charged_lepton_pole_dressing_invariant.md) checks only $27B$ in logarithms. A second independent comparison is essential. Two positive extra suppressions on top of the historical factors cannot do this. Neither inferred number enters a forward solve. No action term has selected the relative [charged stiffness](charged_stiffness_action_selector_v1.md).

## Does the actual scalar response supply enough interference?

The [two-vertex test](encapsulation_kinetic.md) leaves a general positive static quadratic form possible on the original tree inputs. There is a stricter test of two concrete shapes. Work in the coordinates $v(t)=(1,t)^T$ of the auxiliary and normalized intrinsic vertices. For a chirality with positive kinetic matrix $K_X(z)$ nondecreasing in squared frequency up to the tau, set $G=K_X(z_e)$ in units of its tau contraction at the tau pole. Define the quadratic $f(t)=v(t)^\dagger Gv(t)$. Its minimum is at

$$
 b=-\mathrm{Re}\,G_{01}/G_{11}
$$

using zero-based matrix indices. If $G_{11}=0$, positivity makes $f$ constant. On the tree inputs at least one chirality must have $E=f(t_e)\ge d_e=t_e/p_e=1.033748897\ldots$ since $d_e$ is the geometric mean of the two kinetic ratios. Monotonicity gives $T=f(1)\le1$. Thus that chirality needs $G_{11}>0$. The triangle inequality for the two endpoint vectors after application of $G^{1/2}$ gives

$$
 G_{11}(1-t_e)^2\le(\sqrt E+\sqrt T)^2,\qquad
 b=\frac{1+t_e}{2}+\frac{E-T}{2G_{11}(1-t_e)}
 \ge\frac{\sqrt{d_e}+t_e}{\sqrt{d_e}+1}=0.5042963\ldots .
$$

This test allows different left and right responses. It assumes the mass term itself is unchanged and there is no singularity between the electron and tau in this response.

Consider a positive channel form $M=\sum_i w_i v(t_i)v(t_i)^T$ plus any nonnegative diagonal. If a contribution to $G$ is proportional to $M^{-1}$ with positive coefficient, its center is $M_{01}/M_{00}$, at most $\sum_i w_i t_i/\sum_i w_i$. Positive sums of inverses preserve the largest such bound, since the centers average with weights proportional to their $G_{11}$. Adding a nonnegative diagonal to $G$ cannot raise this positive ceiling.

* The [universal scalar derivative term](../theory/ae31_c2_full_scalar_derivative_pole.md) has exactly the equal-weight shape after reversing channel order and rescaling the intrinsic coordinate. Its center is **0.3534573**. The [saved matrix](../artifacts/action_extension/BHSM_AE31_C2_FULL_SCALAR_DERIVATIVE_POLE.json) verifies both traces. The singular part fixes a shape only. It supplies no finite scalar propagator.
* For the [responding moving surface](encapsulation_rows.md), the Hessian of the sum of three independent stationary energies under probes $\delta x_i=\delta a+t_i\delta b$ is exactly the weighted form with $w_i=F_i''(x_i)$. Each probe keeps its own compensating parent. The returned center is **0.3368831**. This sum tests the shape of the three responses. It does not describe three simultaneously occupied particles or identify mechanical curvature with a quantum propagator.

Even allowing arbitrary positive strengths, the inverse forms above cannot reach 0.5042963. If the first two weights were equal, an inverse of this type would require the tau weight to be at least 1.91287 times either light weight, before any additional diagonal suppression. That is a necessary inequality, not a prescription for choosing a weight.

The [finite mixed response](../theory/ae31_c2_lepton_composite_mixing_structure.md) contains state-dependent coefficients. The [common ultraviolet shape](../theory/ae31_c2_scalar_uv_hessian_factorization.md) leaves them undetermined. Coherent occupation changes, a chirality-changing response, low spectral support or a finite matrix of another shape can evade the test. A new calculation must determine these terms on the same domain and state as the charged pole.
