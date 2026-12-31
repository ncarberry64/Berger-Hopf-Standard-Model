# What has to cross the electric contact?

[Study](BHSM_SPIKES.md) · [Winding test](spike_knot.md) · [Earlier inverse field](redistribution_current.md) · [Calculation](../src/bhsm/systems/spike_contact.py) · [Tests](../tests/test_systems_spikes.py)

**The saved field can return with the winding intact only if the surroundings move charge across a section where the total signed charge density vanishes.** A common motion of all charges gives zero there. Opposite charges moving differently can give nonzero current. This test is specific to the earlier inverse family, which prescribed the field and inferred the missing current. It is not a threshold for winding alone.

## Measure flux locally

Use exactly the [earlier state and error bounds](spike_knot.md). Write $\tau$ for conformal time and $t=-z$ for a spatial coordinate on the unit angular comparison sphere. This equator is a measuring section in the charged calculation. It is distinct from the parent median and the planar gap. Put
$$
 g=\nabla t=(y,-x,-u),\quad v=(y,-x,u),\quad h=v-g/3,
 \quad b(\tau)=d\omega\sin(\omega\tau),\quad \Omega=2\pi n .
$$
Here $n\ge12$, $0.999999<d\le1$, $0<\omega\le1$, $d\cos\omega<0.540303$, $b(1)>0.841469$. The field requires $\rho_T=4d\cos(\Omega\tau)t$ and a total current $j_T$ whose longitudinal coefficient is $-4d\Omega\sin(\Omega\tau)/3$. The additional current required is $J=j_T+4b v+r$, where $|r|<0.00402$ at every point and time. These are normalized conformal quantities in the saved units.

Let $\mathcal F_t$ be the proper area **mean** of $J\cdot g/|g|$ on a fixed regular level. Write $p=\sqrt{1-t^2}$, so $|g|=p$. The mean of $u^2$ on this two-sphere is $p^2/3$. Therefore $v\cdot g=p^2-2u^2$ has mean $p^2/3$, while the transverse $h$ contributes zero at every level. This removes the unknown transverse amplitude without assuming it vanishes. We obtain
$$
 \left|\mathcal F_t-\frac{4p}3[b(\tau)-d\Omega\sin(\Omega\tau)]\right|<0.00402.
$$

| Test on the equator $t=0$ | Necessary extra flux in model units |
|---|---:|
| First quarter of a fast reversal, $\tau=1/(4n)\le1/48$ | $\mathcal F_0<-100.49$ |
| End of the full period | $\mathcal F_0>1.1179$ |
| Signed integral over one period | $\int\mathcal F_0\,d\tau>0.6089$ |
| Integral of absolute value over one period | $\int|\mathcal F_0|\,d\tau>63.32$ |

For the first row use $b(\tau)\le\tau$. For the last two use $\int b=d(1-\cos\omega)$, with $\cos\omega\ge1/2$, and $\int_0^1\Omega|\sin(\Omega\tau)|d\tau=4n$. Large opposed crossings do not restore the initial charge distribution. Multiplying the signed bound by the section area divided by the full volume, $2/\pi$, gives an extra northern charge greater than 0.387 in the normalized convention, starting from zero. This is a hemisphere integral. The [earlier dipole bound](redistribution_current.md) weights charge by position instead.

If extra carriers are restricted to an area fraction $f$ of this cut at the fast quarter, the peak absolute normal current **within their support** must exceed $100.49/f$. For example $f=1/4$ requires more than 401.96. This follows by integrating a bounded current, independently of the number of passages. A planar throughflow fraction is not an area fraction of this cut. Concentrating a fixed required transfer into a smaller region raises the required local current. No capacity or available charge population is assumed.

## A constructive test with two opposite charge streams

One can go further than the section bound. Work in the same normalized volume. Suppose the **extra** source consists of causal carriers, so the sum of their absolute charge densities $M$ satisfies $M\ge |J|$ in the normal frame. This assumption can be tested for actual charged populations. A polarization term or a displacement current need not admit that interpretation.

At $\tau=1/(4n)$ use the latitude formula on **every** level, with $\langle p\rangle=8/(3\pi)$ under normalized volume. Triangle inequalities give
$$
 \langle M\rangle\ge \langle |J|\rangle
 \ge \frac{8}{3\pi}\left(\frac{8\pi n d}{3}-\frac1{3n}\right)-0.00402
 >85.30 .
$$
This is a requirement on the absolute charge of the additional carriers in the saved units. A zero net charge does not reduce it. It is independent of the transverse amplitude. Concentrating current into a small portion of each level cannot evade the integral.

Can the missing charge and current even be represented by separately conserved streams? Take the actual extra signed density $\sigma=\rho_T-\rho_{\rm legs}$ and current $J$ from the inverse calculation. For any time-independent $M(x)>|\sigma|+|J|$ throughout the motion, put
$$
 n_\pm=(M\pm\sigma)/2,\qquad F_\pm=\pm J/2.
