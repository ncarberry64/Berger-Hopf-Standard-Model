# What the formed spin pair measures

**13 December 2026 | Finite incoming-hi calculation**

The disagreement between the two November probes can be resolved on the
saved homogeneous wall. The isolated coordinate-time spin-gap derivative
is **0.462385706237** per unit reduced axial field. A different calculation
using the supplied first-angular-harmonic magnetic insertion has **zero**
linear diagonal response on these same legs. The source fields differ.
Neither number supplies an intrinsic physical magnetic moment.

## What is resolved on the homogeneous wall

Use the incoming-hi spin-gap orientation `E[1] - E[0]`, with axial spin
expectations near +1/2 on leg 1 and -1/2 on leg 0. The frozen pair in the
84-state angular Hamiltonian has zero tail outside the first six components.
The internal separation is 0.00015519725, and the distance to any other
level is at least 0.27564. These are simple trial levels.

Let `q` be the local Higgs-null direction in the unit Tr16 basis and `z`
the unit projection of the central direction perpendicular to q. Use the
owned right coframe, radius R, wall lapse N and angular Higgs projector P.
In the homogeneous frame take

    B_i = 2 q·A_i / R²
    Z = z·A_3 = -sqrt(5) Im(H† D_3 H) / |H|²
    h = |H|
    T = q·[A_1,A_2] / R²
    q·F_3 = B_3 + T

T is also `4i tr(P [D_1 P,D_2 P]) / (sqrt(16/3) R²)`. This last expression
keeps the spatial derivative of the frame in a different local gauge.
The verifier tests a varying SU(2) and hypercharge gauge jet. It takes the
variation of q and z with H throughout. Z uses a unit-sphere angular index.

Hold geometry and temporal fields fixed. Differentiate the six-state block
in all 16 local directions. Independently take three q displacements of
size R²/2, an axial z displacement, a radial Higgs displacement and a common
transverse rescaling of A_1 and A_2 by 1/(2T). Invert their six readouts.
The resulting spin-gap differential is

    dGap = c·d(B_1,B_2,B_3,Z,h,T) + e·dw
    c = (-1.98e-14, 3.07e-13, 0.462385706237, 0.771821363913,
          1.64682601222e-7, 4.46575919712e-8)
    ||e||_2 = 1.205e-12

The two probe responses were held out of this construction.

| Trial force | Raw slope | After removing Z, h and T |
| --- | ---: | ---: |
| Central | 0.726417973550 | 0.462385706237 |
| Higgs-aligned | 0.464662259812 | 0.462385706237 |

The difference is accounted for by +0.261755847247 from Z,
-1.72536064e-7 from h and +3.90272702e-8 from T, up to roundoff.
The isolated coefficient in wall proper time is 0.417154768500.
Independently it equals `R (j_1 - j_0)/(2 sqrt(16/3))` for the two bare
charged angular currents. Its closeness to the velocity bound is kinematic.

The separate 84-coordinate field action gives `A = D20[4:,4:]` after
interior elimination and holding the four temporal traces. For `A dw = f`,
use the weighted intrinsic Higgs sheet row W from KH20 in place of dh.
The coefficient of dh in W is -0.03212230665. This counts the sheet once.
The residual of the independent transpose solve for the gap decreases
from 2.32265e-8 with (dB, dZ, W) to 2.04666e-13 after adding dT.
The previously unresolved amplitude force obeys the finite relation

    chi_H = -0.02015777187 dZ + 2.13656164660 W - 0.06192131653 dT
            + tiny dB terms + e_f·f
    ||e_f||_2 = 6.40732e-13

The November unit-force witness has dT = -16.14952743, accounting for
its -7.21199e-7 missed gap. The full coefficients and residual vectors
are in RESULT.json. These are Euclidean residuals per unit input norm.
No bound on the physical response norm is supplied.

Adding the two temporal projections, R and N extends the local test to
22 variations in the saved temporal gauge. All six supplied samples give
residual norms below 1.1e-12, including the contact in
`d(Gap/N) = dGap/N - Gap dN/N²`. The reconstructed proper-gap rates agree
within 5.6e-16. No interpolation or formation history is used.

## Why the prescribed probe behaves differently

The saved angular insertion has zero potential at the observation point
and a nonzero first derivative. Normalize its curvature there to q on
axis 3. It leaves `|F_1|² + |F_2|²` unchanged to first order. In the
homogeneous chart the same reduced unit field, with unchanged Higgs
amplitude, all three phase currents and
`G_ij = tr(D_i P D_j P)/(2 R²)`, changes this invariant by **1.89393948**.

