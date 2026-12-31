# How much work can the same flow give back?

[Study](BHSM_RETURNING_FLOW.md) · [Perfect reflection](boundary_echo.md) · [One hit](boundary_drag.md) · [Calculation](../src/bhsm/systems/recirc_static.py) · [Tests](../tests/test_systems_recirc_static.py)

**At a face that turns one quarter of the flow on each visit, the next visit can give back at most one sixteenth of a small speed pulse's work.** With as many later visits as desired the bound rises to one quarter. The other energy stays in the rays. A signed change in the surrounding current can persist after the torque has stopped.

This is a calculation on the fixed [optical parent](circulation_streams.md). Both outgoing populations return. Each encounter splits the incident **intensity** in the same proportions, with no dependence on previous choices and no interference. A fraction $\epsilon$ reflects elastically in the face frame, the rest passes through. The choice $\epsilon=1/4$ illustrates this rule. No microscopic value is known.

## Follow both paths

At the stationary single meridian both branches return to the same latitude and direction of departure after $T=2\pi$. Let $I_e,I_o$ be the parts of the saved intensity even and odd in $u=p_\phi/E$ at fixed $v=p_\psi/E$. Reflection interchanges $u$ and $-u$. Each visit therefore preserves $I_e$ and multiplies $I_o$ by $q=1-2\epsilon$. Starting with uniform orbital phases, at time $nT$ the whole population is $I_e+q^n I_o$. The ray angular momentum about $\phi$ is $-5q^n$ and the next impulse on the face is $-10\epsilon q^n$. The other angular momentum stays fixed. Energy is unchanged. A restraint receives the load if the face is held.

For any $0<\epsilon<1$ the limiting impulse summed over all visits is $-5$. For a quarter, the first two are $-2.5$ and $-1.25$. After eight only $-0.01953125$ remains in the rays. Above one half the impulse alternates with shrinking magnitude. Perfect reflection alternates forever and complete transmission makes no change. These statements at rest hold for the full initial imbalance.

## Return of a speed disturbance

