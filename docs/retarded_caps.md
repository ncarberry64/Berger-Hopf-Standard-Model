# A causal field in both sides of the parent

[Main results](BHSM_COUPLED.md) · [Shared preparation](coupled.md) · [Wave solver](../src/bhsm/systems/retarded_caps.py) · [Series arithmetic](../src/bhsm/systems/cone_series.py) · [Independent field tests](../tests/test_systems_cap_dynamics.py)

## What is being solved

Consider the following conditional reduction. Vary one common neutral trace for the intrinsic matter and the two reflected parent caps. Start from otherwise empty caps, with no incoming wave at formation. Retain the frozen [parent weight and angular equation](../theory/ae3_c2_photon_symbol_audit.md) at the round point. Allow the metric to respond through the two spatial lengths of the [Einstein comparison](axis_gravity.md). The force, energy and pressures all come from the same restricted matter and gauge Hamiltonian. Nothing in this calculation imposes a new physical contact coefficient or includes a second independent intrinsic photon.

The common-trace variation with a concentrated source **changes the transmission condition** relative to the [smooth resolved join, section 6](../theory/ae3_reciprocal_join_localization_enclosure.md). This is an explicit compatibility test. In a smooth parent, variation across the two artificial faces cancels the normal gauge and metric momenta. A separate intrinsic action varied on that trace contributes a current and a stress. At zero field the intrinsic derivatives $D_3=S/(2C)$ and $D_Y=3S/(2C)$ are nonzero for the prepared occupation. Even if opposing currents removed the gauge residual, variation of the intrinsic lapse would still see its nonzero energy. A smooth bounded bulk stress integrated across a shrinking collar tends to zero and cannot supply this concentrated term. An additional independent intrinsic gravitational variation, a distributed source or a changed jump law has to be justified by the joint action. The two metric equations below test the integrated work and gravity. They leave the full normal metric equation open.

## Coefficients on the causal region

Use $R=(A^2C)^{1/3}$, $s=\log(C/A)$ and conformal time $dt=R\,d\eta$. Unlike the frozen proper depth used in the [launch calculation](parent_launch.md), $x=\pi/2-\rho$ is **angular** distance into either cap. Put $f=\cos^2 x$, $\sigma=-(x+\sin(2x)/2)/\pi$ and $W=1-4\sigma^2$. Take radial length $R\,dx$ with zero shift. The horizontal angular lengths are

$$
 R\cos x\,e^{-s f/3},\qquad R\cos x\,e^{-s f/3},\qquad R\cos x\,e^{2s f/3}.
$$

This particular continuation of the [median lift](parent_enclosure.md) uses exponential interpolation in place of linear interpolation of squared lengths away from the median. Both agree at the median. The exponential choice preserves the angular volume pointwise. Its departure from the round squared metric vanishes as $\cos^4 x$ at the poles. We keep the identity material profile, reflection symmetry and fiber length $F=2R$. The [parent coefficient relations](BHSM_AETHER_EINSTEIN_CARTAN_JOINT_PUSHFORWARD_V15_75.md) give $K_{G5}\propto F^3$ and $K_{F5}/K_{G5}=F^2/2$ on their stated branch. Test $K_{F5}=K_0(R/R_0)^\nu$ with $\nu=5$, and with $\nu=0$ to isolate the effect. $K_0=1$ is a dimensionless control. The projected Einstein constant is independent of this normalization. Neither the frozen material weight nor the fiber law has been solved dynamically here.

For each neutral connection $u_i$ let $z_i=2,10/3$ from one parent $\mathrm{Tr}_{16}$. Both identical caps are included in

$$
 D_i^{\rm cap}=4\pi^2 z_i R K_{F5} W\cos x\,e^{-4s f/3},
 \qquad L=\frac{4e^{8s f/3}}{\cos^2 x}.
$$

