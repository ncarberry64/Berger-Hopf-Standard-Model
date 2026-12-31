# Corrections for the spatial mode and the electric coupling

[BHSM review](BHSM_MIXED_FLOW.md) · [NightCrawler](BHSM_NIGHTCRAWLER.md) · [Calculation](../src/bhsm/systems/mixed_conventions.py) · [Independent checks](../tests/test_systems_mixed_conventions.py)

An excitation can carry an oriented pattern while a measurement shows only part of that pattern. Two manuscript inconsistencies turn on what was projected and what stayed fixed. The proposed corrections below leave the manuscripts intact.

## The Codex — spatial evolution and sky measurement

**Resolved within the stated scalar model.** In Project NightCrawler, *7x10 The Codex*, internal pp. 11, 13 and 28 (PDF 81, 83 and 98), keep the spatial spectrum of (18)–(19) and distinguish the angular values used in (30) and (89). On the spatial three-sphere of radius $R_H$ use
$$
 F(\chi,\hat n)=a\cos\chi+\sin\chi\,\mathbf b\cdot\hat n,\qquad
 R_H^2\Delta_3 F=\partial_\chi^2 F+2\cot\chi\,\partial_\chi F+
        \frac{\Delta_{S^2} F}{\sin^2\chi}.
$$
The first four Cartesian coordinates restricted to the unit sphere span these functions. On a sky at fixed $\chi$, the angular Laplacian kills the monopole and gives $-2\sin\chi\,\mathbf b\cdot\hat n$ for the dipole. Substitution into the full operator gives $R_H^2\Delta_3 F=-3 F$ for all four. The tests also trace the second derivatives along three independent great circles, without using these polar coordinates.

**Suggested replacement for (89)–(91).** If the evolving object is the degree-one scalar on the full spatial sphere, use the radial factors above and the coefficient $3c^2/R_H^2$ for the spatial term in the stated wave model, retaining any separate time-dependent terms. Project onto the sky only at observation. If the object is an angular map alone, use the angular dipole eigenvalue 2 and give its own evolution law. The direction-only expression cannot define a smooth nonconstant global field at the two poles. This correction carries no implication for a family index, a spin representation, or the curl eigenvalue of a vector field.

## Fine structure — keep the source and field normalization together

**The manuscript conflict is identifiable. The physical normalization is open.** In the NightCrawler working set, the curvature fraction $\Xi$ is a ratio of averaged field contractions. The following formulas cannot refer to the same nonzero $g$ and the same positive $\Xi$ except at $\Xi=1$.

| Source location | Relation |
|---|---|
| *A Geometric Origin of the Fine Structure Constant*, p. 6 §5, HARA–FSC v1.0 B p. 4 §4 and C p. 2 §1 (C source lines 31–45) | $1/e^2=\Xi/g^2$, so $e^2=g^2/\Xi$ |
| C p. 3 §4 (source lines 106 and 111), G p. 2 §1.3 and p. 3 §3 | $e^2=g^2\Xi$ |
| C p. 3 §3 (source lines 85–98) | $\Xi^{-1}=12\pi^2[1+\beta\ln(\Lambda/\mu)]$ with $\beta$ fixed by the low endpoint |
| *CARBERRY_FSC_2026v2*, pp. 2–4, especially §4 and §6 | A different running equation and an explicitly conceptual scope |

**Replacement common to all versions.** For one local Maxwell kinetic coefficient $K>0$ and source $gA\cdot j$, take $A_c=\sqrt K A$. Then
$$
 {\cal L}=-K F^2/4+gA\cdot j,\qquad e^2=g^2/K,\qquad
 \alpha^{-1}=4\pi K/g^2.
