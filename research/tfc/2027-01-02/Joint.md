# Scalar metric response from the joint moving histories

2 January 2027 · Exploratory calculation on Norman P. Carberry's retained moving S³ dynamics

## Physical question

When the electromagnetic preparation changes, does the actual coupled solution generate a resolved scalar response of the surrounding geometry? The five histories include the Maxwell field, two charged regions, evolving geometry and a passing distribution at the same time. This test differentiates their action with respect to a defined metric variation. It does not infer forces by fitting a depth or a momentum history.

The scalar variation is a change of the regular four-metric of this solution. The historical loads A and B are covectors on different specified incidence data. This calculation does not equate the physical uniform scale to the M₈ amplitude, the optical distribution to spacetime itself, or an M₄ test variation to the entire five-dimensional cap action. No contact law or activation condition is supplied.

## From the archived action

Use the local action at c4ce1c485d0b3733a0bdd5ea0fc8b34eb120d5e0. The field and geometry terms appear in src/bhsm/systems/smooth_local.py, function site. The charged contribution is in spin_energy.py. The two-angle synthesis and evolving distribution are in joint_evolution.py and joint_sky.py. Use solver coordinates, native time and the reference round probability measure throughout. The spatial metric is s² exp Q, the lapse sf and the shift b. In a conformal variation s→s exp(ε(t)Y), hold f, b, Q, canonical matter and optical variables fixed in the partial derivative. Evaluate this derivative anew on every evolving state. The test function Y is independent of time. The metric variation is δg=2 εY g, so a log metric variation convention δg=εYg gives half of all work covectors below.

At fixed other fields, the canonical Maxwell contribution depending on f is

    H_M = f (DᵀMD + BᵀMB) / (2λ),     M = P₄(Q),

where P₄ is the archived exponential through degree four. The magnetic vector B in this local formula is unrelated to an attachment load. The remaining shift and Gauss terms have no dependence on s. Varying s with sf held fixed gives a spatial force +∫Y H_M. The corresponding lapse variation gives −∫Y H_M, as the matter contribution to the Lagrangian is minus its Hamiltonian. Their sum vanishes identically for the full conformal variation. The passing Hamiltonian f√(vᵀ exp(−Q)v)−b·v−1 is also independent of s. Neither zero requires evaluating a drive waveform. Both still couple to lapse, shift or shape separately, and their histories influence the solved geometry. All amplitudes and normalizations apply solely to this classical branch.

Only the signed mass term of spin_energy depends on s at fixed stored canonical spinor. Write Mψ for the real sum of each conjugate component times its mass-index partner with the two owner signs + and −. Its direct projected force is

    F_spin = −μ∫Y s f Mψ.

Let G be the sum of the spatial and kinetic numerators in site with the cosmological contribution removed, and V=−2ℓ f s⁴. The gravitational Lagrangian density is (G+V)/(2γ). In particular the code variable space already includes V. Keep the signs of the original Hamiltonian-minus-gravitational-Lagrangian representation when converting to the Lagrangian. Write u=s_t−b·Ds, r=div b and J for the archived connection contraction J^k=Σ(inv)^{ij} Γ^k_ij. The matrix inv is P₄(−Q). First variation in ε and its rate gives

    p_s = (4s r−12u)/(2γf)
    Π_Y = ∫ Y s p_s
    F_geometry = ∫ Y(2G+4V)/(2γ) + ∫ (DY)·L
    L = [−2s² f J + 12s f inv Ds + 4s² inv Df]/(2γ) − b s p_s .

These expressions follow from δ(Ds)=Y Ds+s DY and the analogous rate variation. The notation for δ(Ds) suppresses the common factor ε. The term multiplying ε′ in δu is sY. The minus sign in the last part of L is from the shift in u. The direct spatial derivative of the test is needed even at a stationary radial profile. The equations projected onto this variation would require

    Π_Y(t)−Π_Y(0) = ∫₀ᵗ [F_geometry + F_spin] dt .

