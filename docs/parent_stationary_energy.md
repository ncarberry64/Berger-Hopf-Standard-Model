# How much energy does the moving parent contribute on a stationary branch?

[Parent energy study](BHSM_PARENT_ENERGY.md) · [Earlier stationary calculation](exchange_steady.md) · [Numerical calculation](../src/bhsm/systems/parent_stationary_energy.py) · [Tests](../tests/test_systems_parent_stationary_energy.py)

**The parent contributes slightly more energy in the muon comparison. The difference is about one millionth of an optical energy unit.** The total occupied-minus-empty energy ratio is 1.000096 on this branch. Even a common shift of the energy origin and a common conversion of the clock cannot reproduce the three archived lepton masses. This result concerns the chosen circulating pair with a moving meridian and a fixed global optical radius.

## Keep the same parent and remove the entire excitation

Use the [moving layer](preparation_skin.md), optical clock and raw [pressure response](organize_flow.md) of the previous release. Retain all four tensor loads without subtracting a chosen column. Hold the isotropic background, material inertia $I=1/48$, stiffnesses, and geometry of the optical paths fixed. The layer can rotate and flex. Its rest stress and the work of forming it are outside this incremental functional. The common background cancels by assumption.

The occupied state includes a normalized addition, a reflected reference deficit and their Maxwell fields. The pair is neutral overall but has angular numbers $(5,-5)$. The compensating inventories in the parent must then be $(-5,5)$, including the first layer momentum. The second population retains its corresponding rigid orbit means. The diagonal tensor means vanish. Keep the first positive spatial branch with massless level $+6.5$ and vary only $x=m_f R$ using [the same internal ratios](lepton_optical.md). The [saved stationary archive](../artifacts/systems/level_exchange.json) gives a summary for the electron. The new calculation reconstructs its column for the component energies, boundary velocities and mass derivative, and checks the summary. No formation history is repeated.

In the empty comparison the charged addition, reference deficit, their fields and both compensating inventories are removed together. All perturbations can then vanish and the incremental energy is zero. This reference keeps both **total** angular momenta and total charge zero. Separate occupation, parent momenta and transparent orbit means differ between the two sectors. A trajectory preserving all those separate labels cannot remove the excitation. Removing only the charge column leaves unbalanced parent momenta. The locally neutral launch also fails as an empty reference because it still contains both occupations.

## The layer moves even at steady energy

Let $B=J/\sqrt{2Z}$ be the angular source, $A$ the positive diagonal shift kernel, $C$ the map from angular profiles into the layer, $U$ its velocity map and $P$ the four raw matter and Maxwell stresses. Evaluate the [stationary shifts](preparation_dynamics.md) $w_1,w_2$ and relative layer velocity $v$ at each charged and Maxwell state $X$. The coordinate rate is $v+Cw_1=s e_0$ with no flex drift. The angular intensity $h_1$ satisfies $h_1-Uv=0$ on the moving face. Both transmitting orbit means and the shear condition hold. The charged phase and uniform material angle can keep advancing while all these energies stay constant.

In scaled angular units, with norms integrated over the corresponding skies and flight age, the stationary energy is
$$
 F=H_0(X)+\tfrac12\sum_{i=1}^2(\|h_i\|^2+w_i^TA^{-1}w_i)
       +\tfrac I2 v^Tv-\tfrac12P^T\mathcal R P.
$$
Here $H_0$ is the bare pair including Maxwell energy. The bulk strain $d=-\mathcal R P$ uses the positive response $\mathcal R$ after elimination of the tensor sky. The last term includes the charged stress work $d^TP$, tensor sky energy, its coupling and the elastic cost. Adding the stress work to the reduced expression again would double count it. The calculation reconstructs all four contributions and verifies the equality. The charged operator and Maxwell equation include the reciprocal force from the same $d$. Full pressure and angular transport residuals are checked at this stationary solution.

| Quantity in optical units | Electron | Muon | Tau |
|---|---:|---:|---:|
| $x$ | 0.000445937 | 0.0901117 | 1.50000 |
| Bare pair and Maxwell energy | 12.99950399 | 13.00075349 | 13.34125724 |
| Net tensor adjustment | −0.00542271 | −0.00542167 | −0.00514813 |
| Parent including all couplings | 0.028480255 | 0.028481293 | 0.028753333 |
| Total above empty | 13.02798425 | 13.02923478 | 13.37001057 |
| Uniform angle rate $s/\sqrt Z$ | −0.004733838 | −0.004733838 | −0.004733835 |
| Nonrigid relative rate norm divided by $\sqrt Z$ | 0.001559103 | 0.001559103 | 0.001558995 |

