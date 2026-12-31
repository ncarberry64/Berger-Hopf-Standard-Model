# What keeps driving the contact after a disturbance?

[Whole system](BHSM_SYSTEM.md) · [Held and moving sources](organize_flow.md) · [Earlier pressure work](sustain_balance.md) · [Calculation](../src/bhsm/systems/electron_exchange.py) · [Checks](../tests/test_systems_electron_exchange.py)

**The reference flow gets closer to the angular response supported by its changing source on the last two returns. Each disturbed history gets slightly farther from the reference in this same part of the response.** The difference measures how well each flow follows its own source. Across all four parts of the environment combined, the differences shrink. We can now see which of these changes is supplied by the excitation itself.

Use the five occupied histories at trips [1174](../artifacts/systems/parent_patterns_history.json), [1430](../artifacts/systems/sustained_motion_history.json), [1431](../artifacts/systems/particle_identity_history.json) and [1432](../artifacts/systems/grounding_history.json). No trajectory is replayed or extended. These are the same winding-five, reflected-pair optical model at angular degree seven, radial order ten and one-quarter reflection. Each departing wave retains its own past. The two turns at 1158 and their opposites are the only disturbances.

## Measure the error after allowing the surroundings to readjust

For each charged and electromagnetic state $X$, use its actual angular source $B(X)$ and four pressure loads $P(X)$ from the [existing equations](preparation_dynamics.md). The environmental minimum at these fixed loads defines a moving reference. There is no prescription to reset the state to the minimum. For two preparations, form the **difference** of their departures from their respective minima. Its squared energy norm is positive and includes correlations missed by subtracting scalar budgets.

Use $b=B(X')-B(X)$ and $p=P(X')-P(X)$ and let all lower-case environmental variables denote differences at equal optical time. The environmental subsystem is linear in the applied loads. Therefore the difference equations are exact for finite differences even though $B$ and $P$ are nonlinear. The angular inventories cancel. For the original preparation on its own, use the original sources and inventory instead.