This is an independent numerical check on a finite approximation. The right side contains no acceleration computed by differentiating the recorded momentum. The geometry term contains its local configuration derivative, including lower derivative gravitational self-interactions. It is not an externally supplied body force. The scalar gravitational kinetic form is indefinite. Do not infer stability from a sign. A local virtual variation need not belong to the entire truncated trial space, so departures from this weak equation can reflect the projection as well as the integrator.

## Spatial tests and data

Use y=sin²χ in the round reference chart. Evaluate Y=1 (uniform), 2y−1 (odd under interchange of the two ends) and 4y(1−y) (equatorial belt). The gradient in the radial frame is 2√[y(1−y)] Y_y. The belt includes a uniform component. It is not an independent replication of the uniform signal. The odd test is sensitive to an unresolved dipole. The readings use 112 radial nodes and the solver's 49 angular samples. Equality of electromagnetic energy in the two preparations holds on the launch slice for the specified normal observer. The reflected pattern required a new constraint preparation, including a change in the passing population. No field is externally reset after release. The comparisons at equal original time test numerical sensitivity, not coincident proper readings of a particular travelling observer.

Files under data use the prefix joint_. inputs.csv stores separate projections of the spatial, kinetic, cosmological, gradient, spinor and momentum terms, plus the electric and magnetic lapse moments. Step −1 is the stationary reference. Each of 341 subsequent slices is measured three ways. forces.csv assembles the projected force and integrates a cubic spline in native time. balance.csv compares the result with independently measured momentum. differences.csv compares pairs on common time knots. paired.csv compares the difference between preparations from the two time resolutions on their common knots, which removes errors shared by the two preparations before comparing resolutions. sources.csv records hashes of the actual reduced history files read.

## Results and limitations

For the uniform variation, the stationary gravitational load is about +6.1204 × 10⁻⁸ and the signed mass load is about −6.1204 × 10⁻⁸. Their residual is about −2.3 × 10⁻¹² using separately integrated components. The initial spatial Maxwell response at fixed lapse is about +0.0029762 with an opposite lapse term. It would be an error to count that spatial contribution alone as a four-metric trace.

The maximum accumulated momentum residual divided by peak absolute momentum is 0.534% for the standard 48-step histories and 0.136% for the 96-step histories over [0,4π]. The odd projection misses by 15.65–18.48% across the runs, and fails as a precision readout. The belt has a relative residual below 0.54%. The common dilation is sensitive to both integration and optical discretization. In the reference preparation the maximum change of the uniform geometric term is about 0.007412 under time refinement and 0.10877 under optical refinement. No reflected run with the refined optical grid is available here.

| Uniform scalar projection | Peak change of preparation, 48 steps | Peak change of preparation, 96 steps on the same knots | Peak difference between these two changes |
| --- | ---: | ---: | ---: |
| Gravitational configuration derivative | 6.06042 × 10⁻⁷ | 3.03675 × 10⁻⁷ | 3.02367 × 10⁻⁷ |
| Conjugate momentum | 4.28553 × 10⁻⁷ | 2.14740 × 10⁻⁷ | 2.13812 × 10⁻⁷ |

The maximum discrepancy between two preparation contrasts is 99.57% of the finer contrast for both uniform quantities. It is 101.15% for the belt geometry force. These ratios are empirical refinement tests, not confidence intervals. Neither an exact absence of a nonlinear geometry response nor a quantitatively stable response follows from these stored histories. The signed spinor force contrast remains below 6 × 10⁻¹⁸ in the uniform test. Those small differences have no independent physical interpretation here.

## Reproduction

Run python -B joint.py from the study directory with NumPy and SciPy. This assembles the work covectors and all sensitivity tests using the portable action moments. The optional command python -B joint.py --raw STRESS_WORK TRANSFER_WORK regenerates the input moments and source hashes from the private full snapshots. The first root is the Jan 1 stress/work folder, which supplies moment, moment_rev, moment_time and moment_fine. The second is Jan 2 transfer/work, which supplies moment_time_rev. The raw reader follows the prior extraction convention of excluding the duplicate constraint preparation calls and stopping at 4π. It reconstructs the Fourier fields and signed spinor, incorporates the stationary backgrounds and differentiates the retained action as specified above. No Git repository or original snapshot is required for the compact replay.
