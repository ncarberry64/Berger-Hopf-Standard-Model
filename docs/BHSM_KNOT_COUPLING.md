# How a detached electron knot could couple to its environment

[Systems milestone](BHSM_SYSTEM.md) · [Continue the research](BHSM_CONTINUE.md#continue-with-the-detached-electron-and-its-environment) · [Family and muon comparison](knot_families.md) · [Calculated record](../artifacts/systems/knot_coupling.json)

**Norman P. Carberry’s working picture** is that a knot forms on the electromagnetic surface, detaches enough to move relative to it and sits on it. The environment then constrains the excitation to the same electron wherever it forms. A differential can persist between the two. The earlier bubble analogy leaves the geometry open. Here detachment means an independent position and internal distribution. We test both supported contact and a gap without assuming a hard wall.

**The family work gives the crucial distinction.** A rule that selects the same electron every time must still allow a muon and a tau with the same charge. In the [retained BHSM calculation](electron_families.md) the three internal mass weights differ. The electron is the lightest of the retained states. The knot's spatial linking number alone cannot label those three masses. We can now specify what a response preserving one electron would have to do and test it against the muon.

## Work backward from the same electron

1. **Preserve charge.** The [charged action](../theory/ae31_c2_local_em_ward_identity.md) supplies a common electric generator for the three charged leptons. For a normalized occupation, continuity accounts for charge including any flux through the local boundary. The linking density and charge density of the saved state have different spatial moments. Linking alone does not supply its charge.
2. **Preserve the local field when the center moves.** For the [saved spatial state](knot_lift.md), a particular compact connection $\alpha$ gives the required charge-weighted potential $3\alpha/2$. If the geometric term is defined by the unit sphere area convention $2\alpha$, the remainder must be $-\alpha/2$ up to gauge. Move the knot along its axis by one profile width and leave the remainder behind. The field then misses the translated target by **32.93%** in relative spatial norm. Making the remainder follow the knot removes that error exactly. The [environment calculation](knot_environment.md) fixes the required response for this split. It does not identify the source that produces it. Identical intrinsic observables could also allow some changes in shape.
3. **Constrain the size and magnetic moment.** For one unit of linking, changing how much of a test envelope is occupied by the core changes the calculated dipole ratio from **0.989 to 0.803** in the weak feedback limit. The [current calculation](knot_current.md) explains why. The moment samples where the oriented density changes. The integer records how the direction wraps. The held magnetic energy alone decreases as the width grows.
4. **Distinguish a common scale from a family response.** With fixed charge, shape and stiffness, and a Dirac denominator proportional to the family mass, preserving the entire dimensionless magnetic equation requires a width inversely proportional to mass. That would give the same mass-normalized moment for all three. The [saved Operation Muon result and new comparison](knot_families.md) retain a nonzero electron–muon difference in the projected two-loop sector. Even the correct common scale would leave that difference unexplained.

The material can change the energy of a whole assembly without changing an intrinsic particle property. A vacuum mass, a bound-state energy shift and a change in exchange energy in a solid require separate comparisons. No knot radius, relative height or magnetic moment has been extracted from a material spacing.

## Work forward from the current

In the local stationary Dirac block let $\rho$ be the upper density, $\mathbf n$ the spin direction, $a$ its spinor phase connection and $D=E-q\Phi+m>0$. The [lower equation gives](knot_current.md#the-coupling-already-in-the-charged-equation)

$$
 \mathbf j=\frac{2q}{D}\left[\rho(a-q\mathbf A)+\tfrac12\nabla\times(\rho\mathbf n)\right].
$$

This is the direct coupling. The spatial variation of the oriented density can drive circulation. The electromagnetic potential changes that current. Maxwell's equation must return the same field after including all host currents. At the held spatial zero the two terms cancel. Even an arbitrary single normalized Dirac current misses at least **99.89%** of that particular target field in the [isolated, static, ordinary-coupling comparison](knot_inverse.md). That test asks who supplies the whole field. The 32.93% translation test instead starts with the prescribed field already present.

For a released trial we solved the magnetic dipole and the current returning through the interior. The result conserves stationary current in this projection. The compact trial fails the remaining upper equation, including on an interval where the spin was forced to be constant. Simply smoothing its edge while keeping an exactly fixed spin exterior under the same radial hypotheses fails too.

The [support calculation](detached_surface.md) gives a quantitative requirement for the next state. With no boundary work, the integrated mass reduction and attractive electric response must cover the binding deficit, electric self-repulsion and a positive kinetic cost set by the moment. A free static gap with rigid sources cannot confine the center in all three directions. Contact can provide a reaction if the parent supplies it. An actual responding host must balance the opposite momentum and remain stable when allowed to relax.

## Compare with what we already have

| Previous result | Use here | Limit |
|---|---|---|
| [Mass families and Operation Muon](knot_families.md) | The isolated muon coefficient changes by $2.575220118$ per unit of an internal variation that leaves the mass sum rule fixed. | The full transverse current and physical mass poles remain open. |
| [Titanium spectrum](knot_inverse.md#test-the-new-fields-against-the-saved-materials) | Transferring the revised field overlap plus an adjustable dipole gives less than 95 MHz at a short bond, versus at least 900 MHz in the stressed [Yang et al. comparison](https://arxiv.org/pdf/1712.04082#page=4). | This rejects that transfer model. Host currents and exchange require their own solution. |
| [Twisted and offset carbon sheets](detached_surface.md#use-the-saved-carbon-controls-as-a-check) | The archived voltage model gives pressure per energy difference 3.24 to 8.33 times the frozen separated-mode slope. | These are controls under a proposed identification of displacements. Neither is a measured electron force. |
| [Alexander Novickis’s work](novickis_comparison.md) | Linked field configurations and a possible competing energy term suggest tests of stability and two independent surface gradients. | [Paper I, Eq. 4.1](https://zenodo.org/records/22966145/files/Toroidal_Electron_Full_Paper.pdf?download=1#page=14) assigns charge by postulate. The [gauged model](https://zenodo.org/records/20963184) requires care about which phase is charged. No proposed coefficient was adopted. |

## Next calculation

The [next study](BHSM_KNOT_RESPONSE.md) implements the clarification that relative motion retains electric contact and that continuing spacetime flow is present before formation. It tests parent support and all three families together.

Start with the existing family projectors and one environmental law. Allow the spin to change outside the core. Solve both components of the normalized charged state, the scalar background, electric potential, magnetic current and support reaction together. Account for formation, outgoing flux and total linking. Check the lower bound on the support before attempting a stability calculation. Compare the same state after translation and a change of material, allowing for external binding. Then compare the three family poles and the transverse muon response with the same clock, photon normalization and boundary conditions.

The decisive result would be a stable intrinsic electron branch with reproducible charge, mass and moment, accompanied by distinct allowed heavier branches. The present calculation supplies necessary conditions and rejects several trial mechanisms. It does not establish uniqueness, explain why exactly three branches survive or calculate the physical muon anomaly.

## Reproduction and status

The [study driver](../scripts/bhsm_knot_coupling.py) starts from `ecc4b27f`. It checks the saved electron, materials, gap-flow, shared response, pole comparison and Operation Muon records by digest and writes a separate output. The [continuation instructions](BHSM_CONTINUE.md#continue-with-the-detached-electron-and-its-environment) include the offline checks. The reference action remains `BHSM-AE-4.0.0`. All 18 formal completion requirements retain their earlier status.
