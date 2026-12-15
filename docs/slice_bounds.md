# Does the response follow a particle through the history?

A particle prepared once and a particle prepared anew at the last slice can have **opposite changes in the same current component**. This happens on the saved gauge-invisible direction for a whole interval of mass ratios. The propagated energy and spatial stress also respond. We can determine these signs before choosing an absolute conversion between geometry and particle units.

[Saved directions](../artifacts/systems/slice_path.json) · [Origin of the gauge-invisible direction](carrier_response.md) · [Rational interval calculation](../src/bhsm/systems/slice_bounds.py) · [Checks with independent spinors](../tests/test_systems_slice_bounds.py)

## Precisely which comparison

On the [canonical local lepton symbol](systems_charged.md), rescale the spinor by $R^{3/2}$ to use a fixed norm. Take the positive signed momentum of the lowest spatial level. On a proper-time interval the spinor and its Pauli expectations obey

$$
i\dot\psi=(mX+pZ)\psi,\qquad
p=\frac{3}{2R},\qquad
\dot b=2(m,0,p)\times b,\qquad b=(x,y,z).
$$

Use a constant positive mass and zero external fields. Prepare the normalized positive eigenstate at node $i=1$, propagate to $f=369$, and read the energy and current there. Vary the preparation with the initial momentum on each nearby history. In the second comparison replace the propagated state at $f$ by the positive eigenstate of the final symbol. The latter changes the preparation.

Use the **radius term only** at fixed proper duration $T$. For $l=\log R$, write $r=\delta l$, so $\delta p=-pr$. Each step lasts $T\Delta u$ and uses constant $l,r$ equal to the averages of its two printed endpoint values. The initial and final readouts use the corresponding node values. The spinor is continuous through these jumps. There is no imposed far boundary condition. The time coordinate here is Lorentzian proper time.

Let $L$ be the elapsed time between the two interior nodes. Define $E_i=\sqrt{m^2+p_i^2}$, $\alpha=m/E_i$, $\beta=p_i/E_i$ and $s=p_f/p_i$. The initial state and its tangent are

$$
 b_i=(\alpha,0,\beta),\qquad
 \delta b_i=(\alpha\beta^2,0,-\beta\alpha^2)r_i .
$$

## Uniform control of the propagation term

Write $U$ for the unitary evolution. Hold the reference initial spinor fixed when differentiating $U$ alone. Duhamel's identity gives the real insertion

$$
K=\langle\psi_i,iU^\dagger\delta U\,\psi_i\rangle
  =\int_{t_i}^{t_f}z(t)\delta p(t)\,dt.
$$

This isolates the propagator part. It is defined with the displayed Hamiltonian and phase convention. A physical phase comparison needs a reference.

The printed $l$ increases. Let $V=l_f-l_i$ and $n=(m,0,p)/\sqrt{m^2+p^2}$. On each constant segment, rotation about $n$ preserves the distance from $b$ to $n$. At a jump this distance can increase by at most the change of $n$. The angle of $n$ from the positive $Z$ axis is $\arctan(m/p)$, with derivative $mp/(m^2+p^2)\le\beta$ in $l$. The total variation of the direction is therefore at most $\beta V$. Since $b_i=n_i$,

$$
 |z(t)/\beta-1|\le 2V,\qquad
 \left|K/\beta-\int\delta p\,dt\right|\le 2VA,\qquad
 A=\int|\delta p|\,dt .
$$

For **every** $m>0$, the hidden direction gives $K/\beta$ between $-2.742231$ and $-2.742051$ in units of $10^{-9}$. The visible direction gives between $3.235503$ and $3.235674$ in units of $10^{-5}$. The time integral retains a response even when the gauge boundary reading vanishes.

## A moving initial state and a final measurement

Write $\Delta p=p_i-p_f\ge0$ and $C=1+2L\Delta p$. The equation for $b-b_i$ has a rotating homogeneous part and a forcing of magnitude at most $2\alpha\Delta p$. Hence $\|b-b_i\|\le 2\alpha L\Delta p$ and $\sqrt{x^2+y^2}\le\alpha C$. The tangent forcing is $2\delta p(-y,x,0)$, so

$$
 \|\delta b\|\le\alpha B,\quad B=\beta|r_i|+2CA,\qquad
 |\delta\dot y|\le 2E_i\alpha B+2\alpha C|\delta p|.
$$

Use $\delta y_i=0$ and integrate $\delta\dot z=2m\delta y$ a second time. With $J=\int (t_f-t)|\delta p(t)|\,dt$, at every step

$$
 \left|\frac{\delta z}{\beta\alpha^2}+r_i\right|
 \le D=\frac{2(E_iL)^2 B+4E_i C J}{\beta}.
$$

After expanding $B/\beta$, the bound grows with $m/p_i$. Evaluating at an upper ratio therefore covers the whole interval below it. For fresh preparation instead,

$$
 \frac{\delta z_{\rm fresh}}{\beta\alpha^2}
 =-s(E_i/E_f)^3 r_f,\qquad
 s\le s(E_i/E_f)^3\le s^{-2}.
