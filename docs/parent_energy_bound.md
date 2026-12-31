# A common radial action bounds the mass correction

[Parent energy study](BHSM_PARENT_ENERGY.md) · [Optical pair](lepton_optical.md) · [Bounds](../src/bhsm/systems/parent_energy_bound.py) · [Independent checks](../tests/test_systems_parent_energy_bound.py)

**Allowing the boundary to move through a whole cycle still leaves the energy ratio too small in the additive comparison.** The argument covers finite radial speeds. It requires the same parent clock, canonical phase area and other conserved inventories on all three branches. A local mass in this calculation is a parameter in a retained pair. Its energy above the parent has yet to be identified with an isolated lepton pole.

## Compare the two moving parents at equal action

Let $H_\emptyset(R,p)$ be the common empty radial generator. For example the [regular interface action](../theory/bhsm_covariant_bubble_interface_mechanics.md) contributes $\sqrt{p^2+(4\pi\sigma R^2)^2}$. Keep any common flow, external work and other conserved data in $H_\emptyset$. Assume an adiabatic optical pair adds its entire energy once in this clock,
$$
 H_m(R,p)=H_\emptyset(R,p)+H(mR)/R,\qquad
 H(x)\ge 2x,\qquad H_x\le 2.
$$
Here $H_m$ denotes the occupied generator even at zero input mass, distinct from the empty $H_\emptyset$. The two factors of two count the particle and the reference deficit. The [single screened mode](lepton_pressure.md) satisfies both inequalities directly. The [moving-cycle calculation](../src/bhsm/systems/parent_energy_cycle.py) uses that mode. The linked mode proof follows below.

Use the area of $\{H_i\le E\}$ divided by $2\pi$ in the same radial sector. For a single nested family of closed levels this equals $I=\oint p\,dR/(2\pi)$. Let $E_i(I)$ be the inverse and $\Delta_f=E_f(I)-E_\emptyset(I)$. Empty and occupied turning points and periods are allowed to differ. The zero-action limit compares minima. Multiple disconnected wells, separatrix crossings, or unmatched angular recoil need a separate prescription.

On the electron sublevel at the chosen action,
$$
 H_\emptyset\le E_e-2m_e,\qquad H_\mu\le E_e+2(m_\mu-m_e).
$$
For the second bound integrate $H_x$ at fixed $R,p$ on the common branch between the masses. Each larger sublevel in these inclusions contains at least the selected phase area. Hence
$$
 \Delta_e\ge2m_e,\qquad \Delta_\mu-\Delta_e\le2(m_\mu-m_e),
 \qquad \boxed{\Delta_\mu/\Delta_e\le m_\mu/m_e}.
$$
No comparison of unaligned time samples or derivative of a turning point is required. Equivalently on a regular cycle, $\partial_E I=T/(2\pi)$ and $\partial_m I|_E=-(2\pi)^{-1}\int H_x\,dt$ by implicit differentiation of the momentum on both arcs. Thus $dE_m/dm|_I=\langle H_x\rangle_t$. A large current limits this slope through $H_x^2+J^2\le4$ on the linked pair.

## Uniform estimates for the saved linked spaces

Use [the stationary matrices](../src/bhsm/systems/circulation_moving.py) at zero probe, spatial winding 5, upper degree $N=12,20$, Maxwell count $L=2N+7\le47$, stiffness $Z=16$ and $\lambda=1/(2\pi^2 Z)$. All estimates below are for the finite Galerkin equations in exact arithmetic. Their positive quadrature and reflected nodes preserve the stated projections. No numerical eigensolve is needed.

For any normalized real column $c$, $\int|\rho|\le2$ and $\int\sqrt y\,|J^1|\le2$. Each follows from the two unit populations. In particular the single-column matrix for $\sqrt y\,j^1$ has diagonal spin coefficient $\sqrt y$ and transverse coefficient $-\sqrt{1-y}$, giving norm one. The reflected contribution obeys the same bound.

The scalar basis is bounded by $\sqrt{2k+1}$. The magnetic basis $p_k(y)=\sqrt{2(k+1)}P_k^{(0,1)}(2y-1)$ satisfies $\sqrt y\,|p_k|\le\sqrt{2(k+1)}$. To see this, put $t=2y-1$. Orthogonality and the endpoint value give $2yP_k^{(0,1)}(t)=P_k(t)+P_{k+1}(t)$ with ordinary Legendre polynomials on the right. Write $P_k(t)$ as the angular mean of $z^k$, $z=t+i\sqrt{1-t^2}\cos\theta$. Summing the geometric series under the mean gives the Legendre generating function $(1-2tw+w^2)^{-1/2}$. Since $|z|\le1$ and $|1+z|\le2\sqrt y$, the claimed estimate follows.

For $h_L=\sum_{k=1}^L1/k$, the two Maxwell inverses now give
$$
 \|V\|_\infty\le\lambda\sum_{k=1}^{L-1}\frac{2(2k+1)}{4k(k+1)}
 \le\lambda h_L<0.01406,\qquad
 \|\sqrt y\,p\|_\infty\le\lambda\sum_{k=0}^{L-1}\frac{4(k+1)}{4(k+1)^2}
 =\lambda h_L .
