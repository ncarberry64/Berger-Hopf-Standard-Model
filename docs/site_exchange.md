# What cobalt pairs tell us about spacing

[Previous field overlap](knot_spacing.md) · [Materials context](BHSM_KNOT_SPACING.md) · [Calculation](../src/bhsm/systems/site_exchange.py) · [Checks](../tests/test_systems_site_exchange.py)

**Two cobalt pairs at the same nominal spacing have fitted exchange magnitudes differing by a factor of 9.09.** If one assigns a single exchange strength to that distance, at least one pair misses by 0.89 meV or more at the reported central values. The material calculation has to distinguish the two bond directions. The experiment does not by itself determine how much comes from the host, orbital structure, local distortions or the proposed electron geometry.

## Recover the measurements and their sign convention

[Spinelli et al., *Nature Communications* 6, 10046 (2015), Figs. 2–3](https://www.nature.com/articles/ncomms10046) placed pairs of cobalt atoms on Cu₂N/Cu(100) and studied tunnelling spectra in a magnetic field. Their analysis used a site-dependent magnetic anisotropy and an isotropic exchange parameter $J$ between two effective spins. They reported the following fitted magnitudes in [Supplementary Table 1, p. 1, column J](https://static-content.springer.com/esm/art%3A10.1038%2Fncomms10046/MediaObjects/41467_2015_BFncomms10046_MOESM1431_ESM.pdf). The [authors’ copy, p. 17](https://arxiv.org/pdf/1411.4415#page=17) has the same entries. Distances below are nominal grid separations. Figure 2e gives the surface cell length $a$ as approximately 3.6 Å. The coordinates count cells along the nitrogen and vacancy directions, respectively.

| Label | Pair coordinates | $d^2/a^2$ | Fitted magnitude $\lvert J\rvert$ (meV) |
|---|---|---:|---:|
| A | (1, 1) | 2 | 0.8 |
| B | (3/2, 1/2) | 5/2 | 0.35 |
| C | (0, 2) | 4 | 0.22 |
| N | (2, 0) | 4 | 2.0 |
| D | (3/2, 3/2) | 9/2 | 0.12 |

**Sign discrepancy.** The table prints negative values for C and N. The [paper, Fig. 2f and accompanying discussion](https://www.nature.com/articles/ncomms10046#Fig2) places both on the positive antiferromagnetic side. Supplementary Fig. 1 also lists positive $J$ for N. The calculation preserves the signed table entries and uses only their magnitudes. No inference about an absolute spin sign follows. Rows repeated for inequivalent atoms give one exchange value per pair. The table prints 0.8 for A, so the rounding test uses one decimal place for it.

## Work backward from the equal-length pair

Let $p=2.0$ and $q=0.22$ meV be the two fitted magnitudes at $d=2a\simeq0.72$ nm. For any common number $j$ the triangle inequality gives

$$
 \max(|p-j|,|q-j|)\ge\frac{p-q}{2}=0.89\ {\rm meV}.
$$

The arithmetic mean 1.11 meV attains this bound with relative errors 44.5% and 404.5%. A distinct optimization minimizing the worst **relative** error gives the harmonic mean $2pq/(p+q)=0.3964$ meV and a floor $(p-q)/(p+q)=80.18\%$. Indeed the two relative-error intervals first touch at this value. Any decomposition into a common term plus directional corrections requires the corrections to differ by 1.78 meV. This statement is invariant under moving an arbitrary common offset between the terms. It cannot identify either correction individually.

The authors discuss an unobstructed bond path in N and turns in other paths. Their [Supplementary Note 1 and Fig. 1](https://static-content.springer.com/esm/art%3A10.1038%2Fncomms10046/MediaObjects/41467_2015_BFncomms10046_MOESM1431_ESM.pdf) show that spectra from different realizations of N could be described by varying the nitrogen-axis anisotropy while holding the fitted exchange fixed. The cost of rotating one site and the strength coupling the two sites must be checked separately.

## Could one width describe the other four magnitudes?

Drop N altogether. As a **conditional screen**, suppose the magnitude is a common positive amplitude $P$ times the absolute scalar trace coefficient from [the held Hopf fields](knot_spacing.md). This is an extra identification for testing. Maxwell field energy does not supply the material exchange Hamiltonian. Even allowing arbitrary $P$ and width $L$, the proposed template

$$
 j(y)=P\frac{|1-x|}{(1+x)^4},\qquad y=d^2/a^2,\quad x=\beta y,\quad \beta=\frac{a^2}{4L^2}
$$

cannot reproduce the four central values. The zero of the scalar trace at $x=1$ divides the test into two exhaustive cases.

1. If $x_C<1$, then $\beta<1/4$. Both factors in $j_B/j_A=[(1-5\beta/2)/(1-2\beta)][(1+2\beta)/(1+5\beta/2)]^4$ decrease with $\beta$. Thus $j_B/j_A\ge(3/4)(12/13)^4\simeq0.54452$. The fitted ratio is 0.4375.
2. If $x_C\ge1$, then $x^3(x-1)/(1+x)^4$ increases because its derivative is $x^2(5x-3)/(1+x)^5$. Consequently $j_C/j_D\le(9/8)^3\simeq1.42383$. The fitted ratio is 1.83333.

If each value lies within relative error $e<1$, a ratio can change by at most a multiplicative factor $(1+e)/(1-e)$ in either direction. The smaller error required to meet either necessary bound is 10.90%. This is a lower bound, with no assertion of attainability. Allowing each table entry half a last printed digit still gives a 6.99% floor, and the equal-distance absolute floor remains 0.8625 meV.

## Which conclusion survives larger uncertainties?

The table gives fitted parameters. Its display precision is not a statistical error model. [Figure 2f](https://www.nature.com/articles/ncomms10046#Fig2) shows fitting uncertainties. Use an **illustrative** independent allowance of 0.10 meV per entry to see which conclusions are sensitive. This choice is neither a reconstructed confidence interval nor a joint fit with covariance. The unavoidable equal-distance absolute residual is still at least 0.79 meV. The four-point magnitude test is much less decisive.

To demonstrate this ambiguity, vary $\beta$ numerically and minimize the largest absolute error over $P$ at each trial. Choose two simple nearby pairs of values **after inspecting the data**. The purpose is to exhibit nonuniqueness. Both examples omit N. Neither changes a BHSM parameter.

| $\beta$ | $P$ (meV) | $L/a$ | Template A, B, C, D (meV) | Largest error (meV) | C slope (meV per unit strain) |
|---:|---:|---:|---|---:|---:|
| 0.32 | 15 | 0.884 | 0.746, 0.286, 0.155, 0.186 | 0.0663 or less | +0.723 |
| 2.50 | 230 | 0.316 | 0.710, 0.437, 0.141, 0.105 | 0.0902 or less | −0.714 |

The smaller fitted couplings have large relative errors in these examples. The calculation reports the full residuals. Magnitudes intentionally discard sign information, so passing this loose tolerance gives no evidence of a signed exchange law.

**A discriminator is the direction of change at C.** Under $d\mapsto d(1+\epsilon)$ at fixed $P,L$, away from $x=1$,

$$
 \left.\frac{\partial j}{\partial\epsilon}\right|_0
 = j\,\frac{2x(5-3x)}{(1+x)(x-1)} .
$$

The two examples predict opposite slopes. A reversible bond-extension measurement with the same magnetic state can distinguish these two restricted templates. A physical material can change $P$, $L$, local anisotropy and the coupling pathway as it strains. Those extra responses must enter a comparison with the measured derivative. Establishing the equilibrium site spacing also requires the force and positive relaxed stiffness of the complete material. Positions imposed by atom manipulation cannot establish that minimum.
