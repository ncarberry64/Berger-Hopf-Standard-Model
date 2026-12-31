# How much of the growth can nonlinear feedback cancel?

[Circulation measurements](two_cap_charge.md) · [Passing flow](passing_regions.md) · [Earlier calculation](sixth_balance.md) · [Numerical record](../artifacts/systems/resolution_windows_24.json) · [Matrices](../artifacts/systems/resolution_windows_24.npz)

**The three weak disturbances can slip in phase, but the feedback in this history is too small to stop the growth of any of the three squared contrasts.** Charge density, the electromagnetic field and spatial strain each move farther from the occupied reference on average. These integrals describe changing structure across the moving surface. They do not measure the current of either circulation region, the net charge or the total energy.

## Follow the moving reference

Use the same closed hypersphere, winding-five charged pair and passing distribution as in the [previous comparison](BHSM_SIXTH_BALANCE.md). Follow the normal observers of the prescribed spatial slices. For proper volume $V$ and reference volume $V_0$, set $a_V=(V/V_0)^{1/3}$. Integrate

$$
 C_X=\int |a_V^d X-X_0|^2 \,\frac{dV}{a_V^3}
$$

in the same angular coordinates as the reference. The powers $d$ are 3 for proper charge density, 2 for the orthonormal electric and magnetic fields, and 0 for spatial strain $Q$. The common scale remains free in the equations. Compare consecutive intervals of length $T=2\pi$ in volume-averaged normal proper time $d\tau=\bar N(t)\,dt$. Local observers may accumulate different elapsed times. No ray or seed clock enters the calculation.

The primary order increases from 16 to 24, the auxiliary bases from 24 and 30 to 30 and 38, and the flight grid from $50^2\times72$ to $62^2\times104$. The squared difference starts at second degree. Its sixth-degree term therefore uses [the fifth-order primary response](../artifacts/systems/fifth_return_24.json) and the volume and lapse through degree four. The sixth-order mean field is essential to a separate balance calculation and cannot alter this coefficient.

## Consecutive means from the original start

Let $a^0$ denote the three reference amplitudes and $s=\max_i |a_i/a_i^0|$. The start may contain any nonzero mixture, including a single mode. For a fixed translation $t_0$ in optical time, the signed products on this past-decaying branch transform by replacing each amplitude with $a_i\exp(-iz_i t_0)$. The summed frequencies and conjugate signs give this identity for every product. Thus the two-interval test can start at any such translated slice while the translated amplitudes satisfy its cap. That identity alone does not justify chaining separate proper-time expansions.

For starts with $s\le1/64$, the fastest growing amplitude first reaches the $1/16$ boundary no earlier than $\log(4)/\max_i\Im z_i$ in optical time. The driver uses the sum of absolute nonconstant lapse contributions over the larger box to set a conservative duration for the retained history. At order 24 this gives approximately 195.67 intervals. We take 195 whole intervals. This choice does not bound the omitted dynamics.

For each field compute the [proper-time primitive](../src/bhsm/systems/sixth_proper.py) $P(\tau)$ through degree six, always with the same starting slice, including the corrections for the moving clock endpoint. Form

$$
 A_j=\frac{P(jT)-P((j-1)T)}{T},\qquad D_j=A_{j+1}-A_j.
$$

For the first comparison at $0<s\le1/16$ the [rational bounds](../src/bhsm/systems/sixth_direction.py) permit independent 1% changes to every stored real and imaginary component of $A_1,D_1$ while preserving Hermiticity. For the longer comparison at $0<s\le1/64$ take the binary matrices of the means as given, without a variation allowance. Convert their entries to rationals before subtracting. Certify $A_1>0$ and, for each $j=1,\ldots,194$,

$$
 A_{j+1}-(1+19/10000)A_j>0.
$$

These inequalities for the **same initial amplitudes** imply $A_{195}/A_1>(1.0019)^{194}>1.4452$. The 44.52% lower bound concerns the retained polynomials alone. This is a sequence of analytic integrals of the supplied history. It supplies neither a long finite evolution nor a bound on higher orders.

## Separating feedback from leading growth

