# Which electric current can the parent supply?

[Closure study](BHSM_CLOSURE.md) · [Inverse test](redistribution_current.md) · [Calculation](../src/bhsm/systems/closure_source.py) · [Checks](../tests/test_systems_closure_source.py)

**Changing the width transfers charge between layers. It leaves the four charged legs responsible for the total dipole on the retained branch.** The simplest distributed reading requires a radial current even at fixed width. Trying to assign that current locally to each occupied spinor fails a speed test near the poles. A material change of gauge kinetic weight can alter the field seen by the spinors. We can bound the energy it would need to reproduce the earlier reversal under specific geometric conditions.

## Vary the retained terms before assigning a source

Use the [intrinsic lepton and scalar action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) on the neutral truncation of the [previous calculation](redistribution_neutral.md). In the signed number convention for the electron, use $A_\tau=-\Phi$ and write the photon coupling as $\rho A_\tau+j^i A_i$. The common sign connecting signed number and physical electric charge is absorbed in this choice of potential. The generator $T_3+Y_{\rm hyp}$ on the left and right charged lepton has eigenvalue $-1$ on both. The lower Higgs component has $-1/2+1/2=0$. The Yukawa term is invariant and has no connection derivative. The two neutral gauge components commute. With their common material multiplier and retained kinetic ratio, the photon and difference kinetic terms diagonalize by the same constant change of basis everywhere. The scalar phase current is present in the difference equation. The electric variation therefore gives just
$$
 \rho=\sum_a s_a\psi_a^\dagger\psi_a,\qquad
 j^i=\sum_a s_a\psi_a^\dagger\alpha^i\psi_a,\qquad
 \dot\rho+\operatorname{div}j=0.
$$
Here $s_a$ are the two additions and two deficits. Use unit-sphere coordinate densities with normalized angular measure, in the common conformal clock. The equation follows by the charged Dirac equations or by gauge variation. Each full Dirac leg has this continuity law separately.

In the [retained material action](../theory/ae3_reciprocal_join_localization_enclosure.md) the response constraint, localized join strain and odd rotation inertia have no explicit photon connection in this sector. The occurrence of $\Lambda(\sigma)$ in the gauge kinetic term changes the displacement. With densitized antisymmetric excitation $H^{MN}$ in conventions $\partial_M H^{MN}=J^N$, using any reference excitation $H_0$ instead gives
$$
 \partial_M H_0^{MN}=J^N+\partial_M(H_0-H)^{MN}.
$$
The second term is identically conserved by antisymmetry. It includes the polarization charge, its time derivative in the spatial current, and the spatial curl contribution. A moving coefficient can make this term large. It is fixed by the fields and material and cannot also be assigned independent charged initial data. Varying the material gives the reciprocal kinetic work. Eliminating stationary material variables does not generate an additional direct derivative through those same equations.

This count applies to the stated neutral sector. It does not cover charged weak vectors, other fermion occupations, a charged scalar component or different kinetic profiles that mix the two directions. The intrinsic action alone lives on the carrier. Reading a common boundary trace gives a delta source on variation. The following distributed test requires the [different projection hypothesis](volume_source.md). It uses one photon.

## Gauge completion of a moving reading

On the reflected half let $x$ run from the median to $b=\pi/2$. Use round angular orbits of radius $r(x,u)$, radial scale $B$, lapse $n$ and zero shift. Write $P\,dx$ for the normalized depth probability, $Y=\int P n/r\,dx$, $d\tau=Y\,du$ and
$$
 \beta=P n/(rY),\qquad \bar w(x)=\int_x^b w(y)\,dy .
$$
The time derivative couples to $P$. The angular derivative and spatial connection couple to $\beta$ by the [inverse length projection](distributed_fields.md). Both weights integrate to one. Dots below use $\tau$. Assume angularly independent weights, a common angular frame and no additional gauge couplings. These hypotheses make the reduction explicit.

A depth-dependent gauge transformation would make independent direct averages of the potentials inconsistent. On the interval put
$$
 \ell(x)=\int_0^x A_x(y)\,dy,\qquad
 \widehat A_\nu=A_\nu-\partial_\nu\ell,\qquad
 A_{*\tau}=\int P\widehat A_\tau,\qquad A_{*i}=\int\beta\widehat A_i .
$$
This is the Abelian parallel transport to the median. Under $A\mapsto A+d\lambda$, both readings transform by the derivative of $\lambda(0)$ alone. This follows by transforming any connection to radial gauge. Thus a prescribed reading on that gauge slice fixes the extension up to the remaining common gauge when the interval has no independent endpoint phase.

Vary $\rho A_{*\tau}+j^i A_{*i}$ at fixed material and charged variables. Integrate the derivative of $\delta\ell$ by parts in time and angle, then interchange the two depth integrals. On solutions the volume current per depth is
$$
 J^\tau=P\rho,\qquad J^i=\beta j^i,\qquad
 J^x=\int_x^b[\partial_\tau(P\rho)+\operatorname{div}(\beta j)]\,dy
     =\dot{\bar P}\rho+(\bar P-\bar\beta)\dot\rho .
