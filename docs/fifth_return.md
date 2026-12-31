# Fifth-order feedback and freely evolving shapes

[Physical interpretation](BHSM_FIFTH_RETURN.md) · [Reproduction](BHSM_CONTINUE.md#continue-with-the-fifth-order-return) · [Earlier mean](fourth_mean.md)

## What is being tested

On one spatial axis of the prepared comparison, follow the winding-five charged pair, the complete retained metric and electromagnetic columns, and a collisionless distribution on the same surface. This tests a particular mathematical realization of contact. Its signed occupations, matter operator, incoming population, initial amplitudes and common optical time are model inputs. The observer normal to the slice measures proper intervals with the local lapse and scale. A circuit here is $2\pi$ of the original optical coordinate. The perturbed rays can slip relative to that mark. There is no corresponding clock in the condensed core.

Two independent calculations share the same background and the same past-decaying weak solutions. No fitted mass, target period or population correction enters either. Gate 7 stays paused.

## Feedback calculation

Let $p$ be a sorted list of signed primary labels, $a^p$ its product with negative labels conjugated, $m_p$ the sum of signs and $Z_p$ the corresponding sum of $z_i$ or $-\overline{z_i}$. The linear solutions evolve as $\exp(-iz_i t)$. Nonzero imaginary parts select a particular solution that vanishes in the far past. Free homogeneous solutions are additional data. The uncoupled integer labels $1,-3,-1$ are used to report phase slip and to separate carrier-matched terms. They do not replace $Z_p$ in the inverses.

For $m=1$ at degree five the inputs must contain three positive and two negative labels. This gives 60 distinct products. Every proper subproduct has $|m|\le3$. The only fourth-order subproducts have $m=0,2$. Consequently the earlier 21 independent quartic means and the 30 new quartic double harmonics, with the ten new third harmonics, suffice for this output. A fourth spatial harmonic cannot feed this row at this order. All 18 cubic primary shapes enter, including the six outside a carrier match. Other fifth-order output harmonics have not been solved.

For each product sum the weak local action over its unordered multiset partitions, excluding the undetermined single block. Identical factors carry their factorial divisor. The geometric term requires the sixth action variation with the fourth power in the inverse lapse. Ordered matrix products preserve the frame connection. Signed matter response and longitudinal electric displacement are solved together with the other coordinates. For optical transport expand the length, including every position of the shear variation,

$$
 L^2=v^T e^{-Q}v,\qquad H=(1+h)L-\beta\cdot v-1 .
$$

Transport at each proper subproduct uses its own past-decaying inverse $(Z_p-k)^{-1}$ and both ordered advections. The odd spatial harmonic picks up an extra minus sign under the half-period reflection of the angular tests. The prior even-only shortcut would reverse the reflected load on $m=3$. The full-grid test checks that sign independently. The saved third and downstream columns use the corrected convention. The old even-sector signs are unchanged.

The independent mean-only response retains terms with one positive singleton and one fourth-order spatial mean. It includes the linear optical response to that mean and its subsequent interaction with the singleton. The combined solve adds every other partition. No bare force is identified with a rate. Write the coherent charged projection in the primary coordinates as $b=a+P_3(a)+P_5(a)$. For each monomial,

$$
 (V_j)_{i,p}=-i(Z_p-z_i)(P_j)_{i,p},\quad
 \dot b=-iz b+V_3(b)+V_5(b)-D V_3(b)[P_3(b)]+O(|b|^7).
$$

The real differential acts on conjugate slots too. The coordinate correction belongs to the full rate. It cannot be uniquely attributed to the mean. These are local rates of a specified projection on the chosen history. They are coordinate dependent and are distinct from the total population, work on a physical shear, or growth of a measured particle.

### A necessary condition for a return

The real part of $\dot b_i/b_i$ is a trigonometric polynomial in two relative phases. At fixed ratios and common amplitude fraction $s$ it is $\gamma_i+s^2 c_i+s^4 q_i$. Combine opposite phase indices, then subtract the sum of the absolute paired coefficients from the constant term. For a box of amplitude ratios, enclose each real power product including inverse powers before summing the coefficients. Retain the center and bound the complex radius. Minimize each lower quadratic in $s^2$ using endpoints and any interior minimum. These are floating point enclosures of the saved polynomial. They do not bound the uncomputed terms or the radial truncation.

With $a_0=(0.05985354,0.00092219,0.01074570)$ rounded for display, use $|b|=s(a_{01},r_2a_{02},r_3a_{03})$. The box $0.68\le r_2\le1.04,\ 0.55\le r_3\le1.21$ encloses the earlier sampled mixture. The 40 and 100 subdivisions per axis both give the conservative first-coordinate inequality

$$
 \frac{d}{dt}\log |b_1| \ \ge\ 0.00021559 -0.000373s^2+0.000418s^4 > 0.000132 .
$$

The polynomial's positive minimum is a useful exclusion within this model. A free periodic trajectory confined to this box would need the integral over its period to vanish. The weak part of the series is physically the more relevant part. At the old unit launch some fifth-order terms exceed the cubic terms. Extrapolating the bound to that amplitude cannot establish a property of the full dynamics.

At the exact reference ratios the mean-only contribution to $q_3$ lies between 0.0003870 and 0.0026963 for every phase. The full $q_3$ bound is 0.0015745 to 0.0050257. In the wider ratio box the triangle bound no longer determines that sign. At the exact ratios the carrier-matched fifth-order contributions to coordinates 1, 2 and 3 have signs positive, negative and positive, respectively. The nonmatching terms can change the instantaneous second-coordinate sign. Within $s\le1/64$ the lower rates for all three coordinates are positive throughout the box.

### Numerical checks

The new third and double field residuals divided by the larger of one and the input norm stay below $2.3\times10^{-15}$. The optical stress trace check at degree five is below $8.0\times10^{-16}$ relative to the maximum lapse source. The largest componentwise scaled primary residual is $7.8\times10^{-12}$ or less. These checks cover the retained equations. Large unweighted coefficients occur near small frequency differences. Absolute errors in a unit product reach 0.129 in the pencil, 17.8 in Maxwell and 0.638 in matter. The independent scale dipole residual reaches $1.88\times10^6$ unweighted, with a triangle bound $1.05\times10^{-8}$ after the reference amplitude factors, before the common $s^5$. Only order 16 has been run at fifth order.

## Finite evolution

The finite solve uses all radial, transverse, longitudinal and charged coordinates of $m=0,1,2,3$ plus their conjugates at order 16. It resolves 284, 422, 286 and 286 field entries and 472, 394, 474 and 474 charged sideband entries respectively before the masks and reality conditions. The dipole scale coordinate, uniform lapse and rigid rotations have the same masks as in the earlier solves. The uniform scale remains dynamical. The spinor eigenbasis is fixed but its full coefficients move. No projection onto the three original amplitudes is used to update any field.

On each step synthesize the full fields and derivatives by Fourier addition on 16 azimuth nodes and the 112 original latitude nodes. Differentiate the local signed spin Hamiltonian, Maxwell Hamiltonian and gravitational action together. The time derivative on a test gives a separate momentum term $DP$, with $D=i\partial_t$. Subtract the stationary and linear parts of the force by differentiation at the background. Matrix functions in the local action keep four strain insertions or commutator orders. Products with lapse, matter, shift and scale remain live. This is a small-strain approximation even though amplitudes are stepped at finite size. The independent weak-source check recovers both the mean and second harmonic from a complex input.

Write $I=I_0 e^u$. The zero azimuth mode is counted once. The log field has a full flight grid and both orbital actions, including the changing angular mean. Its source is the brightness advection divided by intensity, with the free flight handled implicitly. In particular the term proportional to $4I\partial_\tau H$ divides by $I$ and occurs only once. All retained flight modes can contribute. The pressure uses the exponential and the varying null Hamiltonian. No clipping, population rescaling, synchronization or imposed reinjection takes place. The floor is a lower bound at all azimuths on the sampled actions and flight grid. It follows from $\exp(u_0-2\sum_{m>0}|u_m|)$. Positivity is built into the representation. Inventory and momentum are separate diagnostics.

The linear optical force uses the higher 50 by 50 action grid with 72 flight points and the original poles. The nonlinear optical force is integrated on a separate grid. Subtract the direct Hessian and the linear brightness from the nonlinear pressure. Add back the projected log contribution beyond the linear part. This avoids counting the linear force twice. The direct and free optical terms in the linear operator are recomputed for each spatial harmonic.

### Smooth initial conditions and autonomous evolution

Start with the same past-decaying solution for every component through cubic order, including all the velocities $Z_p w_p$, both signed matter columns, the electrostatic solution, the induced optical poles and the log of the intensity expanded to degree three. In particular the log terms are $u_2=I_2/I_0-u_1^2/2$ and $u_3=I_3/I_0-u_1I_2/I_0+u_1^3/3$. This specifies correlated initial data, without imposing a later phase relation.

Use the reference $R$ as a time-dependent change of variables $X=R+\delta X$. The dynamical equations contain the residual of $R$ including its time derivatives. For example the full unscaled field equation has the form

$$
 M(D)w+C^\dagger y+\mathcal O_{\rm lin}[w]+F_{\rm loc}+DP+\mathcal O_{\rm extra}=0.
$$

The $\delta w$ equation moves every linear term in $R$ to the right along with the finite loads evaluated at $R+\delta X$. The charged and log equations use the same subtraction. Thus an error in the reference must be corrected by the dynamics. Repeating the linear solution or evaluating the polynomial on freely growing amplitudes would omit that correction.

For preparation only, multiply the residual forcing of these correction equations by a smooth function increasing from zero to one over negative times. This is a numerical choice of consistent initial data, with no claim that a physical system forms by this procedure. The transient tests include no preparation and a short degree-seven polynomial with three vanishing derivatives at each endpoint. The longer preparation uses the regularized beta integral $I_x(8,8)$ over half a circuit with seven vanishing endpoint derivatives. At and after zero the multiplier is exactly one. There is no imposed work or feedback from outside the equations during the measured interval.

Use a stiffly accurate two-stage diagonally implicit method with diagonal fraction $1-1/\sqrt{2}$. At a diagonal stage $D w=z(w-w_{\rm old})$ with $z=i/h$. The history includes the second derivatives of the metric, old nonlinear momentum and induced optical poles. Eliminate the signed matter blocks, solve every retained field row and iterate the finite forces, log distribution and shape together. Numerical dissipation, finite quadrature, initial preparation error and the unsteady uniform scale remain possible sources of drift.

### Comparing returns

Use the same instantaneous normal frame, physical coframe, moving volume and two positive charged populations. Compare $s_{\rm geom}^{3/2}(X-X_{\rm bg})$ for local contrasts, including the normal metric rate and both rank-one spin densities. For the optical distribution use the original action measure and the full intensity contrast. One azimuth rotation is allowed for the whole state. At every resolved Fourier component and quadrature point, the magnitude difference lower-bounds the complex difference at any rotation. Take the weighted norm of those differences, divided by the initial contrast norm. This permits a necessary test even when no single rotation aligns every field. Independent rephasing of the carriers would invalidate it.

The search score is the largest of the relative lower bounds for shear, proper charge, combined electromagnetic field, two spin densities and sky. It excludes the uniform scale and its rate so that the growing global dilation cannot by itself decide the test. A nonzero score rejects an exact return of the sampled profiles. It is neither an error estimate nor a proof about all intervening times. Full records at the circuit marks also include the scale, its rate, aligned residuals and projected carrier diagnostics. The measured inventory is the relative change of $\int I^{3/4}$ from the undisturbed optical distribution. The two charged totals are direct quadratures of the reconstructed fields. Drift is measured from the actual initial state. No initial normalization is silently imposed.
