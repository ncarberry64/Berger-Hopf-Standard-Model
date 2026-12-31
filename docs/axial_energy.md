# Which charged preparation fits the energy?

[Axial response](BHSM_AXIAL_RESPONSE.md) · [Depth equations](depth_local.md) · [Radial basis](depth_domain.md) · [Calculation](../src/bhsm/systems/axial_energy.py) · [Tests](../tests/test_systems_axial_energy.py)

**The usual assignment of a particle and a hole costs too much in the retained depth block.** A different signed reference can match the energy and the mean pressure. It has the wrong occupation spectrum, a different current through depth and a residual shear. Even its axial potential, which reverses across the middle, has zero initial electric velocity along the axis. Finding a position and producing a restoring impulse are separate tests.

Use the same vectorlike comparison as `b6750f84`. The metric, identity material and mass scale stay fixed. Use $R=\zeta r$, time $t_{\rm proper}/R$ and energy $RH$ internally. The old contact has $rH=5.10330755$ before launch and at most $5.10371145$ after either disturbance. Reuse the old generator $L_z=-0.99833425$ as a matching condition when indicated. This calculation checks energy and field equations in a particular sector. It does not derive the physical occupation, the chiral attachment or the parent motion.

## A bound before choosing the angular populations

The [cubic-carrier test](depth_domain.md#keep-both-poles-and-both-signs) admits both angular branches starting at $j=2$ under the stronger bare zero-trace condition. The complete block has $|\lambda|\ge4.5$ and free energies of magnitude at least $E_0=\sqrt{25+\mu^2}$. First assume unit positive occupation supported on the positive free spectrum and unit subtraction on the negative free spectrum. The free energy is then at least $2E_0$ even with arbitrary radial mixing within each sign.

A continuum check follows by squaring the free operator. Its form satisfies $H_0^2\ge (63/4)s^{-2}$ with $s=\sin\rho$. Taking positive square roots by operator monotonicity gives $|H_0|\ge\sqrt{63/4}/s$. Thus the angular interaction in the energy is bounded in magnitude by $\|A\|_\infty/\sqrt{63/4}$ times the free contribution for this choice of signs. Nonnegative field energy then requires
$$
 \|A\|_\infty\ \ge\ \sqrt{63/4}\left(1-\frac{\zeta\,5.10371145}{2E_0}\right)
 \ \simeq\ 1.81909
$$
to reach the saved budget. $A$ denotes the local dimensionless connection in radial gauge. Neither the old projected amplitude nor a weighted energy norm alone bounds its supremum at the tips.

The **finite** calculation can go further. Keep all 12 levels per angular and leg component, 24 wave modes of both parities and the 121-node quadrature. Let $e_i,d_i$ be the wave modes and squared frequencies, $y_i,v_i$ their canonical coordinates, $N=64\pi^2 R/3$ and $p^2=\sum_i d_i|y_i|^2$. Set
$$
 M_i=\frac{e_i}{s\sqrt{Nd_i}},\qquad
 b=\max_B\lambda_{\max}\left(B^\dagger\,\mathrm{diag}(w\|M_{\rm row}\|_2)\,B\right).
$$
$B$ runs over the radial synthesis matrices and $w$ are the weights for $d\cos\rho/2$ in increasing order. Each local Pauli contraction has operator norm equal to the vector length. Cauchy therefore bounds each normalized column's absolute interaction by $bp$, including angular superpositions. Unit added and subtracted traces give an allowance $2bp$. Numerically $b=0.49303127$. Even dropping the velocities and electric energy and completing the square gives $rH\ge(2E_0-2b^2)/\zeta\simeq8.96474$.

If the orbital generator is matched and the field has to carry its opposite, $|L_z|\le p\|v\|/\sqrt{d_1}$ where $d_1$ is the least wave eigenvalue. Thus the field plus interaction contributes at least
$$
 f(p)=\tfrac12(p^2+d_1 L_z^2/p^2)-2bp .
$$
For any trial $p>0$ the minimum is bounded below by $f(p)-f'(p)^2/2$ because $f''\ge1$. Evaluating near the positive stationary point gives a floor of $0.60861011$ in $RH$. The total is at least $9.99632$ in $rH$ for the polarized pair at this generator.

### What if positive and negative energies mix?

Let $\Delta$ be the signed density in the **normalized reduced block**, with added and subtracted traces each one. Impose the additional filled-reference condition $0\le P_-+\Delta\le I$ there, where $P_-$ projects on negative free energies. The diagonal blocks of $\Delta$ then have the signs of $H_0$. The off-diagonal blocks can be nonzero. Taking the trace of $(P_-+\Delta)^2\le P_-+\Delta$ yields
$$
 \operatorname{Tr}(H_0\Delta)\ge E_0\operatorname{Tr}(\operatorname{sign}(H_0)\Delta)
 \ge E_0\operatorname{Tr}(\Delta^2).
$$
Using the four occupancies from the previous depth preparation gives $\operatorname{Tr}(\Delta^2)=1.00418$. With the **old contact's** generator imposed separately the lower bound is $rH\ge5.30461$, above the budget. These are joint requirements on a prospective transfer, not properties of a single historical preparation. At fixed occupation the common unitary equation preserves the trace of the square. For the old rank-one addition and rank-one subtraction it is two.

The filled-reference inequality is an extra hypothesis in the compressed block. If applied only to the state after uniform spectator dilution, $\Delta\otimes I_5/5$ has trace of the square smaller by five while keeping the same normalized energy. That weaker inequality alone cannot justify the compressed bound. The first polarized estimate still holds for the same sign supports. These screens also do not exclude cancellations in lower angular channels, a different material or radius, or a different embedding of the charged state.

## A signed equilibrium at the original energy

To test the role of subtraction, keep the same two-cap equations and allow a different signed density. Use $j=2$, aligned $\lambda=11/2$, lowest normal level, and $|M|=1/2,3/2,5/2$ in that order. On the added columns use the energy signs $(+,-,+)$. Give the negative and positive magnetic weights the probabilities
$$
 \tfrac12\big((f,g,1-f-g)\ \pm\ (0,\alpha,0)\big)
$$
respectively. Subtract partners with both magnetic and energy signs reversed and the same probabilities. The six added and six subtracted columns start orthogonal. The middle pair of angular magnitudes reverses the usual assignment of particle and hole.

Continue each seed by the eigenvector with largest overlap in $H_G-\Omega F_z$. Require distinct columns and overlaps greater than .95. This permits nonextreme rotating eigenvalues. Solve Gauss's law and the three wave components with zero total angular generator as in the [earlier rotation](depth_local.md#prepare-the-rotation-before-perturbing-it). No extra axial field is imposed. For the initial guess take only the lowest wave at its free frequency, with squared amplitude $-L_z/\sqrt{d_1}$, set $\alpha=-L_z/3$, and solve the linear trace, free energy and axial stress conditions. Then adjust $f,g,\alpha$ against the full energy, matter $L_z$ and integrated axial pressure. This is an inverse construction with three fitted populations. The eigenvector, wave and angular equations are checked separately.

| Quantity | Signed comparison |
|---|---:|
| $f,g,\alpha$ | 0.53555084, 0.36705312, 0.33282017 |
| $rH$, before any disturbance | 5.10330755 |
| $\Omega$ | 2.22859684 |
| Integrated axial gap $RH$ | magnitude below $10^{-9}$ |
| Axial gap weighted by $s^2$ | −0.06671128 |
| Current reading against $s^2$ | −0.00503685, previous −0.10310822 |
| $\operatorname{Tr}\Delta^2$ | 0.54179795 |

The signed solution uses **36.7% reversed occupation**. In particular the free negative-energy seed of magnetic weight $-3/2$ has positive change in occupation exceeding .28. A filled negative-energy reference could not support even a positive change there, including after dilution. The spectrum cannot be obtained by unitarily evolving either of the prior signed densities. A different reference state and a physical way of preparing it would need independent justification. Matching the energy and mean pressure alone cannot supply them.

## How much axial response survives these matches?

For the signed equilibrium take the odd axial moment
$$
 Z=\langle\Lambda s\cos\rho\,(e y)_z\rangle .
$$
The static value is $-1.24062\times10^{-11}$ and $v_z=0$. Give the field a velocity increment along the transverse $y$ axis. Project $s^{32}(e y)_x$ onto the wave modes, remove components along the position columns, and normalize the remaining vector $k$ to squared length $2\zeta(0.00039589208)$. Orthogonality cancels the energy cross term and total angular impulse. This test supplies an in-plane impulse at the smaller saved energy and has no initial axial electric impulse.

At launch the changes in the charged columns and their first derivatives vanish. Gauss data and their first derivatives agree. In inertial axes the change in the second derivative is
$$
 \delta\ddot\psi=-i\,\mathcal P\left[
 \frac{X\sigma_y\, e k}{s\sqrt N}\,u\right],
$$
with $\mathcal P$ the radial coefficient projection, $u$ the reconstructed columns. Differentiate $j_z=-[X\sigma_z]$ with this change on both sides of the bilinear. The axial position change and its first three derivatives vanish. The first response is
$$
 \delta y_{i,z}^{(4)}=\langle e_i\,\delta\ddot j_z/s\rangle/\sqrt N,\qquad
 \delta Z^{(4)}\simeq2.81789\times10^{-12}.
$$
The projection matters because the finite multipliers need not commute. An independent commutator test uses the projected operators. At fixed populations the 8 and 16 level checks give $2.80410$ and $2.81886$ in the same $10^{-12}$ units. Reversing the mass sign reverses the response, and it vanishes within numerical precision for zero mass. These are controls of the equations, with no alternate particle mass assigned.

### Balancing the launch pressure

Use the [polar material moment](depth_force.md) $D=J_B-J_T-J_r$. Turn the same velocity profile into $k(\sqrt{1-b^2},b,0)$, retaining the same energy and generator. Write $W=w(1-\Lambda)$, $a=e y$, $V=e v$, $K=e k$. At launch only the transverse kinetic term changes. Solve
$$
 \Delta D=-\sum W(K^2+2b V_y K)=0
$$
to get $b=0.01091776$. The axial fourth derivative changes by $3.07651\times10^{-14}$. The $x$ impulse alone gives zero in this derivative because the stationary columns and its multiplication matrix are real and their induced second derivative change is purely imaginary.

The reference acceleration $\dot V$ is unchanged at launch and so is the longitudinal work. With $U=e\,\delta v$, primes for $\rho$ derivatives,
$$
 \Delta\dot D=2\sum W\big[a'\cdot U'+(4a/s^2-\dot V)\cdot U\big]=-0.23872736 .
$$
Changing the sign of the $x$ component reverses this derivative. Matching one incremental moment at one time leaves a prompt pressure departure and the underlying depth-weighted shear. This illustrates a charged response to an imposed transverse impulse. It does not show spontaneous regeneration by moving geometry, persistent pressure absorption or recovery of an electron.
