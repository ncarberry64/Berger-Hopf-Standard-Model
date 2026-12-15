# One change in the environment, four physical questions

[Whole system](BHSM_SYSTEM.md) · [Earlier response study](BHSM_SHARED_RESPONSE.md) · [Calculation record](../artifacts/systems/environment.json) · [Reproduce or extend](BHSM_CONTINUE.md)

**If the environment rearranges around a persistent pattern, count the energy of that rearrangement once.** Compare the pattern together with its surroundings to the same surroundings without the pattern, prepared under matched conditions. Then ask how this energy changes when we apply a field, give the whole system momentum or change the clock used to read it. These are four different questions about one prepared system.

Imagine reversing a weak field around a bound object. The part of the energy shift that changes sign tells us about its permanent magnetic response. The part that keeps its sign can measure induced response. If the complete isolated object carries that change in stored energy with it, the change also enters its inertia. An ideal clock comparison sees the same energy with the appropriate time conversion. Predicting the gravitational field the object **creates** takes another step. We need to know how the energy and stress are distributed.

This develops Norman’s [formation and return picture](BHSM_SYSTEM.md) using the [relative energy definition](../theory/ae3_family_mass_ontology_recovery_audit.md), [shared action](../theory/ae4_stratified_dirac_zeta_induced_owner.md) and [saved projections](../artifacts/systems/shared_response.json) at `32c760d1`. The results below establish conditional connections and give tests for rejecting a proposed identification. **A physical BHSM state supplying all four responses remains to be constructed.**

## What the existing calculations tell us

| Evidence | What carries across | What it leaves open |
|---|---|---|
| [Two archived calculations on the same 72 variations](carrier_response.md) | After holding timing fixed, the mean particle response tracks $9/16$ of the gauge response on this short history. The factor comes from the existing spatial operators. | A direction invisible to timing and the gauge channel changes the chiral difference. We still need its projection onto physical states. |
| [Normalized particle dispersion](pole_inertia.md) | One inverse operator gives the energy, magnetic slope and tensor of inertia, including motion of the rest point. | Two exact examples agree on the mass change while the inertia and magnetic changes disagree. |
| [Charged families](lepton_response.md) | On a closed local branch, the same two log changes enter mass, inertia and passive gravity. Two differences of the isolated magnetic coefficient can recover both geometric directions. | An independent transverse current can erase this information. |
| [Bound matter in a reversed field](magnetic_binding.md) | Both signs of field and a zero reading at each of two stations separate field mismatch from clock mismatch in the stated model. | One parity alone leaves a continuous ambiguity. Unmatched source work can mimic stored energy. |
| [Conserved stress and gravity](stress_gravity.md) | Total integrated inertia and the long-wavelength clock source share the energy change in the static comparison. | A conserved shear can affect a ray through the object with no change in the clock potential. |

The first row is a new comparison of **saved numerical data**. In the 72-coordinate norm the relative discrepancy of the average derivative is $4.991\times10^{-9}$ on the separately saved radius terms and $3.255\times10^{-6}$ or less on the summed rows after timing removal. These measure agreement of printed rows. They give no accuracy guarantee on physical mass, magnetism or gravitation. The other rows use exact identities, conditional coefficient bounds or deliberately constructed controls. No observations entered these tests.

## Work backward from each reading

Use $c=\hbar=1$. Fix a physical preparation, a clock, a local spatial frame, the field source ensemble, all conserved labels and a rule for continuing the same state. Let $\epsilon$ denote one environmental variation, including the motion of the domain. Use a signed local magnetic field $B$ after selecting the spin component and removing orbital contributions. Take $u=p_\parallel^2/2$ at fixed canonical momentum along a principal direction on a smooth reflection-even slice. Use a weak uniform lapse $N=1+\phi$ with fixed local field and spatial units. Set the probes to zero after differentiation.

Write $F$ for the stationary energy of the excitation with its surroundings minus that of the matched parent, each with the same reference clock and boundary terms. $F_u$ is the rest curvature in this direction. Use the inverse **after** subtraction only when this matched dispersion describes one excitation. For a transition between two moving bodies take the difference of their separately established inertias.

| Question | Readout | Change caused by the same $\epsilon$ |
|---|---|---|
| Rest mass $M$ | $F$ at rest | $F_\epsilon$ |
| Magnetic moment $\mu$ | $-F_B$ | $-F_{B\epsilon}$ |
| Dispersion inertia $I$ | $1/F_u$ | $-I^2 F_{u\epsilon}$ |
| Passive response $P$ to the lapse | $F_\phi$ | $F_{\phi\epsilon}$ |

