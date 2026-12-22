# Can normal motion support the width of the contact?

[Flow and support](BHSM_FLOW_SUPPORT.md) · [Normal operator](normal_domain.md) · [Saved broadening test](parent_support.md) · [Calculation](../src/bhsm/systems/flow_normal.py) · [Independent checks](../tests/test_systems_flow_normal.py)

**The dressed normal profile supplies the required sign.** Broadening the contact lowers its squared normal cost. The same variation on the bare lowest mode has zero first derivative. Whether the normal cost enters the physical energy with the required strength is still open.

## Move the same probability as in the parent calculation

Use the even sector of the oriented squared problem on the identity join, folded onto $0\le x\le\pi/2$ from median to pole. Put $c=\cos x$, $s=\sin x$, $F=(2x+\sin 2x)/\pi$, $\Lambda=1-F^2$. The normalized bare half-density is $2c/\sqrt\pi$. The saved probability **after** applying the carrier once is $g^2$ with

$$
 g=\sqrt{15/(2\pi)}\,c\Lambda,\qquad
 N=R^2\langle A^\dagger A\rangle=\int_0^{\pi/2} |g'|^2\,dx-\tfrac14.
$$

Transport this normalized probability with $\tan y=e^\epsilon\tan x$ at fixed material geometry. Positive $\epsilon$ spreads it toward the poles. The inverse Jacobian $j=dx/dy=e^{-\epsilon}c^2+e^\epsilon s^2$ gives $g_\epsilon(y)=\sqrt j\,g(x)$. Thus

$$
 N_\epsilon+\tfrac14=\int (jg'+j'g/2)^2 dx,\qquad
 N_\epsilon-N_0=A_-(e^{-2\epsilon}-1)+A_+(e^{2\epsilon}-1)
$$

where $A_-=\int(c^2g'-scg)^2dx$ and $A_+=\int(s^2g'+scg)^2dx$. Both are positive here, so the normal cost alone is strictly convex along this path. Reapplying the carrier to the transported probability would change the path.

The bare values are $N_0=3/4$ and $A_-=A_+=1/2$. For the dressed profile one obtains

$$
\begin{aligned}
 N_0&=\tfrac34+25/\pi^2-2695/(24\pi^4),\\
 A_-&=\tfrac12+315/(16\pi^2)-291863/(5760\pi^4),\\
 A_+&=\tfrac12+15/(16\pi^2)-247973/(5760\pi^4),\\
 \left.\partial_\epsilon N_\epsilon\right|_0
 &=-75/(2\pi^2)+1463/(96\pi^4)\simeq-3.643095095 .
\end{aligned}
$$

To reproduce the integrals use $\Lambda'=-8Fc^2/\pi$, expand in powers of $x$ and $e^{ix}$, and integrate $x^n e^{imx}$ by parts. For $m\ne0$ the integral is the endpoint difference of $x^n e^{imx}/(im)$ minus $n/(im)$ times the preceding integral. The tests instead differentiate the transported amplitude directly at fixed destination coordinate and integrate there.

For finite $\epsilon$ the map is regular at both endpoints. The median derivative stays zero. At pole distance $d$ the transported dressed amplitude still vanishes as $d^4$. Dividing by the fixed carrier, of order $d^3$, recovers a square-integrable input linear at the pole, admissible on this oriented half-density domain. The dressed physical amplitude after dividing by $\sqrt{c^3}$ is of order $d^{5/2}$. Smooth extension of a physical spinor and the alternative reflected first-order junction remain separate questions.

## What strength would balance the saved load?

Let $L$ be the positive derivative of the [saved adjusted cap energy](../artifacts/systems/knot_response.json) under the same broadening. If the only missing derivative comes from dependence on $N$, stationarity requires $L+(\partial E/\partial N)N'_0=0$ in the saved energy units.

| Occupation with deficit | Saved $L$ | Required $\partial E/\partial N$ |
|---|---:|---:|
| Electron | 0.321235 | 0.088176 |
| Muon | 0.320653 | 0.088017 |
| Tau | 0.226898 | 0.062282 |
| All three | 0.869607 | 0.238700 |

These are inverse requirements from the archived numerical controls. No single constant multiplier on one copy of $N$ supplies all four. A common action can have a state-dependent derivative or multiple occupied contributions. The calculation chooses neither. A positive second derivative of $N$ alone cannot establish stability of the combined energy.

## A check on retaining the local angular cost

As a separate comparison consider the positive squared sum $N+k^2\langle\sec^2 x\rangle$ at $k=3/2$. No extra angular term is added to the saved energy. The expectation of $\tan^2 y$ is $e^{2\epsilon}(1-2695/(32\pi^4))$ on the transported dressed state. The added derivative is about $+0.60935313$, leaving the combined derivative negative at $-3.03374196$.

Its form ground state on the even domain is $g_*\propto c^\nu$ with $\nu=(1+\sqrt{10})/2$. Completing the square with $\partial_x+\nu\tan x$ gives the minimum $\nu^2-1/4$ since $\nu(\nu-1)=k^2$. There are two endpoint restrictions.

* The required bare input $g_*/\Lambda$ behaves as $d^{\nu-3}$ with $\nu-3<-1/2$. It lies outside the square-integrable carrier range of inputs.
* In this squared comparison the one-dimensional stress $p=(g_*')^2-g_*g_*''=\nu\sec^2 x\,g_*^2$ vanishes at the pole and obeys $p'=-(k^2\sec^2 x)'g_*^2$. Dividing by orbit volume proportional to $c^3$ gives the negative exponent $2\nu-5=\sqrt{10}-4$. The local stress therefore diverges even though the integrated stress goes to zero.

The stress here is the balance of this comparison operator only. The physical normal stress must follow from the [same variation as the parent forces](normal_balance.md), including carrier response and allowed endpoint data. The negative width derivative supplies a direction to test without selecting the ground state or inserting a mass term.