$$
The first sum starts after the removed constant. The magnetic matrix norm is bounded by $\sup_y\sqrt{y p(y)^2+(1-y)p(1-y)^2}<0.01988$. Compression into the orthonormal column basis preserves these upper bounds.

Write the occupied equation $(D_A+xM+V)c=\varepsilon c$, where $M$ exchanges the mass columns, $M^2=1$, $\{D_A,M\}=0$ and $[V,M]=0$. The free spatial gap is 6.5. The unpaired value is 6.5 and the remaining spatial blocks have eigenvalues $1/2\pm(6+2k)$ for $k\ge1$, before the overall sign reversal. Put $v=c^TVc=U_E\ge0$ by reflection and the positive scalar inverse. Squaring $(D_A+xM)c=(\varepsilon-V)c$ in norm yields
$$
 (\varepsilon-v)^2=x^2+\|D_Ac\|^2-\operatorname{Var}_c(V)
 \ge x^2+(6.5-0.01988)^2-0.01406^2>x^2+g^2,\qquad g=6.48 .
$$
For a positive level $\varepsilon-v>0$ since $v<g$. The [energy counting the fields once](lepton_optical.md) is $H=2(\varepsilon-v)+v+U_B\ge2\sqrt{x^2+g^2}$. The stationary derivative is $H_x=2c^TMc$, so $|H_x|\le2$ whenever the branch is smooth. These two inequalities hold on the indicated finite spaces even beyond the following sufficient interval for smoothness.

## Why the same positive branch exists throughout the interval tested

For $0\le x\le2$ the free positive line at $\sqrt{x^2+6.5^2}$ has separation at least $14/(\sqrt{60.25}+\sqrt{46.25})>0.96$ from the remaining spectrum. The nonlinear potential $B(c)$ has norm at most $\delta=0.01406+0.01988$ for unit $c$. By polarization of its quadratic dependence, $\|B(c)-B(d)\|\le2\delta\|c-d\|$ on the unit sphere. Indeed the symmetric bilinear polarization has norm at most $\delta$ on two unit vectors by the parallelogram identity.

Map the input real line to the simple eigenline nearest this free level. Choose the shorter of the two signed chord distances. Projecting one perturbed eigenvector off the other gives a sine bound of $\|B(c)-B(d)\|/(0.96-2\delta)$ by spectral separation. The shorter chord is at most $\sqrt2$ times the sine. The resulting Lipschitz constant is below 0.108. Compact real projective space is complete, giving a unique fixed line for this map. Simplicity and the derivative norm strictly below one give smooth continuation by the implicit function theorem in local coordinates. This controls the specified line only. It does not imply time stability.

An additional conditional bound follows from the anticommutator with $M$,
$$
 \varepsilon H_x/2=x+c^TMVc,\qquad H_x\le2(x+0.01406)/g.
$$
Suppose $m_\mu R\le X\le2$ throughout the electron sublevel, with the same occupied branch defined on it. Then $H_e-H_\emptyset\ge2g m_\mu/X$ and
$$
 H_\mu-H_e\le\frac{X(m_\mu^2-m_e^2)/m_\mu+2(0.01406)(m_\mu-m_e)}g .
$$
Using the same area inclusions with $t=m_e/m_\mu$ gives
$$
 \frac{\Delta_\mu}{\Delta_e}\le
 1+\frac{X^2(1-t^2)/2+0.01406X(1-t)}{g^2}
 \le1.048296
$$
at the retained ratio. This stronger result needs the stated radius bound. A single starting radius cannot certify it.

## What any replacement must change

[Operation Muon](../artifacts/systems/operation_muon_family_pauli_20261215.json) supplies $r=m_\mu/m_e=202.07291134$ before comparison and $r_*=206.76828299$ in its separate archived reference. The general ceiling is 2.27084% below the reference. Holding the floor $\Delta_e\ge2m_e$ requires a mean mass slope at least $2(r_*-1)/(r-1)$, **1.02335159 times** the maximum allowed slope. Holding the slope instead requires $\Delta_e/(2m_e)\le0.97718127$.

If all three ratios must agree, write $m_\tau=1$, $m_e=a$, $m_\mu=b$ and reference weights $(e,m,1)$. With any positive common conversion factor $K$, a match would give $\Delta=K(e,m,1)$. Applying the same slope ceiling from muon to tau requires $K(1-m)\le2(1-b)$. Thus $\Delta_e/(2m_e)\le e(1-b)/(a(1-m))\le0.96672456$. This last test needs continuation through the tau and assumes the same subtraction. No pole mass, matched parent preparation or selection of action is inferred.

An open supply, a different lapse, recoil required to conserve the pair's angular inventory, or matter contributing directly to the moving surface inertia may invalidate the common additive model. Any such effect needs its own clock, work and reference calculation before it can supply a mass correction.
