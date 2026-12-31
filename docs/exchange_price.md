# Which level interactions still cost energy?

[Level exchange](BHSM_LEVEL_EXCHANGE.md) · [Trajectory reader](../src/bhsm/systems/exchange_levels.py) · [Work calculation](../src/bhsm/systems/exchange_price.py) · [Checks](../tests/test_systems_level_exchange.py)

**The strongest remaining pairs share the same lower level.** The calculation resolves the actual transfer of population first. It then asks a separate question about the work the parent would spend if each measured momentum and pressure waveform continued periodically.

## Follow both free signs and both blocks

Expand the single normalized column of the reflected pair in the massless reference basis. With $E$ diagonal, the full charged equation is
$$
 i\dot c=(E+\textstyle\sum_h V_h)c,\qquad
 I^h_{ij}=2\operatorname{Im}(\bar c_i V^h_{ij}c_j),\qquad
 \frac{d}{dt}|c_i|^2=\sum_{h,j} I^h_{ij}.
$$
The seven real symmetric interactions are the mass term, electric constraint, transverse magnetic field, first and second angular shifts, diagonal strain and shear strain. The angular shifts include the angular contribution to the scalar potential. Each strain includes its direct vertex, the magnetic correction and the scalar stress derivative. They are evaluated along the [same motion](preparation_dynamics.md) using the actual fields. Their sum reconstructs the charged derivative to within $3.7\times10^{-15}$ on the recorded grid.

Each current is antisymmetric in $i,j$. The integrated change of the pair's free energy $2c^\dagger E c$ from one unordered pair is $2(E_i-E_j)\int\sum_h I^h_{ij}\,dt$. The saved upper triangles use the order in `levels`. The first block is in energy order, the second uses the same radial basis with reversed energy signs. Neither occupation nor power needs to be monotone.

| Interaction | Change in weight at +6.5 | Change in free pair energy |
|---|---:|---:|
| Reflected angular flow | +0.073409 | −0.524245 |
| Transparent angular flow | +0.001051 | −0.021395 |
| Diagonal pressure | +0.000804 | −0.017396 |
| Shear pressure | +0.001518 | −0.006380 |
| Electric constraint | −0.004938 | +0.000030 |
| Transverse field | +0.003183 | +0.000056 |
| Mass term | below 0.000001 in magnitude | below 0.000001 in magnitude |

The largest net transfers to +6.5 came from +8.5 (0.056348) and +10.5 (0.015344). Meanwhile +10.5 gained 0.014157 from +12.5. Its population **increased** over the new window despite losing weight to +6.5. The negative levels also exchanged weight, with 0.013020 moving from −11.5 to −9.5. The free energy change of −0.569328 includes reversible exchanges. The [conserved budget](BHSM_LEVEL_EXCHANGE.md#check-all-three-balances) counts the field and interaction energies separately.

## A work measure for joint interference

Use the normalized positive Fourier coefficient over each consecutive $T=2\pi$ interval. At $n=2,4,\ldots,14$ collect the seven full angular source components and two raw shear pressures in $Y_n$. Construct $L_n$ by factoring the [angular cost](exchange_limit.md#why-this-is-exactly-the-vanishing-cost-test) with its positive eigenvalues and adjoining the independent [shear row](exchange_shear.md) at two and four. Thus
$$
 \mathcal C=\sum_n\|L_nY_n\|^2 .
$$
This is the work lost per trip in a periodic response to those prescribed sources. It tests the channels that mix. Other conditions still apply to the transparent field, diagonal pressure, Maxwell motion and charged equation. Actual transient loss comes from the two cut traces. In 72 of the 144 trips the periodic estimate was larger than actual loss and in 72 it was smaller.

Let $O$ collect the seven angular and two direct shear matrices in the reference basis. For $E_i-E_j=n$, record $z_{ij}=2[\bar c_i c_j]_n$, where brackets denote the normalized complex coefficient. Its magnitude measures the part of that pair which keeps time with the gap over a flight. The factor two counts the reflected pair. Define $A_{ij}=L_n O_{:,ij}$. The split
$$
 L_nY_n=\sum_{E_i-E_j=n} A_{ij}z_{ij}+R_n+F_n
$$
is exact for the measured coefficients. Here $F_n$ is the Maxwell correction after applying $L_n$. The remainder $R_n$ contains all bare terms at frequency $n$ from products with other gaps, including modulated populations. All 42 levels are retained. The complex vectors must be added before squaring. The stored `isolated` and `coherent` entries for the largest term are its squared norm and its real inner product with the whole output. The latter assigns interference to both contributors and can have either sign.

| Cycles per trip | Sum of periodic costs | Lower bound after retiming |
|---:|---:|---:|
| 2 | 0.2801261 | 0.0933238 |
| 4 | 0.1918194 | 0.0639243 |
| 6 | 0.0543348 | 0.0266037 |
| 8 | 0.0069161 | 0.0023642 |
| 10 | 0.0015552 | 0.0008736 |
| 12 | 0.0001781 | 0.0000733 |
| 14 | 0.00000177 | 0.00000017 |

## Can the phases cancel everything?

Take real columns $b_j=A_j|z_j|$ indexing all pairs at that gap. For any real unit vector $u$ and any chosen column $p$, projecting the complex sum and applying the reverse triangle inequality yields
$$
 \|L_nY_n\|\ge
 \left[ |u^Tb_p|-\sum_{j\ne p}|u^Tb_j|-\|R_n\|-\|F_n\| \right]_+ = d_n .
$$
Every product phase can vary independently in this bound, even when the resulting phases could not come from one charged column. Both correction vectors can point anywhere with at most their measured norms. The magnitudes $|z_j|$ stay fixed. A change of phase *during* a trip that alters a coherent magnitude or increases a correction falls outside that constraint.

For a useful witness choose the largest column and fit it by the others with real coefficients between −1 and 1. Normalize the residual and evaluate the displayed inequality directly. A zero residual gives the trivial bound. Validity depends only on the projections, independently of the quality of the fit. In particular the optimizer makes no choice in the actual time evolution.

The sum of $d_n^2$ was above 0.001138 on every trip, and at least 26.0% of the respective periodic cost. Over the whole set the lower bounds sum to 0.187163. At trip 432 alone the bound was 0.0011544 against a periodic cost of 0.0024899. These are estimates from the recorded coefficients. They are **not** a lower bound on future losses or on the transient trajectory.

If the dominant product alone shrinks with the other magnitudes and corrections capped at their measured values, it must lose at least a fraction $d_n/|u^Tb_p|$ to allow zero. For trip 432 that is **79.5%** of the coherent magnitude for (+8.5,+6.5), **77.4%** for (+10.5,+6.5) and **86.5%** for (+12.5,+6.5), each at its own frequency. Other ways to pass the inequality include increasing competing terms or spreading the products across frequencies. Passing it alone does not construct a solution.

The [finite-budget result](exchange_limit.md) makes this test informative beyond the measured window. The sum of periodic costs must tend to zero under its assumptions. Therefore the pattern of present magnitudes and small corrections cannot last unchanged. That is a restriction on the dynamics, with no prescribed time of arrival or selected pair.