$$

The following outward summaries hold on $0<m/p_i\le1000$. The upper ratio is a test range. No lepton mass or absolute unit was used to set it.

| Response | Hidden direction | Visible direction |
|---|---:|---:|
| Carried $\delta z/(\beta\alpha^2)$ | $[9.4110,15.1340]\times10^{-6}$ | $[0.11009,0.18057]$ |
| Fresh $\delta z/(\beta\alpha^2)$ | $[-36.9212,-36.9197]\times10^{-6}$ | $[0.14530,0.14531]$ |
| Carried $\delta E/(p_i\beta)$ | $[-36.9213,-36.9182]\times10^{-6}$ | $[0.14530,0.14531]$ |
| Carried $\delta(pz)/(p_i\beta)$ | $[-36.9208,-21.7849]\times10^{-6}$ | $[0.14529,0.32587]$ |

Here $z$ is the signed Pauli projection. To convert it to a current coefficient use the appropriate charge, angular mode and normalization. A volume density includes a further term. With $\mathcal V\propto R^3$, the sign of $\mathcal V_f\,\delta(z/\mathcal V)/\beta=(\delta z-3zr_f)/\beta$ is negative for the hidden direction and positive for the visible one. This distinction matters when comparing a per-particle response with a source density.

## Separate preparation from propagation

There is a third comparison. Keep the **same initial spinor** in the perturbed problem and vary the Hamiltonian alone. The initial tangent is zero. With $A(t)=\int_{t_i}^t|\delta p|\,ds$, the same argument now gives $\|\delta b(t)\|\le 2\alpha C A(t)$. Let $J_s=\int(t_f-t)\delta p(t)\,dt$. In the equation for $\delta\dot y$ keep the term $2\alpha\delta p$. The remaining terms are bounded by $2E_i\|\delta b\|+2|\delta p|\,|x-\alpha|$. Integrate twice using $|x-\alpha|\le\alpha(C-1)$ and $\int(t_f-t) A(t)\,dt\le LJ/2$. This gives

$$
\left|\frac{\delta z_{\rm fixed}}{4m\alpha}-J_s\right|
\le (E_i C L + C-1)J .
$$

The signed moment $J_s$ weights the history by remaining time. For $0<m/p_i\le1000$ the fixed-input response divided by $4m\alpha$ lies in $[-1.034,-0.320]\times10^{-13}$ for the hidden direction and $[1.857,2.922]\times10^{-9}$ for the visible direction. On the hidden direction the initial preparation term must therefore dominate the change from propagation alone. The signs refer to $z$. The lepton charge reverses them for the integrated current.

## Change the interpolation

The separate `interpolation_test` in the [record](../artifacts/systems/state_response.json) allows the log radius and its variation to move independently between their endpoint values, each monotonically on each individual interval. The sign of the variation itself may change. For each step enclose $p/p_i$ by its endpoint range and $r$ by its endpoint range. Multiply the intervals to enclose $\delta p/p_i$, integrate against the nonnegative constant and remaining-time weights, and use the maximum absolute endpoint for the absolute bounds. Total variation is unchanged under monotone filling. The rotation and work bounds extend by ordered step approximation, or by integrating $dE=z\,dp$ for continuous profiles of bounded variation.

Even with that freedom, the hidden direction gives $\delta z_{\rm fixed}/(4m\alpha)$ in $[-1.051,-0.302]\times10^{-13}$ and $\delta z_{\rm carried}/(\beta\alpha^2)$ in $[9.398,15.147]\times10^{-6}$ on the same mass range. The energy and trace signs persist too. This does not cover overshoots, a changed duration, or independent uncertainty in the nodal values.

## Check the source by work at each jump

The integrated single-mode energy $E=mx+pz$ stays constant during a step. At each jump it changes by $z\,\Delta_j p$, including the jumps at both ends. Differentiate this exact balance and use $\delta E_i=\beta\delta p_i$. With $W=\operatorname{TV}(r)+\max |r|(1-s)$, the variation of $\delta p/p_i$ across all jumps is at most $W$ by the product rule for differences. The successive midpoint averages cannot increase total variation. Telescoping gives

$$
 \left|\frac{\delta E_f}{p_i\beta}+s r_f\right|
 \le (1-s)(|r_i|+D)+2VW,\qquad
 \frac{\delta(p_f z_f)}{p_i\beta}
 =s\left(\frac{\delta z_f}{\beta}-r_f\frac{z_f}{\beta}\right).
$$

The spatial trace here is $pz$. These are single-mode sources. Gravitational propagation needs a conserved total source and a metric equation. Both formulas exclude a changing mass, external forces and boundary fluxes.

The calculation uses rationals on the printed data and outward bounds for square roots and exponentials. It encloses the exact piecewise comparison even for rapidly oscillating spinors in the stated domain. The checks independently differentiate products of complex matrix exponentials at several mass ratios. The enclosure does not include error in the archived path, a transfer from affine to nonlinear histories, selection of a global state, or uncertainty in the physical couplings.
