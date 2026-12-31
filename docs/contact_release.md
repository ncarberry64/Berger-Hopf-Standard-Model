# Can the available field motion remove the growing responses?

[Physical conclusion](BHSM_RECIPROCAL_FLOW.md) · [Earlier single-mode constraint](timing_constraints.md) · [Solver](../src/bhsm/systems/reciprocal_flow.py) · [Quadratic calculation](../src/bhsm/systems/contact_release.py) · [Independent checks](../tests/test_systems_contact_release.py)

## Which motion is free?

Keep the [original charged phase](coupled_response.md) in one first spatial harmonic. The initial canonical perturbation of the passing population is zero. This permits an immediate change in the measured ray stress on the deformed geometry and a full subsequent response of all paths. The initial physical shear, its conjugate speed and, in the second family, both transverse electromagnetic polarizations and their momenta may have arbitrary complex coefficients. Each negative harmonic is the conjugate of its positive partner. No frequency, phase lock, external drive or nonlinear restoring term is imposed. The second angular direction follows by the exchange symmetry. A negative real temporal frequency in the *same* positive spatial harmonic is a separate disturbance.

Write the dynamical data as $x=x_0+B y$. Lift the free fields to the linear constraint rows $Cx=CAx=0$ by solving for the allowed scale coordinates and speeds, using the earlier dipole convention. The scale columns have full column rank with two remaining compatibility conditions. All the lifted tensor columns already meet them. For the Maxwell data keep the kernel of the two conditions on these columns. The electric constraint is included in the charged reduction. Verify the full rows on the resulting basis and reconstruct the lapse and shift in the time evolution.

Use the reduced Hermitian energy and angular forms $H,G$ of the [previous calculation](timing_constraints.md), pulled back to the coefficients $(1,y)$. For the closed, fixed-norm perturbation the two integrated tests require $E=J=0$ at quadratic order. The unchanged phase alone gives $E=-9.38391104\,10^{-5}$, $J=1.64205931\,10^{-7}$ in optical units. That bare phase is a **normalization**, not a proposed physical launch. The added fields can satisfy both tests. These remain necessary conditions for a nonlinear continuation.

## A bound for every choice of phases

For a simple growing pole $v_j$ of the real symmetric pencil, its projection relative to its own bare phase value is
$$
 r_j(y)=\frac{v_j^T G_{\rm dyn}(x_0+B y)}{v_j^T G_{\rm dyn}x_0}=1+M_j y.
$$
The transpose follows from the symmetric eigenvalue equation. The absolute values are independent of eigenvector normalization and common angular origin. Direct decomposition of the launch checks this projection.

Write $Q=H_{yy}$, $c=-Q^{-1}H_{y0}$ and $R^2=c^\dagger Qc-H_{00}$. In each tested projection $Q$ is positive definite. The allowed energy condition is $\|y-c\|_Q^2=R^2$. Let $d=\mathbf 1+Mc$, $W=M Q^{-1}M^\dagger$, $b=W^{-1}d$. The closest simultaneous zero is $y_*=c-Q^{-1}M^\dagger b$ and costs $C=d^\dagger b$ in this squared norm. If $C>R^2$, even ignoring the angular restriction there is no such preparation. Indeed,

$$
 \max_j |r_j(y)|\ \ge\
 \frac{\max(0,C-R\sqrt C)}{\|b\|_1}.
$$

Apply Cauchy-Schwarz to $b^\dagger M(y-c)$ and bound $|b^\dagger r|$ by the one-norm of $b$ times the largest component. For one row this gives $1-\sqrt{R^2/C}$ when positive. For a paired release of both angular axes, the independent first harmonics contribute additively to the quadratic energy. The lower bound on the maximum remains valid by applying the same inequality in the direct sum with each copy scaled by its own launch magnitude. The distinct angular constraints can only restrict the result.

## Two near-unit frequencies

Select the fastest computed growing pole within 0.1 of each of the two real frequencies $-1,+1$. The poles are identified by the projection after choosing the populations. No rate is used to set the fields of either background. The table gives $C/R^2$ and, when impossible, the lower bound on the larger relative coefficient. The two preparations belong to [different histories](contact_history.md).

| Preparation | Shear only | Lower bound | Shear and Maxwell | Lowest normalized Jacobian singular value at a simultaneous zero |
|---|---:|---:|---:|---:|
| Saved | 1.10403 | 0.04827 | 0.34813 | 0.488 |
| Same stress and inventory | 2.04296 | 0.30048 | 0.36895 | 0.452 |

