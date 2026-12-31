# What can a separating contact radiate?

[Study](BHSM_RELEASE.md) · [Surface flux](release_front.md) · [Moving transfer](BHSM_AETHER_MOVING_INTERFACE_TRANSFER_V15_12.md) · [Calculation](../src/bhsm/systems/release_radiation.py)

**Current interpretation.** Norman specifies that the [skin stays connected and settles](BHSM_CONNECTED_SKIN.md). Free edges are an excluded control. The seed’s attachment can change on the same surface.

## A sharp loss front needs a second participant

Try consuming the strip from the center with edges at $s=\pm q(t)$ at speed $v=\dot q\ge0$, leaving the incoming exterior solution untouched. In the units of the [opening test](release_front.md), each edge receives $L=(v,vX_t\pm X_s)$ per unit coordinate time. Write $Y'=X_t\pm vX_s$ for its velocity. With time-positive spacetime signature, orthogonality gives

$$
 L^2=(v^2-1)|X_s|^2,\qquad
 1-|Y'|^2=(1-v^2)|X_s|^2,\qquad
 L\cdot(1,Y')=0 .
$$

At a regular timelike edge, the tension transmits momentum with **zero rest power**. If that edge stores four-momentum $mU$ with proper time $\tau$ and four-velocity $U$, its balance with additional incident four-force $D$ and outgoing radiation rate $R$ is

$$
 \frac{d(mU)}{d\tau}=L\frac{dt}{d\tau}+D-R,\qquad
 \frac{dm}{d\tau}=U\cdot(D-R).
$$

Radiation can draw on stored energy, incident work or a change in what crosses the boundary. An edge with no storage or other participant cannot convert this spacelike flux by itself into future-directed outgoing rays. A free null tip has no rest frame and the [unforced solution](release_front.md) gives zero boundary flux there.

For a causal removal front in the regular exterior, only $v=1$ gives nonzero future causal $L$. From the origin this is $q=t$. Its directions are $(\pm C(2t),-S(2t))$. A sum of future rays equal to one null vector must be collinear. If each event is replaced independently by its own straight free rays, their positions at a later fixed time depend only on emission time and the transverse label. This is a set of zero spatial volume. A square-integrable Maxwell field supported there has zero energy. This excludes that local ray prescription. A distributed coherent source, recoil on another arm or a change in the exterior invalidates its assumptions.

## Shrinking to the point cannot replace the field equation

On a fixed regular four-dimensional chart with bounded, nonsingular electromagnetic coefficients, take $F$ and the excitation form $G$ locally square integrable and the regular current locally integrable. Suppose $dF=0,dG=J$ off the first event, which extends along one transverse direction. Cut off a smooth test form inside a radius $\delta$ around that line. Its cutoff derivative has squared integral $O(\delta^3/\delta^2)=O(\delta)$. Cauchy bounds the extra weak terms by this derivative norm times the local field norms. The ordinary current term inside the tube tends to zero. The equations therefore extend through the event without a new concentrated source. This statement assumes the same regular electromagnetic domain. It does not decide a change of topology, singular material response or a later extended current.

## How much can a finite, bounded current send out?

As a separate **test** take the diamond $0<t-s<h$, $0<t+s<h$ after contact. Integrating $|X_s|^2$ with Jacobian $1/2$ gives the proper area per width below, with $U_h=U(h)$ and $V_h=V(h)$.

| History | Four times the area | Area at $h=0.1$ |
|---|---|---:|
| Connected, opposing | $h^2+U_h^2-V_h^2$ | $1.70364\times 10^{-6}$ |
| Open, opposing | $h^2-U_h^2-V_h^2$ | $4.85043\times 10^{-7}$ |
| Matching | $h^2+U_h^2+V_h^2$ | $0.00499951$ |

The opposing areas scale as $7\pi^2 h^6/40$ and $\pi^2 h^6/20$, respectively. Concentrating the incoming energy sharply reduces the proper area available to an ordinary bounded current.

Use canonical flat Maxwell units, no incoming field and translation symmetry along the width. Test a proper sheet current $K$ parallel to that width, independent of the transverse coordinate, with $|K|\le K_0$. This neutral, divergence-free current is prescribed. Its planar density is $\int |X_s|^2 K\,\delta^2(x-X)\,ds$. For the one polarized wave equation, the outgoing amplitude and energy per width below $\Omega$ are

$$
 H(\omega,n)=\int |X_s|^2 K\,e^{i\omega(t-n\cdot X)}\,ds\,dt,\quad
 E_\Omega=\frac{1}{2(2\pi)^2}\int_0^\Omega\!\omega\,d\omega\int_0^{2\pi}|H|^2\,d\theta
 \le\frac{\Omega^2K_0^2 A^2}{8\pi}.
$$

Here $A$ is proper area. The normalization follows by solving each spatial Fourier oscillator from zero data and adding its squared velocity and gradient, using both signs of the wave vector. Momentum inserts $n$ into the same integral. For $\Omega h=1$ the energy bounds divided by $K_0^2$ are $1.15482\times10^{-11}$ connected and $9.36097\times10^{-13}$ open. This gives no conversion from canonical current to $\gamma WL$.

## Hindsight from the incoming momentum

Suppose this band alone must carry the whole opposing patch momentum **and** energy, leaving no recoil. This is an inventory test, separate from the unforced surface solution. Its ratio $p=|P|/E=0.999781108$ must be the mean cosine about the outgoing axis. At the uniform intensity cap the best allocation fills the directions of largest cosine first. Thus the previous cap gains a factor $\beta/\pi$, where $\sin\beta/\beta=p$ and $\beta=0.0362414$ radians.

There is a stronger size constraint. The diamond lies inside radius $h$ of the event since the curves are built from unit characteristics. Project the amplitude onto angular Fourier orders $|k|\le N$. Multiplication by cosine compresses to a tridiagonal matrix with off-diagonal $1/2$ and largest eigenvalue $\cos(\pi/(2N+2))$. Set $g=\sqrt{1-\cos(\pi/(2N+2))}$. Applying the triangle inequality to $\sqrt{1-\cos\theta}\,H$ shows that the norm fraction in the remaining orders must be at least

$$
 \delta_*=\frac{g-\sqrt{1-p}}{g+\sqrt{2}}
$$

when the numerator is positive. For each plane-wave factor the order $k\ge0$ coefficient has magnitude $|J_k(\omega|X|)|\le z^k/k!$ with $z=\Omega h/2$, by the integral representation of the Bessel function. Sum the squared tail on both sides, bounding successive ratios by $z^2/(N+2)^2<1$. The resulting multiplier on the original energy cap is at most

$$
 \frac{2z^{2N+2}}{(N+1)!^2[1-z^2/(N+2)^2]\delta_*^2}.
$$

At $N=8$ and $\Omega h=1$ this is $1.16711\times10^{-14}$. This restriction concerns a very narrow beam from a very small region. Letting the parent take momentum, spreading the current, using other polarizations or resolving higher frequencies changes the test. No all-frequency bound or physical radiated fraction follows.
