# What the radial electromagnetic field takes and gives back

[Parent response](BHSM_PARENT_RETURN.md) · [Prior rotation](mixed_induction.md) · [Calculation](../src/bhsm/systems/return_radial.py) · [Checks](../tests/test_systems_return_radial.py)

**The existing finite caps change the frequency that the charged state can sustain.** Their radial field can accept energy, then return some. For two 1% disturbances we can bound the energy taken by *all* higher radial modes and preserve the handed electric and magnetic readings for six rotations. The tested response leaves nearly all of the initial amplitude error at the end of those six turns.

## Replace the field once

Use the [distributed common connection](electron_equilibrium.md) with $K_{F5}=1$ and the even, finite-energy domain of [the radial calculation](family_caps.md). Freeze the supporting metric, material and scalar. Restrict both neutral connections to the same profile and keep the three invariant angular directions of one handedness. The two reflected caps and both neutral traces give a **single** kinetic factor $C=4\pi^2(2+10/3)=64\pi^2/3$. This replaces the local field with stiffness 16. Adding the two field energies would require a separate action.

Take the intrinsic radius $r=\exp(\ell_1)$ from the [saved path](../artifacts/systems/slice_path.json), parent radius $R=\zeta r$, $\zeta=512(43264-3675\pi^2)/(11025\pi^5)$. Here $r=0.9949167174$, $\zeta=1.0612511793$. Use intrinsic time $\tau=t_{\rm proper}/r$ for comparison with the local solution. The parent clock is $\tau/\zeta$. With $0\le x\le\pi/2$, $c=\cos x$, $F=(2x+\sin 2x)/\pi$, $\Lambda=1-F^2$, $p=\Lambda c$ and $f=15\Lambda/(2\pi\zeta)$, use the positive operator
$$
 T=-p^{-1}\partial_x(p\partial_x)+4/c^2,\quad
 Te_n=\lambda_n e_n,\quad
 \langle e_i,e_j\rangle_p=\delta_{ij},\quad b_n=\langle f,e_n\rangle_p.
$$
Choose real modes with $b_n\ge0$. For a vector-valued radial field $u=\sum u_ne_n$, put
$$
 d_n=\lambda_n/\zeta^2,\qquad y_n=\sqrt{Cr\zeta^2}\,u_n,\qquad
 g_n=b_n/\sqrt{Cr\zeta^2},\qquad a=\sum_n g_n y_n .
