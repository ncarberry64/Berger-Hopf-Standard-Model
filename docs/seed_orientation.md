# What a single tilted charged wave can supply

[Seed flow](BHSM_SEED_FLOW.md) · [Charged orientations](capture_geometry.md) · [Orbit response](formation_selection.md) · [Calculation](../src/bhsm/systems/seed_tilt.py) · [Checks](../tests/test_systems_seed_orientation.py)

**A single relative orientation can give both first shape changes a restoring sign.** That result is conditional on transferring the spatial cubic into the earlier free directional release. The free charged beat has a different time dependence and carries a density and current of its own. The calculation below identifies what still has to be transferred.

## Start from the existing charged geometry

Use the holomorphic direction of the opposed path in the [capture test](capture_geometry.md), measured relative to the two axes of the central tube,

$$
 w=\sqrt{x}\,z_1+e^{i\delta}\sqrt{1-x}\,z_2,\qquad 0\le x\le1 .
$$

A common rotation of tube and waves cannot change $x$. The free angular columns $f_n=\sqrt{n+1}\,w^n$ have spin up and spatial eigenvalue $d_n=n+3/2$. Their densities $|f_n|^2$ are invariant under common phase rotation, so **tilting a single occupied level cannot generate the required cubic**. A coherent transition can. The [charged mode scan](selection_modes.md#what-is-resolved) already found growth near first-angle number three on the occupied stationary state. Here we isolate the free spatial overlaps for the two level differences of three adjoining $n=5$. This does not rotate the interacting eigenproblem or assume its growth rates survive.

For $l<h$, $h-l=3$, the spatial beat is $\bar f_l f_h=\sqrt{(l+1)(h+1)}|w|^{2l}w^3$. In coordinates with $w$ as first axis, $|w|^2$ is uniform on $[0,1]$. Thus its projection on the unit complex harmonic $2w^3$ is

$$
 P=\frac{2\sqrt{(l+1)(h+1)}}{h+1},\qquad
 \frac{P^2}{\|\bar f_l f_h\|^2}=\frac{4(l+h+1)}{(h+1)^2}.
$$

All remaining power has higher spatial degree. For positive free energies $e_n=\sqrt{d_n^2+\mu^2}$ take $\theta_n=\tfrac12\arctan(\mu/d_n)$. With spinors $(\cos\theta_n,\sin\theta_n)$ the projected number density, Hopf current and free lapse vertex per complex beat amplitude are

$$
 \rho=P\cos(\theta_h-\theta_l),\qquad
 j_K=P\cos(\theta_h+\theta_l),\qquad
 V_F=(e_h+e_l)\rho/2.
$$

Continuity gives $(e_h-e_l)\rho=3j_K$ since $K w=iw$. The lapse vertex uses the [symmetrized free Hamiltonian](selection_joint.md#keep-the-coupling-in-both-directions). The angular shape also applies to a negative-energy column pair with the corresponding energy, current and occupation signs. The two rows below refer to positive free levels at the saved optical mass $\mu=0.00044593659685$.

| Levels | Cubic power fraction | Beat frequency | Frequency minus fast gravity frequency |
|---|---:|---:|---:|
| 2, 5 | 8/9 | 2.99999998689 | +0.14757850007 |
| 5, 8 | 56/81 | 2.99999999517 | +0.14757850835 |

Neither beat coincides with either [free gravity frequency](formation_gravity.md). Detuning allows a driven response. The wave amplitudes, source history, compensating matter and conversion into the hidden third sky moment remain unknown.

## Keep the two axis responses separate

Test the spatial pattern $\operatorname{Re}w^3$ in the [existing free release](formation_selection.md#which-spatial-patterns-contribute), per unit $I\epsilon^2$. Its mean square is $1/8$. In the ordered real basis with phase shifts $(z_1^3,\sqrt3 z_1^2z_2,\sqrt3 z_1z_2^2,z_2^3)$ the powers are

$$
 (x^3,\ 3x^2(1-x),\ 3x(1-x)^2,\ (1-x)^3).
$$

Different longitude pairs decouple under the orbit projection. The relative phase $\delta$ drops out there. A uniform distribution of $x$ would give power $1/4$ in each component by integration. No such distribution is needed here.

Put $t=2x-1$, $v=x(1-x)$ and $p=1-3v$. The pure powers differ by $t(1-v)$ and the mixed powers by $3tv$. Write $R=X^2+Y^2,\ \Delta=X^2-Y^2$ in the previous orbit labels. After averaging each label sign, retain half the difference between each orbit response and its axis exchange. Applying the [orbit divergence](formation_selection.md#compute-the-orbit-mean-without-choosing-a-second-order-metric) to the unpaired Fourier powers gives this part as $\Delta(a+bR+c\Delta^2)/32$. The rows below are the coefficients on $d_1=5h^2-E$ and $d_3=3E-5h^2$, now using $h$ for the lapse variation and $E=\dot u^2+13u^2$.

| Longitude pair | Flight term | $a$ | $b$ | $c$ |
|---|---|---:|---:|---:|
| 3, 0 | $d_1$ | 153 | −234 | 81 |
| 3, 0 | $d_3$ | 9 | 30 | 9 |
| 2, 1 | $d_1$ | −183 | 474 | −243 |
| 2, 1 | $d_3$ | 33 | −22 | −27 |

On the [central stationary tube](forward_tube.md) let $s$ denote the absolute normal cosine and $S=\sqrt{s^2+\Delta^2}$ the flight factor. Form the moments on one incident hemisphere with full-sky normalization,

$$
 M=4\int_{s>0}s^2 S (1,R,3\Delta^2)\,\frac{d\Omega}{4\pi}
   \simeq(0.517327906,0.089570726,0.036555726).
$$

The $\phi$ response differentiates in $X^2$ at fixed $Y^2$. The derivative yields $a+bR+3c\Delta^2+b\Delta$, and the last term integrates to zero by exchange. The $\psi$ response has the opposite sign for this part. Contract each row with $M/32$ in table order to obtain $C_1,C_3,L_1,L_3$. Recover the mean from the earlier balanced calculation. The individual stiffness changes are

$$
 \begin{aligned}
 K_{\phi,\psi}&=\frac{3M_0}{16}\big[(180p-80)h^2+(26-44p)E\big]\\
 &\quad{}\pm t\big[(1-v)(C_1d_1+C_3d_3)+3v(L_1d_1+L_3d_3)\big].
 \end{aligned}
$$

## Test a single tilt and its limits

The two coefficients of $K_\phi$ are cubic polynomials in $t$. For $K_\psi$ substitute $-t$. Testing between all real roots in the physical interval gives both coefficients strictly positive for both axes when

$$
 0.52863429<|2x-1|<0.58870518 .
$$

The numerical endpoints change by less than $5\times10^{-12}$ from quadrature order 64 to 128. These are rounded estimates for the strict coefficient test. The corresponding $x$ intervals are approximately $(0.20565,0.23568)$ and $(0.76432,0.79435)$. For axial waves the $E$ coefficients fail at a lapse return. Equal mixing fails the $h^2$ test near launch.

At $t=1/\sqrt3$ the pure fraction is exactly $1/2$. The resulting rows on $(h^2,E)$ are $(1.59797013,0.74775390)$ and $(0.34200951,0.02823796)$. Their signs follow even without numerical quadrature. The bounds $s\le S\le(1+s^2)/2$ and the azimuthal averages $R=(1-s^2)/2$, $\langle\Delta^2\rangle=(1-s^2)^2/8$ give

$$
 (1/2,1/12,1/32)\le M\le(8/15,2/21,4/105).
$$

Taking the smaller endpoint product for each moment in each coefficient bounds all four from below by $0.0254$. Thus this example gives a positive change at every finite positive time of the free release. The earlier absence of a uniform margin still applies. The result does not cover moving boundary delays or overcome the bare negative stiffness at a specified intensity.

The [static opposed family](capture_geometry.md#electromagnetic-work-along-the-two-families) has decreasing electromagnetic trial energy throughout the interval at this mass. It supplies no interior minimum to hold the alignment. Tilting just its missing column from $x=0$ changes the pair's angular totals by $(-5x,+5x)$ even before adding the beat. A physical history must carry the recoil, generate the coherent levels and deliver the required directional moment while evolving the other sources. No trip of the earlier history is repeated.
