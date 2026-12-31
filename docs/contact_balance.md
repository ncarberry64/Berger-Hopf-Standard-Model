# Does the energy balance at rest persist during a bend?

[Moving support](BHSM_MOVING_SUPPORT.md) · [Static comparison](electron_profile.md) · [Mode and observers](BHSM_ELECTRON_INTEGRATION.md) · [Calculation](../src/bhsm/systems/contact_balance.py) · [Checks](../tests/test_systems_contact_balance.py)

**On the saved growing mode, the pair and field reinforce part of the change in passing energy at the chosen charge level.** Total density varies as the spatial curvature changes. This happens in the coupled equations with reciprocal forces and no prescribed return pulse. The near cancellation at rest compares two different equilibria. Stability concerns the response to a disturbance of one equilibrium.

## Follow the same physical reading

Start at the old steepest proper gradient of passing energy at $y=0.9000526421$. Follow the level of proper signed charge density through that orbit, $q=3.5436045964$ in the saved units. The gradient $q_y=19.68162704$ makes this a regular marker. This choice reverses the earlier [charge readout at a fixed passing energy](BHSM_ELECTRON_INTEGRATION.md). It supplies a reference surface for comparison. It need not follow a material element or define an electron boundary.

Use the recorded growing mode of the first angular direction of the smooth opposed pair, winding input five, with unit charged column norm. Each entry is the magnitude of a **complex first-order coefficient** multiplying $\exp(i\phi-i z\tau)$ with the conjugate added for a real perturbation. Energies are proper densities times $2\pi^2 R^4$. For the total, evaluate spatial curvature independently of the path and charged readouts.

| Observer prescription | Passing | Pair and Maxwell field | Total from curvature | Pair and field divided by passing, complex |
|---|---:|---:|---:|---:|
| Normal to optical slice | 17.528726 | 0.752062 | 17.757622 | $0.01222+0.04113i$ |
| Zero total energy flux | 17.156146 | 0.820519 | 17.757622 | $0.03453+0.03309i$ |

Add the complex coefficients before taking magnitudes. Exact cancellation would give $-1$ in the last column. In the zero-flux frame the in-phase part of the pair and field change reinforces the passing change by about 3.45%. The complex sum agrees with the curvature readout within $5.2\times10^{-9}$ in the saved projection. Adding twelve radial test functions for the charged readout alone changes its value by $3.1\times10^{-8}$ or less. Neither check bounds errors outside the finite model.

## Separate geometry from the two sources

Write the spatial metric as $R^2s^2m$ with $s=S+u$, $m=g_0\exp Q$. Here $g_0$ is the unit round metric and $Q$ is transverse and trace free there. In the [optical action](coupled_geometry.md) the background extrinsic curvature vanishes, so its quadratic terms give zero first variation in the normal constraint. Through linear order,

$$
 \gamma s^4\rho_{\rm tot}=\tfrac12s^2\mathcal R[m]-2s\Delta_m s+
 |\nabla s|_m^2-\ell s^4 .
$$

The first variation of $\mathcal R[m]$ vanishes for this shear on the unit sphere. Vary the entire expression including $s^{-4}$ and keep $\ell$ fixed. With round derivatives,

$$
 \gamma S^4 \delta\rho_{\rm tot}=
 -6Su+6u\Delta S-2S\Delta u+2\nabla S\cdot\nabla u
 -4u|\nabla S|^2/S+2S Q:\nabla^2 S-Q(\nabla S,\nabla S).
$$

For either source with background optical energy $H$, optical stress $\Pi$ and canonical perturbation $B$, use

$$
 S^4\delta\rho=B-\tfrac12 Q:\Pi + u\,\partial_S H -4uH/S.
$$

For passing rays the explicit derivative is zero and $B$ comes from the retarded path response. For the pair and field, $B$ is the [lapse vertex](selection_joint.md) of the signed columns, Gauss and Maxwell perturbations. The explicit derivative is the scalar mass term. The calculation evaluates these vertices independently of the curvature reading.

## Change observers and track the level

In the normal frame let $\delta j_i$ be the total optical momentum from the [momentum constraint](coupled_geometry.md). Use $v_i=\delta j_i/(H_{\rm tot}+\Pi_{{\rm tot},ii})$ along the stationary principal angular directions to move to the zero-total-flux frame to first order. Background radial currents vanish. With proper charge current $J$ and proper passing energy flux $F$, the changes of observer add $-v\cdot J$ to $\delta q$, $-2v\cdot F$ to the passing density perturbation and $+2v\cdot F$ to the pair and field perturbation. The opposite fluxes cancel for the total. At a given event the two observers therefore measure the same total perturbation through first order. Their charge levels can select slightly different events.

For each density in the chosen frame compute

$$
 D_q\rho=\delta\rho-\rho_y\,\delta q/q_y.
$$

A common radial relabeling cancels. Applying another infinitesimal tilt before reconstructing the zero-flux observer also gives the same result. These tests remain on the same optical slicing and stationary reference. Finite boosts require transforming the full comparison.

The experiment tests a particular interpretation of reciprocal response. Enforcing pointwise cancellation would suppress this disturbance by assumption and require a separate justification. A changing total density in one region is consistent with conservation in the full moving system. These calculations establish neither microscopic conversion of Aether nor late-time loss of encapsulation.
