# What a neutral survival measurement could determine

For a fixed coherent three-slot generator, the first two even coefficients
of survival loss determine two scalar moments of a projected retarded
response. **Even the number of reachable slots can remain ambiguous.**
One additional appearance coefficient resolves that ambiguity on the
historical nearest-neighbor chain.

[Capture](../theory/ae31_c2_capture_neutrino_propagation_gate.md) supplies a
weak `nu_e` source. The [mode identification](../theory/ae31_c2_neutral_seed_identification_bridge.md)
supplies the internal slots. Their physical intertwiner is open. The example
below takes slot 0 as the source **only as a diagnostic**. Slot 2 has no
assigned detector flavor.

## From survival back to the return

Take the fixed Hermitian generator of the [coherent wake construction](../theory/ae31_c2_neutral_wake_generator_adjudication.md)
as a conditional input. Write $e$ for the normalized source, $Q=I-ee^\dagger$,
$h=e^\dagger H e$, $v=QHe$ and $D=Q(H-hI)Q$ on the complement. For
$K=H-hI$ and $\mathrm{Im}\,z>0$, eliminating the complement gives

$$
e^\dagger(zI-K)^{-1}e=\frac1{z-\Sigma_e(z)},\qquad
\Sigma_e(z)=v^\dagger(zI-D)^{-1}v
=\frac{m_0}{z}+\frac{m_1}{z^2}+\frac{m_2}{z^3}+O(z^{-4}).
$$

The expansion holds at infinity. The coefficients are $\|v\|^2$,
$v^\dagger Dv$, $\|Dv\|^2$. Only the two projected actions $v,Dv$
are needed. In particular $K^2e=m_0e+Dv$ and
$e^\dagger K^4e=m_0^2+m_2$. Expanding the absolute square gives

$$
1-|e^\dagger e^{-itH}e|^2=L_2t^2+L_4t^4+O(t^6),\qquad
m_0=L_2,\quad m_2=-12L_4-4L_2^2 .
$$

The cubic amplitude is imaginary and drops out at these orders. Two responses
give identical loss through order four exactly when these two moments agree.
For a varying block the first variation vanishes exactly when both
$\mathrm{Re}(v^\dagger\delta v)$ and
$\mathrm{Re}[(Dv)^\dagger(\delta D\,v+D\delta v)]$ vanish.

The sharp remaining freedom is $m_1^2\le m_0m_2$ by Cauchy–Schwarz.
For $m_0>0$, choose a complementary basis with $v=(\sqrt{m_0},0)^T$.
Every allowed $m_1$ is realized by a real symmetric $D$ with first column
$(m_1,\sqrt{m_0m_2-m_1^2})^T/m_0$. Its last diagonal is free.
Equality leaves two reachable dimensions. Strict inequality gives three
because $e,Ke,K^2e$ are then independent. If $m_0=0$, the source is
invariant for all times and $m_2$ must vanish. These are exact statements
for Taylor coefficients, with no identifiability claim for noisy samples.

## The extra measurement on the saved chain

The [v14.55 channels](../src/bhsm/interface/completion/pair_wake_neutrino_bvp_v14_55.py)
and [historical seed](../src/neutral_bridge_pmns_source.py) share support
$0\leftrightarrow1\leftrightarrow2$ off the diagonal. Suppose the full
generator has this support. Put $A=|H_{10}|^2$, $B=|H_{21}|^2$ and
$d=H_{11}-H_{00}$. Then $m_0=A$, $m_2=A(d^2+B)$.
The first nonzero possible amplitude at slot 2 is
$-t^2H_{21}H_{10}/2$. Its probability starts with $F_4t^4$,
where $4F_4=AB$. Thus for $A>0$,

$$
B=4F_4/A,\qquad d^2=(m_2-4F_4)/A,\qquad
m_0m_2-m_1^2=4AF_4 .
$$

The necessary and sufficient additional tests are zero quadratic appearance
and $0\le4F_4\le m_2$. For a dark source both $B$ and $d^2$ remain unknown.
Signs, edge phases and $H_{22}$ remain invisible at these orders. The
[v14.57 diagnostic](BHSM_DTN_HEAT_KERNEL_NEUTRINO_KILL_SCREEN_V14_57.md)
contains a direct complex 02 edge. Its quadratic appearance rules out this
chain inversion. The general survival result still applies.

[Replay](../src/bhsm/systems/neutral_response.py) checks the
[saved capture ledger](../artifacts/systems/baseline.json) and uses the
exact historical matrix in its own units. Its $(m_0,m_1,m_2)$ are
$(1/9,1/3,325/324)$. The diagnostic $(L_2,L_4,F_4)$ is
$(1/9,-341/3888,1/1296)$, recovering $(A,B,d^2)=(1/9,1/36,9)$.
The Gram determinant $1/2916$ certifies reachability for this seed alone.

## What to compute next

After fixing the physical weak source, request $QHe$ and $Q(H-hI)QHe$
from the same projected parent/child, interface and relative-zeta response.
This reduces the output needed for the two survival coefficients. It leaves
the gauge domain, matching, time scale, physical detector and response
derivation open. A time-dependent, dissipative or memory-dependent return
requires its own evolution proof. The [Euclidean overlap](../theory/ae31_c2_neutral_semigroup_response_transport.md)
cannot supply that step. No physical propagation, mass splitting, PMNS value
or empirical comparison follows here.

Run `python -B -m pytest -q -p no:cacheprovider tests/test_systems_neutral_response.py`.