In the notation of the [constrained response](organize_flow.md#what-the-environment-can-restore), write $w_1,w_2$ for the angular shifts, $h_1,h_2$ for the optical distributions, $x,v$ for the material displacement and relative velocity and $I$ for its inertia. Stars denote the minimum. For equal inventories $w_1^*=L_1 b$, $w_2^*=-L_2 b$. The original preparation also has the rigid offset $L_1 B_0$ in its first shift. Completing the squares gives

$$
 V_i=\tfrac12\big(\|h_i-h_i^*\|^2+\|w_i-w_i^*\|^2_{A^{-1}}\big)
     +\mathbf1_{i=1}\tfrac I2\big(\|v-v^*\|^2+x^TK^2 x\big).
$$

Here $K^2$ is the material restoring matrix and the rigid position has zero cost. The first population encounters the layer. The second crosses without mixing. For the strain coordinates $q$, let $s=\sqrt{6}/\mathrm{scale}$, $K_f$ be the allowed tensor symbols and $D=\Omega^2-\langle K_f K_f^T\rangle$. The pressure minimum is $q^*=-sD^{-1}p$. For each of the diagonal and shear sectors, with optical distribution $H$,

$$
 V_t=\tfrac12\big(\|\dot q\|^2+\|q-q^*\|_D^2+\|H+K_f^Tq\|^2\big).
$$

The exact work balances at these moving minima are

$$
 \dot V_1=(w_1-w_1^*)^T\dot b-\mathcal L_1,\qquad
 \dot V_2=-(w_2-w_2^*)^T\dot b,\qquad
 \dot V_t=s(q-q^*)^T\dot p-\mathcal L_t .
$$

These follow by differentiating the live energy and subtracting the derivative of the constrained minimum. The diagonal loss is zero. The other losses are positive squares of **mismatch differences** at the contact. Only the directly contacting angular sector and the shear can mix. These losses account for changes in ordered motion in this model. They do not identify where all the physical energy ends up.

## Recover work directly from the departures

The two complete consecutive returns after 1430 include the shift, displacement and departing distributions on a common phase grid. In either contact sector write $o_-,o$ for the previous and current departure, $f_-,f$ for their drivers, $R$ for the flight generator, $k$ for the symbols and $Q$ for the face Gram. Use the saved memory at the start of the current trip. Its continuation is

$$
 a(t)=e^{-Rt}\left(a(0)+\int_0^t e^{Ru}Rk(f-f_-)(u)\,du\right).
$$

With reflection fraction $\epsilon$, the jump $j=o_- - a-o$ is $2\epsilon$ times the mismatch. The integrated loss is $(1-\epsilon)\int j^TQj\,dt/(2\epsilon T)$ for flight length $T=2\pi$. In the tensor case take the shear projection.

The first angular driver is $w_1$. Recover the angular moment $\ell$ and material velocity by integrating the recorded forcing against their free rotations. With $G$ the bulk Gram, $C,U$ the existing layer couplings, and $J=Qj/T$,

$$
 \dot\ell=-R(\ell+Gkw_1)-J,\quad
 \dot x=v+Cw_1,\quad
 \dot v=-K^2x+U^TJ/I,\quad
 b=A^{-1}w_1-k^T\ell-IC^Tv .
$$

Thus the stored trace yields the source history without evolving the charged state. Use the saved charged sources at the endpoints and integration by parts to compute the first angular work independently of $V_1$,

$$
 W_1=[b^T(w_1-\tfrac12 L_1 b-L_1 B_0)]_{\rm start}^{\rm end}
        -\int b^T\dot w_1\,dt .
$$

The offset $B_0$ vanishes for differences. The other work entries are inferred from the changes plus the respective losses.

## Does work replace the losses?

The two middle columns give $100W_1/\int\mathcal L_1$ from direct reconstruction. A value above 100% means the source adds more to the angular deviation than contact removes. The final column uses **all four** sectors.

| Preparation or difference | 1430 to 1431 | 1431 to 1432 | Total excess change over both |
|---|---:|---:|---:|
| Original, relative to its own supported state | 98.10% | 89.34% | +2.234% |
| Full acceleration + minus original | 104.34% | 103.61% | −0.0295% |
| Full acceleration − minus original | 104.07% | 103.34% | −0.0288% |
| Returning force + minus original | 100.76% | 101.82% | −0.3399% |
| Returning force − minus original | 100.79% | 101.87% | −0.3490% |

In the full acceleration comparisons, total source work removes an additional 2.86 to 3.03 times the resolved mixing loss over the individual trips. In the returning force comparisons the total source work is positive, replacing 11.2% to 12.0% of the loss. The latter differences shrink mainly through mixing. The contacting angular part is small. At 1432 it carries about $5\times10^{-16}$ to $1.1\times10^{-15}$ optical energy units in the differences, compared with $3.8\times10^{-9}$ to $6.6\times10^{-9}$ in the combined differences.

Across the longer interval 1174 to 1432 the contacting angular difference energy **falls** to 44%–69% of its earlier value, while the transparent angular difference energy rises by a factor of 4.28–5.64. No monotonicity is inferred in the unobserved interval. No proof of lasting instability follows from the recent reversal.

### Is the supported angular pattern protected simply by cost?

At a fixed source the shift sum after removing the rigid offset is $d_*=(L_1-L_2)B$. The two positive angular squares have combined compliance $C_s=2A-L_1-L_2$. The least added energy at the constrained minimum to erase all seven components of that sum is $d_*^TC_s^{-1}d_*/2$. This is the vector form of the [one-probe bound](organize_flow.md#what-the-environment-can-restore). Minimizing with a vector multiplier gives the required change $C_s(-C_s^{-1}d_*)$. The calculation preserves the angular inventories and makes no claim that the dynamics realize this variation.

At 1432 the cost is 0.00013703 in optical units. The original angular excess is about 0.45542. This sufficient test for protection by a small energy budget fails. The result leaves open whether the available motion actually couples to the erasing directions.

## Error checks and scope

We use [the stored age reconstruction](equilibrium_memory.md) directly on **differences** to avoid subtracting two large energies. The transmitted angular distribution is in the invariant finite moment span. We keep measured departures for both tensor parities and the first angular population. At 1432 the original ray cost reconstructed this way differs from its scalar ledger by $-3.42\times10^{-6}$. Over the four cuts, moment or delay discrepancies are below $1.70\times10^{-6}$ for the original and $4.24\times10^{-11}$ for differences.

As a sensitivity check, change only the sky cost to match the stored moments by least norm projection. If the reconstructed moment is $m$ and the stored one $m_s$, add $(m_s+m)^TG^+(m_s-m)/2$ to the raw cost before subtracting the minimum. This is a diagnostic, with no change to the saved trajectory. The direct work fraction agrees with both versions of the endpoint balance to within 0.18 percentage points. All eight excess-work signs survive. The two original loss integrals agree with the saved work ledger to $4\times10^{-12}$. Moving from six to eight Gauss nodes per spline cell changes the energy ratios and direct work fractions by less than $10^{-10}$. These checks bound discrepancies between calculations on the same saved traces. They supply no independent trajectory error bound or continuum limit.

The application is restricted to the moving optical preparation. Its winding is given and the two bending modes of the [smooth spatial study](BHSM_DEFORMATION.md) are absent. The fixed-source solution helps identify the response sustained by the charged pattern. The calculation asks how that response tracks a moving source. It does not require microscopic synchronization for particle identity, establish a physical compression profile or prove a stable electron.