Abbreviate this coefficient as $Z$. The conformal Lagrangian per direction is $\frac12\int Z(u_\eta^2-u_x^2-Lu^2)\,dx$. The reciprocal sign of the two axial exponents follows from the inverse axial metric in the time and radial terms and the two transverse inverse lengths in the angular magnetic term. With $v=u_\eta,g=u_x$, the field equation and source law are

$$
 \partial_\eta(Zv)-\partial_x(Zg)+ZLu=0,\qquad
 Zg|_{0}=R D_i,\qquad (w,b)=(u_3,u_Y)|_0 .
$$

Here $D_i=\partial_{u_i(0)}E_m$ from the [intrinsic Hamiltonian](coupled.md). Positive $x$ points into each cap. On the empty retarded front $x=\eta$ both $u$ and $v+g$ vanish. The nonzero one-sided derivatives describe a characteristic front. The fields vanish ahead of it. Switching on the current at formation is a weak initial-value experiment. It does not implement a smooth source turn-on or prepare an interacting vacuum.

## One energy and two metric variations

The proper energy densities per angular depth, summed over both neutral directions and both caps, are

$$
 T=\sum_i\frac{Z_i v_i^2}{2R},\qquad N=\sum_i\frac{Z_i g_i^2}{2R},\qquad
 B=\sum_i\frac{Z_i L u_i^2}{2R}.
$$

These are electric, radial field and angular magnetic contributions. Write $E_c=\int_0^\eta(T+N+B)\,dx$. At fixed canonical momentum $Zv$, metric variation gives the generalized integrated pressures

$$
 2P_t^c+P_l^c=\int[(\nu+2)T-\nu(N+B)]\,dx,\qquad
 P_l^c-P_t^c=-2\int f(T-N+B)\,dx .
$$

The first identity is $-\partial_{\log R}E_c$. The second is $-\tfrac32\partial_s E_c$. This includes the work associated with the assumed variation of $K_{F5}$. The effective pressures are conjugate to these two lengths. They need not coincide with local stress at any single cap depth. Use $E=E_m+E_c$ and $P_{t,l}=P_{t,l}^m+P_{t,l}^c$ in the spatial Einstein equations and initial constraint. The intrinsic part includes the scalar gradient and omits the local comparison field. The cap fields exert equal and opposite radial reactions by reflection.

The outward power at the wall has two independent evaluations,

$$
 \mathcal P=-\sum_i D_i v_i(0)/R
            =-\sum_i Z_i(0)v_i(0)g_i(0)/R^2 .
$$

The moving front contributes zero net energy defect because $u=0$ and $v=-g$ there. The two work equations are $\dot E_c=-2hP_t^c-kP_l^c+\mathcal P$ and $\dot E_m=-2hP_t^m-kP_l^m-\mathcal P$. Each side of the parent receives $\mathcal P/2$. For the [intrinsic measuring tube](coupled.md) with fraction $f_{\rm tube}$, assign $f_{\rm tube}E_m$ to the inside and $(1-f_{\rm tube})E_m$ to the outside. The tube sends $f_{\rm tube}\mathcal P$ into the parent, and its signed outward sweep is $-\dot f_{\rm tube}E_m$. No cap energy is counted again inside the tube. There is no surface store in this diagnostic. Its two charge contributions are $\mp3 f_{\rm tube}$ in structural units. Pressure, scalar torque and electric charge balance have separate meanings.

For the direction $u_Q=(3u_3+5u_Y)/8$, the boundary fields are $E_Q=-\partial_\eta u_Q/(RC)$, $B_Q=2u_Q/A^2$ and the radial component is $\partial_xu_Q/(RC)$. Just after launch $E_Q$ equals that radial component while $B_Q$ is zero. For the relative source vector $(1,3)$ the common fraction of the initial normal power is

$$
 \frac{(1+3)^2}{(6+10)(1/6+9/10)}=\frac{15}{16}.
$$

The orthogonal neutral component carries the rest. The ratio uses equal radial incidence and an empty incoming characteristic. The common factor of three between the two trace conventions cancels. A physical gauge normalization cannot be inferred from the ratio.

