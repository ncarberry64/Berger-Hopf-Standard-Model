# A measured pressure path from lattice spacing to magnetic field in DTN

[Spacing question](BHSM_KNOT_SPACING.md) · [Calculation](../src/bhsm/systems/dtn_response.py) · [Checks](../tests/test_systems_dtn_response.py)

**Compressing the chain direction raises the field needed to saturate this material.** The two measured slopes determine one combination of local anisotropy and exchange. Even exact knowledge of that combination would allow infinitely many choices of the two terms.

## Work backward from the upper critical field

For the tetragonal nickel compound DTN, [Povarov et al., Figs. 2 and 6 and the saturation relation](https://www.nature.com/articles/s41467-024-46527-x) report a pressure derivative of the lattice parameter $c_P=-0.038\pm0.003$ Å/kbar at 1.8 K and of the upper critical field $b_P=+0.78\pm0.03$ T/kbar below the structural instability, with $b=\mu_0 H_{c2}$. Combine the low-temperature slopes as effective measurements along one hydrostatic path. This assumes the diffraction derivative represents the critical-field regime.

Express the single-ion anisotropy $D$ and exchanges along and across the chains $J_c,J_a$ in kelvin, dividing the energy parameters by $k_B$. With $\gamma=\mu_B/k_B=0.67171381472$ K/T from [NIST CODATA](https://physics.nist.gov/cgi-bin/cuu/Value?mubskk), the model gives

$$
 g\gamma b=D+4J_c+8J_a,\qquad
 \frac{d(D+4J_c)}{dc}\bigg|_{\rm path}
 =\frac{\gamma(g b_P+b g_P)-8(J_a)_P}{c_P}.
$$

Following [the paper's reduction, Eqs. 3–4](https://arxiv.org/pdf/2306.15450#page=4), take $g=2.26$ constant and neglect the change in $J_a$. The required change is **+1.184 K/kbar**, or **−31.16 K/Å** of the lattice parameter. Combining the quoted slope endpoints gives −35.13 to −27.77 K/Å. These are sensitivity limits with fixed $g$ and $J_a$, without a covariance model or an accuracy guarantee. The path can include internal atomic rearrangements. This derivative does not hold all other structural coordinates fixed.

## Try the previous coefficients

The [published supplement, pp. 6–7, section VI C](https://pmc-oa-opendata.s3.amazonaws.com/PMC10940708.1/41467_2024_46527_MOESM1_ESM.pdf#page=6) quotes the earlier zero-pressure magnetostriction comparison and a pressure-constrained model. Use its signs for both. Multiplying the combined length slope by $c_P/(g\gamma)$ returns a field slope.

| Effective derivatives $(D_c,(J_c)_c)$ in K/Å | Combined K/Å | Reconstructed T/kbar |
|---|---:|---:|
| Earlier comparison $(0,-2.5)$ | −10.0 | +0.250 |
| Pressure model $(-4.1,-6.5)$ | −30.1 | +0.753 |

**Sign check.** [Zapf et al., p. 4](https://paul-egan.com/wp-content/uploads/2013/09/2008-direct-measurement-of-spin-correlations-using-magnetostriction.pdf#page=4) print 2.5 K/Å for the exchange derivative, while the 2024 supplement quotes −2.5. Inserting +2.5 literally gives −0.250 T/kbar. The comparison of magnitudes survives either sign. Do not infer an orientation or adopt a signed microscopic law from the earlier number without resolving that difference.

The earlier assignment accounts for roughly a third of the measured central slope under these transfer assumptions. The pressure model uses the critical field among its constraints. Its agreement tests internal consistency. Its quoted uncertainties of 0.7 and 0.3 K/Å are correlated through the fit and the shared length scale. Any shift $(-4t,t)$ of the two derivatives leaves this field unchanged. A second observable with a different sensitivity, such as the pressure-dependent excitation spectrum, is needed to separate them. The result constrains the energy of the coupled ionic and electronic system. It cannot identify a width of an isolated excitation or assign these coefficients to a BHSM knot.

## Check the elastic conversion separately

[Zapf et al., Fig. 5](https://paul-egan.com/wp-content/uploads/2013/09/2008-direct-measurement-of-spin-correlations-using-magnetostriction.pdf#page=3) list room-temperature stiffnesses $(C_{11},C_{12},C_{13},C_{33})=(26.1,15.3,12.4,14.2)$ GPa using tetragonal $C_{13}=C_{23}$. The [earlier manuscript, Table I and Eq. 9](https://arxiv.org/pdf/0705.0365#page=4) distinguishes these inputs from a $7.5\pm0.7$ GPa estimate extrapolated to zero temperature. At room temperature the free-transverse Young modulus from the printed tensor is $C_{33}-2C_{13}^2/(C_{11}+C_{12})=6.77$ GPa.

Both [supplemental Eq. S.21 in the preprint](https://arxiv.org/pdf/2306.15450#page=15) and [the journal supplement, p. 6](https://pmc-oa-opendata.s3.amazonaws.com/PMC10940708.1/41467_2024_46527_MOESM1_ESM.pdf#page=6) give the hydrostatic to uniaxial modulus ratio

$$
 \frac{|\Delta P/(\Delta c/c)|}{E_{zz}}
 =\frac{C_{11}+C_{12}}{C_{11}+C_{12}-2C_{13}}
 =\frac{41.4}{16.6}\simeq 2.494.
$$

The same paragraph prints 4.76. That number does not follow from the listed stiffnesses. Applying the listed ratio unchanged to the reported $23.1\pm1.7$ GPa gives $9.26\pm0.68$ GPa, propagating only the latter spread, whereas the paragraph gives $4.9\pm0.4$ GPa. The true low-temperature ratio would require a matched stiffness tensor. The discrepancy remains an arithmetic and transfer caution. The field inversion above uses the measured $dc/dP$ directly and bypasses this conversion.
