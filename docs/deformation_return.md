# How the changing shape acts back on the excitation

[Result](BHSM_DEFORMATION.md) · [Quadratic solve](deformation_solve.md) · [Calculation](../src/bhsm/systems/deformation_return.py) · [Audit](../src/bhsm/systems/deformation.py) · [Tests](../tests/test_systems_deformation.py)

## Which contributions can change the timing?

A quadratic product has even total angular parity. To return to the first harmonic $A=(1,0)$ requires three first-order waves, or a first-order wave $i$ and the induced shape $j=A-i$. As $i$ ranges over $\pm A,\pm B$, the latter pairings use the mean, the first double, the difference and the sum. The second double enters the exchanged calculation. Both axes were solved directly through second order. Only the first-axis fundamental is solved at third order. The other axis follows by exchange on the symmetric branch. Cubic harmonics such as $(3,0)$ and $(2,1)$ cannot feed this coefficient at the same order.

Start from the [archived third-order force](timing_feedback.md#reuse-the-forced-solution). Subtract its [partial normalization and fixed-background Maxwell contributions](timing_charge.md), leaving the original purely optical force. The new occupied components and electromagnetic fields now supply those effects. Calculate the gravitational, moving-frame and Maxwell gradients for the first-order triples and the first-order waves paired with the solved shapes. This uses derivatives of the action through order four. The same repeated-argument divisors apply as in the [quadratic solve](deformation_solve.md).

## Redirect the existing population

The earlier optical force already includes the change in population driven by two first-order waves. In the following cross term $I_j$ denotes only the **linear** brightness induced by the new quadratic geometry. For unit reference velocity $v$ put
$$
 u_i=Q_i v,\quad l_i=-v^T u_i/2,\quad V_i=h_i+l_i-b_i\cdot v,
 \qquad l_{ij}=u_i^T u_j/2-l_i l_j,\quad
 V_{ij}=l_{ij}+h_i l_j+h_j l_i.
$$
The two orders of matrix multiplication in the expansion of $\exp(-Q)$ give equal contractions. With the [same transport operator and retarded division](timing_kinetic.md) as before,
$$
 I_j=\mathcal R_2\mathcal B(I_0,V_j),\qquad
 I_{ij}=\mathcal R_3\big[\mathcal B(I_i,V_j)+\mathcal B(I_j,V_i)+\mathcal B(I_0,V_{ij})\big].
$$

Writing $L=(v^T\exp(-Q)v)^{1/2}$, the cross term in the lapse row $IL$ is $I_{ij}+I_0l_{ij}+I_i l_j+I_j l_i$. The shift row is $-I_{ij}v$. Use the same cross coefficient of $I(1+h)\partial_Q(L^2)/(2L)$ in the tensor row. These terms contribute to the force once. In the density readout also include the new $I_{ij}$ and the change of the linear response to the cubic geometry, keeping the archived direct brightness contribution.

## Test the unused spatial equation

Eliminate the scalar potential and longitudinal electric displacement in each known gradient before returning to the original normalization. For a scalar eigenvalue $L_s>0$ and the two source rows $f_V,f_L$ this adds
$$
 \delta D_L=\lambda f_V/\sqrt{L_s},\qquad
 \delta V=(\delta D_L+\lambda f_L)/\sqrt{L_s}.
$$
Couple both corrections back to the other gradients. With $z_3=\nu+3i\sigma$, solve
$$
 (z_3\mathcal G-\mathcal H)x_3=f_3,\qquad
 D_3=R(z_3)x_3+\gamma s_{u,0}.
$$
Here $s_{u,0}$ is the direct cubic scale gradient in the row held out at the first harmonic. Test $D_3$ by the [saved transpose pairing](timing_feedback.md#reuse-the-forced-solution) as well as by reconstructing the physical fields and substituting in the original equations. The unused row is never used to set the sources.

Contributions to $D_3$ on the finest grid, rounded individually, are as follows. The archived path term excludes the two replaced matter terms, so it differs from the earlier total.

| Contribution | Real | Imaginary |
|---|---:|---:|
| Archived path return | −1.91083e−5 | +6.54199e−4 |
| Other direct triples | +5.55255e−9 | +4.98675e−9 |
| Mean with first wave | −1.58798e−4 | −1.33314e−3 |
| Difference with second wave | +3.31891e−6 | +5.46849e−6 |
| Double with reversed first wave | +1.76509e−4 | +6.77555e−4 |
| Sum with reversed second wave | −1.92787e−6 | −4.09283e−6 |

Keep the first-order projection fixed. Vary the scalar count, upper Jacobi row, flight quadrature per variable and half-period samples together. The rate columns are the imaginary parts of the corrections per squared amplitude.

| Orders | Magnitude of unused row | Charged | Boundary | Aligned density |
|---|---:|---:|---:|---:|
| 8, 16, 36, 48 | 8.08e−5 | −1.37388 | −1.35902 | −5.43869 |
| 18, 24, 42, 56 | 7.66e−11 | −1.27177 | −1.25736 | −5.39136 |
| 24, 30, 50, 64 | 1.75e−10 | −1.27177 | −1.25735 | −5.39137 |

The final change in each real or imaginary rate component is below $10^{-4}$. The dipole residual is small but nonmonotone. The finest retained pencil residual is $5.30\times10^{-13}$, the independently restored Maxwell and spin rows are below $3.55\times10^{-10}$ and the two evaluations by direct and transpose pairing agree within $2\times10^{-17}$. These are numerical checks in the specified projection. They supply no continuum error bound.

## Is there a common stopping amplitude?

For each signal $d=d_1 e^{-izt}[1+(d_3/d_1)a^2+O(a^4)]$, with $\dot a=\sigma a$, measure
$$
 i\dot d/d=z+\kappa_d a^2+O(a^4),\qquad \kappa_d=2i\sigma d_3/d_1.
$$
The three coefficients are $-0.202782-1.271765i$ for the leading charged component, $-0.251456-1.257353i$ for the [proper circumference](deformation_marker.md), and $1.641455-5.391375i$ for the density projected on its first-order direction. On exchanging the axes the real shifts reverse. For the circumference the calculation includes the cubic displacement of the charge zero and the change in the tangent along the loop. For the charge integrated up to the moving cut the bulk coefficient is −0.464837 and the displacement contributes +0.150296, giving −0.314540 per $a^2$.

Linear growth is positive. All three first corrections to growth are negative. Their separate formal zeros $\sqrt{-\sigma/\operatorname{Im}\kappa_d}$ are 0.02978, 0.02995 and 0.01446. The relative signal for the circumference and the aligned flow has a correction of magnitude
$$
 a^2|\kappa_{\rm boundary}-\kappa_{\rm flow}|/(2\sigma).
$$
This reaches unity at 0.02227 and 1.81 at the apparent boundary zero. The cubic approximation has lost the ordering needed to infer recovery there. This diagnostic does not bound the neglected terms even at smaller amplitudes. The [older transport series](timing_series.md) isolates one contribution and cannot supply the missing coupled orders.

For a smooth constrained evolution with this growing tangent, a higher-order term cannot reverse the linear instability arbitrarily close to the stationary point. Existence of that reduction for the full constraints and recovery toward a different finite-amplitude state remain separate questions.

## Resume from the fields

From the repository root with `src` on the Python path, restore the [finest record](../artifacts/systems/deformation.json) without a new search or a new solution of the five sectors.

```python
import json
from scripts.bhsm_deformation import ROOT, OUTPUT, inputs
from bhsm.systems import deformation as d

fine = json.loads((ROOT / OUTPUT).read_bytes())["results"]["scan"][-1]
run, sol, third = d.resume(inputs(), fine)
marker = d.deformation_marker.marker(run, sol, third)
```

Each sector stores the unscaled field coefficients, the signed Jacobi coefficients for both sides of both columns, and the projected path load. Complex entries are real and imaginary pairs. The third-order record stores the physical first harmonic, the condensed force with the zero path block omitted, and the direct scale entry. The restart reproduces the geometric measurements. A higher-order flight calculation needs the angular brightness arrays reconstructed from the transport law, since the saved load projections alone cannot determine them.

The next test needs either a constrained finite-amplitude evolution or the remaining cubic angular sectors followed by the coupled fourth-order response and fifth-order return. Track both angular momenta, energy, signed norms, the moving zero and the independent spatial equations together. Test recovery from perturbations of any candidate bounded motion before identifying it with encapsulation.
