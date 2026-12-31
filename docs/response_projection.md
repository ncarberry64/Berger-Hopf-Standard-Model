# Which spatial changes can the two charged channels see?

[Moving response](BHSM_MOVING_RESPONSE.md) · [Previous homogeneous probe](channel_impulse.md) · [Calculation](../src/bhsm/systems/response_projection.py) · [Checks](../tests/test_systems_response_projection.py)

**The saved optical state resolves thirteen independent radial profiles for each real charged channel.** Just three profiles per channel already separate the three instantaneous scalar readings from the three immediate current responses. This is a statement about the information in the retained model. The parent still has to determine which spatial fields are present and how strongly they respond.

## What the action specifies

The [intrinsic term](../theory/ae31_c2_intrinsic_m4_lepton_action.md) inserts $Y_f$ in a chirality-changing bilinear. The [charged gauge rewrite](../theory/ae31_c2_lepton_composite_mixing_structure.md) inserts a unit matrix on the same family space. Its bare inverse on an admissible positive coexact current-C2 mode is $5/(3G_{C2})$. This assigns the interaction strength to the auxiliary quadratic block. Integrating out the auxiliary field restores the original interaction. It must be counted once.

For a real local multiplier on the optical slice, put the common time and radius conversion in the amplitudes. Write $\alpha(y)$ for the auxiliary change and $\beta(y)$ for the intrinsic change multiplied by $Y_\tau$. Let $t_f=Y_f/Y_\tau$. The exchange operator for one family is then

$$
 B[\alpha+t_f\beta]=X\otimes C[\alpha+t_f\beta].
$$

$X$ swaps the two mass rows. $C$ multiplies each spatial spin component by its argument and projects back to the retained basis. This is a conditional projection of the local vertices. Identical spatial profiles leave one visible combination per family. If the profiles differ, the two spatial matrices can be linearly independent even in one family.

Three separate choices of basis matter here.

* The internal Yukawa operator supplies $t_f$. The [internal profile normalization](../theory/ae31_c2_universal_scalar_profile_transport.md) is an integral on the Berger space.
* The real radial modes used below are scalar test functions on the optical three-sphere, normalized with the measure $dy$. They span local perturbations allowed by the reduced reflection symmetry.
* The current-C2 gauge kernel acts on coexact **vector** modes. In the optical [Maxwell reduction](circulation_moving.md) the first transverse eigenvalue is 4, while the constant scalar has eigenvalue zero. A mode number in one basis does not select a profile or a residue in the other. The [earlier cap calculation](../theory/ae31_c2_v1566_dynamic_dtn_recovery.md) also rules out adding a second bulk response using the same gauge coefficient.

A physical calculation needs the projection of the current kernel into the left-right bilinear on the moving history, including the mode overlap, measure and clock. The [common singular scalar matrix](../theory/ae31_c2_scalar_uv_hessian_factorization.md) fixes a channel shape. Its singular generalized eigenvalues are identical. Finite mixing and the [external-frequency derivative](../theory/ae31_c2_composite_lorentzian_kinetic_pole.md) are needed for a normalized physical direction. Rescaling a channel and inversely rescaling its vertex cannot supply either.

## Exact finite spatial range

Use the [reflected particle and vacancy](circulation_moving.md) and a real axisymmetric multiplier $h(y)$. The mass exchange changes sign under the reflected mass rotation. The subtraction of the vacancy changes the sign again. The pair therefore samples $h(y)+h(1-y)$. We restrict to fields preserving this relation. An odd field acting independently on two columns would require a larger state. With normalized measure $dy$ on $0\le y\le1$ use

$$
 h_k(y)=\sqrt{2k+1}\,P_k(2y-1),\qquad k=0,2,4,\ldots
$$

where $P_k$ is the Legendre polynomial. Let $U,D$ denote the two arrays of real spatial basis functions, one for each spin component. In the [linked basis](../src/bhsm/systems/circulation_moving.py),

$$
 C[h]=\operatorname{diag}\left(\int_0^1 U^T h U\,dy,\ \int_0^1 D^T h D\,dy\right).
$$

At winding $n=5$ and upper radial order $N=10$, products of upper functions span $y^5\mathcal P_{20}$, with $\mathcal P_j$ polynomials of degree at most $j$. Products of lower functions belong to $y^6(1-y)\mathcal P_{18}$, a subspace of the former. Reflection-even projection kills exactly the odd members of $y^5\mathcal P_{20}$. Such a member vanishes to order at least five at **both** ends. It has the form $y^5(1-y)^5 q(y)$ with $q$ odd about $1/2$ and of degree at most 15. There are eight such directions. Consequently the even projection has dimension $21-8=13$, filling every even polynomial through degree 24. Duality gives thirteen independent matrices $C[h_0],\ldots,C[h_{24}]$ with even subscripts. Every higher even mode has zero first-order matrix.

