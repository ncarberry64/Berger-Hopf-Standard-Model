# What holds the electron knot together in a moving parent?

[Systems milestone](BHSM_SYSTEM.md) · [Previous response](BHSM_KNOT_RESPONSE.md) · [Results](../artifacts/systems/flow_support.json) · [Replay](BHSM_CONTINUE.md#continue-with-the-moving-parent)

**The key distinction is between holding the charge in place and keeping its winding there.** In a slow local comparison, a continuing difference in the parent's rotation pulls inward as the electric footprint spreads. Both sides of the contact can respond. The same calculation favors an orientation. When the internal shape is released, the winding can move far outside the region containing most of the charge. This leaves a concrete task for the surrounding geometry. It has to return stress and angular momentum in a way that keeps the pattern organized, even as the underlying flow keeps moving.

Norman P. Carberry's [account of persistence](BHSM_KNOT_RESPONSE.md#what-bhsm-means-by-persistence) places spacetime flow at the surface before the knot forms. Its paths can be blocked, diverted or mixed. The knot has its own organization and can move across the electric surface while remaining coupled to it. The continuing differential prevents complete equalization. The calculations below ask which parts of that proposal follow from existing BHSM equations. They use rotation relative to an exterior as one testable component of the flow. No physical gap, external spring or measured electron size has been introduced.

## Start with what a persistent pattern would have to do

| Requirement | What the calculation supplies | Where the answer stops |
|---|---|---|
| Remain in electric contact | [One field](electric_contact.md) couples both distributions at zero normal gap. Relative slip costs energy even as both widths move. | The local pair is neutral overall. Its compensating reference is a choice. |
| Hold a finite footprint | [Width and shape](flow_scale.md) give an inward work equal to the kinetic and electric spreading work at a numerical stationary point. | The parent scale is prescribed. Allowing it to expand freely gives negative curvature at joint balance. |
| Orient the excitation | [Differential torque](flow_torque.md) persists even for one held pattern whose total angular momentum vanishes. | Two different ways for the compensator to exchange momentum reverse the preferred direction. |
| Maintain normal thickness | The [transported normal state](flow_normal.md) gives a response of the sign needed to oppose the saved load. | Its strength in the same physical energy has yet to be derived. |
| Sustain pressure across the parent | [Two pole tests and a pressure bound](flow_pressure.md) quantify what the surrounding material has to supply. | Redirecting the saved charged legs alone leaves an uncompensated pressure. |
| Keep the link through time | The [compact launch](flow_winding.md) retains positive occupied density as the relative winding changes and returns. | It also exposes a local current conservation error in the restricted mode calculation. |

## Follow the flow forward

Use the [archived spatial source](hopf_bending.md) and the [electric contact control](electric_contact.md) with a mobile, spin-balanced compensating hole. The parent angular momentum has profile scale $D$. Define $H=mD^2\Omega$ from its differential rotation, and measure local energies in $1/(mD^2)$. With kinetic energy $K$, electrostatic energy $U$, and favorable shift energy $-HJ$, the common width balance reads
$$
                  2K+U=-H\,\partial_{\log(R/D)}J .
$$
The derivative measures **how the changing footprint samples different parts of the same flow**. Rigidly turning the whole coordinate system gives no holding work. Persistent circulation can transmit stress without consuming power in a stationary state.

At the illustrative $H=16$ and the earlier slow trial's scale, both sides equal $0.76881$. The two widths settle in the restricted calculation at $R/D=1.3383$ and $L/D=1.9221$. The field is still present. Tilting the axis costs energy locally. Releasing one more deformation lowers the energy immediately. On allowing 4 through 64 radial variations, the charge width approaches $1.43D$ while the first equatorial spin reversal moves from $3.61R$ to $51.03R$. On this infinite chart a change of winding can be placed indefinitely far out with arbitrarily small energy cost. The [proof](flow_scale.md#release-the-shape-of-the-knot) concerns the energy floors in different sectors. It does not show that a nonsingular knot unwinds continuously.

The separate compact test gives a reason to track time as well as width. Four intervals of the loaded evolution have relative winding $-1,0,+1,-1$. The charge carrier stays present. The intervals track a relative direction of two rest components, distinct from electric charge and from the single Pauli lift on the flat chart. The round evolution drops spatial modes needed for local current conservation. Its winding history cannot be assigned to the physical electron.

## Work backward from the necessary parent response

1. **The parent must react to changes of scale.** Holding its angular momentum fixed while all lengths scale together gives $E=K e^{-2a}+U e^{-a}-HJ e^{-3a}$. At any stationary common scale the curvature is $-2(K+U)$. The [local calculation](flow_scale.md#return-the-reaction-to-the-parent) gives required parent energy derivatives after the two widths and texture scale adjust. It also identifies how the angular ruler changes when the contact broadens across the parent.
2. **A preferred orientation needs the return of angular momentum.** In the separate held magnetic example at equal widths the shift coefficient changes from $-1/(16\pi)$ to $7/(48\pi)$ as the constraint changes from fixed mechanical to fixed canonical momentum of the partner. An angular preference alone cannot select a physical alignment law or dissipate excess energy.
3. **Normal motion can oppose narrowing.** Transporting the dressed profile through the existing normal operator gives $N'=-3.64310$. To offset the electron's saved broadening load through this term alone would require $\partial E/\partial N=0.08818$ in the cap calculation. This is an inverse requirement. The same number cannot be assigned to all four saved loads.
4. **A physical current has a budget.** At the electron loading the pressure test requires a peak multiplier above $8.55$ for a common transmitted profile. The saved charged pair can supply at most $1.000001$ with that probability. Even separating the weak and hypercharge currents leaves a positive moment of at least $0.53795$ in the stated variation. One can manufacture a mathematical return profile that removes both pole defects and cancels pressure for each load separately. The [constructed returns](flow_pressure.md#a-regular-inverse-test-that-crosses-zero-pressure) require enormous local amplification. They cannot be supplied by those charged legs. This distinguishes missing material work from freedom to choose an arbitrary current.

The local chart, the held magnetic seed, the normal operator and the compact modes test distinct aspects of the same proposed mechanism. Their scales, trial states and constraints differ. Adding their numerical energies or transplanting their angular signs would give a spurious balance. The local envelope and the parent enclosure each need their own [moving boundary balance](normal_balance.md).

## What to carry forward

The next calculation is a **finite moving surface with one normal state and a responding parent**. Derive the transmitted current, normal stress and angular recoil by varying the same charged state and material geometry. Retain the spatial components needed to restore local continuity. Test whether a linked direction remains in a fixed fraction of the charge distribution through a return of the surrounding flow. A recurrent integer alone would also pass for a link that disappears and reforms elsewhere. Check both pole coefficients, the pressure moment and the released shape variation before identifying a stable particle.

**Data correction.** At `77bd7987` the forward and reverse launch each reported twice the enclosed northern charge. The [density and current check](flow_winding.md#where-local-conservation-fails) gives $Q_N/q=-16/(27\pi)$. The generator and both entries in the working record are corrected. The [new replay](../scripts/bhsm_flow_support.py) verifies the earlier digest after reversing just those two replacements. No crossing sign or other saved result changed.

This is a conditional extension of the systems milestone. The reference action remains BHSM-AE-4.0.0. No coefficient was fitted, no physical electron size, mass, lifetime or spin was inferred, and no formal requirement has been promoted.
