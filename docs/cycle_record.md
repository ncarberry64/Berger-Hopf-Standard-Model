# Does the surrounding flow keep time with the source?

[Cycle study](BHSM_CYCLE_TEST.md) · [Saved histories](../artifacts/systems/self_organization.json) · [Reader](../src/bhsm/systems/cycle_record.py) · [Tests](../tests/test_systems_cycle_record.py)

**The two source readings nearly repeat after one flight. The surrounding probe has its closest match at a different delay.** Even at the closest source match, the parent is still exchanging energy. This comparison uses the archived [unsteered releases](BHSM_SELF_ORGANIZATION.md) without evolving them again.

## Look for a shared period

Use the leading angular source moment $J_1$, half-region charge contrast $Q$ and surrounding flow probe $D$. A flight takes $T=2\pi$, sampled every $\delta=T/64$. For each start $i\delta$ and trial period $P=k\delta\ge T$ with two complete periods available, compare the adjacent waveforms $a,b$ at equal phase. For each reading use
$$
 c=\langle(a+b)/2\rangle,\qquad
 r=\sqrt{\frac{2\langle(a-b)^2\rangle}
 {\langle(a-c)^2+(b-c)^2\rangle}} .
$$
Brackets are trapezoidal averages over one period. The common center retains any offset between periods. Identical constants score zero. No phase shift or rescaling of one copy is allowed. A zero score means equality at the saved samples.

Every six-flight record provides 16,641 pairs. In all six records the smallest $\max(r_J,r_Q)$ occurs at $k=64$. The smallest $r_D$ occurs at $k=90$. The common test minimizes $\max(r_J,r_Q,r_D)$ at a single start and duration.

| Winding | Best source error | $r_D$ there | Best $r_D$ alone | Best common error | Common $k$ |
|---|---:|---:|---:|---:|---:|
| 1 | 0.00282 | 1.157 | 0.194 | 0.800 | 64 |
| 3 | 0.00385 | 0.855 | 0.188 | 0.732 | 93 |
| 5 | 0.00554 | 0.797 | 0.191 | 0.654 | 93 |
| 7 | 0.00737 | 0.841 | 0.197 | 0.654 | 93 |

At winding five the best probe match still has $r_J=1.131,\ r_Q=1.169$. Both opposite flex kicks keep all three preferred lags and change the best common error by less than 0.000012. The time and resolution checks span only two flights. Comparing the same first pair changes any score for an individual reading by less than 0.000024. Those checks cannot test the later preferred delays.

These are discrete comparisons of three projections. A close match need not reproduce the other field components, material velocities or incoming paths. The scan permits one to three flights per trial period. It gives no period estimate for an eventual attractor.

## Account for every starting phase

The [closed optical balance](organize_flow.md#what-the-environment-can-restore) gives $H=H_{\min}(X)+V$ and $H(t)+L(t)=H(0)$, where $V$ is the saved environmental excess and $L$ accumulates angular and shear mixing. A repeated charged state up to common phase would have $\Delta H_{\min}=0$. A complete return also requires $\Delta V=0$, hence $\Delta L=0$ without new work.

At winding five the best source pair starts at $155\delta$. During its first flight $\Delta L=0.0329262$ and $\Delta H_{\min}=-\Delta L-\Delta V=-0.0095313$. Even the energy minimum associated with the charged state changes. Replenishing that flight's entire mixing cost requires average power 0.00524036 in optical units if the same loss is maintained and the full state must return. Energy alone cannot ensure that return.

The work test covers arbitrary continuous phases and durations within each record. Suppose the cumulative loss is nondecreasing and compatible with the archived values $L_i$ to their saved precision. For $N$ intervals define
$$
 m_j=\max\{0,\min_i(L_{i+j}-L_i)-10^{-9}\},\qquad 1\le j<N .
$$
All saved losses are below one. The subtraction allows for rounding both endpoints to nine significant figures. Any interval of length $P\ge 2\delta$ contains at least $j=\lfloor P/\delta\rfloor-1$ whole grid intervals. Its loss is at least $m_j$ and $P\le\min(j+2,N)\delta$. Therefore for every $P\ge T$ within the history,
$$
 \frac{\Delta L}{P}\ \ge\
 \min_{63\le j<N}\frac{m_j}{\min(j+2,N)\delta}.
$$
Starting the minimum at $j=1$ covers every $P\ge 2\delta$. Shorter isolated intervals could lie between observations. A train of shorter identical full cycles spanning at least $2\delta$ would still have to satisfy the cumulative test.

| Winding | Lower power for $P\ge T$ | Actual mean loss rate over six flights |
|---|---:|---:|
| 1 | 0.00016738 | 0.00034484 |
| 3 | 0.00083587 | 0.00178994 |
| 5 | 0.00204207 | 0.00464173 |
| 7 | 0.00382509 | 0.00909222 |

All eight records have positive $m_1$. The bounds apply to replacing the observed losses if the cycle is required to close. The histories themselves draw down the modeled energy. The calculation supplies no external mechanism, physical power in watts, or bound on future losses. It accounts for storage precision only. Numerical integration and model truncation errors remain uncertified.
