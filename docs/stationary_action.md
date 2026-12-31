# How lapse and shift alter the local interaction

[Whole system](BHSM_SYSTEM.md) · [Shared weak response](BHSM_WEAK.md) · [Calculation](../src/bhsm/systems/stationary_action.py) · [Tests](../tests/test_systems_stationary_action.py)

**At all 371 saved states, letting the geometry satisfy its local equations reverses the sign of one fourth derivative.** The derivative measures the response to changing the rate of common expansion. Its direct term is negative. Allowing lapse and shift to respond beyond first order gives a larger positive correction. The derivative with respect to the size coordinate stays negative.

This result concerns the local BHSM-AE-2.0.0 action, evaluated numerically. A sign of a fourth derivative alone cannot establish stability, a scattering amplitude or a particle property. No later weak coupling is inferred from this sign.

## Which variables can be eliminated?

The [retained expression](../src/bhsm/interface/aether_jax_full_local_action.py) evaluates a local action $S(x,m)$ at 96 quadrature points. The 74 entries of $x$ are 37 geometric coordinates and 37 coordinate velocities. The 24 entries of $m$ set the lapse and shift. They are stationary variables in this local calculation. The [saved states](../artifacts/flagship_integration/BHSM_N12_GATE7_AUGMENTED_FIXED_DESCRIPTOR_NEWTON_ENDPOINT_CANDIDATE.npz) supply the same coordinates, velocities and auxiliary variables together. No path is solved again.

Let $S_m=0$ and suppose $B=S_{mm}$ is invertible. Stationarity allows a local branch $m=m(x)$. It need not minimize $S$. A direction $d_i$ in the retained coordinates has full tangent
$$
L_i=(d_i,-B^{-1}S_{mx}d_i),\qquad g_{ij}=S_3[L_i,L_j,e_m].
$$
Here $e_m$ denotes an open auxiliary slot. Differentiating $S_m=0$ once gives the tangent, and a second differentiation gives $m_{ij}=-B^{-1}g_{ij}$. The calculation solves linear systems.

Write $F(x)=S(x,m(x))$. Because $S_2[L_i,e_m]=0$, the first three responses are
$$
F_i=S_1[L_i],\qquad F_{ij}=S_2[L_i,L_j],\qquad
F_{ijk}=S_3[L_i,L_j,L_k].
$$
Differentiate the third derivative. Each of its three lifted arguments can change. This gives exactly
$$
\begin{aligned}
F_{ijkl}={}& S_4[L_i,L_j,L_k,L_l]\\
&- g_{ij}^{T}B^{-1}g_{kl}
 - g_{ik}^{T}B^{-1}g_{jl}
 - g_{il}^{T}B^{-1}g_{jk}.
\end{aligned}
$$
For two size and two velocity arguments there is one size–size pairing with velocity–velocity, and two mixed pairings. The minus signs arise from the auxiliary equation. Since $B$ is indefinite in these samples, either sign of the correction is possible. A test with explicitly solvable quadratic auxiliary variables checks all five fourth derivatives in two different auxiliary bases.

This reduction is a way to carry geometry into the second, third and fourth variations together. If reduced vertices are used, the same eliminated lapse and shift must be omitted from any subsequent internal exchange sum. A propagating exchange between physical modes is a separate calculation.

## What the saved states show

The two independent probes at a single state are $q=q_0$, the logarithmic common size coordinate, and $v=\dot q_0$, its velocity in the original coordinate clock. All other entries of $x$ stay fixed. The values are raw derivatives in retained units, without Taylor factorials. The direct column already includes the first response of lapse and shift in every slot.

| Saved index | Direct $S_4[L_v,L_v,L_v,L_v]$ | Correction | Reduced $F_{vvvv}$ | Reduced $F_{qqqq}$ |
|---|---:|---:|---:|---:|
| 0 | −10,476,792 | +18,415,408 | +7,938,616 | −533,757 |
| 185 | −10,481,590 | +16,830,549 | +6,348,959 | −670,910 |
| 370 | −10,593,880 | +16,249,840 | +5,655,960 | −751,080 |

The reduced velocity derivative ranges from approximately 5.58 million to 7.94 million over the samples. The mixed derivative $F_{qqqv}$ has opposite signs at indices 141 and 142. These are findings at sampled states. No enclosure between samples is claimed.

The following checks use the saved arrays in place.

- The auxiliary gradient norm is below $10^{-10}$, the auxiliary block has ten negative eigenvalues and its spectral condition number is below 6300 at every sample.
- At indices 0, 185 and 370 the [analytic action](../src/bhsm/interface/aether_n3_exact_full_local_action_jet_v17_60.py) checks the value, gradient and Hessian against automatic differentiation within $2\times 10^{-12}$ times the larger of one and the reference norm.
- At those three indices a separate numerical check perturbs each retained probe by $\pm10^{-5}$. It initializes the auxiliary coordinates with the tangent, then solves their nonlinear equations with three Newton updates. Centered differences of the resulting reduced Hessians recover every cubic and quartic entry within relative tolerances $10^{-5}$ and $3\times 10^{-4}$, respectively.

In a full checkout with the acceleration dependencies installed, call `bhsm.systems.stationary_action.audit(Path.cwd())` from the repository root with `src` on the Python path. The function verifies the saved array digest before evaluating the action. The algebra tests need only NumPy and pytest.

## What remains for the whole system

These are local variations in two directions. A physical history must tie velocity changes to derivatives of the same coordinate changes, include endpoint and seam terms and impose the remaining constraints. Its physical spectrum and normalized external modes still have to be selected. Carrying this result into the later weak sector also requires an explicit map between the actions and clocks. These data leave those requirements open.
