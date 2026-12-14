# Operation Muon | Spin response in a calibrated weak field

14 December 2026

For a negative muon at rest longitudinally, the existing calibrated
subtotal gives a **spin splitting of 135.538745 MHz/T** and an **anomalous
splitting of 157.843114 kHz/T** in the weak-field limit. The present
calculation separates the two by comparing adjacent magnetic levels.
A finite-time phase ratio implements the same separation for isolated
decaying poles. The independent BHSM response is still open.

## What was computed

The table uses the [eight retained terms](../operation_muon_physical_readout_20261214/README.md)
with a0 = 0.0011659186179552334. Columns give zero-field slopes in
ordinary frequency and the partial range of standard uncertainties
from the [17 documented sources](../operation_muon_uncertainty_20261214/README.md).
Digits facilitate replay. The ranges allow all cross correlations at
the recorded marginal scales. They enclose both top-mass scales.

| Readout for B along +z | Hz/T | Partial standard scale in Hz/T |
|---|---:|---:|
| Adjacent orbit, same spin | 135380902.159829 | 111.284 to 111.330 |
| Spin up minus spin down, same orbit | 135538745.274173 | 111.349 to 111.524 |
| Spin up minus spin down, next orbit | 157843.114344 | 0.0650 to 0.1941 |

The spin gap has slope +8.9808923423e-26 J/T or +5.6054321051e-7 eV/T.
For spin along +z the signed moment of a negative muon is half the
negative gap slope, **-4.4904461711e-26 J/T**. Reversing the charge
reverses the sign under charge conjugation. B is a uniform, calibrated
total magnetic field in the local rest frame. No laboratory field was
assumed. A value per tesla denotes a derivative at zero field.

These results are conditional on the usual on-shell local Dirac and Pauli
description. The calibrated subtotal enters as an input. The calculation
adds no QED, Higgs or native term to it. The remaining matched weak terms
and the disjoint native response lack a complete value and error bound.
The 2e-10 physical admission guard is unchanged. The table does not test
that guard or bound the total uncertainty.

## Calculation without a production history

The C2 current has lepton charge -e, with e positive. Its minimal vertex
fixes the Dirac term. The independent Pauli coefficient is a. Use
p_z = 0, mechanical momentum pi = p + e A, b = e hbar B / (m^2 c^2)
and energies in units m c^2. For B positive, label states by n >= 0 and
s = +/-1, the eigenvalue of beta Sigma_z. This spin operator commutes with
the transverse Dirac Hamiltonian. The commutator [pi_x,pi_y] = -i e hbar B
gives the oscillator matrix element sqrt((2n+1+s)b). The two-state block
and positive energy in the point model are

    H = [[1, v], [v,-1]] + s a b I/2,   v = sqrt((2n+1+s)b)
    E(n,s) = sqrt(1+(2n+1+s)b) + s a b/2.