Here $P$ measures the coupling to an imposed potential. A slowly varying potential would give the corresponding leading force $-P\nabla\phi$ in the specified static limit. A uniform change of time units alone is unobservable. Comparing clocks requires a second reference. A heavy source producing a metric requires a field law.

The [paired momentum test](signed_modes.md) starts from the existing charged slice symbol. For a specified local perturbation, three signed pairs determine the changes in rest energy, inertia and resting momentum. A fourth pair checks the reconstruction. Even all levels together can miss an off-diagonal component that affects mixed magnetic and clock responses.

## Calculate forward once

For either branch let $L(x,s)$ be a real stationary energy with the constraints included, $s=(\epsilon,B,u,\phi)$ and $x$ the remaining fields and centered multipliers. Work on a fixed reduced domain after gauge fixing. Assume a smooth stationary branch with $L_x=0$ and invertible $K=L_{xx}$. For each input define

$$
v_i=-K^{-1}L_{xi},\qquad T_i=(v_i,e_i).
$$

For the stationary value $f(s)=L(x(s),s)$, one linear system with these right-hand sides determines all derivatives needed here.

$$
f_i=L_i,\qquad
f_{ij}=L_{ij}-L_{ix}K^{-1}L_{xj},\qquad
f_{ijk}=D^3L[T_i,T_j,T_k].
$$

The gradient kills the terms proportional to higher derivatives of $x$. In differentiating the Hessian contraction, both terms with second derivatives of $x$ vanish because $D^2L[(h,0),T_i]=h^\top(Kv_i+L_{xi})=0$. Equivalently substitute just the first-order motion of $x$ into the full cubic polynomial. The [implementation](../src/bhsm/systems/environment.py) uses rational coefficients and checks stationarity and the tangent solve. Reduce both branches, including the moving parent, before forming their difference. Dropping the direct term $L_{ij}$ would discard explicit source dependence.

This reduction concerns a conservative stationary branch. The [retarded event equations](../src/bhsm/interface/ae4_mixed_event_response.py) require their own causal domain and may have nonsymmetric response. The [real pole calculation](pole_inertia.md) handles a moving minimum using the physical energy normalization. Neither a retarded block nor the radius parameter of a boundary problem automatically supplies $L$. The [fixed-momentum result](BHSM_AETHER_COHERENT_INERTIA_INTERFERENCE_V15_20.md) also makes the distinction between a canonical momentum and a prescribed velocity important.

## Try to break the common interpretation

A sufficient local condition for closure through the required derivatives is

$$
F=(1+\phi)\left[M(\epsilon,B)+u/M(\epsilon,B)\right]+O(u^2,\phi^2)
$$

with $M>0$. This assumes the whole pattern including its energy change is carried by a closed shell with a common clock. A magnetic field can break isotropy. The condition must be justified in the direction used, even if the zero-field dispersion is known. At zero probes it implies

$$
\delta I=\delta P=\delta M,\qquad
\partial_B\delta I=\partial_B\delta P=-\delta\mu.
$$

For an independent test, compute $\partial_B\delta I=2I^3 F_{uB}F_{u\epsilon}-I^2 F_{uB\epsilon}$ and $\partial_B\delta P=F_{\phi B\epsilon}$ before imposing closure. The cubic order here counts $u$ as one input. The first of these mixed checks requires the $p_\parallel^2 B\epsilon$ term in ordinary momentum coordinates, beyond the cubic pole example.

**One exact control.** In dimensionless units take a single relaxing variable with

$$
H=1+\epsilon+(x-\epsilon)^2/4-(1-x)B,\qquad L=(1+\phi)(H+u/H).
$$

The stationary value of $x$ is $\epsilon-2B$ locally. Thus the mass is $1+\epsilon-(1-\epsilon)B-B^2$. At $B=\pm1/8$ the odd and even changes are $-1/8$ and $-1/64$. The calculation obtains both coefficients separately from rest energy, inverse momentum curvature and lapse response. It then compares them with integrated magnetic work and the zero spatial frequency of a balanced static source. All agree. The [two-station control](magnetic_binding.md) uses the same shifts with a different constant gap. It recovers clock ratio $99/100$ and local field ratio $3/2$ and checks a second strength without refitting.

Now keep the stationary equation and add $\epsilon(2u-3B+4\phi)$ to the test energy. All four original readings and the rest energy change survive. Only the other changes differ.

| Exact control | $\delta M$ | $\delta\mu$ | $\delta I$ | $\delta P$ |
|---|---:|---:|---:|---:|
| Complete carried energy | 1 | −1 | 1 | 1 |
| Same relaxation with independent source terms | 1 | 2 | −1 | 5 |