$$
These are reconstructed variables. B’s appendix gives a parent action with coefficient $1/(4g^2)$, leaving the physical projected kinetic response to be derived. The first formula corresponds to $K=\Xi$, the second to $K=1/\Xi$ at fixed vertex. Under $A=\lambda\widetilde A$ both $g\to\lambda g$ and $K\to\lambda^2 K$. The invariant is $g^2/K$. To translate from the first formula to the second with the same $\Xi$ one must also translate the vertex, $g_{\rm second}=g_{\rm first}/\Xi$ up to sign. It is insufficient to invert the fraction alone.

A fraction of total squared field amplitude does not fix the coefficient of a variation. For a two-component positive quadratic form with diagonal entries $k_1,k_2$, an amplitude ratio $f_1^2/(f_1^2+f_2^2)$ can be held fixed while $k_1$ varies. Even at fixed coefficients the curvature along $f_1$ depends on whether $f_2$ is held fixed, follows a constrained direction or is eliminated dynamically. State the allowed variations before using a curvature fraction as a kinetic coefficient.

### Use the existing BHSM neutral direction

The [neutral Hessian](../theory/ae31_c2_neutral_connection_hessian.md) identifies the connection direction $v=(1,1)^T$ in hatted coordinates. Suppose a single positive physical kinetic matrix $K_{\rm phys}$ exists at the photon pole after constraints and mixing have been handled. With $A_{\rm neutral}=vA$ and source $J_3+J_Y$, the conditional coefficient is
$$
 e^2=\frac{1}{v^T K_{\rm phys}v}.
$$
The unit vector $v/\sqrt2$ also divides the source by $\sqrt2$, leaving the same coupling. The [spatial comparison](mixed_induction.md) uses 16 for one retained stiffness. It supplies no physical photon normalization. In the [saved finite-cutoff diagnostic](../artifacts/action_extension/BHSM_AE3_C2_PHOTON_SYMBOL_AUDIT.json), the electric to spatial derivative ratio for the cutoff-halving witness is 0.9089329912. A common field rescaling leaves that ratio unchanged. This diagnostic concerns the indicated isolated trace and mode only. The full physical photon residue remains to be derived.

### Check both directions of running

Use the manuscript’s rounded log interval 12.1, $A=12\pi^2=118.4352528$ and low inverse-fraction target $B=137.036$. C’s rational law gives $\beta=(B/A-1)/12.1=0.01297968$. This is calibration. For the following control only, match the two versions to the same initial inverse coupling $A$ and hold each version’s own vertex fixed across scales. That requires $g^2=4\pi/A^2$ in the first and $4\pi$ in the second. It does not assume the two vertex conventions coincide.

| Conditional computation | Low inverse coupling | Signed difference relative to manuscript target |
|---|---:|---:|
| C §1 with the fitted fraction | $A^2/B=102.35930$ | −25.305% |
| C §4 with the fitted fraction | $B=137.036$ | 0% by construction |
| Revised equation with the earlier identification and positive coefficient 0.013 | 101.34228 | −26.047% |

The revised law $d\varepsilon/d\ln\mu=-\beta\varepsilon(1-\varepsilon)$ gives
$$
 \varepsilon^{-1}(\mu)-1=(\varepsilon^{-1}(\Lambda)-1)
       \exp[-\beta\ln(\Lambda/\mu)] .
$$
If $\varepsilon^{-1}$ still means the inverse coupling and the earlier endpoints are kept, reaching $B$ would require $\beta=-0.01215144$ in this convention. This is a diagnostic value only. Changing the direction of the independent variable also changes the equation’s sign. A different meaning for $\varepsilon$ or independently running vertex needs its explicit conversion. The checks integrate the printed equation in decreasing $\ln\mu$.

**Decision for continuation.** Retain the normalized source formula, the distinction between spatial and sky patterns, and the original version labels. Quarantine both numerical charge identifications from predictions until the physical kinetic response and the running of the vertex are computed. Do not reuse an electron input that set the running as an independent success for a mass, a magnetic moment or a family selection. None of these checks changes the [existing charge assignments](systems_charged.md).
