# Operation Muon | Recovering spin and orbital response from gauge currents

14 December 2026

**The two spin components missing from the motion measurements can be
recovered from present-time BHSM currents and their rates in the saved
finite model.** This calculation supplies the weights for that recovery
and the two endpoint corrections to the orbital phase. It needs neither
a fitted anomaly nor a history of the muon's formation.

[Calculated weights and tests](RESULT.json) · [Verifier](verify_torque.py) · [Source hashes](SOURCE_LEDGER.json) · [Replay](REPLAY_RECEIPT.json)

The input is the [six-time incoming trial](../operation_muon_moving_response_20261214/README.md)
and its direct, first-harmonic, locally calibrated field per unit \(eB\).
The Hamiltonian contains the time-dependent gauge, coframe, Higgs and
Yukawa terms of the retained action. Geometry and the prescribed background
are held fixed in the magnetic variation. The probe is normalized by its
curl in the local frame. The incident-to-total field transfer for a physical
muon remains open. The clock is the trial proper wall interval \(\tau\).

## Where the missing spin response went

Use the original charged projector \(C=-i\sum_c Q_c G_c\), with signed
lepton charge \(-eC\), and the first moments \(f=(w,q_1,q_2,q_3)\)
on the unit sphere. Write \(j_i=\alpha_i C\) with the factor \(-e\)
removed. For the applied axis \(k\), the Hamiltonian derivative in the
coordinate-time equation and the instantaneous spin torque are

\[
 V_k=-\frac{NR}{2}\epsilon_{ijk}q_j j_i,\qquad
 i[V_k,S_m]=\frac{NR}{2}(q_m j_k-\delta_{km}q_i j_i).
\]

Here \(S_m=\Sigma_m/2\). The verifier reconstructs the archived insertion
and checks this identity on all three axes at all six times. For a field
along axis 3 the leading transverse spin signal measures the two spatial
moments \(q_1 j_3,q_2 j_3\). A center of density cannot determine them.

Subsequent spin evolution also contributes. Let \(U_t\) propagate from
the entrance to time \(t\), \(U_h\) to the high endpoint, and
\(S_{m,h}(t)=U_t U_h^\dagger S_m U_h U_t^\dagger\). The output derivative
divided by elapsed wall time is

\[
 Y_m=\tau^{-1}\int U_t^\dagger
 \big(i[V_3,S_m]+i[V_3,S_{m,h}(t)-S_m]\big)U_t\,dt .
\]

The direct row norm is 0.34060526 and the second term has norm
\(3.91888\,10^{-6}\) per transverse component in the trial convention.
Both terms were evaluated. The sum reproduces the preceding checkpoint's
two motion-insensitive spin probes, with diagonal entries
\(-0.27810303,+0.27810303\) to the digits shown. These are operator
responses on unit directions in coefficient space. No population of a
probe direction is asserted.

## Momentum and the two endpoints

Use the internal kinetic momentum \(\pi_i=-i(E_i+\Omega_i)/R\) in the
same coframe as the spin. Its explicit derivative for the applied field
is \(P_i=-R\epsilon_{ij3}q_j C/2\). With the entrance spinor held fixed
and \(J=\tau^{-1}\int U_t^\dagger V_3 U_t\,dt\), form

\[
 K_i=i[J,U_h^\dagger \pi_{i,h}U_h]
       +(U_h^\dagger P_{i,h}U_h-P_{i,l})/\tau .
\]

The isolated exit term has row norm 30,728.72 per unit time. Including
the entrance gives a contact difference with norm 0.61372448. The
dynamical row has norm 0.49999967 and their vector sum has norm
0.79161674. This cancellation is why a single endpoint cannot supply
the change of orbital phase. It assumes the same direct field convention
at entry and exit. A changed preparation would supply its own derivative.

For transverse complex expectations \(s_h,p_l,p_h\) at zero field,
encode each ordered x,y pair as \(x+i y\). Let \(y,k,b\) be the actual
expectations of \(Y,K,P_l\) respectively. The mean phase derivatives
per \(eB\) are

\[
 W_s={\rm Im}(y/s_h),\qquad
 W_p={\rm Im}\left[\frac{k-b(p_h-p_l)/(\tau p_l)}{p_h}\right],
 \qquad W_{\rm rel}=W_s-W_p .
\]

The code implements this cancellation in **relative_phase** and checks it
against direct two-end subtraction on stored matrix elements. These
matrix elements are used for the identity check only. Undefined directions
are rejected. The applied field, timing and kinetic momentum still need
a common laboratory interpretation. For ideal transverse motion, extracting
the physical anomaly would then require the relative rate divided by
\(\gamma\) times the signed orbital rate, under the assumptions stated
in the [preceding calculation](../operation_muon_moving_response_20261214/README.md).

## A current measurement that suffices in the finite representation

Only the 24 by 2 complex coherence between the first harmonic and the
transported spin pair is varied. All response observables above are
odd in angular parity. Diagonal sectors make no first-order contribution
to their numerators in this trial. Their values are still needed for the
unperturbed transverse signals. Other even modes would add further mixed
coherences outside this calculation.

