# Operation Muon · What the Higgs pole fixes in the heavy-quark response

**December 14, 2026.** The t,c,b scalar exchange in the two-loop muon Pauli
vertex can be estimated with independent Higgs measurements under a
point-coupling assumption. A separate calculation addresses the dependence
on virtual exchange. This leaves the calibrated subtotal, other channels
and the physical guard unchanged.

## Conditional estimate at zero photon momentum

The calculation keeps the fixed BHSM muon vertex, uses independent running
quark inputs and varies the quark vertices. No measured muon magnetic
moment enters. At the Higgs scale the point-coupling projection is

    Δa = −1.44388584e−11 κ_t − 1.70470953e−14 κ_c − 4.55838156e−14 κ_b.

Here g_i = κ_i m_i / v_F is a comparison prescription, with v_F = 246 GeV
in the running-mass convention. The retained external g_mu is fixed
independently. Real CP-even, momentum-independent vertices and a single
scalar pole are assumed. The two ATLAS interpretations give the following
sensitivity ranges when each input varies over its quoted range.

| Free charm fit | Range for Δa, in units of 10⁻¹¹ | Sign test |
|---|---:|---|
| Resolved gauge loops | [−1.489, −1.226] | negative |
| Independent effective gauge loops | [−1.432, −1.110] | negative |

Displayed ranges round outwards. Both signs of b and c were included.
Even in the second case the smallest top magnitude is 1.1232e−11
and the maximum opposing magnitude from b and c together is below
1.25e−13. The sign therefore holds throughout these boxes. It depends on
the common positive top and muon sign convention and the point model.

These are **sensitivity ranges**, with marginal 68% top and bottom inputs
and 95% charm limits. No joint confidence level follows. Both fits assume
only SM decay modes. The effective fit allows independent loop modifiers.
Its unknown short-distance contributions would need separate accounting in
a complete vertex. Neither fit is a BHSM likelihood.