$$
Indeed $\partial_xJ^x=-\partial_\tau J^\tau-\operatorname{div}J^i$. Zero pole flux fixes the constant and normalization gives zero median flux. For $t=-w_3$, $g=\nabla t$, let $d=\langle t\rho\rangle$. The first harmonic has $\rho_1=4dt$ and longitudinal current $4\dot d\,g/3$, since $\langle t^2\rangle=1/4$ and $\Delta t=-3t$. The flux of its dipole past a fixed cut is
$$
 \langle tJ^x\rangle=\dot{\bar P}d+(\bar P-\bar\beta)\dot d.
$$
A cut moving at $\dot x$ receives the additional $-\dot x P d$. Even if $P$ is stationary the second term generally remains. Integrating over the full cap still gives $\dot d=\langle g\cdot j\rangle$. Any weighted sum over depths instead acquires terms from derivatives of its weight and from the edges. These must be retained when interpreting an apparent current.

## A local Dirac interpretation fails at launch

Test the stronger requirement that the same reduction reproduces the local causal Dirac current of **each** occupied leg. In a local orthonormal frame the velocity matrices anticommute and square to one. Their contraction with any unit spatial vector has norm one. Thus the combined squared radial and angular velocity cannot exceed one.

At a smooth simple pole write $y=b-x$, $r=B_0y+O(y^3)$ and $P=P_m y^m[1+O(y)]$ with $m>0$ fixed, a smooth time-dependent leading coefficient and $n_0,B_0>0$. Put $N=n/Y$. Allow $\beta/(PN/r)\to\eta$ to quantify the change required in the angular reading. The saved coefficient gives $\eta=1$. Then
$$
 \dot{\bar P}/P=O(y),\qquad
 (\bar P-\bar\beta)/P\longrightarrow-\eta N_0/(m B_0).
$$
The physical angular and radial velocities therefore tend to $\eta j/\rho$ and $-\eta\dot\rho/(m\rho)$ by multiplying the corresponding coordinate ratios by $r/N$ and $B/N$. Width velocity cannot cancel this leading term.

Choose a point of the [initial spin frame](induction_winding.md) with $T=i\sigma_3$ and either spin column. With $p=(1+s)/2$, its rest vector is $\sqrt p\,\alpha_1\pm i\sqrt{1-p}\,\alpha_2$. The real free rest vectors give
$$
 \rho_{\rm leg}=1,\qquad |j_{\rm leg}|=\bar x=p k_1/E_1+(1-p)k_2/E_2,\qquad
 |\dot\rho_{\rm leg}|=d_0(E_2-E_1),
$$
where $d_0=\sqrt{1-s^2}\,\alpha_1^\dagger\alpha_2$, $k_1=3/2,k_2=5/2$, $E_i=\sqrt{k_i^2+\mu_0^2}$. Differentiate the interference using the two free frequencies. Any additional Hermitian multiplication at launch cancels from the local density derivative. This uses the original round angular principal operator.

For $\mu_0<0.00045$, $|s|\le\mu_0/30$, use $x_i\ge x=1-\mu_0^2/4.5$, $d_0^2\ge(1+x^2)(1-s^2)/2$ and $E_2-E_1\ge1-\mu_0^2/3$. The [carried weight](redistribution_tip.md) has $m=8$. The squared speed for $\eta=1$ exceeds **1.0156**. At this power even a modified positive $\eta$ must be below **0.99228**. Keeping $\eta=1$ would require $m>3000$ by the same conservative bound. These are necessary tests only. Opposite spin contributions can cancel. A signed sum of subtracted currents has no such speed limit. This obstruction concerns a local per-leg interpretation of the nonlocal variation. It permits a different normal operator or an explicitly nonlocal effective source.

## The charge moment constrains an actual reversal

Let $E_i=\partial_i A_\tau-\dot A_i$, $E_x=\partial_x A_\tau-\dot A_x$ and $F_{xi}=\partial_x A_i-\partial_i A_x$. At a fixed time write the positive densitized electric coefficient as $K_E$, including the gauge normalization. Integrating Gauss against $t$ with zero outer flux gives
$$
 \int\langle (g,0),K_E(E_i,E_x)\rangle\,dx=-d .
$$
This holds even for a positive anisotropic matrix depending on angle, time and depth. Assume there is no magnetic contribution to the electric displacement and no coupling to a second field in this direction.

In the [inverse family](redistribution_current.md) at $\tau_*=1/(3n_{\rm osc})$, both cosines are $-1/2$. The transverse electric component vanishes and the required angular electric field is $+c g/2$, with $c=4\lambda d_0/3$ and $\lambda=1/(32\pi^2)$. Four normalized legs give $|\dot d|\le4$ because $|g|\le1$. Thus $d/d_0>0.88888$ for $n_{\rm osc}\ge12$. A common electric field $+c(g,0)/2$ at every depth gives the opposite sign of the Gauss pairing for **any** such $K_E$. The same sign argument applies to a nonnegative scalar multiple at each point. Polarization from a positive instantaneous kinetic multiplier cannot produce that synchronous reversal. A projected reading may reverse while other field components compensate.

