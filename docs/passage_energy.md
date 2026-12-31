# Energy carried through a moving charged surface

[Passage study](BHSM_PASSAGE.md) · [Frozen kernel](transition_kernel.md) · [Algebra controls](../src/bhsm/systems/passage_energy.py) · [Tests](../tests/test_systems_passage_energy.py)

**A charged field carries both a displacement and a momentum into the next part of the motion.** Their values retain the phase of the earlier excitation. The field's work on matter, the energy it still holds and the work done by the changing geometry can be separated without assigning a lifetime or a loss rate.

## Moving domain of the calculation

Use the same reflected half caps, trace, generator normalization and finite weighted energy branch as the [frozen calculation](transition_kernel.md). Keep the round angular profiles fixed in comoving coordinates. Allow smooth positive $R(t)$, $v(t)$ and $K_{F5}(t)$ with
$$
 d\tau=dt/R,\qquad
 ds^2=R^2(d\tau^2-d\rho^2-\sin^2\rho\,d\Omega_3^2),\qquad
 m=(vR)^2/4,\qquad \alpha=4RK_{F5}.
$$
Here $t$ is proper time on the wall. The dot is $d/d\tau$ and prime is $\partial_\rho$. The radius multiplies the five-dimensional gauge action once after the metric and measure are combined. The two reflected contributions are already in $\alpha$. The intrinsic charged mass term occurs once. This restriction has no independent motion of the material relative to these coordinates. A change of profile, relative lapse, shift or junction requires additional variations. In particular the [shared trace](retarded_caps.md#what-is-being-solved) changes the unsourced smooth transmission law.

Use one real degree-one scalar harmonic of unit norm under the full angular integral. Its gradient divided by $\sqrt3$ has unit vector norm. Treat the two real charged directions separately and add their energies. For a complex pair in place of two real entries take real Hermitian products with the corresponding normalization. The current includes its spinor and spatial overlap factors. This section treats it as prescribed and uses a linear charged response with a real Higgs magnitude in unitary gauge. The Higgs kinetic energy and the other background sectors require their own budgets.

## A single radial field and its wall condition

Let $\Phi,X$ be the original temporal and contravariant gradient coefficients at $b=\pi/2$. Write $J_0,J_X$ for the signed source columns in the [frozen convention](transition_kernel.md#project-the-inverse-onto-the-two-currents), with source term $-J_0\Phi-J_X X$. In the bulk use variables with the tangential gradient removed, temporal $u$ and covariant radial $a$. The retained wall electric combination fixes $u_b=\Phi+\dot X/\sqrt3$. With the same $p=W\sin^3\rho$, $w=W\sin\rho$ as before, the action per unit conformal time is
$$
 \frac{\alpha}{2}\int_0^b[p(u'-\dot a)^2+3w(u^2-a^2)]\,d\rho
 +\frac m2(\Phi^2-X^2)-J_0\Phi-J_X X.
$$
For $P=\alpha p(u'-\dot a)$ the independent variations give
$$
 P'=3\alpha w u,\quad \dot P=3\alpha w a,\qquad
 m\Phi=J_0-P_b,\quad mX=-J_X-\dot P_b/\sqrt3 .
$$
In particular one must differentiate the **weighted** displacement, including $\dot\alpha$. The boundary equations follow from $P_b(\delta\Phi+\delta\dot X/\sqrt3)$, with one integration by parts in time. Eliminating $u,a$ gives the radial equation
$$
 \partial_\tau\!\left(\frac{\dot P}{3\alpha w}\right)
 =\partial_\rho\!\left(\frac{P'}{3\alpha w}\right)-\frac P{\alpha p},
 \qquad
 \frac{P'_b}{3\alpha w_b}=
 \frac{J_0-P_b}{m}-\partial_\tau\!\left(\frac{J_X/\sqrt3+\dot P_b/3}{m}\right).
$$
No division by an instantaneous frequency denominator occurs. At $\rho=0$ the regular finite weighted energy branch has zero flux. For smooth regular data with the [frozen pole exponent](transition_kernel.md#compute-the-longitudinal-boundary-response) $\beta>0$, $P=O(\rho^{5+\beta})$ and $u=O(\rho^\beta)$ suffice. Integrations below apply directly to regular solutions, or in the energy limit of such solutions when the traces and work converge.

## Count field, source and geometry work separately

Define
$$
 T=\int_0^b\frac{\dot P^2}{6\alpha w}\,d\rho,\qquad
 U=\int_0^b\left(\frac{P'^2}{6\alpha w}+\frac{P^2}{2\alpha p}\right)d\rho,\quad
 E_B=T+U,\quad E_S=\frac m2(\Phi^2+X^2),\quad E=E_B+E_S .
$$
Multiplying the radial equation by $\dot P$ and integrating by parts gives the bulk flux. Differentiating the two trace equations gives its opposite in the surface budget.
$$
 \dot E_B=u_b\dot P_b+\frac{\dot\alpha}{\alpha}(T-U),\qquad
 \dot E_S=-u_b\dot P_b+\frac{\dot m}{2}(X^2-\Phi^2)
                      +\Phi\dot J_0-J_X\dot X .
$$
Positive $u_b\dot P_b$ transfers energy into the bulk from the surface. It cancels internally. The last two source terms equal
$$
 \mathcal P_J=-J_X(\dot X+\sqrt3\Phi)+\Phi(\dot J_0+\sqrt3 J_X).
$$
The second term cannot be discarded for a general charged transition between unequal masses. The opposite work must be supplied by the matter and scalar sectors. If the matter source is held fixed as an external drive, it is an input. The two terms involving coefficient derivatives give $\mathcal P_g$. With the optional law $K_{F5}\propto R^5$ they use $\dot\alpha/\alpha=6\dot R/R$ and $\dot m/m=2(\dot R/R+\dot v/v)$. Varying $v$ alone and changing the radius can therefore give the same $m$ with different work.

In proper units the energy is $E/R$, so
$$
 \frac{d(E/R)}{dt}=\frac{\mathcal P_J+\mathcal P_g-(\dot R/R) E}{R^2}.
$$
Integrate the positive and negative parts of $\mathcal P_J/R^2$ separately to measure delivery by matter and return to matter. Include the clock term with the geometry work. Compare the resulting difference with the change in proper stored energy. Simply subtracting two values of $E_B$ would miss wall storage, radius work and the clock conversion. A prescribed geometry requires an external budget for that work.

## Control a returning field even at resonance

To avoid differentiating the field trace in a source estimate, put $Y=X+J_X/m$ and
$$
 \mathcal Q=E_B+m(\Phi^2+Y^2)/2
         =E+J_X X+J_X^2/(2m).
$$
The exact derivative is
$$
 \dot{\mathcal Q}=\frac{\dot\alpha}{\alpha}(T-U)
   +\frac{\dot m}{2}(Y^2-\Phi^2)+\Phi\dot J_0+Y\,m\,\partial_\tau(J_X/m).
$$
By Cauchy–Schwarz, $N=\sqrt{2\mathcal Q}$ obeys
$$
 \dot N\le\frac12\max(|\dot\alpha/\alpha|,|\dot m/m|)\,N
      +\frac{\sqrt{\dot J_0^2+[m\,\partial_\tau(J_X/m)]^2}}{\sqrt m}.
$$
One can regularize the square root at zero and then take the limit. This gives an integrating-factor bound for differences of solutions on the same history, including a missing initial field. For equal currents, fixed $v$ and $K_{F5}\propto R^5$, a monotone expansion by a factor $r\ge1$ amplifies the difference norm by at most $r^3$, hence its proper field energy by at most $r^5$. This is an upper bound. A gap or adiabatic approximation is unnecessary here.

## Canonical variables for an arbitrary radial basis

Write $P=\psi^T q$ with trace vector $e=\psi(b)$ in a fixed conforming real basis. Define
$$
 B=\int\frac{\psi\psi^T}{3w},\qquad
 K=\int\left(\frac{\psi'\psi'^T}{3w}+\frac{\psi\psi^T}{p}\right),\qquad
 M=B/\alpha+ee^T/(3m),\quad A=K/\alpha+ee^T/m .
$$
The integrals use $d\rho$ over the cap. Testing the radial equation gives a canonical system with no differentiated current,
$$
 \pi=M\dot q+eJ_X/(\sqrt3 m)=B\dot q/\alpha-eX/\sqrt3,\qquad
 \dot\pi=-Aq+eJ_0/m .
$$
Its Hamiltonian is
$$
 \mathcal H=\tfrac12(\pi-eJ_X/(\sqrt3 m))^T M^{-1}(\pi-eJ_X/(\sqrt3 m))
  +\tfrac12 q^T A q-J_0 e^T q/m+(J_0^2-J_X^2)/(2m).
$$
Here $\mathcal H=E+XJ_X$ and the two current derivatives at fixed canonical coordinates are $\Phi,X$. The source terms are fixed by eliminating the same trace constraints. Adding another independent weak contact would count the exchange twice.

At frozen frequency $\Omega$ the endpoint reads
$$
 P_b=\frac{3h}{1+(3-\Omega^2)h}(J_0+i\Omega J_X/\sqrt3),\qquad
 h=\frac{\alpha}{3m}e^T(K-\Omega^2B)^{-1}e .
$$
Use this expression away from its bare singularity or solve the full coupled system directly. The bulk compliance in the radial limit is $1/f(\Omega^2)$ in the [previous sign convention](transition_kernel.md#control-the-signs-and-locate-the-resonance). It gives exactly the same charged denominator and signed current matrix. The rational tests check the algebra at all three archived frequencies. Their matrices are controls and approximate no particular radial profile.

## An exact endpoint check for time stepping

For a trapezoidal canonical step of length $h_t$ let bars denote arithmetic endpoint averages, $\Delta$ the final value minus the initial value and $v_i=\dot q_i$ here only. Require $\Delta q=h_t\bar v$ and $\Delta\pi=h_t\overline{\dot\pi}$. Then
$$
 \Delta E_B=\left(\bar\Phi+\frac{\Delta X}{\sqrt3 h_t}\right)\Delta P_b
 +\frac{\Delta\alpha}{2\alpha_0\alpha_1}
       (v_0^T B v_1-q_0^T K q_1),
$$
$$
 \Delta E_S=-\left(\bar\Phi+\frac{\Delta X}{\sqrt3 h_t}\right)\Delta P_b
 +\tfrac12\Delta m(X_0 X_1-\Phi_0\Phi_1)
 +\bar\Phi\,\Delta J_0-\bar J_X\,\Delta X.
$$
These follow by polarization, for example
$\Delta(mX^2/2)=\overline{mX}\,\Delta X+\Delta m\,X_0X_1/2$.
Use $\Delta(E/R)=\overline{1/R}\,\Delta E+\bar E\,\Delta(1/R)$ for proper energy. These identities test the step, independently of the error in approximating the true trajectory. In particular an exact balance cannot certify the phase accuracy of the field.