These controls show why even a perfectly known environmental displacement does not supply the four responses without the source couplings. The second polynomial tests independence before imposing the common clock and boost laws. It makes no claim to satisfy those laws.

## Translate the saved family result

On a **conditional local** spin-half shell with fixed charge magnitude, $|\mu_i|=|q||1+a_i|/(2M_i)$. Under the closed conditions the combinations $2I_i|\mu_i|/|q|$ and $2P_i|\mu_i|/|q|$ both give $|1+a_i|$. This eliminates the ordinary inverse-mass factor. At tree level both equal one. For $1+a_i>0$, their differences probe differences of anomalous terms. Keep only the [already bounded two-loop lepton contribution](lepton_response.md), in its original coefficient units with the common coupling factor removed.

Let $t=\delta\log(M_\mu/M_e)$ and $v=\delta\log(M_\mu/M_\tau)$. The [saved family rows](BHSM_SHARED_RESPONSE.md) give

$$
\binom{t}{v}=
\begin{pmatrix}64&8\\-35&-1\end{pmatrix}
\binom{\delta x}{\delta y}.
$$

Here $x,y$ are the two common geometric cost coefficients in the earlier study, unrelated to the test coordinate above. The same rows give the log inertia and passive response ratios. Tree moment magnitude ratios have the opposite sign. Denote the positive saved weights $w_{\mu e},w_{\mu\tau},w_{e\mu},w_{e\tau},w_{\tau e},w_{\tau\mu}$ by $a,b,c,d,e,f$. Subtract the three isolated coefficient changes in pairs.

$$
\binom{\delta C_{2\mu}-\delta C_{2e}}{\delta C_{2\mu}-\delta C_{2\tau}}
=
\begin{pmatrix}a+c+d&b-d\\ a-e&b+e+f\end{pmatrix}
\binom{t}{v}.
$$

Exact interval arithmetic on the saved weights bounds the determinant of the **product of both matrices** between $38.43969$ and $40.31819$. The inverse has maximum absolute row sum below $1.09$. Thus an additive error at most $\eta$ in each isolated contrast changes the inferred pair by at most $1.09\eta$ in maximum norm for the same fixed matrix. This is a local sensitivity bound. The [record](../artifacts/systems/environment.json) includes the inverse intervals to propagate weight uncertainty separately. The [tests](../tests/test_systems_environment.py) also compare all 64 endpoint choices with direct three-family evaluation. A freely changing transverse vertex can cancel both contrasts. A raw laboratory moment cannot be substituted for this isolated coefficient.

## From passive response to a source for gravity

The [conserved stress calculation](stress_gravity.md) checks a different question. For a stationary localized total with no energy current, including its supports, integrated spatial stress vanishes. Under the stated linearized Einstein comparison, the integrated boost, clock source and null source then all reduce to the energy change. Omitting the supporting stress gives 8, 12 and 8 in the example. Including it gives 6 in all three. These are source contractions, before propagation through the field equation.

At nonzero spatial frequency the earlier cell’s invisible shear pattern gives a conserved example with zero clock change but opposite null-source changes $\pm48/25$ along two oblique directions. Rays must cross the material to see this particular example. A clock and three independent ray projections recover the four allowed source components in the specified static slice. A fourth ray checks them. The [exterior motion and light result](metric_response.md) keeps its original domain. It receives no assumed interior correction.

## Follow the calculation forward

[What a particle carries through a changing environment](BHSM_STATE.md) uses both saved directions below. It computes a normalized local state, shared scalar feedback and the corresponding matter sources, preserving the remaining physical limits.

## The next physical calculation

Start with one specified charged state and its matched parent. Use the same environmental variation in both. Preserve the gauge-invisible direction from the [carrier comparison](carrier_response.md) alongside a direction visible to both channels. The two tests would distinguish an apparent common scale from a response of the internal state.

1. Supply the map from those variations into the normalized particle inverse operator, both spin components and the full current, including source and boundary terms. Check the moving charge normalization and whether the chiral difference survives on these states.
2. Compare the rest energy from the pole with the parent-subtracted energy and its momentum curvature. Test the mixed magnetic and clock derivatives before enforcing equality. If the rest point moves, use the moving-minimum formulas.
3. Supply the complete stress variation and the physical metric equation on that same state. Check conservation, the integrated boost and the independent clock and light contractions. For bound matter account for binding, fields and support once.

The first missing object is the map in step 1. A new scalar fit would leave the demonstrated invisible direction unresolved. The [18 formal requirements](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json) retain their existing status. These calculations consumed the saved records without continuing the paused trajectory or consulting held-out measurements.
