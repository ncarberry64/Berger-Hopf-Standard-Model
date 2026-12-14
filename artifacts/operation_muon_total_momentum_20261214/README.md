# Operation Muon | Momentum exchanged with the magnetic field

14 December 2026

**One part of the apparent orbital signal is internal exchange.** On the
two moving [coherent trials](../operation_muon_coherent_current_20261214/README.md)
the transverse hypercharge torque has magnitude about 0.05676754 per
unit coherence and unit local \(eB\). The adjoining field carries exactly
the opposite term when the matter and field obey the same wall equation.
We resolved the radial projection of the remaining field work. Its
incoming rate coefficient is nonzero. A magnetic anomaly and its total
uncertainty still require the physical spin and momentum responses.

[Results](RESULT.json) · [Calculation](verify_momentum.py) · [Sources](SOURCE_LEDGER.json) · [Replay](REPLAY_RECEIPT.json)

## Moving matter on the saved interval

Keep the six incoming-hi samples, the time-dependent Hamiltonian including
Higgs, Yukawa, gauge and frame terms, and the previous fixed-geometry
variation. The drive along 1 is transverse to motion along 3. Its local
curl fixes the probe per unit \(eB\). There is no incident field calibration
in tesla here. For trial weight \(p\), the entrance columns are
\(\sqrt{1-p}\,u+\sqrt p\,e^{i\theta}v\), where the unperturbed exit
of \(v\) is the aligned traveling harmonic. A saved complex row \(d\)
contributes \(2\sqrt{p(1-p)}\operatorname{Re}(e^{i\theta}d)\).
Below we give the real rows at the detector crossing, per unit coherence.
The impulse derivatives use the trial proper interval \(1.10842719\,10^{-5}\).

| Matter response along 2 | Mode 9 | Mode 11 |
|---|---:|---:|
| Canonical Killing impulse / interval | -0.170302609 | +0.170302623 |
| Explicit connection endpoint difference / interval | +0.113534924 | -0.113534932 |
| Propagation of background connection | +2.42e-9 | +2.03e-15 |
| Connection-improved matter sum | -0.0567676822 | +0.0567676915 |
| Central transverse part of canonical impulse / interval | -0.0567675378 | +0.0567675416 |

The final row is a component. It must never be added to the sum.
In the independent number-velocity tests inherited from the previous
checkpoint, the improved matter phases turn at +0.04703023 and +0.09060375
per local field and interval, respectively. The corresponding density
centers turn at -1.23745 and -0.84089. Neither velocity test chooses
a population. The branches travel in opposite directions and do not
supply a matched physical spin doublet.

Write \(K_i=-i{\cal L}_{\xi_i}\) for the opposite quaternion generator,
commuting with the unperturbed Hamiltonian. The matter connection term is
\(B_i=-i\iota_{\xi_i}\Omega\), with explicit field derivative \(P_i\).
For \(J=\int U^\dagger V U\,dt/\tau\), \(V=\partial_{eB}H\), the
response of \(K+B\) is

\[
 i[J,U_h^\dagger(K+B_h)U_h]+(U_h^\dagger P_h U_h-P_l)/\tau.
\]

The endpoint phases use \({\rm Im}[(k-b(H-L)/(\tau L))/H]\), where
\(L,H\) are the two zero-field complex components \(P_2+iP_3\) of
the chosen momentum, \(k\) is its differentiated impulse per interval
and \(b\) is its entrance derivative. A common positive survival factor
at either endpoint leaves its phase unchanged, even for a field-dependent
factor. Spin-dependent loss and momentum in released channels require
separate responses.

## Which part Gauss fixes

Use \(T_c=-iG_c\), \(C=Q^cT_c\), signed charge \(-eC\) and
\([p]=p^- -p^+\) in one increasing material coordinate. The temporal
sheet equation is

\[
 -[\Pi^\rho]+j_H^t-\psi^\dagger T\psi+J_{\rm other}^t=0 .
\]

The aligned generator annihilates the Higgs value at each sample. Thus
the aligned electric jump and other currents together must supply the
first harmonic of \(\psi^\dagger C\psi\). The moment against quaternion
coordinate \(w\) is +0.353553381 and +0.353553390 per coherence.
Its required first-harmonic norm is at least 0.70710676 with unit Haar
measure. The homogeneous background alone cannot supply this moment.
The Higgs spatial current and induced variations remain in the equations.

In the invariant frame the bosonic canonical generator contains
\(-\int(\Pi{\cal L}_\xi A+p_H{\cal L}_\xi H)\). Its first variation
about homogeneous fields vanishes by angular integration by parts on a
closed sphere. A charge-carrying solution can already have a nonuniform
field at zero probe. Its cross term with the probe must be retained.
Replacing the canonical Lie variation by its covariant version shifts
the total generator by the surface flux of
\(\Pi^n\iota_\xi A\) minus the integral of the Gauss constraint
paired with \(\iota_\xi A\). This follows from
\({\cal L}_\xi A=\iota_\xi F+D(\iota_\xi A)\) with the matter shift
\(+B\). Use one convention throughout and retain exposed surface terms.

For \(f=(w,q_1,q_2,q_3)\), the angular Lie derivative of the drive
with \(Q\) factored out has the exact decomposition

\[
 t=\tfrac12 R^2(0,-q_1,w)=d\phi+t_\perp,\quad
 \phi=R^2q_3/3,\quad t_\perp=R^2(-2q_2,-q_1,w)/6 .
\]