The input rows come from [ATLAS, section 6.2 and Table 5](https://arxiv.org/pdf/2608.07332#page=20)
and [Huang and Zhou, Table 2](https://arxiv.org/pdf/2009.04851#page=10).
The second source uses full-SM running Yukawa mass parameters. The
calculation uses these parameters also in the leading loop kinematics
and varies their quoted errors independently. Moving the comparison
scale together to M_Z or M_t, with the external masses held fixed, widens
the overall envelope to [−1.506, −1.098] × 10⁻¹¹. These scale variations
supply no truncation bound. QCD conversion and radiative matching,
possible nonlocal vertices and correlations remain unquantified.

## Does an absolute coupling cancel?

A simple pole of an inverse two-point matrix D(E,v) with independent
right and left null vectors R,L obeys

    dE/dv = −L (∂_v D) R / [L (∂_E D) R].

This follows by differentiating D R = 0 and contracting with L. It
requires a nonzero denominator and the same differentiable domain,
including any moving boundary or source terms. A common factor on D
cancels at the pole. Interpreting the derivative as a scalar vertex also
requires an identified, normalized radial direction. It probes a static
insertion. The scalar inside this loop can carry finite momentum even
when the external photon is soft.

For a local linear mass m_i = v c_i T_i / √2, the same scalar derivative
g_i = ∂_v m_i yields g_i/m_i = 1/v. This cancels the absolute normalization
in the vertex prefactor only. Masses remain in the loop denominators.
For m_i(v) = v c_i T_i D_i(v)/√2 at fixed c_i,T_i, logarithmic slopes
v ∂_v log D_i survive in v g_i/m_i. A dressing value alone fails to
determine this slope. The analogous distinction in the existing lepton
analysis is documented in the [pole dressing invariant](../../theory/ae31_charged_lepton_pole_dressing_invariant.md).

There is a direct compatibility test. The frozen response shape has
ρ = T_c/T_t = 0.008310500554..., so transferring it to the radial vertex
requires κ_c/κ_t = ρ m_t/m_c. The previous mixed-mass diagnostic gave
1.117. The [historical common-scale reference](../../data/reference_common_scale_quark_ratios_mz.json)
instead gives 2.327 at M_Z. The full-SM common-scale inputs give 2.255,
2.260 and 2.266 at M_Z, M_h and M_t. Unity is outside all three input
boxes. At M_h the ratio of mass dressing factors required relative to
the frozen shape is 0.44253. This is a compatibility test only. No
dressing factor, quark mass or historical charm rescaling is fitted.

Thus simultaneous exact transfer of the frozen ratio to the quark
vertices and homogeneous mass generation for both flavours fails this
comparison. The primary estimate above leaves κ_c independent. The
optional ratio-transfer row fits inside the separate charm limits but
does not prove transfer. The [AE3.1 field-incidence test](../../theory/ae31_c2_quark_parent_third_variation.md)
and [AE4 integration](../../src/bhsm/interface/ae4_existing_asset_system_integration.py)
leave the physical quark vertices open. A universal lepton prefactor
cannot be assigned to the quark sector.

## Momentum carried by the scalar

The earlier [analytic Pauli weights](../operation_muon_quark_pauli_20261214/README.md)
implement [Gnendiger et al., Eqs. 12–17](https://arxiv.org/pdf/1306.5546#page=5).
The following independent integration resolves the exchanged momentum.
Write P = Q² ≥ 0 in GeV², t = u(1−u), X = m²/h² for a scalar of mass h.

    X log(X/t)/(X−t) = ∫₀^∞ [m²/(m²+tP)] dP/(P+h²)
    B(a) = ∫₀¹ (1−2t)/(1+t a) du
         = (1+2/a) 4 asinh(√a/2)/√[a(a+4)] − 2/a.

The first identity follows by partial fractions. Applying the Z divided
difference to the same expression inserts P/(P+M_Z²). Define
s = 1−M_W²/M_Z² and z_i = Q_i(I3_i−2s Q_i)(1−4s)/[8s(1−s)].
For one unit of signed radial quark coupling,

    W_i(P) = 3 α m_mu g_mu /(8π³ m_i)
             × B(P/m_i²) [ Q_i² + z_i P/(P+M_Z²) ]
    A_i(h²) = −∫₀^∞ W_i(P) dP/(P+h²).

Every W_i is positive. Therefore the magnitude per unit κ increases
with m_i because the explicit m_i cancels and B decreases in its argument.
Input extrema for independent signed modifiers occur at box endpoints.
The transfer works by linearity for exchanges admitting this same
scalar spectral decomposition. Extra tensor terms need their own test.

| Fraction of combined kernel | Q below M_Z | M_Z to M_h | Q above M_h |
|---|---:|---:|---:|
| t | 14.03% | 8.49% | 77.48% |
| c | 77.80% | 6.90% | 15.30% |
| b | 68.22% | 9.34% | 22.44% |

These are Euclidean integration weights. They describe neither production
fractions nor probabilities for a real Higgs to decay.

## Exactly what two further measurements could remove

Consider just a regular scalar contribution in this tensor with a finite
real signed radial measure dρ_i(σ), supported above σ₀. Divide the mixed
exchange by the fixed muon coupling, so its regular part is
∫ dρ_i(σ)/(P+σ). The numerical example isolates σ₀ = 4 M_h², the nominal
two-Higgs threshold. No assertion is made that all BHSM states start
there. Lighter contributions, finite-width effects, subtraction
polynomials and independent contacts require separate treatment.

Let r = σ₀/σ. Then

    b(r) = −A_i(σ₀/r) = ∫ W_i(P) r/(σ₀+rP) dP
    M₀ = ∫ dρ_i,     M₁ = ∫ r dρ_i,     T = ∫ |dρ_i|.

M₀ fixes the leading 1/P coefficient at large P. M₁/σ₀ fixes the value
at P = 0. Neither changes the isolated pole at M_h. Taking b(0)=0 by
dominated convergence, b increases and is strictly concave. For r>0 its
second derivative is the integral of −2 W_i(P) σ₀ P/(σ₀+rP)³.
There is a unique interior r* with b′(r*)=b(1). Set

    N = [b(r*) − r* b(1)] / 2.
    | Δa_regular + N M₀ + b(1) M₁ | ≤ N T.

Indeed b(r)−r b(1) lies in [0,2N]. Subtracting N leaves a function
bounded in magnitude by N. Its errors at 0,r*,1 alternate as −N,+N,−N.
No affine function reduces all three magnitudes. The dual bound is
sharp in the specified measure class. Half a unit at r* opposed by half
a unit split between two bracketing points with mean r* has zero M₀
and M₁ and total variation one. As those points approach the endpoints
its response magnitude tends to N. The verifier uses strictly interior
points, tests both moments and approaches at least 99.999% of N. These
are mathematical separation tests without assigned physical states.

| Flavour | b(1) per unit variation | N after both moment constraints | N/b(1) |
|---|---:|---:|---:|
| t | 1.36539e−11 | 2.12106e−12 | 15.53% |
| c | 2.23082e−12 | 7.48135e−14 | 3.35% |
| b | 1.43662e−12 | 6.60822e−14 | 4.60% |

Even when both moments agree, an unrestricted signed residual can
change this projection. For the central M_h mass inputs the smaller
point-model sign margin is 1.11415e−11. If both residual moments
vanish for every flavour and this is the only remaining term, the
sign survives for summed radial variation less than 5.2527 in this
normalization. That variation has not been established.

**Smallest useful input.** Directly contract the matched scalar exchange
with W_i, or provide the two moments and a bound on T for each supported
piece. A positive spectral matrix of Hermitian, physically normalized
sources would give T_i ≤ √(W_mu W_ii)/|g_mu| for their mixed measure,
where W_mu and W_ii here denote integrated diagonal spectral weights.
This follows by Cauchy–Schwarz on partitions. For a difference of native
and reference measures sum their separate bounds. Positivity, finite
weights, the identification of this exchange and any residual contact
bound still require proof. The earlier local SCALAR_CURRENT.md and
GAUSSIAN_SCALAR_MOMENT.md checks of November 4 address a different
lepton-only channel and supply no such quark normalization.

## Checks and scope

Run with standard-library Python 3.14.3 from this directory, keeping
the preceding quark checkpoint beside it.

    python -I -S verify_scalar_transfer.py
    python -I -S verify_scalar_transfer.py another_result.json

The verifier checks the two predecessor hashes. It integrates on
−42 ≤ log(P/m²) ≤ 54 at Gauss orders 8 and 16, splitting the physical
bands and also computing the sharp constant on a separate partition.
The largest relative order change was below 2e−15 in the band integrals.
The earlier series at the original masses agree to 3e−15 relative.
The analytic tails for each dimensionless kernel total less than 8e−19,
using B≤2/3 below and B(a)≤(2 log a+4/a)/a at large a. These checks
measure numerical consistency. They exclude neither physical
model error nor unrepresented current contributions.

No new term was added to 0.0011659186179552334. The preceding Higgs,
vacuum-polarization and QED entries retain their scope. The finite
bosonic weak complement, normalized native Pauli response, matching
and total uncertainty remain open. No formation history is required
for this test. The original 2e−10 guard remains in force.
