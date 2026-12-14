# Operation Muon | Moving spin and inclusive recoil

14 December 2026

**Inclusive decay can be removed from one part of the orbital calculation.**
For a momentum-resolved parent in the local conserving decay sector, the
three daughters together carry the parent's four-momentum times its decay
rate. This holds for each open spin matrix element. It eliminates the
turning of the orbit from this loss term, including its first variation.

**The remaining spin calculation is sensitive to a correlation between
spin and mechanical momentum.** The effect reverses the sign of the
predicted spin change in both saved trials when the second transport term
is included. We give weights and a matrix that recover the transverse
spin signal on the full 84-component trial. The physical expectation
of this matrix and a common laboratory orbit are still open.

[Results](RESULT.json) · [Reproduce](verify_inclusive.py) · [Sources](SOURCE_LEDGER.json) · [Replay receipt](REPLAY_RECEIPT.json)

## Moving weak-field measurement

Use a negative lepton, motion along 3, magnetic field along 1, zero
electric field and a common observation interval. In the uniform-field
limit and for an isolated relativistic branch with the expected electric
current, the orbital rate in ordinary frequency has slope

\[
 \gamma\,\partial_B f_c=e/(2\pi m)=135380902.159829\ {\rm Hz/T},\qquad
 a_\mu=\frac{\partial_B(f_s-f_c)}{\gamma\,\partial_B f_c},\qquad
 g_\mu=2(1+a_\mu).
\]

The SI conversion uses the [independent optical and recoil inputs](../operation_muon_weak_field_20261214/SOURCE_LEDGER.json).
It is a separate calibration. No measured anomaly, magnetic subtotal,
choice of laboratory speed or formation history enters. The frequency
formula assumes the ideal transverse transport of the
[moving readout](../operation_muon_moving_response_20261214/README.md).
The ratio cancels a common field conversion only if both measurements
see the same field.

We checked the minimal C2 Dirac term in a moving frame. Use mass units,
\(p>0,\ E=\sqrt{1+p^2},\ t=p/(E+1)\) and
\(U=(I,t\sigma_3)^T/\sqrt{1+t^2}\) in stacked block notation.
The two contributions per unit reduced field are

\[
 X=U^\dagger\alpha_2(I-UU^\dagger)\alpha_3 U/(2E),\quad
 -i(X-X^\dagger)/2=\sigma_1/(2E^2),\quad
 -iU^\dagger\dot U=(E-1)\sigma_1/(2E^2).
\]

The first follows from the two ordered minimal insertions and
\([\pi_2,\pi_3]=-ieB\). The second follows from \(\dot p_2/(eB)=-p/E\).
The minimal spin rotation and orbit agree at every speed. A unit
transverse Pauli variation projects as
\(U^\dagger\beta\Sigma_1 U=\sigma_1\). These are normalization checks.
They supply no value for the interacting transverse coefficient.

## Decay while the envelope moves

Keep the unaveraged daughter tensor \(C_{abcd}\) from the BHSM
charged-current action. Index \(b\) belongs to the muon. In invariant
mass units the verifier integrates separate tagged electron, muon neutrino
and electron antineutrino distributions. It retains all \(16\times16\)
daughter matrix entries with row \(egh\) and column \(acd\), before
contracting either of the four parent components on either side.

Let \(D\) be the parent rate matrix and \(M_i^\mu\) the same rate
weighted by the momentum of daughter \(i\). Pointwise conservation in
the common phase-space integral implies

\[
 \sum_i M_i^\mu=P^\mu D,\qquad
 \sum_i \delta M_i^\mu=(\delta P^\mu)D+P^\mu\delta D .
\]

The proof includes arbitrary independently varied left and right
coefficients. The numerical check uses the local momentum-independent
tensor with massless neutrinos. The three integrals are evaluated
independently. The charged integration variable is \(E_e/m_e=\cosh u\).
The two neutral integrations use \(1-2E_\nu=\exp(-2u)\), with energies
in parent mass units. Both ranges end at \(\log(m_\mu/m_e)\).
This is an integration chart on three-body phase space. The moving
test boosts the Weyl densities, four-vectors and rate per lab time,
and differentiates the boost and a transverse rotation. No stationary
muon state is prepared.

An initial order-18 check missed the momentum identity by \(1.36\,10^{-8}\)
in relative norm. Orders 26 and 36 with independent 18- and 32-direction
rules agree within \(2.4\,10^{-15}\). The moving matrix and tangent
checks give discrepancies below \(8.0\,10^{-15}\). These figures
describe floating-point checks. In a separate V-A normalization control
the daughter momentum along a fully polarized parent spin is

| Daughter | Spin-directed momentum divided by mass, per decay |
|---|---:|
| Electron | -0.0500035017 |
| Muon neutrino | -0.0499918238 |
| Electron antineutrino | +0.0999953254 |