Only the positive component is needed for the lowest unpaired state.
For negative B, replace b under the root by |b| and reverse s there.
The signed Pauli term keeps s b. The assumptions agree with the
[uniform-field Dirac-Pauli spectrum](https://arxiv.org/abs/1205.5501).
The point model at finite B is used for checks only.

Let u, o, d stand for (n,+), (n+1,-), (n,-). The roots of u and o
coincide, so the crossed gap u-o equals a b. The orbital gap o-d has
slope 1 and the same-orbit spin gap u-d has slope 1+a. For n=0 and
orbital gap C in these units, b = C(1+C/2) exactly in the model.

The verifier also eliminates the negative energy component directly.
With x = sqrt(b), the off-diagonal coupling is first order in x. Its
second-order virtual contribution (2n+1+s)/2 survives even at zero
field. Projecting only the explicit linear B contact would miss it.
Both charge-normalized tree and calibrated cases are checked over
three orbit labels, five weak fields and both orientations. The finite
spin slope converges linearly in |b|. The crossed slope is exact up to
arithmetic. An initial exact-zero test encountered a 1e-79 roundoff
from squaring a rounded square root. Using the exact integer oscillator
element squared removes this error without changing a tolerance.

## Calibration and shared errors

The dimensionless equations are solved first. For SI readout use the
selected optical muonium mass ratio r, inverse recoil coupling A0,
spectroscopic Rydberg constant Rinf and [exact SI constants](https://physics.nist.gov/cuu/Constants/Table/allascii.txt).

    m = 2 h Rinf A0^2 r / c
    K = e/(2 pi m)
    spin = K (1+a),    crossed = K a,    orbital = K

These are cycles per second per tesla. A correction delta a changes each
of the spin and crossed responses by K delta a at fixed mass. A shift
of 1e-10 changes them by 0.01353809 Hz/T. The optical ratio dominates
the absolute spin scale. Its error acts on both a and K. For a signed
anomaly load w and fractional mass load t on each common input,

    delta spin = K [w - (1+a)t]
    delta crossed = K [w - a t]
    delta orbital = -K t.

The test recovers w exactly to numerical precision from the differential
of crossed/orbital. This cancels the explicit mass scale, retaining any
mass dependence of the anomaly itself. The SI spin gap, moment and angular
anomalous rate agree with the November 4 subtotal to relative 3.51e-16.
This checks the conversion only. The stored optical input and the
November result are identified by hashes in [SOURCE_LEDGER.json](SOURCE_LEDGER.json).
No measured moment or discrepancy is used for calibration.

## A finite-lived state and the single residual to compute

For isolated stationary signals with nonzero residue over a common time
window, let

    C_j(t,B) = Z_j(B) exp[-G_j(B)t/2 - i E_j(B)t/hbar]
    P_j = -d_B arg[C_j(t2,B)/C_j(t1,B)] at zero from B positive.

Use continuous phases and a common physical gauge and time convention.
The derivative of each complex residue cancels between the times. The
real inverse lifetime G_j affects the magnitude only. This does not
discard genuine dispersive energy shifts. The phase slopes must refer
to spin-resolved poles with a common orbital branch and matched current.
A spin-changing mixture of poles needs a spectral separation first.

    a = (P_u-P_o)/(P_o-P_d)
    a-a0 = [P_u-(1+a0)P_o+a0 P_d]/(P_o-P_d).

The numerator of the second line is the specific missing projection.
A common clock, field conversion and common additive shift cancel from
the ratio. Unequal state admixtures and excited-state contamination do
not cancel in general. The formula would avoid a separately normalized
three-point calculation if all three energy slopes were supplied by the
same interacting weak-field operator.

Over 2.1969803 microseconds, used only as a reference observation
duration, the calibrated crossed slope gives 2.178871771 rad/T. If combined
phase-slope errors for each signal have magnitude at most L and
D = P_o-P_d > 2L, the anomaly error is at most

    (1 + |1+a| + |a|) L / (D-2L).

At the subtotal, a sensitivity of 1e-10 would require L at most
9.33313e-8 rad/T by this worst-case test. The verifier tests the
saturating signs. No such error control is asserted for a physical
signal. This sensitivity example is independent of the admission guard.

### What would determine the three slopes?

For a two-point inverse D(E,x) expanded as D0 + x D1 + x^2 D2 in a
resolved magnetic basis at the pole, keep the entire degenerate sector.
Assuming an invertible complementary block Q D0 Q on the correct causal
domain, form between the left and right null spaces

    M = L [D2 - D1 Q (Q D0 Q)^(-1) Q D1] R
    N = L (partial_E D0) R.

This reduction requires L D1 R = 0 and regular energy response.
The coefficients of b in the pole energies solve (M + slope N) v = 0.
For complex poles the phase uses the real part. The verified two-state
elimination is the local application of this formula. The full matrix
would require the interacting pole, coupled source variation, moving
leg and domain contacts, and the same matching subtraction once.
The [saved pole and photon audit](../operation_muon_incominghi_20261120/evidence/PROJECTED_PAULI_POLE_PHOTON_INPUTS.md)
does not supply these data. The calibration fixes a local charge scale
but cannot establish the missing state-dependent magnetic projections.

The [compact trial](../operation_muon_transverse_probe_20261214/README.md)
also fails a direct local flat-field test. A planar, weak Landau
calculation on a patch of radius R requires both b and l_B^2/R^2 much
smaller than one, with l_B^2 = hbar/(e |B|). Their product for positive
B is (hbar/(m c R))^2. Using only the trial's own local mass coefficient,
mR = 0.0006246243 in natural units. The minimum over fields of the larger
ratio is 1/(mR) = 1600.96. This excludes that particular approximation
on the trial. It says nothing about the physical radius or a separate
flat on-shell limit. The vanishing first-harmonic diagonal response
cannot be promoted to a zero magnetic moment.

## Replay

From this directory run standard-library Python 3.14.3 with the pinned
predecessor directories available.

    python -I -S verify_weak_field.py
    python -I -S verify_weak_field.py independent_result.json

The first invocation verifies [RESULT.json](RESULT.json) byte for byte.
The second writes a fresh result. The original offline snapshot is
unnecessary for replay. No formation evolution, extra interaction or
external measurement of the magnetic moment is introduced.
