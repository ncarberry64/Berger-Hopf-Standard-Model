# Which turns of the moving parent support recovery?

[Overview](BHSM_PARENT_PATTERNS.md) · [Trials](../src/bhsm/systems/pattern_history.py) · [Readings](../src/bhsm/systems/pattern_motion.py) · [Bounds](../src/bhsm/systems/pattern_bound.py) · [Checks](../tests/test_systems_parent_patterns.py)

## Preparation and forces

Start from the unforced electron at trip 1158. The [earlier corrective experiment](response_recovery.md) saved selected readings of a different history. Its missing full terminal state cannot be inferred from those readings. We use its pressure residual as a directional comparison only.

Write $q$ for the four unscaled strain coefficients, $u=\dot q$, $d=sq$ for the deformation in the Hamiltonian, $m$ for the tensor moments of the returning rays and $\Pi$ for the actual stress of the charged column and fields. In the [moving model](../src/bhsm/systems/preparation_history.py),

$$
 \dot u=A=-\Omega^2 q-s\Pi-K^T m,\qquad
 \frac{d}{dt}\frac{u}{\|u\|}=\frac{(I-\hat u\hat u^T)A}{\|u\|}.
$$

The full acceleration direction is therefore the instantaneous turn of the parent's own material velocity. The second direction uses just $-K^T m$ in the numerator. This changes the **initial test** only. All three terms act throughout each run. The two directions are fixed by the cut, with no fitted ratio of elastic to electromagnetic pressure. The finite comparison using the full force was chosen after seeing the longer linear responses. It checks a nonlinear consequence on the same preparation.

Take three orthonormal rows $Q$ spanning $u^\perp$, obtained by left multiplication of $\hat u$ by each imaginary quaternion unit. A unit vector $z$ in three coordinates gives the exact turn

$$
 u_\theta=u\cos\theta+\|u\|Q^Tz\sin\theta,\qquad
 z_A=QA/\|QA\|.
$$

The kinetic term $\|u\|^2/2$ and all other initial data are unchanged. This comparison preserves energy. The subsequent equations contain no external pulse. The three basis axes at $\theta=\pm0.001,\pm0.002$ span all linear responses to such turns. The two force directions use finite turns at $\pm0.01$. Only the original electron release is disturbed. The other preparations continue independently.

## Time and spatial resolution

Each flight has $T=2\pi$ and 384 cells. For the six reference histories and twelve basis turns we join a four-trip segment and its twelve-trip continuation with identical state at the cut and all 385 previous departures. Each of the four finite tests runs for sixteen trips without interruption. No matched empty parent is remade. No arm receives an updated input from another arm. The maximum sampled errors across these tests were $2.03\times10^{-10}$ in energy and charged work, $1.52\times10^{-11}$ in norm and $2.31\times10^{-14}$ in the scaled angular inventories. The [ledger](../src/bhsm/systems/pattern_long.py) also checks the occupied minus empty energy against the difference of their mixing losses.

At each recorded time we use Euclidean norms of whole coefficient vectors within each reading. For the charged column we measure $\|(I-bb^\dagger)a\|$ with unit perturbed and reference columns $a,b$. The other readings are the thirteen even exchange expectations, all bare magnetic currents, the transverse curl coefficients $\omega_j p_j$, the canonical field momenta, four loads, four unscaled strains and odd Gauss densities. Constant normalization factors cancel in within-reading ratios. No comparison uses a sum of unlike readings. For finite turns the trip RMS is the square root of the Simpson mean of the squared difference. The four-trip aggregate takes the square root **after** averaging squared values.

## From individual responses to a joint bound

For each reading $Y$, take centered differences $D_h$ in the three axes and use $D=(4D_h-D_{2h})/3$. Project the charged derivative off the complex reference line. Each trip gives a real matrix

$$
 G_{Y,j}=\operatorname{Re}\langle D_Y^\dagger D_Y\rangle_j .
$$

For each reading and trip the largest relative RMS change from $D_h-D_{2h}$ against $D$ over all directions is below $9.7\times10^{-7}$. This tests the disturbance step at fixed spatial truncation and clock. It is not a certified continuum error bound.

Let $A_i,B_i$ denote the initial and final window Grams for reading $i$. A joint test asks how small the largest of the eight ratios can be for **one** direction,

$$
 r_*=\min_{\|z\|=1}\max_i\sqrt{\frac{z^TB_i z}{z^TA_i z}} .
$$

A specific $z$ bounds it above. For the lower bound $L$, find nonnegative weights such that $\sum_i w_i(B_i-L^2 A_i)/\operatorname{tr}(A_i)$ is positive definite. If all eight ratios were below $L$ on the same vector, this sum would be negative on that vector. The weights certify a bound on these computed matrices. They are not couplings. The [numerical record](../artifacts/systems/parent_patterns.json) stores every Gram, the witnesses and the eigenvalue margins under `results.early` and `results.late`.

| Comparison | Numerical bracket on $r_*$ | Active readings | Minimum eigenvalue at lower bound |
|---|---:|---|---:|
| Trip 4 over trip 1 | 0.986939–0.986941 | Excitation, pressure, strain | $1.88\times10^{-7}$ |
| Trips 13–16 over 1–4 | 0.968796–0.968797 | Exchange, pressure, strain | $3.72\times10^{-7}$ |

The late optimum permits about 3.12% common improvement in this linear comparison. The actual acceleration direction yields about 1.36% common improvement, limited by strain. The best early witness also improves all eight later, with strain again limiting. Turning toward the earlier magnetic pressure residual improves all eight early but increases the later pressure RMS by 1.02%. Each individual late interval of possible gains extends above unity. These facts distinguish existence of a favorable direction from attraction of arbitrary disturbances.

## Remaining memory

For the two shear rows, [the folded sum](pattern_memory.md) must vanish at every phase for the entire reflected shear distribution to reset. Its derivative at the endpoints then requires $\Delta u_{\rm shear}(NT)=2^{-N}\Delta u_{\rm shear}(0)$, assuming continuous velocities and equal initial shear rays. A nonzero initial shear velocity difference precludes exact simultaneous reset of those velocities and that distribution at any finite integer trip under this law. Partial or asymptotic recovery remains possible.

For each finite turn we formed the folded sum directly from all sixteen strain histories. The two predicted constant departure coordinates agree with the full stored differences at all 385 phases to within $2.5\times10^{-18}$ in unscaled coordinates. Both remain nonzero. A persistent visible pattern can still exchange energy with the surroundings. Exact equality of all returning paths is a stronger test.
