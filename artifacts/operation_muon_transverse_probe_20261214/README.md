# Operation Muon | Held transverse field and the magnetic moment

14 December 2026. The question is whether a weak magnetic probe on the
formed incoming-hi state can determine the intrinsic muon moment. The
[previous calculation](../operation_muon_coupled_return_20261213/README.md)
recovered the angularly constant field from two interior source integrals.
Here the source is the actual first angular harmonic of the archived
magnetic probe. Its value vanishes at the observation point and its curl
there is the requested field.

**What was calculated.** In the finite static model we can impose all
eight transverse field coefficients, calculate the required reaction and
separate a local dipole signature from gauge and Higgs changes given
sufficient spinor data. The applied field at the source and the total
field on the wall are distinct. No solution for the former was assumed.
The saved action does not include the complete interacting vertex.

**What limits the result.** This trial measures a finite spatial mode.
Neither the local amplitude nor a change in spinor components alone gives
an invariant zero-momentum magnetic moment. Sections 4 and 5 give
explicit tests of these two limitations. The physical values of a_mu,
g_mu and the total uncertainty remain open.

## 1. Charge, spin and the homogeneous control

Use proper time on the saved slice. Divide the Hamiltonian and the
insertions by its lapse once. In the six-component fiber let C be the
positive charged projector (the signed lepton charge in units of e is
-C), beta the Higgs mass matrix divided by its local scale m, and
Sigma_i the three diagonal copies of the Pauli spin matrix. Here beta
squared equals C. The mass coefficient is y_mu times the local Higgs
norm. It has not been matched to a physical pole mass.

For an angularly constant, Higgs-aligned connection, use a reduced
magnetic variation per unit eB with dA_3 = R^2 Q/2, where Q is the
original, unrescaled charge vector in the four-generator basis. The
corresponding homogeneous matrix is J = (R/2) alpha_3 C. Form the
commutator of H with beta alpha_3 and take the difference of its
diagonal elements in the two archived eigenstates (second minus first).
It vanishes. Write H as the mass plus coframe, gauge and temporal terms.
The mass commutator times R/(4m) is J. The coframe term with the
opposite sign is 3P/2, where P = beta Sigma_3/(2m). Thus

    gap(J) = 3 gap(P)/2
           - R gap([H_spatial + H_temporal, beta alpha_3])/(4m).

| Term | Proper gap response in trial units |
| --- | ---: |
| Spin shape gap(P) | +0.738045263601 |
| Remaining coframe part gap(P)/2 | +0.369022631800 |
| Spatial connection | -0.143690226472 |
| Temporal connection | +0.000000002620 |
| Direct gap(J) | +0.963377671549 |

The commutator balance closes to 1.82e-13. Direct centered eigenvalue
differences for J and mP agree within 1.71e-11. The sign of the
unperturbed proper gap is negative in the archived order. The response
above uses a different charge convention from a unit Tr16 direction.
Dividing by sqrt(16/3) recovers the earlier 0.4171547685 homogeneous
proper slope. The coframe and connection terms preclude identifying the
whole slope with the coefficient of a Pauli vertex.

## 2. Actual angular source and gauge check

Let E_i be the anti-Hermitian unit-sphere derivatives on the four
first harmonics. Reconstruct them from the 24-dimensional Hamiltonian
after subtracting the six-dimensional homogeneous body. Check the result
against the original real frame in (2w,2q1,2q2,2q3) coordinates. The three
archived vertices reproduce the original magnetic wavefunctions including
their R^2 and charge factors. Denote their potential coefficients by a.
For the reduced electromagnetic line set

    G = stack(E_i),  L_ik = 2 delta_ik + sum_j epsilon_ijk E_j
    phi = G* a/3,    a_T = a - G phi,    B = L a/R^2.

Here G*G=3I, LG=0 and L a_T=3a_T. One third of the squared potential
norm is transverse. Evaluating B at the observation point gives the
identity for the three drives. For the varying Higgs direction we
differentiate both factors of A_i dot Q/|Q|^2. In this homogeneous
background the first variation of the additional phase connection of
the unit Higgs section is an exact angular gradient, killed by L.
The readout is the reduced field and does not identify the entire
nonabelian curvature with that field.