The projected cubic contact \(\iota_{\xi_2}\delta A\) gives \(\phi Q\)
between harmonics 0 and 1. The verifier keeps harmonic 2 in the intermediate
products and checks against fourth moments. Using the commutator of \(H\)
with \(\phi C\), the canonical torque plus the explicit endpoint term
becomes the propagated integral per interval of

\[
 -\frac{N}{R}\alpha\cdot t_\perp C
 +\partial_t(\phi C)+i\phi[H,C].
\]

This retains charge rotation and explicit time dependence. The six-point
interpolant gives a discrepancy of \(4.62\,10^{-12}\) or less on the
reached block. The decomposition isolates an ordinary divergence-free
central mode. The noncentral part still has covariant coupling.

## What cancels with the field

The curl in the saved coframe is \(2+\epsilon d\).
It gives \(3t_\perp\), with \(\|t_\perp\|^2=R^4/24\).
Consequently the central Maxwell potential uses **9** in place of the
[constant angular sector's 4](../operation_muon_central_return_20261213/README.md).
In its unit angular mode let \(b\) denote the field before the probe and
\(a\) the Lie derivative of the magnetic variation. The prescribed
local trace has \(a_L=Q_YR^2/\sqrt{24}\). For either leg \(z\), write

\[
 M=ce,\quad T=ces,\quad A=c(r-es^2),\quad V=9cd,\qquad
 \pi_z=M\dot z-Tz',\quad p_z=T\dot z+Az',\quad
 \dot\pi_z-p_z'+Vz=j_z .
\]

Here \(c=0.0003208119454588855\). The upper-face variation is \(-p_z\).
Angular integration by parts in the canonical generator gives

\[
 W=\int (b\pi_a-a\pi_b)\,d\rho,\qquad
 \dot W=[b p_a-a p_b]_{\rm lower}^{\rm upper}
            +\int (b j_a-a j_b)\,d\rho .
\]

The verifier checks the kinetic identity on independent derivative
components, including both occurrences of the shift \(T\).
On a moving integration cut include its oriented speed times the density
of \(W\). The physical wall here is fixed in material coordinates.
At a joined wall the two intervals contribute \(b_L[p_a]-a_L[p_b]\).
The action gives \([p_b]=J_{\psi,b}+J_{H,b}+J_{{\rm other},b}\) with

\[
 J_{\psi,b}=-\frac{N}{R}\psi^\dagger(\alpha\cdot t_\perp/\|t_\perp\|) T_Y\psi.
\]

Independent assembly of \(-a_LJ_{\psi,b}\) cancels the central
transverse **canonical** matter torque \(+a_LJ_{\psi,b}\) at all six
samples. This is an internal balance conditional on a common dynamical
field and sheet. It does not permit subtraction from a prescribed
external torque in a matter-only calculation. Terms with \(b_L[p_a]\),
the induced sheet currents, remote work and other channels survive.

## Projecting the remaining work

At each time take the regular column on the outer interval \(h<\rho<L\)
of the interior, from the last zero of \(A\) to the wall. Solve
\(-(Ay')'+Vy=0,\ y(L)=1,\ (Ay')(h)=0\) and set \(P=Ay'(L)\).
For a regular time-dependent leg let \(f_z=\dot\pi_z-j_z\) and
\(l_z=T\dot z\). Integration by parts at fixed time gives

\[
 F_z=p_z(L)-Pz(L)=y(h)l_z(h)+\int(y f_z+y'l_z)
 =l_z(h)+\int[y f_z+y'(l_z-l_z(h))].
\]

The second form removes a singular weight on constant rate data. It
requires the incoming trace and integrable weighted remainder. In
\(b_Lp_a-a_Lp_b=b_LF_a-a_LF_b\) the common coefficient \(P\)
cancels. The dynamic forcing remains. This is a projection of the
time-dependent equation, with no static continuation through a zero.

At the upper sample \(h=1.190275991064\), \(P=3.93784694973\) and
\(y(h)=0.56951125134\). The coefficient of \(l_b(h)\) after the
subtraction is \(-0.34588124768\). Cauchy-Schwarz gives

\[
 |a_L(F_b-l_b(h))|\ \le\ |a_L|\sqrt{P}
 \left(\int\frac{|f_b|^2}{V}+\frac{|l_b-l_b(h)|^2}{A}\right)^{1/2}.
\]

The computed multiplier is 0.686367061. This estimates sensitivity to
a norm whose physical value remains unknown. The corresponding separate
multipliers are 0.604589340 and 0.324917640. Legendre dimensions 12, 24
and 36 with 48, 96 and 144 nodes check convergence against an independent
flux variational problem. Independent polynomial value and conormal
columns test the subtracted identity. Quadrature and roundoff are
numerical checks only.

## Next physical test

Obtain the outgoing and incident projection of \(b_LF_a-a_LF_b\) on
the same moving solution, including both faces, the applied-source
current and the induced Higgs, native and relative response once. Retain
the flux into released channels and the spin response on that solution.
In a retained subsystem an outward momentum flux \(\Phi\) contributes
\(-{\rm Im}(\Phi/P_{\rm ret})\) to the phase rate in the 2,3 plane.
A decay width alone does not give its field derivative. A physical
orbital measurement also needs the map from the compact Killing signal
to the momentum seen by the field observer. The original temporal-only
stage \(2^{-9}\) and physical guard \(2\,10^{-10}\) are unchanged.

## Reproduction

From the repository root with the earlier isolated environment, run

~~~text
python -I -S artifacts/operation_muon_total_momentum_20261214/verify_momentum.py --site-packages SITE --output REPLAY.json
~~~

Use the interpreter's inspected package directory for SITE. Compare with
RESULT.json in the recorded environment. The local source ledger gives
context hashes. Replay uses the pinned in-repository evidence.