$$
The projected reading $a$ enters the earlier doublet Hamiltonian $H$ with the same mass parameter $\mu=mr$. Keep its signed relative state $\Delta$, $J=-\mathrm{Tr}(\Delta Q)$. The Hamiltonian in units $1/r$ gives
$$
 {\cal H}=\mathrm{Tr}(\Delta H(a))+\tfrac12\sum_n(|y_n'|^2+d_n|y_n|^2),
 \quad i\Delta'=[H,\Delta],\quad y_n''+d_n y_n=g_n J .
$$
Mode $n$ gains power $g_n y_n'\cdot J$. The matter term loses their sum. The conserved rotation generator is $\mathcal L=\mathrm{Tr}(\Delta S)/2+\sum_n y_n\times y_n'$. This is an integrated symmetry condition. It leaves the local momentum and metric constraints open.

## The retarded response selects a different orbit

With given free initial waves, the exact solution for the projected field is
$$
 a(\tau)=a_{\rm free}(\tau)+
 \int_0^\tau\sum_n g_n^2\frac{\sin[\sqrt{d_n}(\tau-v)]}{\sqrt{d_n}}J(v)\,dv .
$$
The even cap operator has compact resolvent and $g$ has finite norm. The series converges uniformly. For a periodic solution at frequency $\Omega$ away from free resonances the transfer is $G(\Omega^2)=\sum_n g_n^2/(d_n-\Omega^2)$. It is real. A nonzero resonant force on a participating mode would produce secular growth in the forced problem. The reflected geometry supplies no prescribed outgoing loss at the poles. For finite-energy free data every finite modal sum recurs arbitrarily closely, with the remaining tail uniformly small in energy norm. This statement for the free field does not exclude nonlinear transfer to fine scales.

The [saved spectral bound](family_caps.md#why-the-radial-spectrum-needs-a-stronger-estimate) gives $\lambda_1>4.878$ and $\lambda_2>20.878$. Hence $\sqrt{d_1}>2.079$. At the [earlier local frequency](mixed_induction.md) 2.001580, $G>0$ while the state requires $J$ opposite to $a$. The calculated gain is about 0.019339. The local rotation therefore cannot continue at that frequency and preparation in the distributed common field.

Set $y_n=U_n(\cos\Omega\tau,\sin\Omega\tau,0)$, $a_0=\sum g_n U_n>0$. Keep the same rotating highest projector minus lowest projector. Using the [extreme gap](mixed_induction.md#find-a-rotating-solution-with-zero-momentum), write $D=(3/2)^2+\mu^2$, $F_0^2=(3a_0/2)^2+\Omega^2D/4$, $L^2=D+a_0^2+\Omega^2/4+2F_0$. Then
$$
 B=\frac{2(1+9/(4F_0))}{L},\qquad A=\frac{1+D/F_0}{2L},\qquad
 J=-Ba,\quad \tfrac12\mathrm{Tr}(\Delta S_z)=-\Omega A .
$$
Put $s=\Omega^2-d_1$ and $H_>(z)=\sum_{n>1}g_n^2/(d_n-z)$. Maxwell gives $U_n=-Ba_0g_n/(d_n-\Omega^2)$. Projection and $\mathcal L=0$ give the simultaneous update
$$
 s=\frac{Bg_1^2}{1+B H_>},\qquad
 a_0^2=\frac{A}{(1+B H_>)^2/g_1^2+B^2 H_>'},
$$
where $H_>$ and its squared-frequency derivative are evaluated at $d_1+s$. The first mode is the only one on the negative side of the response denominator.

### An orbit exists without a cutoff

The previous bounds give $1.89<\|f\|_p^2<1.90$, $4.878<\lambda_1<6.3$ and $.008<\|g\|^2<.0081$. To bound the first overlap, use $\Lambda\le c^3$, $F\le4\sin x/\pi$ and $|\Lambda'|=8Fc^2/\pi$. The Rayleigh quotient of $f$ is bounded by
$$
 \frac{\langle f,Tf\rangle_p}{\|f\|_p^2}
 \le\left(\frac{15}{2\pi\zeta}\right)^2
 \frac{35\pi}{256}\frac{4+1024/(10\pi^4)}{1.89}<5.82 .
$$
Indeed the integrals of $c^8$ and $c^8\sin^2x$ are $35\pi/256$ and one tenth of that. The quotient is at least $4.878+16\|g_>\|^2/\|g\|^2$, so $g_1^2>.94\|g\|^2$.

On $0\le s\le.017$, $0\le a_0\le.10$, the tail is regular since $\Omega^2<5.62$ and $d_2>18.5$. We have $0<B<2$, $0<A<.5$ from $F_0>\sqrt D$, $L>1+\sqrt D$. The continuous updates for $s$ and positive $a_0$ map the rectangle strictly into itself by $2g_1^2<.017$ and $.5g_1^2<.10^2$. A fixed point exists. Its profile is in the domain of the radial operator. This proves existence for the selected preparation and generator, with no uniqueness or physical stability claim.

## Disturb the synchronized solution

At launch set $y\mapsto k y$ and $y'\mapsto y'/k$, $k=1+\epsilon$, $\epsilon=\pm.01$, leaving $\Delta$ unchanged. The angular generator stays zero. This disturbance scales the entire radial profile. A localized pulse would have different initial data. Since $\sum d_n U_n^2=\Omega^2\|U\|^2-Ba_0^2$, the linear energy term cancels and the exact excess is
$$
 \Delta{\cal H}=\frac{\epsilon^2}{2}\sum_n
 \left[d_n+\Omega^2\frac{1+2k}{k^2}\right] U_n^2 >0.
$$
Use $l^2=\sum_n(|\delta y_n'|^2+d_n|\delta y_n|^2)$ for differences from the rotating solution and $d_*=\|\delta\Delta\|_1$ for trace norm. Unitary variation of constants gives $d_*\le4\int|\delta a|$, since the reference state has trace norm two. Energy differentiation gives $l'\le\|g\|d_*$ and $|\delta a|\le\|g\|l/\sqrt{d_1}$. Thus
$$
 l\le l_0\cosh(\eta\tau),\qquad
 \eta=2\|g\|/d_1^{1/4},\qquad
 l_>\le l_{>,0}+\frac{\|g_>\|}{\|g\|}l_0[\cosh(\eta\tau)-1].
$$
The last bound uses $l_>'\le\|g_>\|d_*$ and integrates twice. The generator leaves the plane invariant by the same antiunitary symmetry as the local comparison.

For six periods $\eta\tau<2.27$ and $\cosh(\eta\tau)<4.90$. The amplitude equation gives $\|U\|^2/a_0^2=(1+B H_>)^2/g_1^2+B^2 H_>'<135$ using $d_2-\Omega^2>12.88$. Cauchy gives $\|U\|^2/a_0^2\ge1/\|g\|^2$. Using these in $l_0^2=\epsilon^2[\Omega^2(1+k^{-2})\|U\|^2-Ba_0^2]$ gives $.324<l_0/a_0<.166\Omega$. Consequently
$$
 \frac{|\delta a|}{a_0}<.075,\qquad
 \frac{|\delta a'|}{\Omega a_0}<.075 .
$$
Both projected fields remain nonzero continuously and retain their signed angular curl sector. This proves survival of the projected twist within the preparation. It allows local radial zeros and tests no other angular sector.

### How much can leave the lowest mode?

For the higher modes, the norm of the undisturbed field and speed in the same energy norm is below $.017a_0$, since even with the speed divided by $.99$ the ratio is at most
$$
 2\sqrt{.06}\,(.09)\,\frac{\sqrt{18.5+5.62/.99^2}}{18.5-5.62}<.017 .
$$
Here $(d+\Omega^2/.99^2)/(d-\Omega^2)^2$ decreases for $d>\Omega^2$. Thus $l_{>,0}<.00018 a_0$, $l_><.957l_0$, and the undisturbed higher-mode norm is below $.053l_0$. Also $\Delta{\cal H}/l_0^2\ge1/2+k/(1+k^2)>.9999$. Expanding the higher-mode energy around the synchronized orbit bounds its gain relative to that orbit at **every instant through six turns** by
$$
 \frac{E_>(\tau)-E_{>,*}}{\Delta{\cal H}}<
 \frac{.957^2+2(.053)(.957)}{2(.9999)}<.52.
$$
This excludes storage of the entire excess by the higher modes on this interval. It is a conservative analytic bound, independent of radial truncation. The measured work below instead subtracts the *disturbed initial* energy of those modes.

## Can the local readings recover while hidden modes and matter change?

**The two projected vectors cannot both return to the rotating orbit at any phase in these six turns.** This is stronger than a statement about retained energy or the sampled endpoints. Use the conserved $\mathcal H-\Omega\mathcal L_z$. At an arbitrary comparison phase $\phi$, denote the reference projected vectors by $a_*,a_*'$ and the mode deviations by $\delta_\phi$. Put
$$
 \chi^2=d_1|a-a_*|^2+|a'-a_*'|^2 .
$$
If $\chi\le.28g_1l_0$, the two reference phases, one at time $\tau$ and the other at $\phi$, differ by a unit-circle chord shorter than $.075+.28(.09)(.166)\Omega/\sqrt{d_1}<.08$, by the earlier field bound. The reference higher-mode norm is below $.053 l_0$. Hence the corresponding deviation norm $l_{>,\phi}<(.957+.08\cdot.053)l_0<.962l_0$. By the triangle inequality on the projected field and speed,
$$
 l_{1,\phi}\le\chi/g_1+\|g_>\|l_{>,\phi}/g_1
 <(.28+\sqrt{.06/.94}\cdot.962)l_0.
$$

Any evolved signed occupation has rotating matter energy at most the extreme spectral gap $2L(a)$, because it is the difference of orthogonal rank-one projectors. The planar gap is concave in $|a|^2$ by its nested square roots. The reference attains that gap, giving the tangent upper bound
$$
 2L(a)-2L(a_*)\le B a_*\cdot(a-a_*)+\tfrac B2|a-a_*|^2.
$$
The linear field variation of $\mathcal H-\Omega\mathcal L_z$ cancels the first term by $(d_n-\Omega^2)y_{n,*}=-Bg_n a_*$. The angular cross term on mode $n$ has magnitude at most $\Omega l_{n,\phi}^2/(2\sqrt{d_n})$. Thus
$$
 \Delta{\cal H}\le
 \tfrac12(1+\Omega/\sqrt{d_1})l_{1,\phi}^2+
 \tfrac12(1+\Omega/\sqrt{d_2})l_{>,\phi}^2+|a-a_*|^2
 <.992l_0^2 .
$$
Here $|a-a_*|^2\le.28^2(.0081)l_0^2/2.079^2$. This contradicts the launch lower bound $.9999l_0^2$. Therefore at **every** phase
$$
 \max\left(\frac{|a-a_*|}{a_0},\frac{|a'-a_*'|}{\Omega a_0}\right)
 >\frac{.28\sqrt{.94(.008)}(.324)}{\sqrt{2(5.62)}}>.0023 .
$$
This is the larger relative vector error of the projected magnetic and electric fields. The proof allows a change in occupation and redistribution among all even radial modes. It does not address later times, a different disturbance or additional dynamical sectors.

## Numerical check

Twelve radial basis functions $c P_j^{(5/2,-1/2)}(2\sin^2x-1)$ and 160 quadrature points give $\sqrt{d_1}=2.0997890784$, $\Omega=2.1033044925$, $a_0=0.0607764647$, $J_x(0)=-0.1153902790$. The first mode carries about 96.81% of the squared projection weight. Integrate the live current and radial equations in rotating axes with DOP853 and tolerances $10^{-11},10^{-13}$, sampling 769 times. The tests compare a separate basis, a finer integration and direct evolution in parent time with two spinors.

| Disturbance | Energy excess | Final relative amplitude error | Sampled range of work on higher modes | Final work there |
|---|---:|---:|---:|---:|
| +1% | 0.000415462 | +0.992240% | $[-9.306,2.051]\,10^{-9}$ | $-4.086\,10^{-9}$ |
| −1% | 0.000423862 | −0.991999% | $[-1.957,9.708]\,10^{-9}$ | $+4.188\,10^{-9}$ |

The largest sampled higher-mode gains are below 0.0023% of the respective disturbance energies. Temporary energy transfer and a persistent projected orientation coexist. The calculation still lacks a dynamical moving material, the independent neutral response, local gravitational balance and a mechanism for irreversible loss. No physical electron mass, damping time or lifetime is inferred.