A gradient along C on this background includes a connection contact.
Write H_1 for the odd block and Phi for multiplication by phi C from
the homogeneous fiber. With H the homogeneous block,

    V_pure = -i (Phi H - H_1 Phi)
    V_raw - V_pure = alpha C dot a_T/R + i phi [C,H].

For a simple incoming eigenvector u at E, the odd-state change is
(E-H_1)^(-1) V u. The pure gauge column gives -i Phi u. Dropping
the gradient without the commutator omits a state variation of norm
1.72e-4 across the two inputs and three drives.
The full gauge identity residual is below 1e-14. This check fixes
the relative sign for the frozen Hamiltonian. No time-dependent
gauge transformation or physical photon residue is inferred.

## 3. Joint constrained field solve

Use the original four radial shapes and first angular harmonic.
Integrate the signed Maxwell Hessian including the background curvature
contact and add the intrinsic Higgs sheet once. The 320 bulk coefficients
include temporal and radial variations. The 16 independent Higgs entries
bring the count to 336. We use the static K block. The time-dependent
momentum derivative, moving geometry, incident exterior and native-relative
return have not been set to known physical values.

Let W give the 80 wall variations (spatial connection, Higgs, temporal
connection), M their reduced curl including the Higgs-direction derivative,
and Y an orthonormal basis of its eight-dimensional range. Define
Q_b = Y^T M W. Impose a **total** field b = Y^T B. For this response
column alone hold the other independent loads fixed. The computation is

    K v - Q_b^T lambda = 0,      Q_b v = b.

This specifies the reaction required to hold the field. The scalar load
associated with varying Q is included through Q_b^T. It differs from a
prescription that sets every scalar row of the forcing to zero.

There are four exact central gauge columns. For x = rho/(pi/2) take
l = x^(alpha+1)(1-x) with alpha=(sqrt(45)-3)/2. Each of the four
harmonics f supplies the gradient d(l f). The angular part l E_i f is
in the first two Jacobi shapes. The radial derivative is

    l' = x^alpha [(alpha+1)-(alpha+2)x]/(pi/2).

It lies in the span of the first Jacobi shape and the wall lift. Because
l(1)=0, all four columns have zero wall trace and zero Maxwell curvature.
Removing them by an orthogonal quotient and independently bordering the
original equations by their multipliers gives the same reaction.
The remaining 340-dimensional saddle has smallest numerical singular
value 0.0002455921 and condition number 1.05e6. No further numerical
null was found on this finite space.

| Archived first-harmonic axis | Signed work coefficient b^T lambda | Two-leg response norm |
| --- | ---: | ---: |
| 1 | -0.023565788210 | 0.404399718589 |
| 2 | -0.023565788212 | 0.404399718593 |
| 3 | -0.005977030871 | 0.808392734563 |

The sign follows K v = Q_b^T lambda. These coefficients are static
action reactions, without a physical impedance or stability interpretation.
The unprojected 344-row residual over all eight directions is 2.28e-14,
including the temporal Gauss rows. Changing radial quadrature from 96 to
160 changes the reaction matrix by 1.71e-14 and wall lift by 2.25e-11.
The finite radial space itself has not been enlarged. The previous
stationary transition issue still prevents a continuum static or causal
interpretation. RESULT.json stores the reaction in the original 12
curvature coefficients, the actual three wall solutions and residuals.

## 4. What would isolate a dipole in the finite model?

Test all 80 minimal wall variations v_w, including all four temporal
and four scalar components at each harmonic. Use the eight coexact
dipole shapes beta Sigma dot (Y d)/2 as an independent diagnostic basis.
They are sensitivities only. No term was added to the action. For each
input leg u_i, apply the same (E_i-H_1)^(-1) to both sets of vertices.
Stack real and imaginary parts of the resulting columns as

    delta u = T_min v_w + T_dip d.

For a common trial coefficient c one would have d=c b/m. Recovering
both b and d in the same chart would allow the ratio
m b^T d / (b^T b) for a nonzero real b, subject to checking proportionality
and unmodeled tensors. The units here use the local Yukawa scale only.

* The two saved spin states give rank 76 out of 88. A unit null vector
  has dipole part of norm 1.32e-4 with response residual 2.79e-16.
  This is a test of the general eight-component signature space.
