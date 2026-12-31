# Transfer, mechanical work and coherent return

[Study](BHSM_PASSAGE.md) · [State and current](passage_modes.md) · [Evolution](../src/bhsm/systems/passage_cycle.py) · [Measurements](../src/bhsm/systems/passage_analysis.py) · [Tests](../tests/test_systems_passage_cycle.py)

## What was varied

Use the same saved $Y_i$, initial $A_i=vR_i$ and empty field for all comparisons. Start in a pure positive-sign heavy state. This specifies one preparation, without reconstructing the saved many-particle background. Choose $R_i/\ell_\kappa=1$ or $0.1$ as two dimensionless controls. The [geometry calculation](passage_geometry.md) explains the missing scale and why the saved motion cannot make the trip.

On each moving segment $|d\log R/d\tau|=1/48$. Stop expanding at 1.005 times the radius of the last free three-body match and retrace the radii. The uninterrupted sweep reverses there with no dwell anywhere. The other two paths have the following deliberate long holds, all in conformal time.

1. At $e_h=3/2+q_1$, hold for $\pi/(4|V_{h1}|)$. An isolated resonant pair would split evenly.
2. At $e_h=3+e_a$, hold for $\pi/(4g_a)$ using the **saved** positive-to-negative contact amplitude $g_a$. For the tau use electron and then muon channels in one state. The old amplitude sets only the time. The projected Hamiltonian governs the exchange.
3. At the turn, wait either zero or $\pi/(e_h-3/2-q_1)$. Both choices have exactly the same outward state before this pause.
4. Cross the three-body matches inward without stopping. Repeat the first field hold on the way back. Finish at $R_i$.

The old contact times are about $1.67\times10^6$ and $1.70\times10^6$ for the tau, $4.64\times10^8$ for the muon. These are long compared with the travel time. The factor 48, the turn, the initial scales and these dwell times are test inputs. No parent equation supplies them. The numbers are sensitive to phase and small changes of the path.

## Which resonance was crossed?

Near each free match, keep the relevant pair $I$ and collect every other state in $J$. Form
$$
 H_2(E)=h_{II}+h_{IJ}(E-h_{JJ})^{-1}h_{JI},\qquad E=\mathrm{tr}(H_2(E))/2.
$$
Iterate from the free block mean including its diagonal corrections. Check the mean equation and isolation from $h_{JJ}$. In a relative interval of $10^{-4}$ around the old equality the difference of the two corrected diagonals changes sign. The off-diagonal there is nonzero in all ten comparisons. This locates the center in the frozen two-state reduction. It does not assert that the full dynamical maximum occurs there.

| Parent, initial scale | First field $vR$ | Later $vR$ at old equality | Old diagonal mismatch divided by twice the corrected exchange |
|---|---:|---:|---:|
| Tau, 1 | 433.656 | 593.776 / 597.001 | 268 / 84.4 |
| Tau, 0.1 | 586.550 | 593.776 / 597.001 | 0.306 / 0.305 |
| Muon, 1 | 6669.634 | 9884.357 | 22,204 |
| Muon, 0.1 | 8556.216 | 9884.357 | 20.8 |

The mismatch is evaluated at the old equality and the exchange at the new center. The shifts are tiny fractions of a radius but can be large compared with the coupling. This explains why pausing at a saved free equality has such different effects in the two tau trials. The ramps pass through the shifted centers even when the pauses miss them.

## A bound that does not need the phases

Let $p$ be total field-sector occupation. Unitary mixing within matter or within the field leaves it unchanged. By Cauchy–Schwarz, $|\dot p|\le2\|V\|\sqrt{p(1-p)}$. Thus the angle $\arcsin\sqrt p$ changes at most by $\int\|V\|d\tau$. The loaded third squared frequency lies below 64 in the retained calculation. The unloaded third value is about 53.21 and adding positive inertia with stiffness ratio 3 lowers the Rayleigh quotients. Since $\sqrt3<q_j<8$ and $\sum w_j\le1$, the Frobenius bound gives
$$
 \|V\|\le\frac{C}{\pi A},\qquad
 C^2=\frac34[(8+2+1/8)+(n-1)(8-2+1/8)]
$$
for $n$ matter states. Here $L_h(+)\le1/2$ and $L_a(-)\le1$. Starting empty, the angle at the turn is at most $48C(1/A_i-1/A_{\rm turn})/\pi$ on the uninterrupted sweep. The round trip doubles this bound. Outward field occupation therefore stays below 3.72% for the tau and 6.06% for the muon, irrespective of the relative phases in this three-mode model. Direct integration gives much smaller values. A dwell adds to the time integral even though the radius stays fixed.

## Can the field secretly empty and refill?

Suppose field population is at least 0.49 just after the first hold, as checked in all four held preparations. Allow arbitrary durations at the later outward equalities and at the turn. Keep the same ramp speeds, no holds on the way back and stop this test at **arrival** at the inward field match.

During a hold, express a fixed observable $O$ in the orthonormal energy basis and let $D$ be its diagonal there. For every normalized state, uniformly in the dwell time $t$,
$$
 |\Delta\langle O\rangle|
 \le\|e^{iht}(O-D)e^{-iht}-(O-D)\|\le 2\|O-D\|.