The net tensor adjustment is included in the parent row. The bare energy difference is 0.00124949745, the parent difference is 0.00000103817 and the combined difference is 0.00125053562. The displayed rates use the optical time and orientation. No actual local skin radius is inferred from the meridian.

## Follow the same positive branch through all three masses

An explicit local bound connects the three calculations. Use angular degree 7, radial order 10. The [earlier stationary estimates](exchange_steady.md#bounds-for-the-stationary-map) bound the Hamiltonian response to changes of the column projector and scaled Maxwell field by $0.525,0.072$ respectively. The Maxwell update has bounds $0.144,0.018$ and maps into radius 0.071. These estimates concern the interaction vertices, independent of the constant mass term. We include that entire mass term in the free operator and change the projector estimate.

For $0\le x\le1.501$ the free level gap to its nearest neighbor exceeds 0.977 from $\sqrt{7.5^2+x^2}-\sqrt{6.5^2+x^2}$. Let $V$ denote the interaction part of the one-column Hamiltonian. At the free massive column and zero transverse potential its norm is below 0.034. To check the full interval, the two mass blocks of that column have identical spatial rows. All interaction vertices are block diagonal. The scalar density is unchanged, the angular and tensor sources are affine in the first block weight, and the electric-stress vertex multiplies the same density. The correction matrix is therefore affine in that weight. The code checks both endpoints.

On the ball of projector distance 0.15 from this free column and field norm 0.09,
$$
 \|V\|\le0.034+0.525(0.15)+0.072(0.09)<0.12 .
$$
Projecting the eigenvalue equation off the original free column bounds the new distance by $0.12/(0.977-0.12)<0.15$. Comparing two perturbed operators instead gives denominator at least $0.977-2(0.12)$. In the maximum of the two distances the update thus contracts by at most $\max\{(0.525+0.072)/(0.977-0.24),0.144+0.018\}<0.81$. This selects a unique nearby stationary ray within this ball for each $x$. The estimates use existing finite numerical matrix bounds without interval certification. A separate calculation at angular degree 9 and radial order 12 changes each tabulated quantity by less than $10^{-8}$. The contraction estimate is for the original resolution only.

## An independent energy bound and the third-family check

The stationary ray is smooth in $x$ by the simple eigenvalue and contraction. At fixed inventories its energy derivative is $F'=2c^\dagger M c$, where $M$ exchanges the two mass blocks. Responses of the fields, normalized column and velocities cancel by stationarity. Re-solving on both sides checks this derivative to $10^{-9}$ absolute error. Write the one-column operator as $D+xM+V$ and its eigenvalue as $\omega$. Because $DM+MD=0$,
$$
 \omega F'=2x+\langle MV+VM\rangle,\qquad
 |\omega F'-2x|\le0.24 .
$$
The frequency is at least $6.5-0.12$ and at most $\sqrt{6.5^2+1.501^2}+0.12$. Thus
$$
 |F_\mu-F_e|\le\frac{(x_\mu-x_e)(x_\mu+x_e+0.24)}{6.38}<0.004646 .
$$
For the tau difference split the integral at $x=0.12$, changing the frequency bound where the numerator changes sign. One obtains
$$
 F_\tau-F_\mu\ge \frac{(x_\tau-0.12)^2}{\sqrt{6.5^2+1.501^2}+0.12}
                 -\frac{(0.12-x_\mu)^2}{6.38}>0.28 .
$$
Even for an arbitrary common offset and scale the adjacent spacing ratio is therefore below 0.017. The direct value is **0.00366967**, compared only afterward with **0.06291723** from [Operation Muon](../artifacts/systems/operation_muon_family_pauli_20261215.json), a relative error of −94.17%. This excludes a common affine conversion of these three stationary energies into the archived masses.

The two signs of the free spectrum provide variations of both energy signs about this branch, as checked in the [tests](../tests/test_systems_parent_stationary_energy.py). A stationary saddle need not be reached by the moving release. Neither the moving meridian nor the fixed global radius resolves the local shape, the full parent constraints or the kinetic normalization of an isolated charged pole.