This control uses the archived mass ratio only for comparison.
The symbolic cancellation is independent of those fractions, the decay
width and the choice of local tensor.

For an ensemble with one momentum \(P\), survival \(n\) and conditional
rate \(d\), the loss equations give
\((nP)'_{\rm loss}=-ndP,\ n'_{\rm loss}=-nd\).
Division by \(n\) removes the loss from the direction of \(P\).
For a resolved spread the residual in the mean momentum is
\(-{\rm Cov}(P,d)\). Momentum exchanged with other fields or escaping
through uncounted channels needs its own balance. This reduction does
not erase [the independent field work](../operation_muon_total_momentum_20261214/README.md).

On an isolated two-spin branch with common unperturbed survival times
unitary transport, pull the variation back by that transport. It has
the form \(-iH_1-G_1/2\) with both matrices Hermitian. Its anti-Hermitian
part recovers \(H_1\). In normalized antipodal input states the loss
contribution to the Bloch derivative is
\(-g+(g\cdot s)s\) for \(G_1=g_0 I+g\cdot\sigma\).
It cancels in the half-difference. The verifier tests all four Hermitian
basis directions. Unpolarized survival, coherent feedback, spin-selective
zero-field evolution and integrated detector weighting are distinct.
A spin-summed lifetime cannot specify the last three.

## A common moving spin pair on the saved fields

A tempting simplification is a spin-independent velocity at every point
in a homogeneous material frame. We tested this specific ansatz over all
directions of motion. It fails even allowing a varying angular profile.
Only the six-component time-local Dirac action and its smooth spinor
equation enter this test. A general envelope can have internal currents.

On a nonzero patch let the stacked two-column spin matrices be
\((L_1,L_2,R_c)\), normalized by the local density. Suppose
\(U^\dagger\alpha_i U=v_i I\) with spatially uniform \(|v|<1\)
for a time interval. Apply inverse Weyl boosts to this algebraic current.
Its spatial components then vanish and the density becomes scalar.
The [two-left-block rank identity](../operation_muon_interacting_pair_20261214/README.md)
gives, on transforming back,

\[
 L_j=l_j D R_c,\qquad l^\dagger l=1,\quad
 D=\gamma(I-v\cdot\sigma),\qquad R_c\ \text{invertible}.
\]

Contract the left field equation with \(m^\dagger l=0\) in weak space
and multiply on the right by \(R_c^{-1}D^{-1}\). Time derivatives of
\(R_c,D\) drop out. The derivative of \(l\) in time is spin scalar.
The scalar Yukawa column multiplies \(D^{-1}\), with spin vector parallel
to \(v\). Thus on two orthogonal transverse directions 1 and 2 the weak
line must be parallel, \(m^\dagger(E_j+\Omega_j)l=0\).

Write the traceless connection as \(\Omega_j=i g_j\cdot\sigma\).
Since \([E_1,E_2]=-2E_3\), their bracket forces parallel transport of
the line in direction 3 with effective vector \(d=g_1\times g_2\).
The next two brackets require the line to be an eigenline of both
\(f_1=g_1-g_2\times d\) and \(f_2=g_2-d\times g_1\) in Pauli notation.
For transverse singular values \(s_1,s_2\) of the two-row matrix,

\[
 |f_1\times f_2|=s_1s_2|(1-s_1^2)(1-s_2^2)|
 \ge s_{\min}^2(1-s_{\max}^2)^2 .
\]

The full three-row connection has \(0<s_{\min}<s_{\max}<1\) on
each sample. The bound exceeds 0.14197. There is no common eigenline.
This only rules out the stated uniform *local* velocity ansatz.

We also reduced the actual 84 rows into angular sectors of sizes
6, 24 and 54. We recovered the angular generators from the Hamiltonian,
constructed their lowering ladders and verified the Hamiltonian, spin
and velocity as spectator identities tensor reduced matrices. The 36
distinct energies on each slice are separated by at least \(1.60\,10^{-5}\)
in trial units. Within each repeated level integrated spin is scalar.
Raw diagonalization of the full nearly split levels leaves small numerical
spreads, recorded separately. The representation check avoids dividing
by those small spacings. The drive changes angular parity. A coherent
mixed state across the parity sectors can have a linear response.

## The spin signal left after matching motion

The fixed-geometry drive is per local \(eB\), with the spin axis 2
read at the end. All rows below describe the change in spin expectation
per proper trial interval. Define the propagated spin
\(S_{2,h}(t)=U_t U_h^\dagger S_2 U_h U_t^\dagger\).
Then the response operator in entrance coordinates is

\[
 Y=\tau^{-1}\int U_t^\dagger i[V_1(t),S_{2,h}(t)]U_t\,dt.
\]

