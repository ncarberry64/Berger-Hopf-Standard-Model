# Operation Muon | Spin and motion over the saved time interval

14 December 2026

The moving-field test found two independent transverse spin responses that
the recorded density motion fails to resolve in this finite representation.
The driven state changes over time. The saved spin pair alone has zero
first spatial moment and zero first-moment velocity before the drive, so
its direction of travel and cyclotron phase are undefined. **This calculation
leaves the physical anomaly, g factor and total uncertainty open.**

## Physical quantity

Use a surviving, moving envelope. For a weak calibrated field along axis 3,
measure the change of spin phase relative to the direction of the kinetic
momentum over the same laboratory interval. For a complex transverse signal
\(z\ne0\) the phase derivative is \({\rm Im}(\partial_B z/z)\). Subtract the
entrance phase derivative if the entering preparation depends on the field.

For ideal transverse motion, vanishing electric field, fixed initial
momentum and units \(c=\hbar=1\), the signed laboratory rates satisfy

\[
 \omega_c=-qB/(\gamma m),\qquad
 \omega_s-\omega_c=-qB a_\mu/m,\qquad
 a_\mu=\frac{\partial_B(\omega_s-\omega_c)}
             {\gamma\,\partial_B\omega_c}.
\]

This extraction assumes the conventional relativistic spin transport law
on the observed branch. See the [Muon g−2 Collaboration, equation 1](https://arxiv.org/pdf/2104.03281#page=3).
A general field requires the velocity, electric and pitch terms. The gamma
factor belongs to the moving muon. The electron and positron beam parameters
in the earlier preparation do not determine it. Neither a magnetic anomaly
nor a target value for either frequency is supplied to the verifier.

A common positive survival factor \(P(t,B)\) multiplies the instantaneous
spin numerator and population equally. It cancels in their ratio, and
\({\rm Im}[\partial_B(P z)/(P z)]={\rm Im}[\partial_B z/z]\).
This holds pointwise, even when the lifetime depends on field. A phase of a
time-integrated signal requires the actual survival weighting. Spin-selective
loss or a changed conditional state requires the spin-dependent open evolution.
The stored propagator is unitary. It supplies no such loss channel, and the
spin-summed rate alone cannot determine one. No infinite lifetime or numerical
width is assigned to the muon.

## Calculation on the archived BHSM trial

The six incoming samples run from \(-10^{-5}\) to 0 in action time.
The lapse gives a wall interval \(\Delta\tau=1.10842718616\,10^{-5}\)
in trial units. The original history metadata classify these fields as
PROVISIONAL_NOT_COLLIDER_SOLUTIONS. No production process is replayed.

1. Recover the charged and neutral gauge connections, radius, lapse, spin
   connection shift, Higgs matrix and family Yukawa interaction at every
   sample. Reconstruct the Hamiltonian and oriented right frame. Verify
   parity and the coupling to the omitted block in the stored 84 rows.
   The constant harmonic reaches the first harmonic at first order under
   the archived perturbation. These two sectors occupy 6 + 24 rows.
2. Hold each of the three unit local magnetic directions fixed in the
   moving coframe. The primary field uses
   \(\delta A_i=-R^2\epsilon_{ijk}q_j Q/2\) for drive axis \(k\),
   unit reduced curl at the origin and derivative per \(eB\).
   The source uses \(q=(-x_3,-x_2,-x_1)\) on the unit sphere.
   The independent Rb recoil input gives \(e=\sqrt{4\pi/137.035999206}\).
   The exterior continuation and the conversion to a field in tesla
   remain uncalibrated. No source rescaling is fitted.
3. For the archived high-end spin columns \(P_0\), set
   \(W_0=U_{\rm hi}^\dagger P_0\) once at zero field and hold this
   entrance fixed. The evolved columns and their derivative are
   \[
    W=U_{\rm hi} W_0,\qquad W'=-iU_{\rm hi}J W_0,\qquad
    J=\int U^\dagger(t)V(t)U(t)\,dt .
   \]
   The integral uses the stored propagators. Two independent collocation
   orders solve the evolution and its variation on the interpolated
   coefficients. The varied state is free at the end.
4. Pull back the spin, velocity, body rotation and covariant momentum
   operators to the two columns, including the explicit potential derivative
   in momentum. For each of the four first spatial moments \(X=F/2\)
   use \(i[H,X]/N\) for the proper velocity and include \(i[V,X]/N\)
   in its variation. These are internal observables. A physical laboratory
   orbit still requires a justified momentum readout on the moving envelope.

## Evaluated responses

The first three entries of each state derivative in [RESULT.json](RESULT.json)
are the primary field axes. The remaining three are the homogeneous control.

| Quantity | Result on the primary drive |
|---|---:|
| Two-column derivative norm per \(eB\), each axis | \(5.33916714236\,10^{-6}\) |
| Same derivative per \(B\) in trial units | \(1.61681791702\,10^{-6}\) |
| Center response norm per \(eB\) | \(5.32004\,10^{-11}\) |
| Proper center-velocity response norm per \(eB\) | \(9.59925\,10^{-6}\) |
| Spatially integrated first-order spin matrix on the pair | 0 |

The unperturbed Hamiltonian preserves angular parity, the primary insertion
reverses it, and the integrated spin preserves it. Thus the first-order spin
matrix vanishes on this even pair for all field axes. The spatial spin density
has a first-harmonic response. Its antipodal values have opposite signs.
Zero integrated change on this pair gives no value of \(a_\mu\).

For the homogeneous control \(\delta A_i=R^2 Q\delta_{ik}/2\) the same
local reduced curl gives a different response. The spin-coherence phase rate
minus the velocity-matrix coherence phase rate is \(-2.06174\,10^{-7}\)
per \(eB\) in trial time. A coherence is the matrix element
\((W^\dagger (O_1+iO_2)W)_{10}\). This control diagnoses sensitivity to the
field profile. It cannot be used as a measured direction of travel.

## What the motion fails to determine

Keep the mixed coherence \(D\) between the two saved incoming columns and
24 first-harmonic components explicit. There are 96 real coordinates, stacked
real then imaginary in row-major order. A Hermitian variation contributes
\(2\,{\rm Re\,Tr}(K^\dagger D)\) to an observable. All row norms and
singular values below omit that common factor of two. No occupation or
coherence is assigned. In this test the spin rows are the odd-to-pair blocks
of \(i[J,U_{\rm hi}^\dagger S_i U_{\rm hi}]/\Delta\tau\).

For the eight endpoint position and velocity rows, then with three additional
body-rotation variation rows, compute \(R=Y-YM^+M\) on the two transverse
spin rows \(Y\). The respective ranks are 8 and 11. In both cases the two
unrecovered singular values are about 0.278103, leaving about 81.65% of each
spin row in norm. The two residual rows and coefficients on the measured rows
are saved under **missing_interference**. The driven changes of the centroid
and its velocity are parity-even and have zero mixed block, including the
velocity contact. They add no information on these coherences at first order.

As a stronger test, stack all six snapshots and the three rotation rows.
Normalize each of these 51 motion rows to unit Euclidean length. Use a
singular gap to locate a pair of probe directions and evaluate the original
rows directly on them. Their joint motion norm is about \(4.0\,10^{-15}\)
while the smaller transverse spin singular value is 0.278103. A separate
propagation of the two Hermitian density variations agrees to within
\(4\,10^{-16}\). The small overlap is a numerical sensitivity diagnostic.
It does not prove an exact nullspace of the full trajectory or establish
that either test direction is populated by a physical state.

## Next physical application

The shortest additional state input for this finite test is the contraction
of the moving envelope's mixed density with the two saved residual rows,
or their phase combination for a specified nonzero transverse spin.
The other required observable is a nonzero directed kinetic-momentum
signal and its field derivative on that same branch. Both can be taken
from a present-state spin and current correlation. The physical calculation
also needs the matched applied-field variation, including the retarded
gauge and Higgs response, and a check of the surviving spin evolution.
No local control field has been substituted for that continuation.
The original \(2\,10^{-10}\) physical criterion remains untested here.
The earlier temporal \(t=2^{-9}\) checkpoint retains its original scope.

## Reproduction

From the repository root with an isolated Python installation, replace
SITE with the absolute site-packages path under that installation containing
NumPy. The verifier rehashes all 57 predecessor files before importing the
pinned action helper. Additional provenance hashes refer to source records
used for interpretation and require no extra files for replay.

~~~text
python -I -S artifacts/operation_muon_moving_response_20261214/verify_moving.py --site-packages SITE --output REPLAY.json
~~~

[Replay receipt](REPLAY_RECEIPT.json) · [Source ledger](SOURCE_LEDGER.json) · [File inventory](INVENTORY.json)
