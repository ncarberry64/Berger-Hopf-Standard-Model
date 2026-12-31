# Stability of three interacting temporal modes

[Calculation](../src/bhsm/systems/triad_stability.py) · [Synthetic controls](../tests/test_systems_triad_stability.py) · [Linear response](BHSM_REPLACEMENT_WORK.md)

A stable oscillation could retain its identity while its components continue exchanging energy. Fixing all amplitudes or imposing a phase relation beforehand would exclude such a possibility. This calculation distinguishes a stationary balance of intensities, a fixed relative phase and a periodic modulation with a running relative phase. None of these tests supplies the missing higher orders of the field dynamics.

## One relative phase

Remove the integer carriers $m=(1,-3,-1)$ on a single spatial axis. With $e^{-iz_jt}$ as time convention, write $\ell_j=-i(z_j-m_j)$ and $s_j=\Re\ell_j>0$. Label the modes $0,1,2$ in that order. The near-resonant cubic truncation is

$$
 \dot A_j=(\ell_j+\sum_k c_{jk}I_k)A_j+r_j P_j,\qquad I_j=|A_j|^2,
 \qquad P=(A_2^2\bar A_1,A_2^2\bar A_0,A_0 A_1\bar A_2).
$$

Here $c$ and $r$ multiply the amplitude **derivative**. The integer relation $2m_2=m_0+m_1$ allows exchange even though the actual frequencies are detuned. Set $\theta=2\arg A_2-\arg A_0-\arg A_1$, $w=(-1,-1,2)$ and $\epsilon=(1,1,-1)$. With $u=I_2\sqrt{I_0I_1}$, at positive intensities

$$
 L_j=\dot A_j/A_j=\ell_j+(cI)_j+r_j(u/I_j)e^{i\epsilon_j\theta},\qquad
 \frac{d\log |A_j|}{dt}=\Re L_j,\quad \dot\theta=w\cdot\Im L.
$$

Changing the common spatial origin or the origin of carrier phase has no effect on these four equations. A nonzero quartet coefficient rules out three strictly constant nonzero magnitudes with a continuously circulating $\theta$. It leaves open modulated magnitudes. The complex equations remain regular when a component vanishes.

## Necessary conditions including modulation

Let $T=\sum I_j$ and $B=\Re c$. The phase-dependent term in $\dot T/2$ is $u\Re[(r_0+r_1+\bar r_2)e^{i\theta}]$. Denote the magnitude of the complex coefficient by $R$. Using $u\le(I_0+I_1)I_2/2$ gives

$$
 \dot T/2\ge (s\cdot I)(1-kT),\qquad
 k=\max\left(0,\max_{ij}\frac{-B_{ij}-B_{ji}+(R/2)\mathbf 1_{\text{exactly one of }i,j=2}}{s_i+s_j}\right).
$$

Every nonzero recurrent trajectory confined to this cubic model must reach norm at least $1/\sqrt{k}$ if $k>0$. If $k=0$, every nontrivial trajectory grows. This is a bound on the chosen amplitude coordinates.

For $A_2\neq0$ the resonant term in $\dot{\log |A_2|}$ has magnitude $|r_2|\sqrt{I_0 I_1}$. Let $h$ be the largest eigenvalue of the real matrix with diagonal $-B_{2j}$ and only off-diagonal entries $H_{01}=H_{10}=|r_2|/2$. Then $\dot{\log |A_2|}\ge s_2-hT$. If $h>0$, a bounded motion with this component present requires long-time mean $T\ge s_2/h$. Otherwise it cannot remain bounded. This bound does not assume a running phase or a fixed amplitude.

Half of the real six-dimensional divergence equals $\sum_j s_j+\sum_k (\sum_j B_{jk}+B_{kk})I_k$. The quartet terms have zero divergence. A stable periodic orbit or smooth stable torus with no expanding exponent must have nonpositive mean divergence. The most negative coefficient of $I_k$ thus supplies a further lower bound on mean $T$. These are necessary conditions only. Squared amplitude is distinct from canonical energy. No independent incoming drive is used.

