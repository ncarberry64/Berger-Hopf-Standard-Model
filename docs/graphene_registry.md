# Two carbon interfaces give a test that one cannot

[Interpretation](BHSM_MATERIALS.md) · [Coordinates to summaries](../artifacts/systems/graphene_measurements.json) · [Calculation](../src/bhsm/systems/graphene_registry.py) · [Independent quadrature](../tests/test_systems_graphene_registry.py)

## Recover the measured geometry

[Li et al., Fig. 4](https://www.nature.com/articles/s41563-026-02817-x) and [Supplementary Figs. S12–13, pp. 23–24](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02817-x/MediaObjects/41563_2026_2817_MOESM1_ESM.pdf#page=23) supply three maps of atomic heights. The main scan is near the magic angle, approximately 1° in the [preprint caption](https://assets-eu.researchsquare.com/files/rs-9384287/v1_covered_e2c08ef9-9a58-4b1e-8b28-d1c453e641e0.pdf#page=17). Treat all angles here as nominal.

For an optional source replay save the publisher’s [main workbook](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02817-x/MediaObjects/41563_2026_2817_MOESM7_ESM.xlsx) as `Fig4.xlsx` and [supplementary workbook](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02817-x/MediaObjects/41563_2026_2817_MOESM3_ESM.xlsx) as `supplement.xlsx` in one directory. The code checks their SHA-256 digests before reading them. The default run uses the archived class summaries.

```sh
python -B scripts/bhsm_materials.py --check --graphene-source /path/to/workbooks
```

In sheets 1, 15 and 18 respectively, reassign each atom to its nearest projected atom on the opposite layer using columns C and D. Verify the partner in F. Recompute $h=100(z_{\rm upper}-z_{\rm lower})$ pm from E in ångströms and check G. These are vertical differences, **not** the three-dimensional distance between two nuclei or a measure of open area. Keep rows with I equal to 1, group by H and reproduce all nine counts, means and population standard deviations on the corresponding statistics sheets. AA means aligned, AB is offset and SP is the saddle region.

| Scan | Rows used / total | AA, pm | AB, pm | SP, pm | AA−AB after removing repeated pairs, pm |
|---|---:|---:|---:|---:|---:|
| Fig. 4 | 2,238 / 7,220 | 359.83 ± 3.30 | 355.07 ± 2.38 | 353.37 ± 2.46 | 4.827 |
| S12 | 2,312 / 6,757 | 355.76 ± 3.90 | 349.48 ± 4.36 | 347.65 ± 4.01 | 6.299 |
| S13 | 3,732 / 6,564 | 339.09 ± 0.89 | 338.56 ± 0.72 | 338.61 ± 0.67 | 0.533 |

The ± entries describe spreads of selected rows. Pair matching can count a pair twice. Neighbourhood refinement also correlates heights. [Supplementary Notes 2 and 4](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02817-x/MediaObjects/41563_2026_2817_MOESM1_ESM.pdf#page=5) describe relative heights and one depth refinement, while the [released fitting code](https://zenodo.org/records/17607266/files/02-CoordinateFitting.ipynb?download=1) shows two neighbourhood passes. The exact processing history is uncertain. The replay starts with reconstructed coordinates and preserves their labels. It does not invert the microscope signal or divide the spreads by the square root of the row counts.

For the same retained rows take the AA−AB difference of both partner heights. The pairs $(\Delta z_u,\Delta z_l)$ in pm are $(0.335,-4.430)$, $(6.345,0.062)$ and $(0.192,-0.337)$. Their differences recover the gap contrasts. Their half sums, $-2.05,+3.20,-0.07$ pm, retain the position of the common midpoint relative to the reconstructed plane. Equal and opposite motion alone would predict zero midpoint change. The comparisons are spatial averages, with possible contributions from background shape and the reconstruction. They cannot identify the individual layer stiffnesses.

## What twisting alone changes

Use the [graphene lattice constant](https://arxiv.org/pdf/2005.06218#page=2) $a=0.246$ nm. In a continuum model without strain the relative in-plane registry is $s=\tau+(R_\theta-I)r$ modulo a primitive cell. Its two singular values are $f=2|\sin(\theta/2)|$. Thus the repeat length is $\ell=a/f$, the area is $\sqrt3\,\ell^2/2$, and a uniform slide of magnitude $d$ shifts the pattern by $d/f$. At 1° the repeat is 14.09 nm and at 2.8° it is 5.03 nm. For exactly aligned sheets $f=0$ and a slide can change registry everywhere at once.

For nonzero small twist, changing variables from $r$ to $s$ maps one complete repeat to one primitive cell with constant Jacobian $f^2$. Normalization by area cancels the Jacobian. Hence **the full distribution of any fixed periodic local response** $g(s)$ is invariant under a rigid slide and twist. This includes a prescribed vertical relaxation law $h(s)$ with the same shape at every angle. By contrast,

$$
 \langle|\nabla_r h|^2\rangle=f^2\langle|\nabla_s h|^2\rangle .
$$

The slope and the repeat length change. A local probe, finite window, electronic coherence, gradient cost or [in-plane reconstruction](https://www.nature.com/articles/s41563-019-0346-z) can break the assumptions of the average. In particular the measured class means need not be area-weighted samples of identical registry points.

## What the change in contrast can constrain

Test an ordinary mechanical explanation first. For a Fourier component of relative height $u_q$ take energy per area $(K+Tq^2+Dq^4)|u_q|^2/2-\mathrm{Re}(P_q^*u_q)$, where $K>0$ is local stiffness per area, $T\ge0$ tension, $D\ge0$ bending rigidity and $P_q$ a registry load. Force balance gives $u_q=P_q/(K+Tq^2+Dq^4)$. A uniform pressure and a spatially periodic load probe different modes.

As a diagnostic only, take AA−AB as one amplitude with constant coefficients and load. Put $q_i=4\pi/(\sqrt3\ell_i)$, $r=q_{2.8}/q_1$, and $R$ the ratio of the contrasts at the larger and smaller angles. With tension alone $R\ge r^{-2}=0.1276$. The observed central ratios are 0.0842 (S13/S12) and 0.1110 (S13/Fig. 4, assigning 1°). With bending alone,

$$
 Dq_1^4/K=(1-R)/(Rr^4-1),\qquad
 (D/K)^{1/4}=1.33\ {\rm nm}\ \text{or}\ 1.21\ {\rm nm}.
$$

These conditional lengths refer to relaxation of a **layer pair**. Neither is an electron size. The two-point inversion uses all of each AA−AB comparison. To check it, apply the inferred amplitude ratio to SP−AB. It predicts −0.154 or −0.188 pm in S13, versus +0.050 pm in the coordinates. The discrepancy of 0.20–0.24 pm is small compared with the within-class spreads. This is a failure to match central values of one fixed shape, without a significance claim. Uncertain angles, different fields and unknown loading prevent exclusion of an elastic mechanism. No absolute pressure can be recovered by rescaling $P,K,T,D$ together.

## Slide one outer sheet

Use a common in-plane coordinate and the same registry convention relative to each outer sheet. With parallel outer lattices, the middle sheet samples $s$ at one interface and $s-\delta$ at the other. The origin of $s$ is arbitrary. The **relative** offset $\delta$ survives a change of origin. Assume identical periodic interface responses $g$ in the rigid registry approximation and a full-cell average. Then

$$
 C(\delta)=\langle g(s)g(s-\delta)\rangle,\qquad
 C(0)-C(\delta)=\tfrac12\langle[g(s)-g(s-\delta)]^2\rangle .
$$

This identity also holds for mean-subtracted heights. If the two layers act instead as positive local conductances $g_1,g_2$ in series, with uniform bias and no lateral redistribution, $G=\langle g_1g_2/(g_1+g_2)\rangle$. Since each has the same mean,

$$
 G(0)-G(\delta)=\left\langle\frac{(g_1-g_2)^2}{4(g_1+g_2)}\right\rangle\ge0 .
$$

Coincident profiles maximize this particular through response. The identity assumes independent columns. It supplies neither a graphene transport law nor a rule for the proposed spacetime flow. A wider interlayer gap can reduce electronic tunnelling. The sign of the conversion from height to transmission must be determined independently.

### What three measured heights leave unknown

Let $s=(u,v)$ be fractional coordinates in a 60° primitive basis. Use the idealized representative points $0$, $A=(1/3,1/3)$ and $S=(1/2,0)$ for AA, AB and SP. Their displacement lengths are 0, 142 and 123 pm respectively, in different directions. Define

$$
 S_1(u,v)=\cos 2\pi u+\cos 2\pi v+\cos 2\pi(u+v),\quad
 S_3=S_1(u-v,u+2v),\quad S_4=S_1(2u,2v).
$$

Illustrate the inverse ambiguity by assigning the Fig. 4 class means to those points. A constant plus $S_1$ alone calibrated at AA and AB predicts SP at $h_{AB}+(h_{AA}-h_{AB})/9=355.595$ pm, 2.223 pm high. Two possible additions each interpolate all three values. With $h=h_0+c_1 S_1+c_j S_j$ the full-cell covariance is $C_h(\delta)=[c_1^2 S_1(\delta)+c_j^2 S_j(\delta)]/2$ by Fourier orthogonality.

| Second harmonic family | $(h_0,c_1,c_j)$ in pm | $C_h(A)/C_h(0)$ | RMS gap mismatch at $A$, pm | Ratio $Q$ |
|---|---|---:|---:|---:|
| $j=3$ | (354.986, 1.059, 0.556) | −0.176 | 2.246 | 1.134 |
| $j=4$ | (356.654, 1.615, −0.556) | −0.500 | 3.622 | 0.795 |

These are examples of non-uniqueness. The second even has a local minimum at the AA point since $c_1+4c_4<0$. Class averages cannot fix local curvature. A measured continuous profile, gradients and the full distribution can already separate these options. Numerical quadrature independently checks both covariance formulas and the conductance identity.

### Reserve one slide for a magnetic test

On one prepared branch, suppose the local moment is a sum of one-interface terms and $\beta(h_1-\bar h)(h_2-\bar h)$ with constant $\beta$. Only the last term changes its mean under the ideal slide. Then, if the denominator is resolved,

$$
 Q=\frac{m(S)-m(0)}{m(A)-m(0)}
   =\frac{C_h(S)-C_h(0)}{C_h(A)-C_h(0)} .
$$

Use $0,A$ to infer the coefficient and predict $S$. At zero applied field an odd moment requires a time-reversal-odd state or externally prepared branch. A scalar gap cannot provide that sign. A susceptibility can be tested separately on a reversible branch. Compare gradients or current-density correlations if the product fails. Real stacks can relax toward preferred offsets, as [Turkel et al. show in local trilayer spectra and topography](https://arxiv.org/pdf/2109.12631#page=6). Verify both individual maps and the **actual** displacement. If the marginal distributions change, subtract independently calibrated one-interface contributions before testing the residual. The two example ratios are conditional tests, not measurements or predictions of the reference action.

## A separate magnetic scale

In [Tschirhart et al., Fig. 1 and pp. 2–3](https://arxiv.org/pdf/2006.08053#page=2) the area $A_m\simeq130$ nm² and density $2.36\times10^{12}$ cm$^{-2}$ give about 3.07 carriers per repeat. The area corresponds to a 12.25 nm period and an ideal 1.15° twist. A one-bond slide would translate the pattern by 7.07 nm in the rigid model. These are geometric conversions for **that** sample.

At 2.1 K after training to ±200 mT and reading at 22 mT the authors infer peak magnetization of 2–4 $\mu_B$ per cell. Use the [CODATA Bohr magneton](https://physics.nist.gov/cgi-bin/cuu/Value?mub). A single loop with projected area $A_m$ would need $I=m/A_m\simeq143$–285 nA. Even subtracting $1\,\mu_B$ of spin at the low end leaves the equivalent of 71 nA over that area. This converts a moment to a scale. It does not locate a current loop, resolve a knot or reproduce the original magnetic image inversion. The earlier isolated profile has [zero asymptotic magnetic dipole](hopf_bending.md). A material orbital moment needs a many-electron current or an equivalent orbital magnetization calculation with the host included.
