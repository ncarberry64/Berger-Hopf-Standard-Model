# Can one opening produce the quark and lepton corrections?

[Whole system](BHSM_SYSTEM.md) · [Previous minimum](BHSM_SEED_MINIMUM.md) · [Flow calculation](seed_speed.md) · [Energy bounds and moving solution](seed_pressure.md) · [Numerical record](../artifacts/systems/seed_routes.json)

**The same flow can act differently on the different particle states. In the saved comparison, the simplest flow that produces the motion gives the wrong pressure.** A more complicated flow on that same opening can reproduce the required changes throughout a prescribed pulse. That construction puts the answers into the flow. It leaves a physical question. Which pattern does the moving parent actually select, and what pays for it?

This study continues `5741d803`. It reads the saved family patterns, required operator differences, gap stiffness, angular convention and archived shape. The only number read from the muon study for the calculation is its previously chosen shape. No observed mass or mixing value determines a new coefficient.

![Common signed speed, pressure differences and minimum initial energy](../artifacts/systems/seed_routes.png)

**Follow-up.** The [parent induction test](BHSM_SEED_INDUCTION.md) derives a source for hidden circulation and checks the work, stability and current of candidate patterns.

## Follow one fixed geometry forward

Keep the [same two obstructions](BHSM_SPIKES.md) and incident amount two. In the [saved comparison](spike_period.md) about 0.862394 passes through the gap and 1.137606 goes around. Divert a signed amount $w$ into the gap and away from the bypass. The sum stays fixed. In the same dimensionless units the additional field energy is exactly
$$
 E-E_0=\tfrac12\kappa w^2,\qquad \kappa=1.68773827337 .
$$
One sign of the diversion reverses the angular motion relative to the reference. Both signs store energy. No reversal of time is involved. The flow is on the accessible side of Norman P. Carberry's pure-energy seed.

Here are the additional assumptions under test. Each point of the angular comparison samples this same split. The change $w$ acts as a signed speed around a Hopf fiber, with unit conversion for the numerical controls. Its positive split energy acts as a scalar contribution to the kinetic operator. This tests one way pressure might affect a state. Actual directional traction needs the separate [stress calculation](spike_skin.md). A strip current, a spacetime velocity and the particle's kinetic operator have yet to be matched by the action.

**Why different families respond differently.** A mode with more phase turns picks up a different angular shift from the same motion. A mode concentrated near a feature samples more of the pressure there. The [least-cost speed](seed_speed.md) uses one angular field for all four rows of the particle map. It generates the previous family motion exactly after projection. Its positive pressure favors the upper partner in both the quark and lepton comparisons. The required signs at the archived round spectral reference are opposite. Changing one common conversion factor or stretching the sphere cannot cure the ratio.

**Why color need not be inserted by hand into a pressure formula.** The up and down quark charges have different magnitudes, as do the two lepton charges. Squaring the charges and subtracting partners gives $+1/3$ for quarks and $-1$ for leptons. Relaxing a stable split in response to a charge-dependent push can give a negative quadratic contribution with just this kind of contrast. The [charge test](seed_speed.md#can-the-same-opening-recognize-color) works backward from the two required means. It also proves that passive relaxation alone fails as the family pattern starts moving. It cannot explain the three colors or their gauge dynamics.

## Work backward from what must return

The [energy test](seed_pressure.md) uses the four required diagonal changes together. At the round reference, keeping both net routes forward allows at most 1.0921 units of split energy. Even with arbitrary angular detail the required mean exceeds 54.1010 in the unit comparison. That is a factor greater than 49.5. With pressure depending only on the radial coordinate the minimum lies between 71.5339 and 71.5581. One nearly minimizing distribution concentrates in three regions. Their number carries no implication about the origin of three generations.

These dimensionless bounds call for counterflow, a stronger independently derived conversion, another source of stress or a change in the assumptions. A negative signed route is allowed in the original circulation comparison. A parent with enough power to realize it is a separate hypothesis. Stored energy is not a dissipation rate.

**A hidden direction matters.** The scalar modes used in the particle map do not depend on a second angular phase. A flow that averages to zero over that phase can carry pressure because its square survives the average. The [full moving construction](seed_pressure.md#one-flow-through-an-entire-pulse) uses this freedom. It reproduces the quark and lepton matrices on the outward and returning legs, with one common field and fixed gap. It is expensive and highly nonunique. The visible motion alone cannot identify that field. The compact formula includes the imposed clock, which has not been generated dynamically.

## What would decide the physical question?

1. Derive the signed local passage and the work of changing it from the same parent boundary conditions. Determine the conversion from this energy to the particle operator before using the bounds. Compare against the counterflow and cost requirements at the entrance.
2. Predict the angular variance at fixed visible motion. A model can reproduce the measured motion yet leave the wrong pressure in the phase that the particle averages over. The three-region example supplies a test distribution only.
3. Evolve the full state including the modes omitted by projection. Even the least-cost speed immediately transfers amplitude outside the retained subspace. Check charge, energy, the return of the same geometry and the parent's reaction during the entire cycle. A return of the exchange matrix alone cannot establish persistence of an electron.

The pressure construction uses the [scalar orientation](seed_response.md) and a projected exchange. It does not bypass the [local unitary bound](seed_local.md) on fixed vector frames, where scalar multiplication gives identical shifts. The physical orientation, origin of the wave, coupling strength, charge separation, time scale, angular support and selection of the seed are still open.

## Reproduction

The [builder](../scripts/bhsm_seed_routes.py) checks five input digests. The [tests](../tests/test_systems_seed_routes.py) include independent moment calculations, signed splits and the moving equations between the stored samples.

```sh
python scripts/bhsm_seed_routes.py --check
python scripts/plot_bhsm_seed_routes.py --check
python -m pytest -q tests/test_systems_seed_routes.py
```
