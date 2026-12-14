# Operation Muon · Heavy-quark Higgs contribution to the soft vertex

**December 14, 2026.** This calculation isolates one missing term of the calibrated
ledger. It computes dimensionless Pauli weights at zero transfer, tests what
independent Higgs measurements could constrain and exhibits a direction in which
the constraint can fail. No compact curl spectrum is extrapolated. No muon
moment or discrepancy enters the calculation.

## Result

For real CP-even radial couplings with interaction −g_f h f̄ f and the saved
fixed muon vertex, the leading external-mass two-loop contribution is

    Δa = A_t g_t + A_c g_c + A_b g_b.

| Flavour | Hγ per unit g | HZ per unit g | Sum per unit g |
|---|---:|---:|---:|
| t | −2.08115603e−11 | −3.82388149e−13 | −2.11939484e−11 |
| c | −1.05801638e−11 | −7.14323869e−14 | −1.06515961e−11 |
| b | −4.73665629e−12 | −1.42583297e−13 | −4.87923958e−12 |

The C2 up-channel family operator predicts a *shape*. Its heavy and middle
slots are (0,0) and (6,0). Using the stored Berger parameter a and width
1/(4π) gives ρ = exp(−[48+36(a²−1)]/(4π)) = 0.00831050055406829.
If this ratio survives in diagonal, canonically normalized scalar vertices
at the matching scale, g_c = ρ g_t. Only one signed scalar is then needed.

    Δa = −2.12824685043e−11 (g_t + 0.229260979912 g_b).

The charm term increases the magnitude of the up coefficient by 0.418%.
Within the positive candidate family the contribution has negative sign.
Independent positive rescalings of each sector preserve all normalized
within-sector shapes while changing this functional without bound. With
unrestricted real signs even its sign remains open.

The literal AE3.1 mixed third variations vanish by field incidence. Hence
diagrams requiring those *bare direct* vertices are absent from that
truncation. That statement does not assign a zero to any physical matched
sector. The larger EFT recovers its inserted matrices. The AE3.2 auxiliary
interaction lacks a canonical Higgs residue and mixing identification.
The AE4 integration still asks for these third variations and trace projections.
A squared-pencil contact derived from the first vertex supplies no extra
normalization. See the [third-variation test](../../theory/ae31_c2_quark_parent_third_variation.md),
[contact result](../../theory/ae31_c2_quark_higgs_contact_closure.md),
[auxiliary-action analysis](../../theory/ae32_c2_einstein_cartan_lr_action.md)
and [AE4 integration](../../src/bhsm/interface/ae4_existing_asset_system_integration.py).

## Direct Pauli weights and independent checks