For motion use the [paired-sky expansion](boundary_echo.md#first-order-return-for-a-small-change-of-speed). Work to first order in the speed $\Omega(t)$ about $I_e$. An initial odd perturbation may also be included to first order in its amplitude. The full unscaled odd sky above is a separate static test. Write $y=r^2$, $x=u/r$ and
$$
 Z=4I_e+u I_{e,u}+v I_{e,v},\qquad H=uZ-yI_{e,u}.
$$
An incident odd perturbation $h(t)$ gives $h(t+T)=q h(t)+2\epsilon H\Omega(t)$. The transmitted part leaves $h$ unchanged. The reflected part flips it and adds the Doppler term. The linear perturbation travels along the resting paths. This expansion applies to smooth small drives on fixed finite intervals, subject to the grazing and switching qualifications of the earlier calculation.

Define $G\simeq297.7734363$ as the earlier even drag coefficient and measure the odd angular flux **at the resting cut** by $b=(\pi G)^{-1}\int\langle x|x|h\rangle dy$. The same functional takes $H$ to one. The direct moving-face term supplies the remaining torque. Thus
$$
 b(t+T)=q b(t)+2\epsilon\Omega(t),\qquad
 \mathcal T(t)=\epsilon G[b(t)-\Omega(t)]=-\tfrac G2[b(t+T)-b(t)] .
$$
Given $b$ on the first interval this is causal. For an initially paired sky it gives $b(t)=2\epsilon\sum_{j\ge1}q^{j-1}\Omega(t-jT)$ with zero drive before launch. At any instant the packet arriving in another $s$ units carries angular momentum $(G/2)b(t+s)\,ds$ for $0<s<T$. This entire interval is already in flight. Consequently $L(t)=(G/2)\int_t^{t+T} b(s)\,ds$ obeys $\dot L=-\mathcal T$.

## Work available to the same face

To quadratic order the power given to the rays is
$$
 -\Omega\mathcal T=\tfrac G4[b(t+T)^2-b(t)^2]
        +G\epsilon(1-\epsilon)[\Omega(t)-b(t)]^2.
$$
The first term accounts for the changing angular signal. The second is a positive remainder of the split when the speeds differ. The identity gives a work bound for this control. It introduces no external absorber, and does not identify the remainder with heat. The full optical exchange is still $\Delta E=\Omega\Delta p_\phi$ per hit. The quadratic signal by itself is not the total energy.

Take a pulse $f$ within the first interval on the paired sky. Its cost is $W_1=\epsilon G\int f^2$. Repeating it one period later costs $2(1-\epsilon)W_1$ in total. Reversing it costs $2(1+\epsilon)W_1$. These give $1.5$ and $2.5$ times the initial cost at a quarter, and recover the perfect reflector's zero and four.

To optimize later work fix a phase in the pulse. The first return has $b_1=2\epsilon f$. Over the next $N$ visits the work per phase after launch, divided by $G/4$, is
$$
 b_{N+1}^2-b_1^2+\frac{1-\epsilon}{\epsilon}
 \sum_{j=1}^N(b_{j+1}-b_j)^2 .
$$
Equal increments minimize the sum for fixed endpoint. Minimizing over the endpoint gives $b_{N+1}=b_1(1-\epsilon)/(1-\epsilon+\epsilon N)$. The largest recoverable fraction of $W_1$ is $\epsilon^2N/(1-\epsilon+\epsilon N)$, approaching $\epsilon$ in the linear model. Each phase can use the same sequence of pulse multipliers. At a quarter this gives 6.25% in one visit and 18.75% in nine. This is a controlled extraction bound, separate from free motion.

## What speed survives on a free support?

Give the support constant positive angular inertia $J$ in the linear model, with $J\dot\Omega=\mathcal T$. The finite budget selects
$$
 \Omega_\infty=\frac{J\Omega(0)+L(0)}{J+R},\qquad R=GT/2 .
$$
For $0<\epsilon<1$ this is an attracting speed within each fixed total. To see this, set
$$
 V(t)=\tfrac J2(\Omega(t)-\Omega_\infty)^2+
       \tfrac G4\int_t^{t+T}(b(s)-\Omega_\infty)^2ds .
$$
The conserved total makes $\Omega_\infty$ the minimizing common offset. The work identity gives $\dot V=-G\epsilon(1-\epsilon)(b-\Omega)^2$. Write $A=\int_t^{t+T}(b-\Omega)^2ds$ and $k=\epsilon G/J$. On that interval $|\Omega(s)-\Omega(t)|^2\le k^2TA$. Using $\Omega(t)$ as a trial offset gives $V(t)\le (G/2)(1+k^2T^2)A$. Hence
$$
 V(t+T)\le\left(1-\frac{2\epsilon(1-\epsilon)}{1+k^2T^2}\right)V(t).
$$
This proves convergence of the speed and of the incident moment in period mean square. The remaining odd part $h-Hb$ simply multiplies by $q$ per visit. The result concerns the delay equations. Long-time convergence for finite moving trajectories would require a separate estimate of changing hit times and positions.

## Does a local difference remain?

For the direct ray contribution to the [current diagnostic](boundary_stream.md#what-is-measured), compare the final flow with the initial one. At fixed labels the initial azimuth is uniform. The chance to hit at orbital time $a$ is $|u|\,da/(Ty(a))$ because the azimuth advances at $u/y$ and winds once. Thus the mean $y$ **at contact** is $|u|$. The full flight averages the angular symbol $k_j$ independently of its starting phase. For an initial perturbation $\delta I_o$ the limiting orbit-averaged change is
$$
 \Delta\bar I=-\delta I_o+\Omega_\infty (uZ-|u|I_{e,u}),\qquad
 B_j=\int_{|u|+|v|\le1}\overline{k_j}\,\Delta\bar I\,du\,dv/2 .
$$
Integrating $u$ against the speed term independently gives $R=935.48283993$. The [drag integral](boundary_echo.md) gives a second interpretation, $R=\pi G=2\int |u| I$. Here the integral uses normalized phase volume and sky measure. The saved exchange symmetry makes this twice the integrated absolute $\psi$ momentum as well. This slope uses the small-speed limit **before** arbitrarily many returns.

The first three $B_j$ determine the direct change $c^TAB$ using the saved angular projection. The two Gaussian orders 24 and 32 agree within $10^{-9}$ before rounding. A separate test differentiates the moving collision integral and checks the full flight average.

| Control | $\phi$ momentum left in rays | Speed | Direct drift change |
|---|---:|---:|---:|
| Held, full initial sky | 0 | 0 | $-0.0006764660$ |
| Free from rest, $J=R$, per unit small $\delta$ | $-2.5$ | $-0.0026724167$ | $-0.0006791642$ |

The equal-inertia control splits the initial $-5\delta$ equally. A zero total would leave zero common speed. The two entries are changes relative to the initial population. They include neither the support's own projected current nor any feedback of geometry, strain or the charged state. Even at a held face, zero optical work does not pay the cost of changing a dynamical field. The action must still supply the interface, its inertia, any compensating currents and the joint energy balance before this can establish recovery of an electron.
