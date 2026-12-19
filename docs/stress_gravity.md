# One stress variation can affect light without moving a clock

A static, localized, conserved change in stress can leave the integrated inertia and the entire slow-motion potential unchanged while changing light propagation. The example below isolates the information carried by an oblique ray. It is a consistency check on a possible source for a metric calculation. **No microscopic producer or gravitational field law follows from the example.**

## First specify what moves

Compare stationary configurations with identical observer, clock, parent subtraction and boundary ensemble, in units $c=1$. Include matter, the environment and all supports once. Write $\rho=\delta T^{00}$ and $S_{ij}=\delta T^{ij}$ for their signed difference. Take a symmetric stress tensor, zero rest energy current and $\partial_i S_{ij}=0$ in the weak-field source approximation. The formulas below also apply to individual real Fourier coefficients on the same slice.

The [infinitesimal boost calculation](systems_matter.md) gives the momentum-density response
$B_{ij}=\rho\delta_{ij}+S_{ij}$. A stationary boost has no first-order spatial contraction or change from simultaneity. Only its integral is the total momentum response. For a compact complete source,

$$
 \int S_{ij}\,d^3x=\int\partial_k(x_i S_{kj})\,d^3x=0 .
$$

A subsystem can export stress through its boundary. For instance, take a smooth compact profile $f$ with unit integral. Give the matter variation energy density $6f$ and stress $2fI$, and its supporting environment stress $-2fI$ with zero energy **change**. These are illustrative signed variations, with the dimensionless magnitudes of the [shared cell control](BHSM_SHARED_RESPONSE.md). The expanding cell itself has no assumed static completion.

## Then choose a gravitational comparison

For this check alone use static linearized Einstein gravity in harmonic gauge, flat signature $(-,+,+,+)$ and a decaying response. To first order,

$$
 \Delta h_{\mu\nu}=-16\pi G\left(\delta T_{\mu\nu}
                -\tfrac12\eta_{\mu\nu}\delta T^\alpha{}_\alpha\right).
$$

Set $h_{00}=-2\Phi$. Coordinate-stationary clocks have $d\tau/dt=1+\Phi$ at this order, and slow motion responds to $-\nabla\Phi$. For a zeroth-order null tangent $\ell=(1,n)$ with $|n|=1$, define the **source contractions**

$$
 C=\frac{\Delta\Phi}{4\pi G}=\rho+\mathrm{tr}\,S
     =\mathrm{tr}\,B-2\rho,\qquad
 L_n=-\frac{\Delta h_{\ell\ell}}{16\pi G}
     =\rho+n^\top S n=n^\top Bn.
$$

The trace term drops out of the null contraction. Integrating along a complete straight ray removes the longitudinal Laplacian if endpoint derivatives vanish. The transverse Fourier coefficient of the resulting optical source samples $L_n(k)$ only at $k\cdot n=0$. Converting those coefficients into a timing or deflection signal requires the metric solution, endpoints and observing geometry. These readouts use a tensor metric, with no spherical or negligible-stress restriction from the [separate R1 check](metric_response.md).

| Integrated variation | Boost along an axis | Clock source | Ray source |
|---|---:|---:|---:|
| Matter contribution | 8 | 12 | 8 |
| Support contribution | −2 | −6 | −2 |
| Complete change | 6 | 6 | 6 |

The partial rows are bookkeeping contributions. Each alone fails static conservation. Only the last row supplies an isolated gravitational monopole. Cancellation follows from conservation for every stationary compact total source, independent of these numbers.

## A compact shear hidden from the clock

Add a second admissible stress variation to the support at fixed density. Define $P=|k|^2 I-kk^\top$ in Fourier space. For a constant symmetric seed $Q$ and a real smooth compact spatial profile $\chi$, use

$$
 S_*(k)=\big[PQP-\tfrac12 P\,\mathrm{tr}(PQ)\big]\widehat\chi(k).
$$

This polynomial acts by local derivatives, so the result retains compact support. The identities $Pk=0$, $P^2=|k|^2P$ and $\mathrm{tr}P=2|k|^2$ give exact conservation and zero trace. Also $S_*(0)=0$. Thus the integrated boost response is unchanged and the clock source difference vanishes everywhere. With the same decaying boundary condition the potential difference is zero. This construction is a possible conserved variation. A matter theory still needs to show that it can realize such a stress.

The [saved direction](../artifacts/systems/shared_response.json) in `matter_cycle.same_trace_with_shear` changes $B_{xy}$ by 2 and leaves all diagonal readings fixed. Reuse just its tensor pattern as $Q_{xy}=Q_{yx}=2$ with other entries zero. At $k=(0,0,1)$ choose $\widehat\chi(k)=1$ by scaling an even bump supported where $\cos z>0$. Then $S_*=Q$. The two axial rays along $x,y$ see no change, whereas rays $n_\pm=(3/5,\pm4/5,0)$ see changes $\pm48/25$. A common small multiplier can scale all variations into the weak-field domain.

**These rays must probe the material region.** For a transverse Fourier mode,

$$
 \frac{L_n^*(k)}{|k|^2}=\left[|k|^2(n^\top Qn-\tfrac12\mathrm{tr}Q)
                              +\tfrac12 k^\top Qk\right]\widehat\chi(k).
$$

Here the star denotes the shear difference. The left side is proportional to the projected null metric perturbation. The right side is a polynomial acting on the projected bump. For the decaying full-ray solution it therefore vanishes in position space outside that projected support. This control requires transmitted rays or equivalent internal probes. It supplies no difference for a purely exterior lensing experiment.

## What can be reconstructed

At any nonzero wave vector along $z$, conservation forces $S_{iz}=0$. There are four unknowns. With common normalization, one clock source and two axial null sources give

$$
 \rho=L_x+L_y-C,\qquad S_{xx}=C-L_y,\qquad S_{yy}=C-L_x .
$$

One additional oblique projection completes the inversion,

$$
 S_{xy}=(25L_+-9L_x-16L_y)/24 .
$$

An error at most $\epsilon$ in each source row gives an error at most $25\epsilon/12$ in the recovered shear. A further ray must satisfy $25(L_++L_-)=18L_x+32L_y$. A failure rejects the shared static description or its calibration. These directions refer to a common Fourier mode of one source. A single line of sight generally cannot supply them. Time dependence, rest currents, different metric couplings and uncontrolled boundary terms require a separate analysis.

[Implementation](../src/bhsm/systems/stress_gravity.py) · [Independent tensor tests](../tests/test_systems_stress_gravity.py)

Run `python -B -m pytest -q tests/test_systems_stress_gravity.py` at the repository root.