The calculation uses [Gnendiger, Stöckinger and Stöckinger-Kim, Eqs. 12–17](https://arxiv.org/pdf/1306.5546#page=5)
for the specified point vertices. It replaces the two SM scalar vertices by their
product g_mu g_f with g_mu = Y_mu/√2 = 0.000429243546871.
Set s = 1−(M_W/M_Z)², x = (m_f/M_H)², z = (m_f/M_Z)²,
t = u(1−u) and L(x,t) = log(x/t)/(x−t). With the integral over 0 < u < 1,

    Fγ(x) = −x ∫ (1−2t) L(x,t) du
    FZ(x,z) = [x Fγ(z)−z Fγ(x)]/(x−z)
    A_f = α m_mu g_mu N_c /(8π³ m_f)
        × [Q² Fγ + Q(I3−2sQ)(1−4s) FZ / (8s(1−s))].

Both kernels are negative. The independent real quadrature integrates
xz(1−2t)[L(x,z)−L(x,t)]/(z−t) for FZ. The difference quotient agrees with
the original integrand by the log product identity. The implementation
is scoped to the pinned masses, away from x=z and x=1/4.

The primary evaluation uses 70-digit arithmetic. For x>1/4 it expands
x/(x−t) geometrically and uses the beta moments B_n = n!²/(2n+1)!
and ∫ t^n (−log t) du = 2 B_n (H_(2n+1)−H_n), with H_n harmonic numbers.
Positivity bounds the discarded tail by the first omitted term divided by
1−1/(4x). For x<1/4, λ=√(1−4x), r=4x/(1+λ)² and

    ∫ L(x,t) du = [log²r + π²/3 + 4 Li₂(−r)]/λ
    Fγ(x) = −x[(1−2x)∫ L du + 2(log x + 2)].

The alternating dilogarithm error is at most the first omitted magnitude.
The recorded truncation estimates concern exact series arithmetic only.
An independent double-exponential integral with steps 1/32 and 1/64
agreed within 2e−16 relative in this replay. The archived lepton Hγ and HZ
totals were recovered within 3e−10 relative. Their values remain counted
once in the old ledger. As an external convention check, using SM vertices
for t,b,c,τ and the muon gives −1.4930e−11 at these inputs, close to that
paper's Eq. 19 with different inputs.

## Which independent data constrain the weighted scalar?

Use the [Born pair widths and leading two-gluon amplitude, Eqs. 2.6, 2.46–47 and 2.58](https://arxiv.org/pdf/hep-ph/0503172)
for the *same* real constant couplings. Define d_i = 3 M_H β_i³/(8π)
for c,b, where β_i² = 1−4m_i²/M_H². Let u+i v be the three-entry row

    α_s(M_H) √[M_H³/(72π³)] (3/4) A_1/2(M_H²/(4m_i²)) / m_i.

The [PDG QCD review, Eq. 9.25](https://pdg.lbl.gov/2024/reviews/rpp2024-rev-qcd.pdf)
sets the comparison input α_s(M_Z) = 0.1180 ± 0.0009. One-loop five-flavour
running gives 0.112861 at M_H. The t loop is real and nonzero.
Keep both parts of the coherent gluon amplitude, including interference.

    F g = (u·g, v·g, √d_c g_c, √d_b g_b),   g = (g_t,g_c,g_b).
    Assume  ||F g||² ≤ Γ_H.

This is a **conditional partial-width budget** for the Higgs. It requires a
common scalar pole with pointlike vertices across the virtual loop and
on-shell decay, the stated leading-order rates, an adequate three-quark
gluon amplitude and no unaccounted destructive effects. The top mass is
the stored pole input. The bottom and charm values are pinned MS-bar
reference masses used as leading kinematic proxies in both calculations.
The original gluon formula uses pole masses. No higher-order conversion,
QCD error bound, strong-interaction dressing or theorem about a BHSM
spectral continuum is supplied here. Inclusive corrections can change a
partial width in either direction. Additional positive disjoint channels
can only consume more of this budget within this model.

A directly checked dual gives Fᵀη=A. The smallest norm follows by using
y=(u·g,√d_c g_c,√d_b g_b), w=(0,v_c/√d_c,v_b/√d_b) and writing
A·g=d·y. Then ||F g||²=||y||²+(w·y)² and

    S = d·d − (d·w)²/(1+w·w)
    |Δa| ≤ √(S Γ_H),    √S = 1.05031477e−9 GeV^(−1/2).

The code verifies a saturating mathematical direction, its dual and a
separate 3×3 Cholesky calculation. Sharpness refers to this quadratic
constraint over real couplings. There is no assertion that the extremizer
is perturbative or selected by the action.

With g_c=ρg_t the pair widths alone suffice, even if the gluon amplitude is
unusable. Replace S by [(A_t+ρA_c)/ρ]²/d_c + A_b²/d_b. Including the
two-gluon channel on this restricted subspace additionally gives the last row.

| Conditional upper envelope for magnitude of Δa | Direct 330 MeV | Combined 7.3 MeV |
|---|---:|---:|
| Independent vertices with two-gluon model | 6.034e−10 | 8.974e−11 |
| Family ratio and pair widths only | 3.808e−10 | 5.664e−11 |
| Family ratio and two-gluon model | 3.235e−10 | 4.811e−11 |

The columns propagate [CMS Higgs-width results, direct lineshape and Table 6](https://arxiv.org/pdf/2409.13663#page=24).
The first is the on-shell 95% upper limit. The second is the upper end of
the combined 95% interval. The latter requires the assumed on/off-shell
production relation including the SM-like coupling ratios and gluon-fusion
interpretation. It cannot be used for arbitrary modified loop dynamics.
These are conditional endpoint images. They carry no claimed BHSM
confidence coverage and provide no error bound on the full muon moment.

**Failure test.** A free real extra amplitude in the first gluon row gives
the enlarged map an exact null direction (1,0,0,−u_t). It changes the Pauli
projection by A_t. The verifier tests both statements. For a bounded complex
extra amplitude of norm ε in √GeV, the additional allowance in the dual
inequality is at most ||η_gg|| ε, with ||η_gg|| = 1.05018134e−9 GeV^(−1/2).
This concerns the width inference only. Any direct vertex effects of a new
interaction would require separate matching. Without shape transfer or
control of the interfering amplitude there is no finite top bound from
these width data alone.

As separate comparisons, [ATLAS Run 2, pp. 8–9](https://arxiv.org/pdf/2207.00092#page=8)
gives a common positive fermion modifier of 0.95 ± 0.05 in one fit and a
95% upper value of 5.7 for a free charm modifier in another. The former
scales *both* SM vertices, giving −1.3413e−11 for t,b,c. The latter only
tests sensitivity upon identifying g_c = κ_c m_c/v, with v fixed by the
rematched Fermi constant. With the family ratio this would give
κ_c/κ_t = 1.117 in the pinned mass convention. The fits have different
assumptions and no combination is made with each other or with CMS.

## Admission and replay

The missing native input for this term is the signed, residue-normalized
projection of the Q_L–H_tilde–u_R and Q_L–H–d_R third variations, with a
validated diagonal family map. If constant point vertices fail, their
momentum-dependent projected vertices and relative contacts must replace
this approximation. A separate gluon remainder must be controlled before
using the unrestricted width projection. Neither a measured muon moment
nor a reconstructed formation history supplies these quantities.

No SM reference, fitted coupling, Higgs width or new Pauli term was added
to the protected 0.0011659186179552334 subtotal. The finite bosonic weak
remainder, full native subtraction, physical photon and spin normalization
and total uncertainty remain open. The original 2e−10 check is unchanged.
No admission follows from comparing any row here with that check.

Run from this directory with Python 3.14.3 and its standard library.

    python -I -S verify_quark_pauli.py
    python -I -S verify_quark_pauli.py independently_generated.json

The first checks byte identity. The second materializes a separate file.
SOURCE_LEDGER.json pins the numerical excerpt, primary sources, Git blobs
at the parent and hashes of earlier local controls. No archive, network,
site packages or private file is needed. RESULT.json carries the full
separated projections. REPLAY_RECEIPT.json and INVENTORY.json record
reproduction and file scope.