## An early test that separates the two geometries

The retarded continuum has its own shape test. At the front $v=-g$ and $u=0$. Thus $T-N+B$ vanishes at launch and the integrated cap pressure difference has zero first derivative. The scalar gradient starts at second order. At $A=C$ and $h=k$ the initial change in matter pressure difference comes from the interaction $\sum_i D_i(0)u_i(t,0)$. For elapsed proper time $t$,

$$
 P_l-P_t=-\mathcal P(0^+)t+O(t^2),\qquad
 \log(C/A)=-\frac{\kappa\mathcal P(0^+)}{6V_0}t^3+O(t^4).
$$

The second relation follows directly from the shear equation. The two cap runs test these coefficients before stepping to the endpoint. Exact roundness would require compensating stress already at first order. In the [empty local branch](round_stress.md) with kinetic weights $(6,10)$ the integrated pressure difference instead starts as $-2S_0^2 t^2/(5V_0)$, giving $\log(C/A)=-\kappa S_0^2t^4/(30V_0^2)+O(t^5)$. These different powers apply to matched empty initial fields and the specified abrupt current. They need not persist for another preparation.

## Working backward

Read the two forces from $Z_i g_i/R$ at the common boundary. Given the same kinetic weights and clock,

$$
 J_Q=-C(D_3+D_Y),\qquad a^2+d^2=\frac{C^2(3D_3-D_Y)}{W_H(w-b)} .
$$

The second reading needs $w\ne b$. At coincidence the scalar term vanishes from both forces. The inverse returns no mass reading there. The mass shift is $\sqrt{a^2+d^2}-1$ in fractional units. With the projected gravitational coefficient, infer

$$
 E=\frac V\kappa\left(h^2+2hk+\frac4{A^2}-\frac{C^2}{A^4}\right),
$$

$$
 P_l-P_t=\frac V\kappa\left[\dot k-\dot h+(2h+k)(k-h)
           +4\left(\frac{C^2}{A^4}-\frac1{A^2}\right)\right].
$$

These compare the wave and metric readings with the propagated matter and integrated field. The calculation uses full internal precision. Rounded printed forces near coincidence cannot resolve a tiny mass shift reliably.

## Numerical method and limits

Use homogeneous polynomials of total degree $n$ in $(\eta,x)$ in the wedge $0\le x\le\eta$. For $I=v+g$ solve

$$
 (\partial_\eta-\partial_x)I=(\partial_x\log Z)g-(\partial_\eta\log Z)v-Lu,\qquad
 (\partial_\eta+\partial_x)u=I .
$$

At each degree the wall slope fixes the new potential, the integrated stresses advance the ordinary variables, and the incident equation with zero front value fixes the new $I$. A monomial $\eta^{n-j}x^j$ contributes $\eta^{n+1}/(j+1)$ to the radial integral. Thus the metric source depends only on already available wave derivatives. The interval is far shorter than the time to reach the opposite pole. No late-time reflection or global stability is inferred.

Compare degree 24 with degree 20 at the same proper time, using 46 decimal digits. In both controls the largest changes in the stored endpoint quantities and the wall rates are below $1.4\times10^{-23}$ and $10^{-18}$ respectively. The solver sums the absolute retained invariant coefficients weighted by the final conformal duration. It also substitutes the finite polynomials into the differential equations at five times and five depths, including one-sided front values. The largest sampled absolute residual is below $1.2\times10^{-23}$. These checks do not bound the omitted Taylor tail.

[Independent quadrature](../tests/test_systems_cap_dynamics.py) integrates the proper Hamiltonian of one cap at other test scales and differentiates at fixed momenta. [Further tests](../tests/test_systems_retarded_caps.py) check both enclosures, the inverse and the loss of a mass reading at coincidence. [Series tests](../tests/test_systems_cone_series.py) cover the characteristic recurrence. See the [calculation record](../artifacts/systems/coupled.json) for the two profiles, state, work, constraint drift and sensitivity to coefficient variation.
