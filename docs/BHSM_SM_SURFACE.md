# From a BHSM particle to Standard Model tests

[System](BHSM_SYSTEM.md) · [Continue](BHSM_CONTINUE.md#continue-with-local-charge) · [Previous equilibrium result](BHSM_EQUILIBRIUM.md) · [Calculations](../scripts/bhsm_sm_surface.py) · [Results](../artifacts/systems/sm_surface.json)

**Seed + local spacetime + hypersphere surface dynamics = particle.** In Norman P. Carberry's proposal the Standard Model emerges from that organization. The task is to follow the seed and the flow forward, then compare the resulting charges, motion and stability with what the Standard Model describes. The known results help us identify missing tests. They cannot supply the answers to those tests by assumption.

**The saved state has a persistent circulating charge pattern. It spreads that pattern around a loop.** A round region enclosing one part of the loop sees much less charge than the earlier measurement suggested. The single moving meridian of the parent supplies a directional impulse omitted by the averaged calculation. A controlled redistribution shows how charge can concentrate without losing the winding. The present equations still need to transfer that impulse into the charged state.

![The saved distribution and an imposed angular redistribution with equal torus contrast have different charges inside round regions.](../artifacts/systems/sm_surface.png)

## What follows from the saved state?

The study starts at `d05e86e9`. It reads the four stored trip 1152 states and earlier internal patterns, without rerunning formation. Numbers are optical model quantities. The charge convention counts an added occupation positively, with the physical electric sign applied separately.

| Question | Answer at this checkpoint |
|---|---|
| Where is the separated charge? | The [earlier cut](sm_surface_flux.md) separates two linked solid tori. The finer reconstruction gives 0.892912 there. Every round geodesic ball in that reference geometry contains less than 0.290 in absolute net charge. The same conclusion holds on the untouched branch. |
| Could a longer run fix this? | Antipodal symmetry limits every such ball to half the unit occupation at every time in this angular sector. A hemisphere has zero net charge. Additional radial resolution alone preserves the obstruction. |
| Could angular motion concentrate it? | [Positive angular modulations](sm_surface_arc.md) preserve the winding, total canonical rotations and torus contrast. In one trial the charge in a 60° ball rises from 0.268 to 0.824. The new longitudinal field costs 0.002286 optical energy units. The redistribution was imposed to test feasibility. |
| Does the parent have the required asymmetry? | The [unaveraged impulse](sm_surface_arc.md#what-the-meridian-can-supply) has a nonzero first angular component. Its projection onto a velocity that would converge directly under the contact is small. An offset center or delayed response matters. The actual relative velocity is unknown. |
| What does the pressure calculation recover? | The [charged and Maxwell stresses](sm_surface_flux.md#what-a-uniform-dilation-can-tell-us) give mean pressure 2.61183 and a uniform frozen dilation slope of −10.44731. This concerns the entire charged chart. It leaves the local pressure jump undetermined. |

These results constrain one reference geometry. The spatial scale of a physical electron, the location of a local surface and a map of the model charge unit into physical units remain open. A loop in the pure-energy geometry is compatible with the proposal. The obstruction here concerns the **distribution around that loop** if one requires a localized, nearly unit-charge round region on the reference slice.

## What can the three contributions do together?

The [regular surface test](sm_surface_response.md) follows the proposal that forward time keeps pressure on the skin while the spacetime present in the pattern changes. On that branch the seed restricts which paths return, local null flow supplies an isotropic pressure and the hypersphere accepts the outgoing work. We retain an electric monopole only as a conditional exterior comparison. None of the measured electron constants enters the formation calculation.

* **Size.** In the flat limit, a positive retained energy coefficient, positive tension and constant nonnegative exterior pressure give exactly one equilibrium radius at fixed retained population. The radius is the positive solution of a monotone equation. The physical coefficients have yet to be derived.
* **Shape.** An equipotential charged surface can be radially stable and still elongate. In the flat comparison the isotropic internal pressure must exceed the remaining inward volume pressure for strictly positive quadrupole stiffness. On the [curved parent](sm_surface_shape.md) the condition changes, and a fixed opposite point charge destabilizes relative displacement of the center.
* **Renewal.** In the local linear comparison the restored internal amount must increase with radius, gently enough to leave the relaxed stiffness positive. The test gives the precise range $0<w\beta<K_A$ and follows the decay of a small disturbance. The two pressure slopes and delays for the actual moving boundary are unmeasured.

This establishes a possible mechanism with explicit failure conditions. The continuing release uses a reflected pair and a delayed parent. No separate uniform population on a child skin has been identified there. The conditional comparison cannot be added to its energy budget without deriving a distinct contribution.

## Which Standard Model patterns come out?

The [internal charge calculation](sm_surface_labels.md) takes the earlier exterior-algebra candidate and asks what follows **before** comparing the generated entries with the stored charge table. Assume a full even block, complement reversal between parity blocks, two weak positions, nontrivial interchangeable colors, singlet and fundamental or dual color matter only, and additive charges with a neutral weak position. These restrictions select three color positions. With one unit for the weak exchange, the resulting electric charge of a subset is

$$
 Q=p-\frac{k}{3}
$$

where $p$ records whether the charged weak position is occupied and $k$ counts occupied color positions. Upper and lower quark partners carry $2/3$ and $-1/3$. The lepton partners carry $0$ and $-1$. Complement reversal gives opposite charge. A common quadratic electric response changes by $+1/3$ for a single-color pair and $-1$ for the full-color singlet pair. This sign difference is a consequence of the same rule. It cannot by itself explain unequal masses or individual pressure balance.

All 15 minimal one-family entries and the optional neutral singlet agree with the saved table. This is a conditional consistency test. Standard Model knowledge informed the older candidate. The [Particle Data Group electroweak review](https://pdg.lbl.gov/2025/reviews/rpp2025-rev-standard-model.pdf#page=3) uses $Q=T_3+Y_{\rm PDG}/2$, equivalent to $Y=Y_{\rm PDG}/2$ here. The microscopic reason for the internal space, its parity block, absence of light cross-block conversions, three families, spin, mass and coupling normalization is still required. The representation test does not assign internal positions to particular spatial gaps.

A [separate magnetic comparison](sm_surface_moment.md) uses measured constants only to check the scale of classical exterior angular momentum. Under the compact one-sign causal current and pure monopole plus dipole assumptions, that exterior accounts for at most 0.487% of a spin projection of one half. This estimate does not apply to general quantum stress or to the entire BHSM differential. Squaring a polarized magnetic moment can even introduce a spurious directional term. The measured moment by itself cannot specify the pressure at the skin.

[The electron and muon comparison](BHSM_LEPTON_ENVIRONMENT.md) now tests this pressure response against circulating matter with its own Maxwell fields. It separates radial restoration from physical decay and tests which energies could represent the family masses.

## The next physical calculation

Keep the meridian's first angular dependence through both the parent constraint and the charged motion. Track the current **relative to the moving local surface**, including the opposite reaction and all field work. Test a displacement to either side of the contact without imposing the final angular pattern. Check whether the resulting concentration restores itself after a change of size or shape. This would test the association of all three contributions in one state.

```sh
python scripts/bhsm_sm_surface.py --check
python scripts/plot_bhsm_sm_surface.py --check
python -m pytest -q tests/test_systems_sm_surface.py tests/test_systems_sm_surface_flux.py tests/test_systems_sm_surface_labels.py tests/test_systems_sm_surface_shape.py tests/test_systems_sm_surface_moment.py
```

The driver checks the previous data hashes and recalculates the results. The stored angular examples are diagnostics only. The [original restart](../artifacts/systems/equilibrium_history.json) stays unchanged.