Let \(T_c=-i G_c\) in the unit-trace generator convention. Use the
following 112 ordered inputs in the fixed material frame.

1. The 64 expectation values of
   \(O_{ac\mu}=f_a T_c (I,\alpha_1,\alpha_2,\alpha_3)_\mu\) at the high
   endpoint. Pack harmonic first, generator second, component fastest.
   These are the lepton Hamiltonian vertices. Remove \(N/R\) from the
   coordinate spatial vertex. The material time vertex has no lapse.
   When starting from the matter Lagrangian, account for its minus sign
   relative to the Hamiltonian.
2. The 48 proper rates of these spatial moments in the same order,
   \(\langle i[H_h/N_h,O_{aci}]\rangle\). A changing basis adds its
   explicit derivative. No time derivative of charge density is needed.

These inputs are source projections. Applying a gauge choice does not
turn the individual weak-current components into separately measured
laboratory observables. Both source and weights have to use the same frame.
A rotating-basis check restores the vertex derivative. Omitting it in the
unit inverse-radius rotation control changes the spin row by \(1.59\,10^{-6}\).

For a mixed coherence \(x\) in the predecessor's real coordinates the
input is \(d=2Mx\) and the desired output is \(2Zx\). The common two
comes from both Hermitian orders. Solve \(D M=Z\) for the output rows
using a thin singular-value decomposition. With measured expectation
values use \(D d\) directly, with no additional factor of two. The file
stores **current_weights** for \(D\) and **coherence_rows** for \(Z\).
The eight output coordinates are spin rate, momentum kick rate, entrance
contact and charged velocity response rate, x then y for each pair.

| Numerical test | Saved trial |
|---|---:|
| Rank of 112 by 96 map | 96 |
| Smallest singular value | \(6.65770\,10^{-9}\) |
| Full coefficient recovery condition number | \(1.64578\,10^8\) |
| Spectral norm of \(DM-Z\) | \(5.04\,10^{-15}\) or less |
| Gain for the two spin rows | 1.09323 |
| Gain for the two kick rows | 2.65043 |
| Maximum disagreement in six independent density tests | \(4.51\,10^{-12}\) |

For fixed nonzero baseline signals and fixed operators the response to
input error of Euclidean norm \(\epsilon\) in these trial units is at most

\[
 |\delta W_{\rm rel}|\le \epsilon
 \left(\frac{1.094}{|s_h|}+\frac{2.651}{|p_h|}
 +\frac{1.112|p_h-p_l|}{\tau |p_l p_h|}\right)
\]

for the computed dual. The small algebraic residual, baseline uncertainty,
field matching, missing channels and model errors are separate. The gains
use the specified relative scaling of values and rates. This is no bound
on the physical anomaly.

Two restrictions are important. Holding the four orbital rows fixed
leaves two transverse spin singular values of 0.304647. Even adding the
two charged velocity responses leaves 0.000168234 in each direction.
Using just the electromagnetic moments at all six snapshots also gives
a poorly resolved direction. Its sampled norm is \(2.98\,10^{-14}\)
and its spin response is \(4.58\,10^{-9}\). This sensitivity result uses
a numerical singular cutoff of \(10^{-12}\) to find a direction, then
evaluates it on the original matrix. It cannot prove a continuum nullspace.

## The physical input that would finish this step

Only the contractions of the normalized moving state's current data with
the first six saved rows, and the unperturbed transverse signals, are
needed for the phase calculation in this representation. The trial
provides the operators. Its stored even pair gives zero for all odd
current expectations. The archived 500 MeV pair is the electron and
positron preparation. Neither supplies the moving muon's mixed density.
The earlier operator-current system keeps the occupation operand open.
The earlier even-harmonic wall load cannot supply these odd moments.

A common positive survival probability cancels from conditioned
instantaneous currents and phases. For spin-dependent loss in a local
no-return model the normalized rate contains an additional
\(-\langle\{\Gamma,O\}\rangle/2+\langle\Gamma\rangle\langle O\rangle\).
The reversible current rate must be separated from this contribution.
The influence of an unremoved error in those 48 rates on the spin and
kick outputs has gains 0.05130 and 0.18746. A physical loss or return
channel can also change the propagator and the dual itself. Its variation
has not been evaluated. No lifetime, return or occupation was assigned.

The remaining physical test is to apply the same projected current
calculation on the normalized surviving muon branch with a matched field,
coherent orbital signal and constrained loss evolution. An empirical
current would be an independent input to that test. The original
\(2\,10^{-10}\) physical criterion and the temporal \(t=2^{-9}\)
checkpoint retain their prior scope. No anomaly, physical g factor or
total uncertainty is reported from the finite diagnostic.

## Reproduction

Use the same inspected installation as the moving-response verifier, with
SITE set to its absolute site-packages directory. The code pins the previous
script and result, then uses its checked operator definitions. No external
archive, network or full history solve is required.

~~~text
python -I -S artifacts/operation_muon_current_torque_20261214/verify_torque.py --site-packages SITE --output REPLAY.json
~~~
