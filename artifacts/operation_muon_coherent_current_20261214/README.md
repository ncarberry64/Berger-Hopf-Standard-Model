# Operation Muon | A moving coherent state and its orbital signal

14 December 2026

**Matching a velocity at zero field did not fix the magnetic response.**
In two moving families of the retained BHSM Hamiltonian, the current
inside the envelope nearly cancels the contribution of its moving density
center. The direction of internal kinetic momentum turns the opposite way
from the center at the tested crossings. This rules out interchanging
these orbital signals in this calculation.

[Response coefficients](RESULT.json) · [Verifier](verify_coherent.py) · [Source ledger](SOURCE_LEDGER.json) · [Replay receipt](REPLAY_RECEIPT.json)

## What was actually applied

We applied the [current projection](../operation_muon_current_torque_20261214/README.md)
to a continuous family of normalized pure states. Two independent orders
of time integration checked the result against the pinned BHSM propagators.
The first spatial harmonic of the original magnetic perturbation has unit
reduced curl at the detector. We varied it along axis 1, transverse to
motion along axis 3, and checked the archived axis 3 projection as well.

The supplied file named **native_spin_odd_current** gives a difference
of two six-component spin densities. Its electromagnetic spatial current
is recovered within \(3\,10^{-28}\). The difference is odd under spin
exchange. Its first spatial moments vanish exactly. The following test
retains the interference that the six-component input alone leaves open.

For one saved spin column \(a\) and one orthogonal first harmonic \(b\)
at the upper endpoint, use

\[
 \psi_h=\sqrt{1-p}\,a+e^{i\phi}\sqrt p\,b,\qquad 0<p<1.
\]

Here \(p\) is a probability and \(\phi\) is a relative phase. The
positive-current Gram is the identity on the canonical spinor
\(\chi=R^{3/2}\psi\) with Haar measure. The zero-field preimage
\(U_h^\dagger\psi_h\) is held fixed under the magnetic variation.
The calculation covers both quadratures. It does not choose a packet,
occupation, physical branch or relative phase for the muon.

The coefficients run over six archived field samples and the trial wall
time interval \(1.10842718616\,10^{-5}\). A common finite survival
factor cancels after conditioning on survival, including from phase
derivatives. The supplied Hamiltonian has reversible propagation.
Spin-selective loss, return and the magnetic derivative of that channel
remain unevaluated. This test does not substitute a width for precession.

## Motion from the action

The first spatial harmonic contains twelve two-dimensional eigenspaces
of the proper Hamiltonian at the upper endpoint. The opposite quaternion
translations commute with the unperturbed Hamiltonian at every sample.
In the first harmonic let \(E_i\) act in the archived right frame and
\(P\) reflect the three imaginary quaternion components. Then
\(K_i=iP E_i P\) is Hermitian and \(K_i^2=I\). Resolving \(K_3=\pm1\)
in each eigenspace determines the two traveling directions without
splitting a degenerate pair by hand.

For a single interference pattern its local translation parameter is
\(R(E_b-E_a)/K_3\). We record every energy and gap, and evaluate all
16 signed combinations with absolute parameter below one. This is a
screen for subluminal pattern motion on the compact sphere. There is
no identification of that parameter with a laboratory boost. A general
wave packet may span several eigenspaces.

The closest two speed magnitudes at the upper endpoint are 0.999999917
and 0.999999960. Their difference integrated using instantaneous
eigenvalues would give \(4.91\,10^{-13}\) radians for matching signs.
This tracking estimate cannot exclude finite-time coherence. The actual
response uses the time-dependent propagators. At the detector the two
large-overlap patterns from these eigenspaces travel in opposite axial
directions. We analyze each separately. They are not treated as a
common moving spin doublet.

## Three ways of following the motion

Let \(F=(w,q_1,q_2,q_3)\) be the spatial embedding coordinates and
\(X=\langle F\rangle\). In the proper right frame the matrices \(D_i\)
satisfy \([E_i,F_a]=\sum_b (D_i)_{ba} F_b\). Define

\[
 V_i^{\rm center} = R X^T D_i\dot X/(X^T X),\qquad
 \dot F=i[H/N,F].
\]

Here \(H\) is the coordinate-time Hamiltonian. The verifier recovers all
four multiplication operators from the magnetic insertions and angular
derivatives on **84 rows**, including the second harmonic. A first
insertion on an input with harmonics zero and one reaches harmonic two.
Dropping it leaves a spurious velocity commutator of norm 0.925 before
clock conversion. The full calculation brings both endpoint contacts
together below \(2.5\,10^{-16}\).

The internal kinetic momentum is \(-i(E_i+\Omega_i)/R\), including
the explicit potential derivative at both ends. We also test \(K_i\),
the conserved canonical angular generator in the homogeneous zero-field
gauge. Its magnetic change follows from the integrated torque
\(i[V_1,K_i]\). This is a check of a symmetry of the trial. An actual
laboratory momentum requires a matched translation generator.

