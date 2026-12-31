# Can a common energy correction repair the mass ratios?

[Main study](BHSM_PARENT_ENERGY.md) · [Earlier mass work and the remaining correction](parent_mass_reference.md) · [Energy bounds](parent_energy_bound.md) · [Computation](../src/bhsm/systems/parent_energy_correction.py) · [Tests](../tests/test_systems_parent_energy.py)

The [earlier pressure result](lepton_pressure.md) asked whether the whole pattern energy could be the mass. A different question survives. Could the parent response provide just the small correction to the retained tree masses? We can test this without fitting a coefficient.

## Compare the required reductions in one unit

Set the tree tau weight to one. Let $t_i$ be the retained parameter and $p_i$ the archived comparison mass divided by its own tau value. Operation Muon contains both sets of numbers. Only $t_i$ enters the state solves. The target is shown after these calculations.

| Family | $t_i$ | $p_i$ | Required reduction $t_i-p_i$ |
|---|---:|---:|---:|
| Electron | 0.000297291065 | 0.000287585375 | 0.000009705689 |
| Muon | 0.060074470933 | 0.059463534268 | 0.000610936664 |
| Tau | 1 | 1 | 0 |

These are differences of ratios. No measurement of an absolute tau shift is implied. The required muon reduction in this common unit is **62.946 times** the electron reduction. The fractional reductions are about 1.017% for the muon and 3.265% for the electron. This increases the muon-to-electron ratio by a factor of 1.023236 relative to the tree value.

## Keep the sign and strength free

Test a common mass multiplier $a$ and any signed response multiplier $b$ for the computed excess $\Delta_i$. Use a positive tau denominator and no additional arbitrary offset. This covers adding, subtracting and replacing the tree contribution. It does not authorize counting a term twice.
$$
 \widehat p_i=\frac{a t_i+b\Delta_i}{a+b\Delta_\tau},\qquad
 t_i-\widehat p_i=\frac{-b}{a+b\Delta_\tau}L_i,\qquad
 L_i=\Delta_i-t_i\Delta_\tau .
$$
If $L_e\ge L_\mu>0$, a positive $b$ raises both ratios. A negative $b$ lowers the electron ratio at least as much as the muon ratio in tau units. Neither sign works. Values in [the forward record](../artifacts/systems/parent_energy.json) use one response at a time.

| Source of the proposed correction | $L_\mu/L_e$ |
|---|---:|
| Stationary moving meridian, full occupied excess | 0.938731 |
| Same meridian, environmental contribution including coupling only | 0.939668 |
| Screened pair, fixed or renewing supply | 0.937645 or 0.938074 |
| Linked optical pair, fixed or renewing supply | 0.939927 or 0.939944 |
| Four sampled nonzero radial actions | 0.936616 to 0.937645 |

There is also a coefficient-independent bound for conservative cycles in the [additive class](parent_energy_bound.md). In tau units let $G_i=\Delta_i-2t_i$. The energy floor and the mass slope give $G_e\ge G_\mu\ge G_\tau\ge0$ whenever they apply across all three slots. Now $L_i=G_i-t_iG_\tau$. Thus $L_e\ge L_\mu\ge0$ at every such action. Equality or vanishing response cannot give the target either. This argument also covers nonnegative mixtures of responses with a single overall sign. The finite-order linked proof needs its branch hypotheses through the tau. The general screened proof does not need a small-amplitude assumption.

## How large a mismatch remains?

Let $d_i=t_i-p_i$. For the reducing sign, if both calculated ratios have fractional error at most $\epsilon$, the reversed ordering forces
$$
 \epsilon\ge\frac{d_\mu-d_e}{p_\mu+p_e}=0.01006225\ldots .
$$
For the raising sign the muon alone misses by at least $d_\mu/p_\mu=0.01027414\ldots$. If the electron ratio is exact, the remaining muon error is at least $(d_\mu-d_e)/p_\mu=1.01109\%$. This is a bound on this common correction, independent of the stored [affine](systems_mass.md) and [concavity](family_concavity.md) tests.

A further contribution would have to supply at least **0.000601231 more reduction for the muon than for the electron**, in the same normalized units, if the common contribution reduces both. This difference is a test, not a term to insert. A changed occupation domain, momentum-dependent kinetic normalization or nonadditive interaction can escape the assumptions. A freely fitted reference or a family-specific multiplier would already contain the information that a physical theory must produce.