## Candidate motions and controls

First suppress the quartet term as a comparison. For each nonempty active set solve $B I=-s$ on its support. Retain negative roots and singular cases as failures of that comparison. A positive solution has active intensity Jacobian $2\,\mathrm{diag}(I)B$ restricted to that set. Include the amplitude growth of absent components. Restore the quartet before inferring transverse stability. It can force an absent outer frequency or couple perturbations to their conjugates. The one-mode middle state and the pair of outer modes both require a two-by-two conjugate linearization in their rotating frame. Nonzero phase drift alone does not justify averaging away the quartet.

The full log-amplitude equations are tested for a fixed relative phase using eight phases at the numerical launch scale and, when available, the averaged interior point. A weakly occupied mode can be continually forced by the other two. The original seeds missed such solutions. The search also starts from each completed complex launch's final amplitudes and relative phase. Where all diagonal growth corrections are negative, take the three isolated saturation estimates as an additional seed, then divide each component in turn by 4, 16, 64 and 256, retaining the other two. These values are numerical starts only. Reject nonzero normalized residuals exceeding $2\times10^{-8}$, and merge duplicates in log amplitude and circular phase. The maximum real part of the four-dimensional Jacobian tests this restricted stability. A fixed $\theta$ constrains the combination of the three phases. It does not require each phase to coincide. These searches are nonexhaustive.

A synthetic control decouples two amplitudes and drives the third, reducing the fixed-phase calculation to a scalar cubic with independently computable roots. One case checks a forced amplitude about $1.11\times10^{-5}$ alongside two amplitudes of 0.1. A second case checks all three solutions, including two unstable branches.

For a positive averaged interior root with nonzero relative drift, continue toward the full quartet at fractions 1/4, 1/2, 3/4 and 1. For each fraction use the relative phase as the independent variable and solve the return equation for log amplitudes after a signed full turn. Integrate the derivative of the three-dimensional phase-parametrized vector field to obtain the return matrix. Multipliers inside the unit disk indicate attraction on that section of the truncated equations. A failed continuation, excursion, phase reversal or missing initial seed gives no exclusion of other cycles. A turning relative phase needs a different section.

Four additional integrations of the complex amplitudes start at phases $0,\pi/2,\pi,3\pi/2$ and a quarter of the reported launch scales. Scale squared is $\max s_j$ divided by the maximum magnitude of each coefficient column plus a quartet allowance $(|r_2|/2,|r_2|/2,|r_0|+|r_1|)$. A zero denominator uses unit scale. The horizon is $20/\max s_j$. Status 0 indicates completion, 1 an excursion beyond 32 in an individual squared scaled amplitude, and −1 integration failure. These are numerical probes with a guard, not physical thresholds or proof of stability.

## Size of a cubic coordinate change

For a monomial $A_a A_b\bar A_d$ in component $j$ the divisor is $\ell_a+\ell_b+\bar\ell_d-\ell_j$. The ordinary self and cross terms have divisor $2s_k$. When all divisors are nonzero, dividing each nonlinear coefficient by its divisor gives a cubic change $H_3$ obeying $D H_3(A)\ell A-\ell H_3(A)=f_3(A)$ for the diagonal linear operator and cubic vector field. The local substitution $A=B+H_3(B)$ removes cubic terms through that order. Ratios of this correction to the component amplitudes at a candidate measure sensitivity to truncation. The averaged comparison uses only its own retained terms. A single-mode formal zero of growth already has a correction ratio at least one half. The coordinate change need not be invertible there.

The controls use synthetic coefficients that admit a running modulated cycle and a distinct fixed-phase solution. They test implementation, including transverse instability and the exact derivative, independently of any BHSM outcome. Stability in the retained envelopes alone does not give stability against omitted harmonics, an energy-conserving continuation at finite amplitude or a proof of encapsulation.