## How much can projection hide?

Differentiate the actual connection reading. Since $\partial_x\widehat A_i=F_{xi}$ and $\partial_x\widehat A_\tau=E_x$, integration by parts gives the gauge-invariant identity
$$
 E_{*i}=\int[\beta E_i+(\bar P-\bar\beta)\partial_i E_x-\dot{\bar\beta}F_{xi}]\,dx .
$$
The radial electric term is present even at rest. The mixed spatial curvature contributes when the angular reading moves.

Write $u=(E_i,E_x,F_{xi})$, $G=(g,0,0)$, and $L=(\beta g,3(\bar P-\bar\beta)t,-\dot{\bar\beta}g)$. Use the depth integral and angular mean for pairings. Then $\langle L,u\rangle=\langle g,E_*\rangle=R$ and $\langle G,K u\rangle=-d$ with $K$ the positive electric and mixed magnetic energy matrix. The omitted pure angular magnetic cost is nonnegative and separate. Define
$$
 M=\langle G,KG\rangle,\qquad D=\langle L,K^{-1}L\rangle,\qquad
 h=\langle G,L\rangle=3/4,\qquad S=MD/h^2\ge1 .
$$
All three pairings must exist. When $S=1$, the two constraints force $R=-hd/M$. Otherwise project onto $G$ and its orthogonal complement in the kinetic metric. The instantaneous field energy obeys
$$
 2U\ \ge\ \frac{d^2}{M}+\frac{(R+hd/M)^2}{D-h^2/M}.
$$
At reversal $R=hc/2$. Minimizing the right side over all common positive kinetic scales at fixed $S$ gives $U\ge cd/[2(\sqrt S-1)]$. Relative to the intrinsic launch photon energy $U_0=cd_0/2$ the lower bound is $(d/d_0)/(\sqrt S-1)$. This is a cost on the same angular conformal clock. It makes no assumption that the parent has that energy available.

For a numerical enclosure take the **identity round cap at the reversal instant** with stationary reading $\dot\beta=0$ and the [retained scalar gauge weight](../theory/ae3_c2_photon_symbol_audit.md). Write $s_y=\sin y$, $\Lambda=1-[1-(2y-\sin2y)/\pi]^2$, $P=15\Lambda^2 s_y^2/(2\pi)$ and $\beta=P/(\zeta s_y)$ with $\zeta=\int P/s_y$. The metric is proportional to $-d\tau^2/\zeta^2+dx^2+s_y^2 d\Omega_3^2$. Its electric weights are proportional to $\Lambda s_y,\Lambda s_y^3$ with the same multiplier. Therefore
$$
 S=\left(\int\Lambda s_y\right)
 \int\left[\frac{\beta^2}{\Lambda s_y}+
 \frac{3(\bar P-\bar\beta)^2}{\Lambda s_y^3}\right]<1.0954.
$$
The calculation encloses the integrands on 4096 equal cells from the tip, using monotonicity of $\Lambda$ and accumulating the signed tail from zero. On the first cell put $k=15/(2\pi\zeta)$. Since $|\zeta s_y-1|\le1$, the absolute tail is at most $k\Lambda^2 y s_y$. The radial integrand is then at most $3k^2\Lambda^3\pi y/2$ by $s_y\ge2y/\pi$. This avoids any endpoint division. Independent quadrature gives $S\simeq1.09436$.

Integrated Gauss alone therefore requires **more than 19 times the intrinsic launch photon energy**. This uses the stated field reading and stationary geometry but only the total dipole of the charge distribution.

## Use the charge distribution as well

When the same probability actually supplies $J^\tau=P\rho$, Gauss may be tested against any smooth $w t$ with $\int Pw=1$. Replace $G$ by $(wg,\partial_x w\,t,0)$. The charge pairing remains $-d$ and
$$
 \langle G,L\rangle=\tfrac34\int[\beta w+(\bar P-\bar\beta)\partial_x w]
 =\tfrac34\int Pw=\tfrac34 .
$$
The boundary terms vanish by normalization. This also provides a smooth test at the tip without using the angular coordinate there. For the preceding unweighted test one can use a cutoff approaching the tip in the finite kinetic norm.

Take $w_0=\sin y(1+\cos^2 y/6)$ and divide by its probability mean. This is a test function in Gauss's law, with no modification of the source or action. In $S$ replace the first factor by
$$
 \frac{\int\Lambda s_y[w_0^2+s_y^2(\partial_y w_0)^2/3]}{(\int Pw_0)^2}.
$$
The same interval procedure with 16384 cells yields $S<1.06$. Independent quadrature gives about $1.05915$. With this additional local charge information the required conformal field energy exceeds **30 times the intrinsic launch photon energy** even allowing arbitrary depth modes and an arbitrary common positive gauge coefficient. This is an instantaneous bound for the specified inverse test. A moving profile changes $S$, as do other angular geometries and other coupling prescriptions. Both the dynamics of a moving parent and the existence of further charged sectors remain open.
