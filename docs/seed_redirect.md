# How two angular directions change the cost of deflection

[Seed flow](BHSM_SEED_FLOW.md) · [Elastic pressure](forward_transfer.md) · [Calculation](../src/bhsm/systems/seed_redirect.py) · [Checks](../tests/test_systems_seed_redirect.py)

**A single spiral can change both angular momenta and still leave one combination locked.** A second independent ripple releases that constraint. With equal light arriving from both sides, a changing shape can give the rays energy while opposite torques cancel. The energy comes from the moving surface. These are controls on a possible interaction during formation. The motion and illumination have yet to be derived from the seed.

## Finite slopes and speeds

Use the unit optical metric $-dt^2+dx^2+c^2d\phi^2+b^2d\psi^2$, $c=\cos x$, $b=\sin x$. Take the inside to be $x<f(\phi,\psi,t)$, equivalently $y=\cos^2 x>\cos^2 f$. On the graph define $g=(f_\phi,f_\psi)$, $q=(1,-g_1/c,-g_2/b)$ in an orthonormal frame, $N=|q|$ and $w=f_t/N$. Require $0<f<\pi/2$ and $|w|<1$.

Apply the [existing normal reflection law](forward_transfer.md#momentum-from-the-directional-flow) with direction cosine $s=v\cdot q/N$. For a unit direction $v$ of incident optical energy $E$, the contact gains

$$
 R=\frac{2E(v\cdot q-f_t)}{N^2-f_t^2},\qquad
 (\Delta p_x,\Delta L_\phi,\Delta L_\psi,\Delta E)_{\rm contact}
 =R(1,-g_1,-g_2,f_t).
$$

The outgoing ray has energy $E'=E-Rf_t$ and velocity $(Ev-Rq)/E'$. Multiplying its two orthonormal angular momenta by $c,b$ gives the opposite canonical kicks. The radial entry is a local impulse. Only the two angular momenta and energy are constant along free unit-sphere arcs. Transmission without redirection gives zero kick. A rigid pattern $f_t=-\Omega\cdot g$ satisfies $\Delta E=\Omega\cdot\Delta L$ at every impact. At fixed $\Omega$ it cannot give net work with zero net torque.

## A constraint that survives both kicks

For $f=F(m\phi+n\psi,t)$ the impulse preserves $nL_\phi-mL_\psi$. Suppose the same symmetry holds on **all** free legs and elastic contacts. Use the [complete transport and mixing hypotheses](formation_contact.md#an-endpoint-bound-beyond-the-retained-linear-sky), including reciprocal, energy-independent splits and identical unit endpoints. Set

$$
 U=L_\phi/E,\qquad V=L_\psi/E,\qquad
 Z=(nU-mV)/\max(|m|,|n|).
$$

The conserved ray quantity is $EZ$. The earlier argument applies with $Z$ in place of the second angular label. On a transported branch of energy factor $\alpha$, $Z'=Z/\alpha$, $I'=\alpha^4 I$, $d\mu'=\alpha^{-3}d\mu$. The two split partners share the conserved momentum and rest energy. Thus $\int |Z|I\,d\mu$ is conserved and neither sign maximum of $|Z|^4 I$ increases.

For $(m,n)=(2,1)$ take the positive launch $I=C+30V-dU$, $C=144\pi^2$, $d=30$ or $80/3$. Test a final phase average even under **simultaneous** reversal of $U,V$,

$$
 G=C+\Delta+D(A-1/3)+LUV+hH_4,\quad A=U^2+V^2,\quad
 H_4=\tfrac12[P_4(U+V)+P_4(U-V)] .
$$

Here $\Delta$ is the change of total normalized ray energy. Independent sign averaging would erase the shear $LUV$ needed for this test. On the diamond $|U|+|V|\le1$ with measure $dU\,dV/2$, the unsigned inventory gives

$$
 \frac7{18}\Delta+\frac5{162}D-\frac{11}{810}L-\frac4{729}h=0 .
$$

To reproduce the fractions set $U=sr$, $V=\pm s(1-r)$ on the half diamond $U\ge0$, count the simultaneous reversal and use Jacobian $s$. Split $r$ at $2/3$ to remove the absolute value, then integrate polynomials of degree at most six per variable.

As $z=|Z|\to1$ with sign $\sigma$, $V\to-\sigma$ and $U\to0$. Everywhere in that sector $|V+\sigma|,|U|\le2(1-z)$. Thus $z^4 I_0\le z^4[C-30\sigma+2(30+d)(1-z)]\le C-30\sigma$. The last inequality follows from $z^4[1+4(1-z)]\le1$. Average both sign bounds at the tips to obtain $\Delta+2D/3+h\le0$.

For $D>0$ these two necessary conditions imply

* With $\Delta=0$ one needs $L\ge755D/297$. The aligned quadratic $D[(U+V)^2-1/3]$ has $L=2D$ and would force $h=27D/40$, violating the tip bound.
* Keeping $L=2D$ and allowing work requires $h\le-81D/125$ and $\Delta\le-7D/375$. The rays must give up energy in this endpoint family.

Additional even moments, a second independent direction or a leg breaking the symmetry can change this conclusion. In particular the bounds do not constrain a general disturbance depending on both angles.

## Angular response of an illuminated surface

Write angular averages as $\langle\cdot\rangle$ and $B=\sin(2f)$. Relative to the reference volume $2\pi^2$ the area weight is $BN$. The radial projection cancels $N$. With signed normal pressure $P$, surface torque and power are

$$
 \tau=-\langle BPg\rangle,\qquad \mathcal P=\langle BP f_t\rangle .
$$

At fixed incoming sky and fixed shape let $f_t=u-\Omega\cdot g$ where $u$ is intrinsic deformation. The existing derivative $P_w\le0$ gives

$$
 -\partial_\Omega \tau=\langle B(-P_w)gg^T/N\rangle .
$$

Its rank is the dimension spanned by illuminated slopes with nonzero drag, up to sets of zero area. For unit isotropic incident intensity on each side $P=-2w(1+w^2/3)/(1-w^2)$. Hence $\mathcal P\le-2\langle B(u-\Omega\cdot g)^2/N\rangle$. Any normal motion costs the surface energy even if the total torque vanishes. This is a velocity response under maintained illumination. A returning sky can have a different pressure.

Take $f=\pi/4+a\sum_k\cos(k\cdot\theta)$ at the sample time, $a=1/12$, $\theta=(\phi,\psi)$. Use $k=(2,1)$ alone or paired with $(1,2)$. Rigid cases have $\Omega=(0.3,0.2)$, $\dot a=0$. The standing pair has $\Omega=0$, $\dot a=1/4$. All three have $|w|\le1/2$ by the triangle inequality.

| Control | Surface torque | Power into rays | Eigenvalues of negative torque derivative |
|---|---:|---:|---:|
| Single rigid | (−0.010840, −0.005420) | 0.004336 | 0, 0.034160 |
| Paired rigid | (−0.014953, −0.014274) | 0.007341 | 0.006792, 0.059618 |
| Paired standing | (0, 0) | 0.143751 | 0.008230, 0.069679 |

For the standing pair inversion reverses $g$ and preserves $BP$. Both total torques vanish exactly although the mean absolute local net torque is about 0.0458 on each axis. Smooth averages changed by less than $10^{-12}$ between 64 and 128 periodic points per angle. The controls establish possible exchanges under imposed movement. They do not supply the energy of deformation or demonstrate a stable particle.
