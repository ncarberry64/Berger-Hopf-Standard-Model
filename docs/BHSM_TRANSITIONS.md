# Formation, persistence and decay in a changing environment

[Whole system](BHSM_SYSTEM.md) · [Starting result](BHSM_WEAK.md) · [Reproduce](BHSM_CONTINUE.md#continue-with-formation-persistence-and-decay) · [Calculation](../scripts/bhsm_transitions.py) · [Saved results](../artifacts/systems/transitions.json)

**One interaction can work in both directions.** It can assemble a charged particle from an appropriate incoming state, return amplitude to it after a disturbance or transfer its energy into many outgoing states. The difference lies in what the environment can carry, which states are already occupied and whether their phases still allow a return.

This study takes the three leptonic channels from checkpoint `32e74675`. It reuses the saved family weights, weak generator, normalization, first resonances and short-history bounds. It does not propagate that history again. The calculation concerns formation of a specified charged state from allowed constituents. It leaves the origin of the particle species, the vacuum and the physical initial conditions open.

## What the three experiments mean

| Experiment | Forward calculation | Inverse check |
|---|---|---|
| Formation | Prepare the lighter charged state and the two neutral states with the right charge, spin, energy and phase. The adjoint interaction populates the heavy state. | Evolve the target backward and project onto available inputs. The squared norm gives the largest possible formation probability. |
| Persistence | A gap inhibits transfer. A return from the surroundings can also restore the initial state. | Prepare both an empty and a full slot. Their later populations constrain how much replacement could be hidden in a stationary count. |
| Decay | The same current supplies outgoing amplitudes. A dense spectrum can keep their phases from returning together on the time scale of observation. | Sum all allowed spatial modes and demand the stored continuum width, with no change in the strength or number of spin states. |

In a unitary model the amplitude $p$ of the selected particle obeys
$$
 i\dot p=a p+g^\dagger U_D(t,0)z_0
 -i\int_0^t g(t)^\dagger U_D(t,s)g(s)p(s)\,ds.
$$
Here $a$ is the energy of the selected state, $z_0$ the incoming preparation in the other channels, $g$ the transition matrix elements and $U_D$ the evolution within those channels. The same $g$ drives formation and return. The [derivation](transition_survival.md) also shows how to recover the spectral density needed for a decay law. This is an exact projection identity whenever the chosen Hamiltonian and its evolution are defined. BHSM still has to supply the full Hamiltonian on a matched environment.

## Carry one charged current across environments

**Small closed surface.** Starting below the first free resonance inhibits transfer. In the lowest-level projection, the saved short path gives a nonzero transition with total probability below $2.6\times10^{-18}$. A separate frozen calculation includes every allowed spin state through total outgoing level 64. If at least half the free energy gap remains as a quadratic form, the parent probability stays above 99.9895% for all times in that projection. The bound weakens when more states are admitted. See [motion](transition_motion.md) and [many-level persistence](transition_survival.md).

**Passage through an energy match.** In the lowest contact model the daughter and its antineutrino also scatter. Including that term shifts the resonance. For one muon spin channel the old free equality allows only 91.43% maximum transfer. A [specified passage](transition_motion.md) through the shifted match gives over 99.8% transfer. Reversing the passage with the matched incoming combination gives over 99.8% formation. This is coherent exchange in a prescribed finite system. The full geometry has not generated the passage, and escape into omitted channels is unbounded by this calculation.

**Growing surface.** The [all-level calculation](transition_shells.md) sums spins and every split of the available energy between two neutrinos. With increasingly fine energy resolution as the radius grows, the discrete sum tends to exactly the three saved flat-space partial widths, including their normalization. At mass times radius 4096 the six checks, two signs for each of three channels, agree within 0.042%. Taking the continuum limit first and then a controlled weak-interaction limit yields exponential survival in the [restricted model](transition_survival.md). Exchanging the limits can leave isolated resonances and recurrences.

**Occupied surroundings.** With the same number of incoming light neutrinos, filling the lowest seventh of the tested states gives collision losses about 0.80 to 0.81 times the corresponding spontaneous loss. Filling the highest seventh gives about 1.13 to 1.16 times that loss. All three channels change which process dominates. In a separate memoryless test a stationary population can contain continuing loss and replacement. The [occupation study](transition_medium.md) gives the conservation laws and a sharp inverse bound using two preparations.

## Where following the parent geometry changes the answer

The previous experiments used the local weak contact as a common hypothesis. Keeping the parent field explicitly reveals a failure of that approximation near an additional resonance.

On two stationary reflected caps with a shared intrinsic trace, a positive-sign heavy state can exchange energy with a neutral spinor and a longitudinal charged field. The matrix element survives the spin projection. In this model the energy match occurs **before** the first free three-body resonance for either heavy family. It holds for every positive normalization under each tested environmental path. The [charged boundary calculation](transition_kernel.md) establishes the pole and [the crossing calculation](transition_crossing.md) establishes the ordering.

| Charged state | Charged field energy match in $vR$ | First three-body energy match in $vR$ |
|---|---:|---:|
| Tau | Between 400 and 589 | 593.776 |
| Muon | Between 6660 and 9810 | 9884.357 |

The same product of scalar amplitude and radius can arise from changing either factor. The local contact tests alone cannot distinguish these changes. The field response can. The [ratio test](transition_crossing.md#which-environmental-change-occurred) removes the common unknown strength and gives disjoint ranges under fixed radius and under the earlier changing-radius fiber law. This is a test of two proposed paths. The actual path and field normalization have yet to be selected.

The field can carry energy back to the charged state. A resonance with that field does not establish a decay. In particular the near-complete transfer calculated for the projected contact system cannot be carried through the earlier field resonance without propagating the field and its phase.

## Following the charged field

The [moving field study](BHSM_PASSAGE.md) carries the positive-sign heavy current, explicit longitudinal field and outgoing channels through both matches. It removes the retained exchange from the regular interaction and tracks work in both directions on prescribed paths. The actual preparation, the other spin projection and the [material junction condition](retarded_caps.md#what-is-being-solved) remain to be coupled to the motion.

No physical muon or tau lifetime, universal particle formation law or observed abundance follows from these conditional calculations. The [18 release requirements](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json) and frozen predictions are unchanged. The whole-system result is a set of compatible checks on a proposed action and three precise ways its behavior can depend on the environment.