Write $D_j=D_{j,2}+D_{j,4}+D_{j,6}$ by degree in the initial amplitudes. For a proposed fraction $f$, test

$$
 f D_{j,2}-|D_{j,4}|-|D_{j,6}|>0.
$$

For the higher degrees take each diagonal difference with the adverse sign, and each off-diagonal pair with the negative sum of its absolute real and imaginary parts times two. This bounds contributions before any cancellation between the two orders. The [calculation](../src/bhsm/systems/resolution_windows.py) covers all ratios on three square faces and minimizes the remaining quadratic in $s^2$. It records unresolved attempts separately. These bounds measure how much higher orders can change the growth of the **squared contrast**. They include changes in the measuring volume and clock as well as the response of the fields.


| Contrast | Upper fraction of leading change, first pair at $s\le1/16$ | Upper fraction, each of 194 pairs at $s\le1/64$ |
|---|---:|---:|
| Charge density | 5% | 5% |
| Electric and magnetic fields | 5% | 5% |
| Spatial strain | 25% | 20% |

The 20% first-pair strain bound at $s\le1/16$ passed at primary order 16. At order 24 the same proof left an unresolved cell on the face dominated by the mode near $-3$, at lower corner $(647,32)/16384$. The next test, 25%, passed. The failed enclosure alone does not supply a physical threshold.

## Numerical checks and contrary evidence

The first two columns give the percentage change between the first two averages. The first launch has all amplitudes at $1/64$ of their references with phases zero. The second has all amplitudes at $1/16$ with phases $(0.4,-0.7,1)$ radians. At the first launch the relative phase $2\phi_3-\phi_1-\phi_2$ of the three carriers drifts by about 0.627 radians by the optical exit estimate of 1229.42. All phases are allowed in the bound.

| Contrast | First launch | Second launch | Change of the degree-six difference matrix from primary 16 to 24 |
|---|---:|---:|---:|
| Charge density | +0.61218% | +0.60290% | 0.565% |
| Electric and magnetic fields | +0.46387% | +0.45705% | 0.556% |
| Spatial strain | +1.25515% | +1.24393% | 0.892% |

The matrix comparison uses the Frobenius norm of the difference divided by the older norm, after multiplying both indices by the corresponding amplitude products. The weighted change can be small while an individual coefficient changes sign. At order 24 the polynomial controls with only the mode near $-3$ show both limitations.

- At $s=0.27$ the strain change is $-0.02892\%$, compared with $-0.07526\%$ at order 16. The contributions to the change are $+1.213\times10^{-16}$, $+4.191\times10^{-16}$ and $-5.608\times10^{-16}$. The sixth term exceeds the combined earlier terms.
- **The earlier uncapped charge and electromagnetic inequalities do not survive refinement.** At $s=1/2$ both polynomial means start positive but the changes are $-0.2532\%$ and $-0.2315\%$, respectively. For this same preparation the first polynomial mean of squared strain is negative, $-2.276\times10^{-12}$. An actual squared contrast cannot be negative. This control disproves the extension of the older polynomial signs to the refined coefficients and shows why the apparent turnover cannot support a physical claim.

The tests leave a later nonlinear saturation, a different preparation, and the long-term survival of both circulation regions open. The [independent formation test](joint_allowance.md) starts from different data. No transfer between those histories or additional reservoir is assumed.

## Reproduction

With the [fifth-order coefficients](../artifacts/systems/fifth_return_24.npz) present, run the [driver](../scripts/bhsm_resolution_windows.py) and [independent controls](../tests/test_systems_resolution_windows.py) from the checkout.

~~~powershell
$env:PYTHONPATH="src;."
$env:OMP_NUM_THREADS="1"
$env:OPENBLAS_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
python -B scripts/bhsm_resolution_windows.py --check
python -B -m pytest --noconftest -q -p no:cacheprovider tests/test_systems_resolution_windows.py
~~~

The driver checks the earlier quadratic and quartic matrices, the fifth-order history digest and the archived results. The tests include an analytic nonuniform clock, an adverse intermediate interval despite net growth, and canceling higher terms. The controls distinguish binary polynomial inequalities from physical accuracy. No empirical comparison is used.