* With b independently known, project off T_min ker M. The three
  probed dipole directions then have remaining norms 0.053499,
  0.053499 and 1.22e-12. The first two have an independent dual.
  For the third, the recorded field-preserving trace variation matches
  the dipole response to 5.70e-12. Its norm is large (1.75e4 per unit
  test signature). It is an algebraic witness in the wall chart, without
  a claim that a physical incident source generates it. The conclusion
  concerns a general dipole vector, not the failure of a two-axis test
  for a common coefficient.
* Adding the only other positive proper-energy level of the same frozen
  fiber (0.02346938) gives numerical rank 88. It is an auxiliary action
  column with no assigned occupation. The smallest singular value is
  1.596e-5. Against all 88 directions the independent left solve for
  (b,d) has residual 2.68e-11. Absolute amplification norms are about
  4.30e4 for b and 6.40 for d. The six-column check also has rank 88.

The reconstructed magnetic field matches both the archived and coupled
drivers within 6.56e-12. The dipole component is below 4.48e-15 for
those minimal inputs. Injecting the unit dipole shapes separately
recovers their coefficients to 1.39e-15. This is a test of the finite
response and extraction. The bare inputs contain no independent loop
vertex, so their small residual cannot bound a physical quantum correction.

## 5. Why this still leaves F2(0) open

Two independent tests prevent a false completion.

1. **Change of basis.** The 24 odd levels and six homogeneous levels
   are separated in this calculation. For the whole tested dipole map
   P from the latter to the former, solve S H - H_1 S = P by its six
   source columns. The residual is 5.70e-16. Complete S to an
   anti-Hermitian generator using -S* in the opposite block. Unitary
   conjugation has this same first off-diagonal derivative and preserves
   all 30 energies to 1.71e-14. Both the minimal probe and a local
   dipole coupling to its odd magnetic field have exactly zero diagonal
   on the even spin pair by parity. A nonzero spinor change alone does
   not define a physical energy shift. The field, current and state
   comparison must use a common physical convention.
2. **Finite wavelength.** Even granting a response depending only on
   squared unit-sphere curl z, these two probes sample z=4 and 9.
   The polynomial (1-z/4)(1-z/9) vanishes on both and equals one at
   zero. Acting on the entire first-harmonic curl gives residual
   4.97e-16. This is a null direction of the sampling experiment,
   not a new interaction or a proposed physical dispersion law.
   The trial gives no map identifying angular labels with physical
   momentum. Its local mR is only 0.0006246243.

The smallest direct physical input still needed is the **charge-normalized
transverse soft derivative** of the matched electromagnetic vertex between
the same interacting muon pole states. Equivalently one can supply the
proper spin-energy slope per calibrated weak field on those states with
the orbital response removed. The former requires the physical two-point
branch and its residue, the photon normalization or verified common charge
ratio, and the magnetic variation of the same native-relative action with
its current and leg contacts. In an on-shell two-tensor representation,
the Pauli dual annihilates the Dirac tensor and has unit pairing with
i sigma(mu,nu) u_nu / (2 m_pole). Its action on the derivative along
q=t u is the target. Comparing permitted directions and controlling
the residual tensors and matching remainder are necessary for an error
bar. A commutator of the compact Hamiltonian cannot supply this derivative.

The pinned [pole and photon audit](../operation_muon_incominghi_20261120/evidence/PROJECTED_PAULI_POLE_PHOTON_INPUTS.md)
and [common-domain audit](../operation_muon_incominghi_20261120/evidence/SAME_DOMAIN_GAUGE_SEAM_M4_OWNER_AUDIT.md)
distinguish the needed interacting contraction from the available local
operators. This calculation uses no fitted anomaly, production history,
extra QED or calibrated Higgs term. The 2e-10 guard and the earlier
temporal-only t=2^-9 admission are unchanged.

## Replay

Use the inspected environment recorded in REPLAY_RECEIPT.json. Replace
SITE with the absolute global site-packages directory of that Python
installation. Run from the repository root with a fresh output path.

```text
python -I -S artifacts/operation_muon_transverse_probe_20261214/verify_transverse_probe.py --site-packages SITE --output REPLAY.json
```

The verifier checks the 57-file archive manifest before loading its code
and verifies the preceding checkpoint before the solve. Compare the result
hash to the receipt in the same environment. Independent checks include
the gauge and original constrained equations, energy finite differences,
a bordered solve, angular reconstruction and the two negative tests.
