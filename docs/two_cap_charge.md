# Charged circulation on the moving hypersphere

**Both regions keep their signed occupation and their direction of current throughout the weak test. The nonlinear response slows the decline in their combined current but cannot cancel it.** The decline is tiny compared with the occupied current. Its sign survives independent changes of the three phases and strengths. Persistence over a finite time and recovery of the organized pattern remain different questions.

[Occupied background](electron_profile.md) · [Fourth-order response](fourth_mean.md) · [Sixth-order comparison](sixth_balance.md) · [Formation constraint](overlap_budget.md) · [Quartic data](../artifacts/systems/two_cap_charge.json) · [Sixth-degree data at primary order 16](../artifacts/systems/tc_six_16.json) · [Primary order 24](../artifacts/systems/tc_six_24.json)

## What changes at higher resolution

Use the prepared, past-decaying history at checkpoint `97edf50f`. It contains the winding-five occupied pair, the electromagnetic and geometric responses and the passing paths on one closed hypersphere. No source is added. This calculation addresses the charged component of circulation. The moving pressure and momentum of the neutral paths require separate measurements. The earlier trial of initially overlapping columns has a different preparation.

Integrate the signed occupation and the current along each positive unit angular tangent over the two regions. On the stationary comparison the narrower pair has charges $+0.46827808$ and $-0.46827808$ and currents $+0.45742796$ and $+0.45742796$. The missing column has the opposite occupation sign and opposite motion, so its signed current has the same sign in the other angular direction. These signs use the added-minus-missing convention. They do not identify a physical electron.

Start at one sixteenth of each reference magnitude, with independent phases $(0.4,-0.7,1)$ radians. Compare two successive averages over $2\pi$ of volume-averaged normal proper time. Each change below is the second mean minus the first. The final column gives the percentage of the **quadratic decline in the sum** canceled by higher orders.

| Primary order | Degree | High current change | Low current change | Decline canceled |
|---:|---:|---:|---:|---:|
| 16 | 4 | $-1.91569\times10^{-9}$ | $-6.76690\times10^{-10}$ | 3.139% |
| 24 | 4 | $-1.91979\times10^{-9}$ | $-6.76406\times10^{-10}$ | 3.170% |
| 16 | 6 | $-1.91771\times10^{-9}$ | $-6.77282\times10^{-10}$ | 3.042% |
| 24 | 6 | $-1.92182\times10^{-9}$ | $-6.76995\times10^{-10}$ | 3.072% |

At degree six and primary order 16 the two absolute occupations together decrease by $2.01849\times10^{-9}$. The current deficit relative to the stationary sum increases from $5.20754\times10^{-7}$ by $2.59499\times10^{-9}$. That is a 0.498% increase **in the deficit**. At primary order 24 the combined absolute occupation falls by $2.02306\times10^{-9}$. The current deficit starts at $5.22736\times10^{-7}$ and grows by $2.59881\times10^{-9}$, or 0.497% of the initial deficit. This change is 2.84 parts per billion of the stationary combined current.

All four individual readings stay within ten parts per million of their stationary values throughout the first two intervals in the retained polynomials, including the wider pair, even with arbitrary starting phases and smaller magnitudes.

A partner can strengthen. Exciting only the mode near frequency $-3$ at one sixteenth of its reference raises the lower current by $3.57\times10^{-12}$ at degree six and primary order 16 on the narrow cut. The corresponding gain at primary order 24 is $3.86\times10^{-12}$. The high current falls by more. Neither individual change measures the total charge of the hypersphere.

## Two geometric cuts and a flux check

Use the [normal frame of the deformation solve](deformation_solve.md). The latitude is $y=|z_1|^2$. The angular average of proper volume per $dy$ is $W=\langle s^3\rangle$ in units of $2\pi^2R^3$. Normalize both angular integrations to one. The high cap starts at $b=0.900052642116$ and the low cap ends at $1-b$. Repeat with $b=0.800105284232$ in place of the narrow cut. For each pair, require each cap to enclose its own stationary fraction of the **instantaneous** total volume. The two boundaries move independently. They follow a choice of latitude surfaces on the prescribed slicing. They need not follow matter, extrema or the actual gradient peaks.

For the signed spinors let $q$ and $\mathbf j$ be the [densitized normal charge and spatial current](deformation_spin.md) from the Pauli bilinears. The spinors already absorb the volume factor. With symmetric spatial coframe $s e^{Q/2}$, the measured tangential current per reference volume on axis $i$ is

$$
j_{\parallel i}=\frac{(e^{Q/2}\mathbf j)_i}{\sqrt{(e^Q)_{ii}}}.
$$

Take $\phi$ on the high cap and $\psi$ on the low cap. This is a volume integral of a projected current. Transport across a moving boundary uses a different component. For optical lapse $1+h$, shift $\beta$ and increasing radial direction $r$, the densitized flux is

$$
F^y=2\sqrt{y(1-y)}\left[(1+h)(e^{-Q/2}\mathbf j)_r-\beta_r q\right].
$$

Angular averaging follows all products, including conjugate sidebands. For a boundary $b+\delta(t)$ put $\sigma=-1$ on the high cap and $+1$ on the low cap. A profile $f$ contributes its integral up to the fixed edge plus

$$
\sigma\left(\delta f+\tfrac12\delta^2\partial_y f+\tfrac16\delta^3\partial_y^2 f\right)_b
$$

