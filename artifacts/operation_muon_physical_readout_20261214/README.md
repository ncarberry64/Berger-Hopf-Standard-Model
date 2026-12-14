# Operation Muon · Can the saved responses determine the physical moment?

**14 December 2026.** The two finite probes leave the magnetic moment
undetermined even if one grants a physical momentum map, exact samples and
rapid ultraviolet decay. The calculation below gives a sharp conditional
error bound and the input needed to use it. It makes no addition to the
action or the calibrated subtotal.

## What is determined

Use the positive g convention with signed electric charge factored out.
The intrinsic anomaly is the normalized on-shell Pauli form factor F₂(0).
A single unknown scalar therefore affects both readouts.

    a_mu = a₀ + Δweak + Δnative
    g_mu = 2(1 + a_mu)
    σ(g_mu) = 2 σ(a_mu)

The eight evaluated entries reproduce a₀ = 0.0011659186179552334.
The archived binary64 g subtotal is 2.0023318372359107. Evaluating the
printed a₀ as an exact decimal gives 2.0023318372359104668. The verifier
reproduces the original binary arithmetic and separates rounding of
each displayed number. Neither subtotal is a completed prediction.

* Δweak includes the remaining finite bosonic and quark Higgs corrections.
  The bosonic leading logarithm, transverse W/Hγ part and lepton Hγ/HZ
  terms are included once. The [conditional quark comparison](../operation_muon_scalar_transfer_20261214/README.md)
  is not an admitted replacement.
* Δnative is the disjoint same-state response, with matched local overlap
  subtracted once and with the leg, current and contact variations. The
  [pole and photon assessment](../operation_muon_incominghi_20261120/evidence/PROJECTED_PAULI_POLE_PHOTON_INPUTS.md)
  specifies the physical normalization. No production history is needed
  to define this observable.

The two hadronic uncertainty sources alone have a marginal standard
uncertainty range of 3.1423 to 4.7223 × 10⁻¹⁰ for a, twice that for g.
It follows from |σ₁−σ₂| ≤ σ₁₊₂ ≤ σ₁+σ₂ with unknown cross covariance
after combining the common spectral rows. This range is neither the
total uncertainty nor a lower bound on a correlated total. The original
2e−10 criterion has not been changed or converted into an uncertainty.

## Why two precise probes still leave an ambiguity

The [finite transverse calculation](../operation_muon_transverse_probe_20261214/README.md)
tested squared unit-sphere curl values a=4 and b=9. Here a and b denote
nodes, distinct from a_mu. The verifier recovers them from the saved
null polynomial. For this information test alone, grant two calibrated
spacelike values of a remaining charge-normalized Pauli term F(z) at
positive squared momenta a<b. The formulas hold for arbitrary such nodes.

For any five distinct positive s_j above any specified finite threshold,

    δF(z) = C (1−z/a)(1−z/b) ∏_j s_j/(s_j+z).

The two samples are unchanged and δF(0)=C. This rational function decays
as z⁻³. Its partial fractions have the form Σ w_j s_j/(s_j+z) with
Σ w_j=C, Σ w_j s_j=Σ w_j s_j²=0. Averaging over small disjoint support
intervals with normalized smooth weights also gives a continuum example.
The correction multiplies the transverse Pauli tensor, so contraction
with the photon momentum still vanishes by antisymmetry. No charge shift
is implied. A signed difference of matched responses need not be positive.

This is an obstruction to inference from the specified data. No pole,
coupling or spectral law from this construction is assigned to BHSM.
A complete action calculation could select a unique response.

## Sharp bound given a spectral input

Suppose a residual after known pieces and all local subtractions has

    F(z) = ∫ s/(s+z) dν(s),    support s ≥ l > 0,    ∫ |dν| ≤ T.

The measure includes the inverse-mass weight implicit in this convention.
Polynomial subtractions, lighter sectors and other tensors must be
controlled separately. No positive gap or finite T is presumed for the
physical problem. Define

    d = √[(l+a)(l+b)],    L = 2l+a+b+2d,    m = l+d
    E = ab/(ab+2lL)
    x = (1−E)b(1+a/l)/(b−a),    y = −(1−E)a(1+b/l)/(b−a).

For measurements f_a,f_b with absolute error bounds ε_a,ε_b,

    |F(0) − x f_a − y f_b| ≤ E T + |x| ε_a + |y| ε_b.

Only the first term is claimed sharp for exact samples, uniformly over
the signed class. With D=(s+a)(s+b), r=1−x s/(s+a)−y s/(s+b),
direct expansion gives

    E − r = 2 E L (s−l)/D,    E + r = 2 E (s−m)²/D.

Thus |r|≤E with alternating errors +E,−E,+E at l,m,∞. A change of
coefficients would need two sign changes to improve all three errors.
After factoring s/D the change is linear, so that is impossible.
Equivalently, take the signed null vector of the two kernel rows on
l,m,R with R>m and normalize its absolute sum to one. Its signs are
+,−,+. As R increases its integrated residual tends to E. Opposite
measures thus give identical zero samples and soft values approaching
±E T. This proves optimal worst-case error even for nonlinear recovery
in this class. The extra high-energy cancellations in the preceding
example were not imposed on this optimization.

The verifier checks the polynomial identities over exact rationals for
all positive thresholds at the saved nodes, using t=√[(l+a)/(l+b)]
to remove the radical. Independent finite-support tests approach the
bound. As l tends to zero, E tends to one. A positive threshold alone
cannot control the error without a size bound.

## Remaining physical measurement or calculation

The shortest route is the charge-normalized transverse derivative of the
matched current at zero transfer on one interacting pole pair, including
changes of the legs. Equivalently, extract the linear spin-energy splitting
in a calibrated, uniform, weak field after removing the orbital response.
The pointwise angular fields have no established conversion to those
quantities. To use the bound instead would require the same physical
normalization, two genuine momentum samples, a threshold and a signed
spectral norm with the other contacts accounted for. The finite-static
residuals and Higgs reference calculations supply none of these as a set.
No experiment was used to infer the missing contribution.

## Reproduction

Use standard-library Python 3.14.3 from this directory with both predecessor
directories present.

    python -I -S verify_physical_readout.py
    python -I -S verify_physical_readout.py independent_result.json

SOURCE_LEDGER.json contains the extracted numerical rows and evidence
hashes. The original local snapshot is unnecessary for replay. The first
command checks byte identity, the second writes a new result. The test
status refers to arithmetic, algebra and reproducibility. The physical
output fields stay unset.