$$
Apply this to the field projector and independently to its proper energy operator. It tests intermediate times even on an arbitrarily long hold. During travel $|\dot p|\le\|V\|$ by the angle estimate. Both directions together cost at most $2C(1/A_{\rm field}-1/A_{\rm turn})48/\pi$ in absolute population. The same bound covers the midpoint scheme since the frame rotations preserve $p$ and $1/A$ is convex in log radius.

Subtract the travel bound and each projector bound once from 0.49. The minimum energy per field quantum on the trip is at the turn by the [mode derivative](passage_modes.md). Multiply the population floor by $q_1(A_{\rm turn})R_i/[R_{\rm turn}e_h(A_i)]$ for a proper energy floor.

| Parent, scale | Both ramps cost at most | Sum of later hold bounds, including turn | Population stays above | Field energy stays above, per 100 launched |
|---|---:|---:|---:|---:|
| Tau, 1 | 0.080024 | 0.004334 | 0.4056 | 12.02 |
| Tau, 0.1 | 0.004780 | 0.000459 | 0.4847 | 23.59 |
| Muon, 1 | 0.005256 | 0.000156 | 0.4845 | 1.18 |
| Muon, 0.1 | 0.001729 | 0.000257 | 0.4880 | 1.56 |

This excludes complete unloading in between for the stated projection and path, including any hidden oscillations during those particular holds. It allows repeated small exchanges. It excludes extra stops at other radii, especially the earlier resonance. The operator inequalities are analytic. Their tabulated evaluations use floating-point eigensystems, without interval certification.

## Split the energy once

Measure every energy and work in units $e_h(A_i)/R_i$. The five operators $O_s$ split $h/R$ into the free heavy state, all three-body products, the charged quanta alone, their spectator neutrino and the interaction. A spectator paired with a field quantum contributes $3/(2R)$ separately. Every neutrino in a three-body state is already counted there. For state $a$,
$$
 d\langle O_s\rangle =
 \langle dO_s+[G,O_s]\,dz\rangle+i\langle[h,O_s]\rangle d\tau
 =dW_s+dQ_s .
$$
Positive $W_s$ is work supplied by the prescribed motion. Internal transfers satisfy $\sum_s dQ_s=0$ because $\sum_s O_s=h/R$. The required work on the parent is $-\sum_s W_s$. The external history has no independent parent energy equation here.

Approximate each ramp by midpoints in $z=\log(R/R_i)$ with 480 steps per unit, rounding up with at least four steps per segment. Apply a half rotation $\exp(-G\Delta z/2)$, the exact frozen unitary $\exp(-ih\Delta\tau)$ up to common phase, and the other half rotation. Measure the operator change at fixed state and both rotation changes as work. Measure the frozen unitary's changes as internal transfers. Reverse the frame rotations on contraction, keeping proper time forward. A radius reversal alone does not undo phase accumulation.

The saved `energy`, `geometry_to_system` and `exchange` arrays follow that five-part order. `amplitudes` and `coherence` carry complex values as real and imaginary pairs. The probability list follows `matter_order` and then the field modes in increasing frequency. The reported field return at the inward hold is its energy **before minus after**. A negative result means further loading. Other transfers into the field are positive.

## Vary only the pause at the turn

Let $a_*$ be the state before the optional pause, $U$ the remaining evolution and $v_k,f_k$ the turn eigenvectors and frequencies after removal of a common frequency. For wait $t$,
$$
 a_h^{\rm end}(t)=\sum_k c_k e^{-if_k t},\qquad
 c_k=(U v_k)_h(v_k^\dagger a_*).
$$
The inward propagator and the outward state give the coefficients independently of the wait. With distinct frequencies the long uniform wait average of the probability is $\sum|c_k|^2$. The triangle inequalities bound the amplitude between $\max(0,2\max|c_k|-\sum|c_k|)$ and $\sum|c_k|$. The two largest terms leave less than $10^{-4}$ of absolute amplitude outside them in every trial. Aligning and opposing those two terms gives two attainable tests. In the tau 0.1 run even the upper bound on return probability is below 0.571. A pause alone cannot restore the part committed to other paths. The average does not assign a physical distribution of waits.

## Numerical scope

The [record](../artifacts/systems/passage.json) stores the inputs to replay the phases and comparisons at all stations. Two builds must agree before it is written. The balance and norm tolerance before rounding is $2\times10^{-10}$ with energies in units of $1/R_i$. Halving ramp resolution changes the reported occupation and energy observables by less than $4.1\times10^{-5}$ on the held, zero-turn-pause paths and $10^{-7}$ on the uninterrupted paths. At the same dwell times, increasing radial order from 16 to 20, propagating five poles instead of three and matching at common frequency 3 each change the held, zero-turn-pause observables by less than $0.00011$. These are separate numerical comparisons. They give no bound on an unchosen history, omitted interaction or long-term phase drift.

The [independent wave](passage_wave.md) keeps both displacement and momentum. Its energy unit, initial state and reversal point differ. Adding its work to this calculation would count the field twice.