through degree six, since the angular mean starts changing at degree two. Solve first for $\delta$ from the volume condition at each degree. Use this same displacement for charge and current. Independently compare the derivative of integrated charge in optical time with $\sigma\langle \dot\delta q-F^y\rangle_{b+\delta}$. Flux and derivative agree at degree six and primary order 16 to better than $7\times10^{-9}$ in the ratio of absolute coefficient sums weighted at the maximal magnitudes and final optical time. At order 24 the largest such ratio on the four cuts is $2.23\times10^{-10}$ rounded up. That ratio bounds an aggregate residual, with no claim of relative accuracy near an instantaneous zero of flux. The whole signed charge residual stays below $3\times10^{-14}$ in the same weak calculation.

Both primary orders use 112 latitude nodes. The counts for induced geometry and matter rise from $(24,30)$ to $(30,38)$. The Legendre projection removes the known square root of $y$ or $1-y$ in the tangent before interpolation and restores it on the region. Repeating with 68 and 96 functions and corresponding quadratures changes the weighted integrated optical coefficients by less than $10^{-16}$. This checks regional integration on the saved fields. Re-solving the fields at higher order changes the answer much more. Neither comparison certifies continuum convergence.

## Free phases and elapsed time

Write $N=\langle(1+h)s^4\rangle/\langle s^3\rangle$ using whole-slice reference averages here. The [proper-time primitive](../src/bhsm/systems/sixth_proper.py) integrates the excess using $N\,dt$ at fixed proper ages. Its moving endpoint includes the quadratic and quartic parts of $N$ when needed. For instantaneous bounds put $t=\tau/N_0$ and $B_k(t)=\int_0^tN_k\,dt'$. The optical endpoint corrections are $d_2=-B_2/N_0$ and $d_4=-(B_4+N_2 d_2)/N_0$. The sixth-degree term for an observable with stationary reference is $C_6+d_2 C_4'+d_4 C_2'+d_2^2 C_2''/2$. Bound each coefficient by its magnitude times the largest allowed products of the growing modes. The resulting sums cover all earlier ages. The mean lapse through fourth degree stays positive and so does the angular mean of proper volume density on all quadrature nodes in the two-interval test. These checks do not establish positivity of every local optical intensity.

Define a loss as the stationary magnitude less the proper-time mean magnitude. Use it for the high cap and for the sum of magnitudes across the pair. The instantaneous bounds keep each sign fixed. The signed temporal products yield Hermitian forms for these losses. For both current and occupation let $L$ be the first loss and $D_k$ the degree $k$ contribution to the further loss by the second interval. Write $D_6=0$ at degree four. At every nonzero choice with $|a_i|\le a_i^{\rm ref}/16$ the checks give

$$
L>0,\qquad D_2+D_4+D_6>0.001L,\qquad
-D_4>|D_6|,\qquad 5(|D_4|+|D_6|)<D_2.
$$

Thus the combined nonlinear correction always opposes the decline in the high and summed readings here. Its magnitude stays below one fifth of the quadratic decline. There is no corresponding universal sign for the low cap.

The [coefficient bounds](../src/bhsm/systems/sixth_direction.py) vary each real and imaginary matrix component independently by 1% of its magnitude. Write each normalized amplitude as radius times a direction on a face of the unit cube. Bound off-diagonal terms adversely over all phases. Use rational arithmetic on the computed binary inputs to cover the three faces, testing all choices of signs for the last inequality. For the gain inequality divide by the fourth power of the radius and test the two endpoints in squared radius on each rectangle. The recorded floors refer to these rescaled forms. A variation of coefficients is a sensitivity test. The omitted higher degrees have no established bound.

## How long the readings persist

With starting magnitudes up to one sixty-fourth of reference, the earliest possible crossing of one sixteenth comes after 195 full intervals. The [successive-interval calculation](../src/bhsm/systems/resolution_windows.py) integrates from the same original time, preserving every phase advance. At both widths the first loss is positive and each of the 194 later increases exceeds 0.1% of the preceding loss for the high and combined readings, for all nonzero mixtures in that smaller box. This test uses the computed matrices without the separate 1% variation. At primary order 16 and degree six with zero starting phases and the full smaller launch the narrow pair's current deficit rises from $3.292\times10^{-8}$ to $1.489\times10^{-7}$. At order 24 the corresponding values are $3.305\times10^{-8}$ and $1.491\times10^{-7}$. Each individual occupation and current stays within three parts per million of its stationary value over those 195 intervals in the retained polynomials. A later turnover, the preparation of the occupied state, and indefinite persistence remain open.

## Reproduction

Run in the research checkout with the archived lower-order fields and one BLAS thread. The second driver uses the full fifth-order response and the actual solved sixth mean, including the charged columns and all 55 independent temporal products.

```powershell
$env:PYTHONPATH="src;."
$env:OMP_NUM_THREADS="1"
$env:OPENBLAS_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
python -B scripts/bhsm_two_cap_charge.py --check
python -B scripts/bhsm_tc_six.py --primary 16 --check
python -B scripts/bhsm_tc_six.py --primary 24 --check
python -B -m pytest --noconftest -q -p no:cacheprovider tests/test_systems_two_cap_charge.py tests/test_systems_tc_six.py
```