A first calculation compares 89 motion rows including six times of
position, aligned charge moments and velocity, canonical and central
transverse impulses, kinetic contacts, and number and charge velocity
responses. The zero entrance contact along the field was removed.
A stronger test also uses 384 current rows, four harmonics times four
generators times four spacetime components at all six samples.

| Matched trial data | Opposite test values of the spin response |
|---|---:|
| 89 motion rows | ±0.08537077 |
| Motion and integrated direct spin torque | ±0.000005242 |
| Motion and all 384 current rows | ±\(3.05016\,10^{-10}\) |

For each test project the mixed spin row off all measured rows in real
coordinates. If the remaining odd-by-even block is \(X=A s B^\dagger\),
normalize \(2\sum s=1\). The two matrices
\((A,\pm B)^T s (A,\pm B)^*\) in stacked notation are positive, trace
one and agree on every parity-even observable. Their off-diagonal
difference is \(2X\). The code checks the traces, eigenvalues and
readouts explicitly. The normalized 473-row mismatch on the last
half-difference is below \(10^{-17}\). These are numerical sensitivity
tests. They do not prove exact rank or identify a physical density.
Convex mixing with the same common moving input preserves the measured
agreements and scales the signal difference by the mixed fraction.

### A sufficient additional correlation

Expand \(S_{2,h}\) in ordered commutators with the full retained
Hamiltonian. The zeroth term gives \((NR/2)q_2\alpha_1 C\).
For \(V_1=\sum_i\alpha_i B_i\) and \(P_j=\int_t^h N\pi_j\,ds\)
using covariant mechanical momentum, the first correction inside the
propagation is

\[
 \sum_{jk}\epsilon_{2jk}\left(
 i[B_k,P_j]-\sum_{ir}\epsilon_{ikr}\Sigma_r\{B_i,P_j\}\right).
\]

The first term is resolved using the density currents. The second
measures a spin and momentum correlation. Add the ordered second
commutator to that correlation. The verifier supplies this single
combined matrix as **trial.mixed.correlation_block** in RESULT.json.
Rows are the 24 odd coordinates. Columns are the 6 constant followed by
the 54 second-harmonic coordinates. Entries are real and imaginary pairs.
For entrance density block \(X=\rho_{\rm odd,even}\), use

\[
 \langle Y\rangle=\sum_{t,a,c,\mu} w_{tac\mu}
 \langle F_a T_c (I,\alpha)_\mu\rangle_t
 +2\operatorname{Re}{\rm Tr}(D^\dagger X)+\epsilon .
\]

Here \(D\) is the combined matrix, and **trial.mixed.local_current_weights**
gives \(w\) in the stored sample order, quaternion coordinate order
\(w,q_1,q_2,q_3\), three weak generators then hypercharge, time then
space. On the stored propagators the residual operator norm is
\(3.45\,10^{-15}\) or less. The separate analytic expansion remainder
on the degree-five Hamiltonian interpolant uses
\(x=2\Delta t\sup\|H\|\) and
\(2\sum|w_t|\|V_t\|\|S_2\| e^x x^3/6\), yielding \(5.15\,10^{-14}\)
or less at the numerical coefficient bound. These checks exclude
continuum, field matching and physical state errors.

| Real coefficient per coherence on earlier crossing | Mode 9 | Mode 11 |
|---|---:|---:|
| Direct | -2.309e-13 | +1.859e-16 |
| Spin and momentum anticommutator | +7.514e-12 | -7.516e-12 |
| Density commutator | +7.515e-12 | -7.515e-12 |
| Second transport correction | -3.006e-11 | +3.006e-11 |
| Complete retained spin variation | -1.526e-11 | +1.503e-11 |

The correction reverses the sign of the sum through first order.
The two moving patterns have opposite directions. Their difference
cannot be used as a physical spin splitting.

## Scope and next application

The extra correlation requires the same moving spin-resolved expectation
as the current measurements. The pinned files provide the operator,
two provisional coherences and a constant-harmonic spin difference.
The last has no odd-even block. Neither the required physical contraction
nor its error follows from this record. A physical calculation still
has to supply the charged dispersive branch and total field derivative
on it, or equivalently the normalized soft transverse vertex with its
matched subtraction. Test the momentum spread and any momentum that
leaves the inclusive channels before using the plane-wave simplification.
The temporal-only stage \(2^{-9}\), the \(2\,10^{-10}\) physical
criterion and the frozen reference subtotal are unchanged. No measured
target or new physical state is used.

Run from the repository root with SITE set to the inspected interpreter
package directory.

~~~text
python -I -S artifacts/operation_muon_inclusive_motion_20261214/verify_inclusive.py --site-packages SITE --output REPLAY.json
~~~