$$
These are **unsigned** carrier densities and their respective number fluxes, in unit charge magnitudes. Each satisfies $\partial_\tau n_\pm+\operatorname{div}F_\pm=0$, and $|F_\pm|<n_\pm$. Their charged difference gives exactly $(\sigma,J)$, including its twist and current reversals. They start locally balanced. The speed inequalities are pointwise. This construction uses normalized comoving densities on the conformal sphere.

For the purely longitudinal prescribed field at $n=12$ one explicit choice is
$$
 M(t)=4d\sqrt{t^2+\Omega^2(1-t^2)/9}+4.01 .
$$
The square-root term is the maximum over a cycle of $|\rho_T|+|j_T|$ by the sine and cosine phases. The free leg density and current satisfy $|\rho_0|+|j_0|\le4$ by Cauchy–Schwarz using $t^2+|v|^2=1$ and $\omega\le1$. The same analytic product estimate as for the current applies to the density, so the two errors together cost less than 0.00804. The buffer 4.01 covers them. Use $\sqrt{x^2+y^2}\le x+y^2/(2x)$ for $x=\Omega p/3>0$, and $\langle t^2/p\rangle=4/(3\pi)$. The endpoint singularity of this bound is integrable. Thus
$$
 \langle M\rangle\le\frac{64n}{9}+\frac{4}{n\pi^2}+4.01<89.38\quad(n=12).
$$

For this one history the required extra stock is therefore bracketed kinematically. Every causal realization needs more than 85.30 in normalized unsigned charge, and a conserved two-stream realization exists below 89.38. This is neither a particle count nor a measured charge. The construction specifies currents from an already chosen field, makes no claim of solving charged matter dynamics and supplies no stress tensor, replenishment process or reason for this occupancy. It retains the earlier final dipole imbalance. It cannot be added to the protected calculation as an independent source with its own unaccounted reaction.

## Can the spacetime motion supply this on its own?

Use the [shift convention](gap_metric.md#which-current-is-measured) $ds^2=-d\tau^2+g_{ij}(dx^i-U^i d\tau)(dx^j-U^j d\tau)$ on a regular slice. Keep the spatial comparison metric and unit lapse, the densitized electric displacement history and the normal charged-leg current within the stated envelope. Ask only what adding the shift terms to the electromagnetic source can supply. This is an inverse compatibility test. Changing the metric also changes the evolution of matter in a full solution.

At fixed spatial metric write $\mathcal D=D/\lambda$ in the [inverse convention](redistribution_current.md), so $\operatorname{div}\mathcal D=\rho_T$. Raising Maxwell's indices, the spatial antisymmetric tensor gains $U^i\mathcal D^j-U^j\mathcal D^i$ relative to the normal magnetic term. The coordinate current includes charge transported with the normal observers. Bringing both changes to the source side gives
$$
 J_U=\rho_T U-\operatorname{curl}(U\times\mathcal D).
$$
These two terms have different meanings. Only the first carries charge across a closed section. At $t=0$, $\rho_T=0$ throughout the comparison. The flux of a globally regular curl through that closed section vanishes by Stokes' theorem. Hence $\mathcal F_0[J_U]=0$ **for every regular shift**, independent of its strength or directional structure. The conclusion also holds at a moving cut coincident with this section at the measurement instant because its sweep multiplies zero total density. At the first fast quarter the total charge density vanishes on the entire sphere. A field acting by a curl alone cannot create the required change of longitudinal displacement.

If the physical accessible section has holes, Stokes' formula has line terms at the edges. Keep those terms and the compensating surface currents when closing the full contact. A new boundary, changed displacement history, varying material polarization, lapse variation or changes of the normal matter current require a new test. Assigning an arbitrary shift to spacetime inside the energy pattern has no meaning here.

## A separate whole-surface test

At the endpoint put $W=v+g=h+4g/3$. With normalized volume $\langle W,v\rangle=1$ and $|W|\le2$. Thus $\langle W,J\rangle>4(0.841469)-2(0.00402)>3.3578$. Use $\operatorname{curl}W=-3h$, $\mathcal D=-4dg/3$ and the self-adjoint curl on the closed sphere. Then
$$
 \langle W,J_U\rangle=4d\langle U,tW-g\times h\rangle .
$$
For $s=x^2+y^2$, the squared length of the kernel is $4s(1-s)$. Since $s$ is uniform on $[0,1]$ in the [earlier angular test](BHSM_LOCAL_GEOMETRY.md#what-a-radial-total-can-hide), its mean length is $\pi/4$. If fixed-coordinate lines are timelike, $|U|<1$ in this chart and the response is bounded by $\pi d$, leaving more than 0.2149 of this moment missing. This extra bound uses the timelike condition. The [prior nonround comparison](nonround_history.md#coordinate-and-clock-conventions) has some spacelike coordinate lines, where this bound cannot be invoked. The closed-section test above needs no such condition.

A nonzero current at zero signed density can be produced by countertransport of opposite charges. Demonstrating that BHSM actually supplies it requires the same carrier occupations, relative velocities, stress, field and reaction throughout. The [separate prescribed kinetic-weight history](closure_response.md) keeps winding without returning this electric field. It is an explicit reason not to apply this current threshold to every possible recovery.