These fractions describe a constraint ellipsoid. No outside energy requirement or missing mass follows from them. With free Maxwell data the nearest point uses only part of the budget. In the kernel of both complex rows take the extreme angular eigenvectors relative to the positive energy form. Move along their quarter circle about $y_*$ with radius $\sqrt{R^2-C}$. The angular form has opposite signs at its ends. A zero on the arc meets both integrated conditions while keeping both pole coefficients zero. The solver directly checks the original constraint rows, unchanged charged data and both forms. This is a constructed cancellation. The six real rows for the two budgets and two complex projections have full rank there. Thus arbitrarily small changes preserving the budgets can restore either growing projection. No selection of the cancelling data follows from the balances.

## A third response survives the enlarged family

The full scans revealed an additional growing contribution near temporal frequency $-3$ that couples strongly to this phase preparation. Test it by itself using the same enlarged Maxwell and shear family. It is a first **spatial** harmonic. Its projected charge on a passing-energy level and its proper circumference response at the charge zero are both nonzero.

| Preparation | Order | Real frequency | Growth per optical time | Lower bound on its own relative projection |
|---|---:|---:|---:|---:|
| Saved | 16 | −3.000152 | 0.00015681 | 0.999209 |
| Saved | 20 | −3.000126 | 0.00016272 | 0.999217 |
| Saved | 24 | −3.000126 | 0.00016229 | 0.999218 |
| Saved | 28 | −3.000126 | 0.00016229 | 0.999218 |
| Same stress and inventory | 20 | −3.000086 | 0.00007341 | 0.999100 |
| Same stress and inventory | 24 | −3.000076 | 0.00007179 | 0.999149 |
| Same stress and inventory | 28 | −3.000077 | 0.00007178 | 0.999148 |

At order 24 the two deliberately balanced cancellations of the near-unit modes retain 0.999956 and 0.999975 of this third coefficient respectively. The lower bound is relative to **that mode in the bare charged phase**. It says nothing about the fraction of energy, charge or original spatial distortion left over. It holds for arbitrary phases in the stated family. Independent changes of charged preparation or initial ray brightness fall outside the bound.

## Reliability and limitations

- The first three scans use the full restricted evolution matrix at cutoffs $(12,19,45,12,48,12)$, $(16,24,54,16,58,16)$ and $(20,28,64,20,68,20)$ in the [existing order](coupled_response.md#resolution-and-scope). All positive rates over $10^{-8}$ from these scans are retained. The $-3$ contribution was absent at order 12 and also absent at order 16 for the control. Its identification followed the scan. The smaller growing spectrum varies with resolution.
- At $(24,32,72,24,78,24)$ use two contour projections of the original constrained pencil at each selected frequency. Integrate $(zG-H)^{-1}G x_0$ around the previous pole with 14 points at radius 0.32 times its growth, then 12 points at 0.08 times that growth after the first frequency update. Use the transpose Rayleigh quotient and check the original pencil, dipole and constraint rows. This is a targeted check. A preliminary iteration that tracked the smallest singular vector of the geometric block lost the control pole near $-3$. The contour recovered it, agreeing with a separate full order-24 control scan at the reported precision.
- From orders 20 to 24 the near-unit frequencies change by less than $5\,10^{-13}$ in complex magnitude. The third changes by $6.58\,10^{-7}$ for the saved preparation and $9.80\,10^{-6}$ for the control. Its local charge projection changes more strongly, especially for the control. The bound is a result about these finite systems. A continuum claim would need control of the omitted response as well as of the allowed initial data.
- The [supplementary refinement](../scripts/bhsm_reciprocal_refinement.py) follows just the $-3$ contribution to $(28,36,80,28,88,28)$. From order 24 to 28 the growth changes by about $3.1\,10^{-10}$ for the saved state and $8.4\,10^{-9}$ for the control. The bare phase projections on proper circumference are $2.6091\,10^{-5}$ and $9.5473\,10^{-6}$. The charge changes on the passing level are $0.00217$ and $0.000977$. In the control that charge amplitude shifts by about 22% on this last refinement. The growth and projection bounds are much less sensitive than the local charge amplitude.
- Equation and signed-form checks use unit dynamical norm, as a small charged fraction amplifies absolute residuals under charge normalization. For example, the original order-16 saved third mode has charged norm 0.0488 per dynamical unit. Its absolute quadratic energy residual was about $1.91\,10^{-7}$ per squared charged unit and $4.54\,10^{-10}$ per squared dynamical unit. The finest contour result also satisfies the tighter absolute check per charged unit. The [relative readings](contact_balance.md) use unit charged norm. Finite-grid residuals and repeated arithmetic supply numerical evidence, without an interval certificate.
