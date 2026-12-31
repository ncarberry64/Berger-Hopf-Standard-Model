# Finite resonant transport and constrained field response

[Results](BHSM_FINITE_INDUCTION.md) · [Solver](../src/bhsm/systems/finite_induction.py) · [Local comparison](../src/bhsm/systems/finite_comparison.py) · [Tests](../tests/test_systems_finite_induction.py) · [Cases](../scripts/bhsm_finite_induction.py) · [Restart](BHSM_CONTINUE.md#continue-with-finite-induction)

## What is being evolved?

Start at 60f37f70, with the same signed charged state, stationary optical intensity $F$, reference metric and inherited 1432-trip history. No empirical values enter the solve. The three poles have the same spatial azimuthal index $(1,0)$ and integer carriers $k_j=1,-3,-1$. Time is surface optical time, normalized as in [the previous calculation](induction_passage.md). The local conversion uses the responding lapse. Energies and work use the same canonical gauge, reference volumes and dimensionless normalization as [the shear calculation](replacement_balance.md). The neutral population is a representation of replacing spacetime in this conditional model.

Separate the carrier phases from the spatial field. Use the original canonical ratios $p=X+Y$, $q=X-Y$, and flight angle $\tau$ in a frame translating at unit background speed. The independent angles are $\theta_\pm=\alpha\pm\tau$. The cyclic second longitude drops out. For a Fourier index $(a,b)$ write $m=a+b$, $l=a-b$. The three indices with $(m,l)=(1,k_j)$ are $(1,0),(-1,2),(0,1)$ in the two angles. The Hamiltonian in this frame retains

$$
 H_{\rm res}=P U,\qquad U=2\Re\sum_j (V_j g_j)(p,q,t)e^{i(\alpha+k_j\tau)}.
$$

Each vertex $V_j$ is the $k_j$ Fourier coefficient of $h-\beta\cdot v-Q(v,v)/2$, integrated along reference orbits by quarter-period symmetry. The columns include the original pencil scaling. The vector $g_j$ extracts lapse, shear and shift from the evolving field column $w_j$. Multiplication by the physical carrier $e^{-ik_jt}$ returns its surface time dependence. The other optical harmonics retain their linear response in the original equations. Keeping just the resonant nonlinear interactions is an averaging approximation. It omits rapid beats, other spatial field harmonics and nonlinear metric vertices in the single-ray Hamiltonian. No estimate of their total remainder is assumed.

## Transport and positivity

For the same surface Hamiltonian and collisionless law as the [single-ray check](induction_leg.md), the advection velocity in $(\tau,\alpha,p,q)$ is
$$
 v_U=(U-pU_p-qU_q,\ U_p+U_q,\ pU_\tau-U_\alpha,\ qU_\tau-U_\alpha).
$$
The transported brightness satisfies
$$
 \partial_t I+v_U\cdot\nabla I=-4U_\tau I .
$$
This is an Eulerian solution of the characteristic equation. Along each trajectory $I_f=I_i(P_f/P_i)^4$ and the reduced volume changes by $(P_f/P_i)^{-3}$. It permits no reset by an outside source. The conserved inventory is $\langle I^{3/4}\rangle$. This invariant and the conserved second angular momentum $\langle Y I\rangle$ are separate tests of discretization. A negative sample invalidates the physical interpretation of that approximation from that point onward.

Use Legendre quadrature on the square of reference actions. The angular fields are real Fourier series with indices in $[-B,B]^2$. Convolution is by exact index shifts inside the retained band. Factoring out $(1+p)^{(a\bmod 2)/2}(1-p)^{(b\bmod 2)/2}$ and the analogous $q$ factors gives the differentiation matrices from the [earlier kinetic calculation](../src/bhsm/systems/timing_kinetic.py). This handles the poles of the angular coordinates without treating them as reflecting walls.

Three representations test the same transport law.

* Direct intensity evolves $I-F$ with all retained advection terms. No Taylor series in launch amplitude or clipping is used.
* Log intensity evolves $L=\log(I/F)$ with source $-4U_\tau-v_U\cdot\nabla\log F$. Positivity alone is insufficient. Changes of the projected mean energy and angular momentum in the log-only run are too large for precise sector accounting.
* Mean and log contrast evolve $b_0=\langle I\rangle_\theta/F-1$ and the nonconstant Fourier coefficients of $C=\log(I/F)-\langle\log(I/F)\rangle_\theta$. Reconstruct
$$
 I=F(1+b_0)e^C/\langle e^C\rangle_\theta .
$$
The mean derivative comes from the direct brightness equation evaluated on this same population. Only the three coefficients opposite the driving harmonics and their partners contribute. The other coefficients follow the log equation, with its constant part reconstructed before differentiating. The average in the denominator converts between variables. It neither fixes nor replenishes the mean, which evolves under the calculated stress. A nonpositive mean stops the solve.

The direct positivity check evaluates relative intensity and the average at opposite azimuths. At the action nodes of the midpoint runs a stronger check subtracts $\Delta\theta^2\sum_{a,b}(a^2+b^2)|I_{ab}|/(8F)$ from the sampled minimum of $I/F$. This bounds the two linear interpolation errors over all angular cells by the maximum second derivatives. In the mixed representation use the sum of absolute nonconstant log coefficients to bound the exponential from below. The check covers the recorded stages and endpoints at the action nodes, without guaranteeing a continuum bound between nodes or steps. Angular sampling for direct midpoint tests uses $4B+8$ points per angle. Log reconstruction uses $2B+4$.

## Simultaneous field solve

For $D_j=k_j(4F+XF_X+YF_Y)-F_X$, the linear brightness in each resonant channel obeys $i\dot b_j=D_j V_j g_j$. Advance this auxiliary column with the very same fields. The finite force is a correction to the existing constrained pencil,
$$
 iG\dot w_j=(H-k_jG)w_j+J^T\Delta_j,\qquad
 \Delta_j=\int V_j^T\big([I-F]_{1,k_j}-b_j\big)\,\frac{dp\,dq}{4}.
$$
Here $Jw_j=g_j$. Subtracting $b_j$ avoids counting the original optical pole twice. The optical Hessian and nonresonant linear columns stay in $H$. The optical residue test compares $\int V_j^T D_j V_j$ with the independently factorized pole. The *full* first-harmonic columns evolve at each carrier, including the signed charged coefficients, transverse Maxwell variables, compressed optical variables, metric and conjugate velocities, lapse and shift. The longitudinal displacement is recovered from Gauss' law. No pole eigenvector is held fixed after launch.

At an implicit stage of length $h$ use $[(k_j+i/h)G-H]w_*=(i/h)G w_{\rm base}+J^T\Delta_*$. Eliminate the diagonal optical block, solve the remaining coupled system and iterate the transport and feedback together to a maximum absolute stage change below $2\times10^{-10}$. The initial adjustment and short probes use the two-stage stiffly accurate diagonally implicit method with diagonal $1-1/\sqrt{2}$. For the main conservative records, switch after time 80 to the implicit midpoint rule for the full system. Resolve the carrier exactly in the rotating coordinates. Steps of 8, 4 and 2 measure optical time in the slow approximation. They would not resolve the dropped rapid terms in the original frame.

## Finite preparation

The amplitude vector at unit scale is $(0.0598535418606,0.000922188039554,0.0107456959045)$ from the saved order-24 charged section. Its use tests a previously proposed balance. It is not an independently selected particle amplitude. For phase tests multiply the first component by $e^{-i\delta}$, changing the combination angle by $\delta$. After launch all modes are free.

For $z_j$ and the charged-normalized eigenvectors $w_j^0$ of the original response, set the fields initially to $a_jw_j^0$. Apply a unit auxiliary canonical flow to $F$, with generator $P$ times the real combination of harmonics with coefficients $i V_j J a_jw_j^0/(z_j-k_j)$. Integrate that displacement with 80 fourth-order Runge–Kutta steps. Its tangent is $b_j=D_j V_j J a_jw_j^0/(z_j-k_j)$. The auxiliary parameter is a way of preparing initial data, with no core time. This finite continuation agrees with the retarded eigenmodes at first order. It does not determine the higher-order retarded history. The added nonlinear initial stress is not initially balanced by higher-order field data. The first 80 units include the constraint adjustment and are retained separately. In the order-24 late run the independent scale dipole residual is about $6.95\times10^{-6}$ in the first window and below $5.7\times10^{-9}$ afterward.

## Energy and work checks

At every stage reconstruct $i\partial_t w$ in the physical carrier frame from $k_j w_*+i(w_*-w_{\rm base})/h$. Pair each signed force with the shear velocity, including both real partners. The spin connection term uses the same velocity and the Maxwell shear force includes longitudinal displacement. The optical contribution includes the direct metric Hessian, the original ray rows and $\Delta_j$. The finite correction is already part of the optical contribution. It has no meaning as an independent power supply or as the [single-leg split](induction_passage.md) of the earlier linear response.

Independently compute the [gravitational rows](replacement_balance.md) from $K+C i\partial_t-B(i\partial_t)^2$. The second metric derivatives follow from applying the velocity map to $i\partial_t w$. With the signed force convention each contribution to $P_Q$ is $2\Re(\dot Q^\dagger F_Q)$, summed over carriers. Different carrier sectors enter the fast-time average separately. Their amplitudes and phases still interact through the same distribution. Compare the sum against the independent metric calculation at each step. The maximum absolute discrepancy in the late run is below $3\times10^{-21}$. Such agreement checks the retained equations only. The normalized rate in the records is $\langle P_Q\rangle/\langle\dot Q^\dagger B_{QQ}\dot Q\rangle$, which uses squared velocity. The reported work is the time integral of the signed power. The amplitude readings are Euclidean norms of the unscaled coefficients across the three carriers, with spatial shear, signed pair, transverse Maxwell, Gauss and density coefficients kept separate. They are not absolute positive energies, mass or net charge.

Let $r_j$ be $w_j$ with every entry zero except the compressed optical rows resonant at $k_j$. Their perturbation is already replaced in the finite moments. The checks against double counting are
$$
\begin{aligned}
 E &= \langle I-F\rangle + \sum_j
 (w_j^\dagger H w_j-k_j r_j^\dagger G r_j+2\Re g_j^\dagger\Delta_j),\\
 L_\phi &= \langle X(I-F)\rangle+\sum_j(w_j^\dagger G w_j-r_j^\dagger G r_j),\\
 H_{\rm slow}&=\sum_j(w_j^\dagger(H-k_jG)w_j+2\Re g_j^\dagger\Delta_j).
\end{aligned}
$$
Here angular brackets include the normalized action and angle integrals. The free transport contribution to the first two lines is linear in intensity. For the direct method the retained energy and angular momentum are at most quadratic in the evolving coefficients, which favors the midpoint rule. From time 80 through 1120 in the order-24 late run the ranges in $E,L_\phi$ are each below $4\times10^{-14}$ and the relative inventory range is $3.21\times10^{-8}$. This is an internal balance, without a positive-definite theorem for all sectors. The log-only calculation drifts appreciably. Over 80–240 at unit scale its energy changes by about $3.38\times10^{-4}$, much larger than the work being tested. It is retained for comparison only. In the 6560-unit mixed calculation the energy range after adjustment is $1.12\times10^{-8}$ or less and the inventory range is about $4.04\times10^{-6}$ relative to the reference inventory.

## Reproduction and comparisons

The [driver](../scripts/bhsm_finite_induction.py) fixes every resolution, launch and time step. Its named outputs are in the systems artifacts directory. The [plot](../scripts/bhsm_finite_plot.py) is computed from these records.

| Cases | Question |
|---|---|
| survey, angle, phase | Does the first change survive amplitude, angular and phase variations? |
| time, half, middle, fine | What changes with step and field order? |
| log, long | What does log-only transport or a longer dissipative calculation do? |
| conservative, shorter, resolved, late | Is the later sign reproducible with midpoint integration? |
| sizes, between, bracket, opposite | How does late work vary with preparation and phase? |
| extended, positive, contrast | When does direct angular truncation fail, and what survives positive reconstruction? |

The size scan multiplies the launch vector, without forcing any subsequent magnitude. At order 16 and angular band 3 the kinetic-normalized rates in the late window are $0.08841,0.03712,0.01433,0.00406,-0.00530,-0.04389$ in increasing launch order in the [table](BHSM_FINITE_INDUCTION.md#how-the-work-changes). The data near zero are sensitive to resolution. At 0.75 the rate becomes $-0.00309$ at band 4. The signs in some intermediate time intervals are unresolved. For example, from 480 through 880 the integrated work at unit launch is about $-0.0231\times10^{-8}$ in the conservative case and $+0.3508\times10^{-8}$ in the resolved case. The late interval 880–1120 was picked after looking at the time history. This is an exploratory comparison and gives no independently predicted crossover.

| Calculation at unit launch | Work 880–1120 in units of $10^{-8}$ | Shear change | Charged change |
|---|---:|---:|---:|
| Field order 16, band 3 | −4.788 | −9.80% | +3.72% |
| Half time step | −4.774 | −9.71% | +3.63% |
| Phase shifted by $\pi$ | −4.809 | −9.95% | +3.74% |
| Field order 16, band 4 | −4.835 | −9.69% | +3.72% |
| Field order 24, band 4 | −4.871 | −9.90% | +3.72% |
| Mean and log contrast, band 4 | −4.853 | −9.91% | +3.72% |

The order-24, band-4 run has 44 nodes in each action coordinate. Its sampled intensity is at least 0.3267 of the local background and its all-angle bound at those nodes is above 0.094 throughout the recorded intervals. The earlier negative cubic population is not erased by this result. The launches and dynamics differ. The direct band-3 survey at 1.5 times the launch already has negative samples. In additional exploratory direct trials at 1.25 times the launch the minimum at band 5 with 52 nodes became negative despite positive samples at bands 3 and 4. No positive conclusion is drawn at 1.25. A preliminary high-order launch with only 20 auxiliary steps also failed the log excursion check. The archived study uses 80 launch steps.

In the extended direct run, discard all physical interpretations from the first window containing a negative sample, 3120–3200, onward. The contrast formulation stays positive through 6560, with sampled minimum relative intensity above 0.082 and a conservative angular bound above 0.011 at the tested nodes. Its higher-resolution comparison extends through 1120. An amplitude after 6560 is not a measured return multiplier. The trajectory need not lie at the original combination phase or on any periodic orbit.

## Is this projection adequate for a verdict on full BHSM?

Expand the transport about the retarded linear solution as an independent test. For a vertex $v$ at Fourier indices $(m,k)$ and a lower brightness term $b$ at $(n,l)$ the source in the $i\partial_t$ convention is
$$
 [(l+4k)v+(n-lp)v_p+(n-lq)v_q]b
 +v[(kp-m)b_p+(kq-m)b_q].
$$
Start with the signed linear coefficients. Sum over distinct choices of the vertex and divide by the composite frequency minus the composite flight harmonic. Iterate to third order. Feed each of the twelve resonant products into the full constrained resolvent using its actual composite frequency. Apply the same charged and shear left inverses as in the [earlier calculation](triad_response.md). There is no calibration to those coefficients.

For an example of the missing feedback, the order-24 real charged self coefficient near $+1$ is $-0.0717055$ here and $-0.0600436$ in the previous calculation. For the same reference launch vector at zero combination phase the formal linear plus third-order relative rates are

| Local expansion | Near $+1$ | Near $-3$ | Near $-1$ |
|---|---:|---:|---:|
| Resonant transport | −4.075e−5 | −5.107e−4 | −3.771e−4 |
| Previous coupled cubic | +3.771e−6 | +1.149e−4 | −3.963e−4 |

These rates use the retarded expansion evaluated at a finite vector, outside a demonstrated error bound. They are distinct from the finite launch integrations. The mismatches persist at orders 16, 20 and 24. The older calculation itself has a weak dipole constraint near $-3$. The first known missing field responses are the mean and second spatial harmonic generated by products of the fundamental, including optical drives away from resonance. Those responses can feed back at the same order as the measured change of growth. No term was adjusted to force a match. A complete nonlinear evolution and a stable return of the full charged, electromagnetic, geometric and optical state remain unestablished.
