# Operation Muon | What uncertainty can the current calculation support?

14 December 2026

**A complete independent prediction remains open.** The eight evaluated
terms give a calibrated subtotal of 0.0011659186179552334 for a_mu and
about 2.00233183723591 for g_mu. No measured muon moment, comparison
total or discrepancy was used. Independent inputs include the recoil
determination of alpha and an optical muonium mass ratio. The calculation
also uses empirical hadronic information. See the [central calculation
and its provenance](../operation_muon_physical_readout_20261214/README.md).

The table gives *possible standard uncertainties of the 17 listed
sources only*, in units of 1e-10. The two rows use the two quoted top
mass scales separately. The last column is an example with every
off-diagonal correlation set to zero.

| Top scale | u(a) across correlations | u(g) across correlations | u(a), diagonal only |
|---|---:|---:|---:|
| plus | 3.084797 to 4.779795 | 6.169595 to 9.559591 | 4.011002 |
| minus | 3.085491 to 4.779102 | 6.170981 to 9.558205 | 4.011001 |

Entries are rounded. These ranges describe a first-order sensitivity
analysis at fixed marginal scales. Neither endpoint bounds the complete
physical uncertainty. The two rows do not define probability intervals
or a prescription for asymmetric output errors. The 2e-10 physical
admission criterion is unchanged and has no role as an error bar.

## Common sources and the largest uncertainty

The [input extract](SOURCE_LEDGER.json) pins the previous result, original
ledger, calibration and gradient sources. Its seven signed rows are the
ones with recorded derivatives. For each of the nine shared inputs x_j,
first sum the signed derivatives and then multiply by its marginal scale.

    w_j = sigma_j sum_i (partial a_i / partial x_j)
    u(a)^2 = w^T R w
    u(g) = 2 u(a)

The last identity follows from g = 2(1+a) for the positive g convention.
The other eight coordinates are the common hadronic vacuum polarization
(HVP, LO through NNLO), the published connected hadronic light-by-light
(HLbL) source, two QED numerical integration errors, gamma-Z and three
vector-vector-axial generation errors. All scales here are treated as
marginal standard scales for this test. The retained HVP marginal
3.9322964803e-10 is recovered from the midpoint of the archived two-source
endpoints. Their half difference checks the published HLbL marginal
7.9e-11. The combined endpoints do not enter as additional errors.

Every positive semidefinite correlation matrix with unit diagonal is
the Gram matrix of unit vectors. The norm of their linear combination
is at most sum |w_j| and at least 2 max |w_j| - sum |w_j|. The latter
is positive here. The verifier constructs two rank-one correlation
matrices attaining the endpoints and checks the induced g variance and
a,g covariance. The same signed-source rule applies to the common
weak-decay theory scale across three terms. Its effect, a sixth-order
QED estimate and a weak logarithmic estimate appear only in the
separate 20-source sensitivity scenario. None certifies a truncation bound.

### The most informative covariance to obtain

Let p and h be the HVP and HLbL marginal scales. For a specified
correlation rho between them, the pair has norm

    D = sqrt(p^2 + h^2 + 2 rho p h).

The remaining 15 scales sum in absolute value to T = 5.74990e-12 on the
plus side. The exact possible range for the listed budget at fixed rho
is [D-T, D+T]. Aligning all other vectors along or against the pair's
resultant attains it. D exceeds T for every allowed rho. Knowledge of
this one correlation would remove h/(h+T) = 93.2% of the width of the
range, irrespective of its value. For example, rho = 0 would give
[3.95337, 4.06837] in units of 1e-10 while leaving every other correlation
free. This example makes no inference about the actual correlation.

## Which uncertainty is still missing?

The [published HLbL value](https://arxiv.org/abs/2412.00190) supplies a
central projection H and a marginal uncertainty. Propagating changes in
the external lepton mass also requires the lepton-mass derivative of
the projection over the [momentum kernels](https://arxiv.org/pdf/2504.10582#page=4).
At the reference point let eta = d ln H / d ln m_mu and A = 1/alpha.
For the leading fixed four-current tensor with its explicit alpha cubed
and optical m_mu proportional to A squared times the Rydberg constant
times the muon/electron mass ratio, the change to the nine loads is

    delta w_j = -3 H sigma_A / A  [j = A]
                + H eta sigma_j (partial ln m_mu / partial x_j).

The norm of this increment for arbitrary correlations is bounded by
2.454e-19 + 8.380e-16 |eta|. The calculation leaves eta unset and
excludes that vector from the table. A reference value alone cannot
determine eta. Reevaluating the lepton kernel against the same hadronic
amplitudes with controlled mass variation would supply this derivative.

Two central contributions remain unevaluated. They are the remaining
matched finite bosonic and quark Higgs terms and the disjoint native
soft Pauli response. The latter needs the same physical spin states
and photon normalization, moving leg, current and contact terms, and
one subtraction of the already retained local response. No extra scalar
comparison or duplicate QED contribution has been included. A full
uncertainty also needs their response to shared inputs, a justified
joint covariance or bounds, and controlled errors on the omitted terms.

### Why even a known central value would not suffice

Grant the two probes more information than is currently available.
Suppose they sample a normalized Pauli term at two known positive nodes
and their first input derivatives are exact. Take the signed rational
response N from the [previous information test](../operation_muon_physical_readout_20261214/README.md),
with N(0)=1, zeros at both nodes and two cancelled ultraviolet coefficients.
Let u be the shift in the optical mass ratio divided by 0.00017. Consider
a change d u N(z) with unknown d. At the reference point u=0 all
values are unchanged. The first derivative at either probe also vanishes,
even for moving nodes, because any node derivative multiplies u. At
zero transfer the first derivative changes by d. In the diagonal example
the change of the listed variance would be

    2 w_ratio d + d^2 = 3.2209263e-12 d + d^2.

The verifier checks this first-order product identity using the pinned
mode and both nodes. This ambiguity concerns information available to
the readout. It supplies no proposed physical pole or free coefficient
for BHSM. The two probes by themselves give no finite upper control of
this sensitivity. The physical action could resolve it through a
normalized soft current calculation and its common-input variation.

## Reproduction

From this directory, with the prior physical readout directory present,
use Python 3.14.3 and the standard library.

    python -I -S verify_uncertainty.py
    python -I -S verify_uncertainty.py independent_result.json

The first command verifies byte identity with [RESULT.json](RESULT.json).
The second writes a new result. Original local snapshots are unnecessary
for replay. The receipt covers the propagated partial budget and
information test. The physical fields in the result remain unset.
