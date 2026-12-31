# Finite incoming ray control

[Ray calculation](../src/bhsm/systems/induction_leg.py) · [Independent tests](../tests/test_systems_induction_leg.py) · [Returning paths](BHSM_MOVING_ASSOCIATION.md) · [Hamiltonian coordinates](timing_orbits.md) · [Transport assumptions](contact_history.md)

Can the linear transfer be recovered along a moving ray whose endpoints are set by the displaced charge zero? Follow one ray backward in the saved reference coordinates. The event at optical time zero has first longitude zero and lies on the graph

$$
 y=\tfrac12+2\Re[a\,\eta\,e^{i\phi-i\omega t}].
$$

Here $\eta$ is the change in the zero of the signed density in the normal frame, reconstructed from the charged solution. The chosen **reference covector** has unit magnitude with positive radial projection $u=0.6$. The remaining projections are $\sqrt{1-u^2}(\cos 0.4,\sin 0.4)$. These are reference labels. The actual crossing speed is measured relative to the moving graph. The test uses a nongrazing ray. It supplies no angular average, physical seed wall or observer-independent local work.

## Moving ray and two prior events

Use the actual linear optical vertex $V$ reconstructed from lapse, shift and shear. Integrate the finite Hamiltonian $H=P W$ with

$$
W=1+2\Re[a\,e^{-i\omega t}V],\qquad
(\dot\tau,\dot\alpha,\dot\beta)=(W-XW_X-YW_Y,W_X,W_Y),
$$
$$
(\dot X,\dot Y,\dot{\log P})=(XW_\tau-W_\alpha,YW_\tau,-W_\tau).
$$

Here $P$ is canonical momentum magnitude, $X=P_\phi/P$, $Y=P_\psi/P$ and $W_\beta=0$. The code takes analytic derivatives in these variables, checking $P_\psi$ independently. The ray propagates in a *supplied* linearly deformed field and marker at finite amplitude. Higher metric and charge responses, field evolution sourced by the finite ray, and conservation of the complete nonlinear system remain untested. In particular the deviations from the linear limit depend on this choice of continuation.

DOP853 integration finds the earlier exit and the earlier same-direction entry from the signed graph. Both times are free. Let their respective times before the present be $T$ and set $P(0)=1$. The intensity and its ratio to the stationary profile $I_0$ obey

$$
 \frac{I(0)}{I(-T)}=P(-T)^{-4},\qquad
 \frac{(I/I_0)(0)}{(I/I_0)(-T)}
 =P(-T)^{-4}\frac{I_0(X(-T),Y(-T))}{I_0(X(0),Y(0))}.
$$

The latter product is recorded as `relative_multiplier`. Both factors are positive. This is a ratio of relative brightness along the same characteristic. No initial population is reset or refilled at either event. A signed passive component obeys the first multiplicative rule as well, including zero by continuity.

## Independent linear limit

The unperturbed event intervals are $T_0=\operatorname{atan2}(u,X^2-Y^2)$ for the earlier exit and $\pi$ for the earlier entry. Expand the reference vertex on the unperturbed orbit through the chosen final event as $\sum_k V_k e^{ikt}$. At zero amplitude the relative multiplier is unity on every background orbit. Terms from endpoint shifts therefore vanish in its first derivative. The derivative with respect to real $a$ is

$$
\frac{2}{I_0}\Re\sum_k
\left[k(4I_0+X I_{0,X}+Y I_{0,Y})-I_{0,X}\right]
V_k\frac{1-e^{i(\omega-k)T_0}}{\omega-k}.
$$

Replacing the entire square bracket divided by $I_0$ by $k$ gives the log momentum transfer derivative. These evaluations use a 256-sample Fourier transform distinct from the moving ray integrator. Reversing $a$ reverses the phase by $\pi$. Both signs are integrated at magnitudes 0.005, 0.001 and 0.0002.

| Temporal mode | Relative multiplier derivative since prior exit | Since prior entry | Relative multiplier since prior exit at +0.005 |
|---|---:|---:|---:|
| Near $+1$ | $-1.44007\,10^{-5}$ | $-3.98150\,10^{-6}$ | 0.999999927969 |
| Near $-3$ | $+1.33919\,10^{-5}$ | $+1.84349\,10^{-3}$ | 1.000000066135 |
| Near $-1$ | $+1.78245\,10^{-4}$ | $+1.15067\,10^{-4}$ | 1.000000890993 |

For the three order-24 runs, the largest absolute centered derivative error in the relative multiplier across both legs falls from $3.90\,10^{-8}$ or less at 0.005 to below $6.4\,10^{-11}$ at 0.0002. The smallest responses reach floating-point cancellation in differencing. The signs refer to the chosen event, longitude, reference direction and phase. These measurements test transfer along individual rays. They do not imply stabilization, phase locking or an external source.
