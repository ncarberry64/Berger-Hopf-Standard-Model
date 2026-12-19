# Separating a magnetic field change from a clock change

Suppose the gap between two states of a localized bound system changes in
a weak magnetic field. A different gap seen at another height could mean
a different clock rate or a different local field. Under the conditions
below, **field reversal at both stations separates the two ratios**. The
same test checks the sign and magnitude of work that must enter the inertia
of a complete assembly.

## Count energy once

Use the [matched rest energy](../theory/ae3_family_mass_ontology_recovery_audit.md)
of two stationary states with fixed labels. Subtract the same matched
parent at each field and form their signed gap $G=E_1-E_0$. Keep the
local clock, constraints, source ensemble and state preparation matched.
Include the relevant field, source and support energy once. Common terms
cancel between states even if they depend on the field. State-dependent
source work survives. A fixed-current potential requires its boundary
work conversion before it can be used as the complete local energy.

Use a quasistatic reversible branch and the **difference** of generalized
moments $m(B)=-dG/dB$ conjugate to the locally calibrated field. To make a
finite test, suppose this difference is independently known to be affine
over the interval, $m(B)=m_0+\chi B$. Then

$$
G(B)-G(0)=-\int_0^B m(x)\,dx=-m_0 B-\tfrac12\chi B^2 .
$$

Multiplication by the final moment doubles the induced part. A constant
moment alone gives no quadratic shift. Reordering the states to keep the
gap positive at a crossing can destroy this test. The
[Pauli readout](../theory/muon_minimum_pauli_readout_20260930.md) does
not supply either composite coefficient.

In units $c=1$, the signed difference of rest masses equals $G$.
For a stationary localized conserved total with vanishing outer stress
moment, the [boost identity](systems_matter.md) gives
$\Delta(\partial P_i/\partial v_j)=G\delta_{ij}$. Apply both reversals
below to every tensor entry. A field-dependent uncompensated shear fails
the check even if the mass and the trace agree. This deduction requires
the complete localized assembly. A subsystem held by external supports
can exchange momentum with them.

## Two stations and one independent check

Assume a static metric, negligible variation across the assembly,
identical local gap physics and a common calibrated time coordinate with
$d\tau=N\,dt$. A local phase rate $G/\hbar$ then gives a readout in
energy units $C=N G$ at that clock. Assume the lapse stays fixed through
each reversal. Recoil, tidal changes, heating, changing clock gain and
unmatched work require separate corrections.

For local field magnitude $b>0$ take three readings in order $-b,0,b$.
A constant station offset cancels in

$$
O=\frac{C(b)-C(-b)}2=-N m_0 b,\qquad
D=\frac{C(b)+C(-b)}2-C(0)=-N\chi b^2/2 .
$$

Let $L=N_2/N_1$ and $s=b_2/b_1$. When both shifts are nonzero,
$r_o=O_2/O_1=Ls$ and $r_d=D_2/D_1=Ls^2$. Thus

$$
s=r_d/r_o,\qquad L=r_o^2/r_d .
$$

Both ratios must be positive. One parity alone leaves infinitely many
solutions. Near a zero shift the inverse is sensitive to noise. Unknown
relative gain is indistinguishable from $L$. A constant field mismatch
is visible even when the instrument settings agree.

Reserve a second field magnitude. Doubling each local field must double
$O$, quadruple $D$ and preserve both inter-station ratios. A cubic term
can pass the first inversion and fail this check. Passing finitely many
checks cannot establish affinity on the entire interval.

## Replay and limits

The [audit](../src/bhsm/systems/magnetic_binding.py) preserves the open
magnetic and metric claims in the [saved response](../artifacts/systems/shared_response.json).
Its exact synthetic example uses $G=7-B-B^2$ and $b_1=1/8$. The local
shifts are $-1/8,-1/64$. All boost residuals vanish and the inverse
recovers $L=99/100$, $s=3/2$. The endpoint-product error in the even
shift is $1/64$. Both doubled-field residuals vanish. The clock
comparison uses an assumed lapse and gives no active gravitational field
or BHSM binding prediction. Physical application requires matched bound
states, source work, conserved stress and calibrated local clocks and fields.

Run `python -B -m pytest -q -p no:cacheprovider tests/test_systems_magnetic_binding.py`.