To see why this is unavoidable, align the nonzero Higgs by a constant
gauge transformation. The reduced fields and phase currents then fix
both neutral components of each connection. The two transverse vectors
in directions 1 and 2 have Gram minor 0.0770341. Preserving their Gram
matrix fixes them up to one common infinitesimal plane rotation. The
two scalar products with the third vector fix that vector up to the
same rotation. This residual gauge motion preserves all curvature norms.
It therefore suffices to evaluate the homogeneous displacement
`dA_3=q R²/2`, with the other fields fixed. Its transverse curvature
variations are `[A_2,q]/2` and `[q,A_1]/2`. The verifier also recovers
the invariant derivative from the twelve necessary rows with residual
7.8e-15. Thus the homogeneous readout cannot implement this bare probe.

For the actual three stored insertions V per e, the saved angular parity
commutes with the full trial Hamiltonian and anticommutes with V at all
six samples. Both incoming-hi legs are even. Hence the projected V vanishes
although the stacked action on the two legs has norm 0.92477. The affine
families H+tV have even eigenbranches near the isolated levels. Solving

    (H-E) dr = -(I-rr†) V r,    r† dr = 0

with the full complement gives nonzero angular changes of norm about
0.2446. The independent spectral sums agree within 1.6e-15.
The listed second derivatives apply only to H+tV. They omit induced
fields and quadratic contacts.

### The remaining source projection is visible

On the round slice, a direct angular multiplication vertex between
constant modes only sees the Haar mean of the connection perturbation
in the fixed right coframe. For a q-aligned amplitude a_i, the required
component is `2 mean(a_i)/R²` multiplied by the corresponding B_i coefficient.
Companions and any nonlocal vertex require their own projected variations.

Let p be the identity of the unit three-sphere, e_i(x) the archived frame,
u=e_1(p), v=e_2(p) and `K=(v uᵀ-u vᵀ)/2`. Consider the two angular forms

    a_i(x) = R² e_i(x)·Kx
    b_i(x) = x_0 a_i(x)

K fixes p and generates a rotation. Both forms are divergence-free since
Kx is Killing and leaves x_0 fixed. Both have the same value and full
first jet as the normalized axial source at p. Their means divided by R²
are (0,0,1/4) and zero from the sphere second moment and parity. Thus they
give coordinate slopes **0.231192853119 and zero**, respectively. The
difference lies in the kernel of the local first-jet measurement. The
verifier uses the owned 8- and 24-point rules only for polynomials through
degree three and independently recovers the norm of the supplied n1
insertion. These are smooth test forms. They have no assigned incident
source, conormal or claim to solve the coupled exterior.

## Normalization and stopping condition

For the finite charged/neutral split, set `X(E)=(E-Hnn)^{-1} Hnc`.
The bare charged Gram eigenvalues differ by 1.49725e-8. The Schur
inverse-slope metric `I+X(E_i)† X(E_j)` restores the full overlap to
3.2e-16 and reproduces all 22 spin derivatives to 1.3e-15. This just
accounts for the eliminated components. The curvature commutator test
also excludes a covariantly constant unit Higgs-null generator on a smooth
patch through this trial point. The stacked commutator norm is at least
0.93290. A dressed photon may still exist.

To convert a finite response, supply the **same-state calibrated
transverse photon overlap** with the charged spin pair and induced
contacts. The held homogeneous probe has fixed coframe curl 2/R. It
does not supply a momentum-transfer limit. The on-shell alternative
needs the charge-orthogonal soft derivative on the normalized interacting
muon branch, retaining the leg variations and native/relative subtraction
once. An arbitrary multiple of the Pauli tensor drops out of the Ward
contraction. That identity alone cannot supply the missing derivative.
No uncertainty on this physical projection follows from a finite residual.
No old QED or calibrated Higgs term was added. The 2e-10 guard and the
earlier temporal-only admission at t=2^-9 are unchanged.

## Replay

From the repository root with the validated Python and NumPy versions
in REPLAY_RECEIPT.json, replace SITE with the inspected global site-packages
directory under that Python runtime. Supply a fresh output path.

```text
python -I -S artifacts/operation_muon_intrinsic_readout_20261213/verify_intrinsic.py --site-packages SITE --output REPLAY.json
```

The verifier checks the pinned evidence and prior witness before using
them. It writes only the requested JSON. Compare its hash with the receipt
for the recorded environment. Numerical assertions also test the equations
independently of byte identity. See SOURCE_LEDGER.json for provenance.