For a fixed input $k$, the largest polynomial degree in the first-order integrals is $25+k$. The quadrature also resolves $25+2k$ for the squared profiles used below. The implementation checks the spatial rank and the vanishing first-order matrix for $k=26$. The uniform mode gives the exact exchange used at the previous checkpoint.

## What the two observables distinguish at trip 1156

For the saved complex column $c$, let $A$ be the [matter Hopf current operator](lepton_optical.md), the product of the mass-row and spatial-spin signs. The pair has $J=2c^\dagger A c$. Two linear readings of a profile are

$$
 S[h]=2c^\dagger B[h]c,\qquad
 L[h]=\left.\frac{d}{d\theta}J\!\left(e^{-i\theta B[h]}c\right)\right|_0
     =2i c^\dagger[B[h],A]c.
$$

$S$ is the instantaneous energy derivative at fixed column and fields. $L$ is the immediate change of the bare Hopf current per unit scalar impulse area. They use the same matrix, with different operations. Neither is a rest mass, a magnetic moment, or the long-time response of the induced Maxwell field.

| Saved preparation | $J$ | $S[h_0]$ | $S[h_2]$ | $L[h_0]$ | $L[h_2]$ |
|---|---:|---:|---:|---:|---:|
| Electron | 1.483046 | 0.000122599 | 0.000145076 | −0.000071778 | −0.000089966 |
| Muon | 1.483325 | 0.000940960 | 0.000165867 | 0.0119848 | 0.0104516 |
| Tau | 1.359938 | 0.503325 | 0.410927 | −0.715581 | −0.668841 |

Read the three [stored preparations](../artifacts/systems/charged_channels_history.json) independently. Only the electron is the original release. For each family, assemble the two rows $(S_f,t_f S_f)$ and $(L_f,t_f L_f)$ acting on the **same** vector of auxiliary and rescaled intrinsic profile coefficients. Each row is normalized to unit Euclidean length for the singular-value check. This rescaling preserves rank.

| Profiles in each channel | Input coefficients | Joint rank | Smallest reported singular value |
|---|---:|---:|---:|
| Constant only | 2 | 2 | 0.84491 |
| Degrees 0, 2 | 4 | 4 | 0.03241 |
| Degrees 0, 2, 4 | 6 | 6 | 0.00519 |
| Even degrees through 24 | 26 | 6 | 0.08242 |

Even a single free channel with six modes through degree 10 reaches rank six here. Fitting these instantaneous numbers could therefore mimic independent changes in all six readings without identifying the mechanism. This also shows why a uniform-probe exclusion need not apply to a spatially varying response.

For a more direct test let $P$ project onto the common null space of the three scalar rows and let $\ell_f=(L_f,t_f L_f)$. By Cauchy–Schwarz, the greatest current slope attainable with a unit profile vector while keeping all three scalar readings zero, divided by the unconstrained maximum, is $\|P\ell_f^T\|/\|\ell_f\|$. It is **28.65%, 16.56% and 15.35%** for electron, muon and tau. The ratios assume equal coefficient norm in these rescaled coordinates. The existence of independent directions survives invertible coordinate changes. Their physical cost needs the finite scalar response. This calculation chooses no amplitudes from measured masses or moments.

## A projection error that matters for the mixed contact

The [action's mixed contact](../theory/ae31_c2_lepton_composite_mixing_structure.md) comes from squaring the first-order operator. With projection $P_s$ on the retained spatial spinors and real multipliers $h,g$, the difference between projecting the full mixed product and forming it from compressed matrices is

$$
 2C[h g]-\{C[h],C[g]\}
 =P_s h(1-P_s)gP_s+P_s g(1-P_s)hP_s .
$$

The family factor $t_f$ multiplies this identity in the rescaled convention. The difference vanishes if either multiplier is constant. For $g=h$ each of the two equal terms measures discarded norm squared. At the electron cut for $h_2$ the per-term loss is about $6.63\times10^{-6}$ out of 1.39155. For $h_{26}$ the first-order compressed matrix vanishes, yet the full squared expectation is about **1.24676**. This limits what can be reconstructed from any number of time samples in the retained basis. An invisible first-order profile can still enter a higher-order contact through modes outside the truncation.

This distinction applies to the order of projection in the parent calculation. A squared contact should not be added separately to the first-order optical Hamiltonian. Likewise, a nonuniform projected multiplier can fail to commute with another projected local operator even when the two underlying multiplication operators commute. Test the corresponding instantaneous charge and angular sources directly for any new spatial pulse.