For each signal we take the change of the phase of \(y+i z\) about
positive axis 1 and divide by elapsed time. Derivatives are per \(eB\)
in trial units. The normalized current direction is insensitive to a
positive scalar charge-density denominator. The stored conversion from
\(eB\) to \(B\) is the independent recoil charge in action units.

## Where the current goes

The action gives the continuity identity
\(\dot F_a=R^{-1}\sum_{ib}\alpha_i(D_i)_{ba}F_b\).
Consequently the number current in the coframe satisfies

\[
 \langle\alpha_i\rangle =
 R X^T D_i\dot X+
 R\langle(F-X)^T D_i(\dot F-\dot X)\rangle.
\]

The first term is the center velocity **times** \(X^TX\). The
second is the internal position–velocity correlation. Omitting either
the correlation or this weighting changes the answer. We evaluated the
second term independently with centered operators and differentiated
spinors. The resulting coefficient discrepancy was \(1.87\,10^{-16}\)
or less.

At the forward crossing, write \(c=2\sqrt{p(1-p)}\) for the coherence
amplitude here only. The transverse y response of the first term divided
by \(c\) varies linearly from +0.08515131290 to +0.11353508315. The
second varies from −0.08515131293 to −0.11353508318. Their sum is about
\(-3.05\,10^{-11}\). These are numerical coefficients of the finite
trial. Their small difference does not measure a magnetic anomaly.

### An explicit test of zero-field velocity matching

At a crossing where the density center points at the detector, the
zero-field axial velocity of the normalized center is independent of
\(p\). The integrated number current depends linearly on \(p\).
The charge-normalized current instead has a linear numerator and a linear
denominator. We separately solved each proposed equality of velocities
for \(p\) and calculated the field derivative at that value.
Each equality is an extra test hypothesis. Neither is imposed on BHSM.

| Pattern and zero-field equality tested | Inferred test weight | Spin phase rate derivative | Center | Internal kinetic | Canonical angular |
|---|---:|---:|---:|---:|---:|
| Forward, number current | 0.85355 | \(2.16\,10^{-11}\) | −1.23745 | +0.28220 | +0.14109 |
| Forward, charged current | 0.78306 | \(2.52\,10^{-11}\) | −1.04209 | +0.35858 | +0.17928 |
| Backward, number current | 0.61092 | \(2.93\,10^{-11}\) | −0.84089 | +0.54357 | +0.27182 |
| Backward, charged current | 0.61092 | \(2.93\,10^{-11}\) | −0.84089 | +0.54357 | +0.27182 |

The axial zero-field residual is below \(1.2\,10^{-16}\). The inferred
weights are ill-conditioned, with sensitivities of roughly eight to
27 million per unit velocity. All four proposed identifications fail
under field variation. In the forward number-current test the spin
derivative relative to the center is +1.23745. Relative to the kinetic
momentum it is −0.28220. Both results refer to the same normalized trial.

The opposite signs persist beyond those weights. The center phase rate
at a detector crossing is a negative linear polynomial in \(p\) divided
by \(c\). The sign of the kinetic rate follows from the imaginary part
of \((k l-b(h-l)/\tau)\overline{h l}\), with \(h,l\) the transverse
endpoint momenta, \(k\) the momentum kick and \(b\) the entry contact,
each variation stripped of \(c\). Expanding this cubic in
\(t^j(1-t)^{3-j}\) on the tested interval gives four positive
coefficients. The backward test covers \(0<p<1\). The forward test
covers \(0.000135041\le p<1\), away from the near-zero kinetic
direction. The file retains both roots and all coefficients. These are
floating-point sign checks for these crossings. They exclude no other
physical solution.

## Remaining physical application

The next required correspondence is the response of the **total
translational momentum** of the surviving envelope to the calibrated
applied field. In a common observer frame this means including the field
and interaction contributions to the momentum charge, and any outgoing
momentum flux, alongside the matter contribution. This can be tested with
the transverse momentum balance over the observation interval. The
compact matter generator, internal circulation and normalized center
supply distinct terms. The signs above preclude replacing one with
another on the evidence here.

The incident field transfer, state-dependent decay and physical
translation and spin normalization have not been supplied by this
calculation. The physical \(a_\mu\), \(g_\mu\) and total uncertainty
remain open. The \(2\,10^{-10}\) guard and temporal-only \(t=2^{-9}\)
checkpoint retain their prior scope.

## Reproduction

Use SITE under the inspected interpreter with NumPy installed. The
verifier checks the preceding two scripts, their results and the pinned
source records. Two independent collocation orders, 6 and 9, agree with
the propagated center and spin variations within \(1.2\,10^{-15}\)
on the same coefficient interpolant. Quadrature and equal-weight checks
are algebra tests only. No magnetic moment enters the state or response.

~~~text
python -I -S artifacts/operation_muon_coherent_current_20261214/verify_coherent.py --site-packages SITE --output REPLAY.json
~~~
