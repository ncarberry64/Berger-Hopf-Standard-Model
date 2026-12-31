# What a sustained incident field can organize

[Whole study](BHSM_SELF_ORGANIZATION.md) · [Earlier open strip](renewal_routes.md) · [Static solution](spike_flow.md) · [Checks](../tests/test_systems_organize_gap.py) · [Calculation](../src/bhsm/systems/organize_gap.py)

**Begin with no field at the gaps.** In the open strip a sustained wave builds the local differential. Any finite amount of extra wave energy in the same polarization eventually leaves every fixed observation region. The openings determine the steady pattern without an imposed throughflow, settling time or target state.

There are important limits. The cuts are held fixed, the ends let waves escape, and the polarization has a single-valued potential. The test also shows why protecting the net flow offers little protection for the local force at a sharp end.

## Launch without prescribing the answer

Keep the [earlier Maxwell law](renewal_routes.md) in dimensionless units on $|y|<1$, with fixed cuts at $x=0$, $a\le |y|\le b$, $0<a<b<1$. These are obstacles on the accessible side. No metric is assigned inside pure energy. The route variable, magnetic field and energy flux are
$$
 j=\nabla\phi,\qquad B_z=\phi_t,\qquad S=-B_z j,\qquad
 \phi_{tt}=\Delta\phi,\qquad \partial_n\phi=0
$$
on the strip with the last condition on walls and both cut faces. The electric field is $(j_y,-j_x,0)$.

Choose a smooth incoming front $F(x-t)$ with $F'=1$ far behind it and $F'=0$ ahead. Start before the front reaches the cuts, with exactly that field. After it passes the cuts at time $T$, write the solution as
$$
 \phi=F(x-t)+(\psi-x)+v,\qquad t\ge T .
$$
Here $\psi$ is the saved steady single-valued potential for unit far drive. This subtraction is made **after** launch. Its gradient correction decays at both far ends. The scattered field has finite energy at $T$ because the incident field was scattered only over a finite time and propagation has unit speed. Equivalently one can truncate the initial data outside the causal region of the cuts when constructing this part of the solution.

The residual $v$ has finite wave energy and satisfies the homogeneous wave equation with zero normal derivative. Indeed $F'(-t)=1$ on each face for $t\ge T$. We show below that for every finite $R$,
$$
 \lim_{t\to\infty}\int_{|x|<R} (|\nabla v|^2+|v_t|^2)\,dx\,dy=0 .
$$
Thus the local steady fields are $j=\nabla\psi$ and $B_z=-1$, and $S$ tends to $\nabla\psi$ in local integral norm by Cauchy–Schwarz. The same limit holds with any added finite-energy scalar wave. The disturbance energy is conserved on the whole open strip. This gives local recovery with no assumed damping or chosen frequency band. It gives no rate and no pointwise convergence of a singular tip force.

At the [saved quarter gap](../artifacts/systems/spikes.json) the limiting pattern carries 0.862394 of the incident 2 through the middle and the rest around. This is a flux of the limiting field. Energy convergence alone does not establish instantaneous convergence on a line of zero width. For example, a spatially averaged flux measured in a finite window does converge.

## Why the waves leave at all frequencies

This extends the [previous low-frequency calculation](renewal_routes.md#solve-for-the-field-on-the-two-sides). Let $H$ be the nonnegative Neumann Laplacian defined by the gradient energy form. Reflect across $x=0$. The even part on $x>0$ has a full Neumann end. A cosine transform in $x$ and the Neumann modes in $y$ give continuous spectral densities directly. The odd part has zero potential on the openings and zero normal derivative on the cuts. Its end trace $u$ is supported on the cuts.

Use $k=\pi/2$, $Y_0=1/\sqrt2$, $Y_n=\cos(nk(y+1))$ for $n>0$, and coefficients $u_n$. For $z$ in the upper half-plane let $\kappa_n=\sqrt{(nk)^2-z}$ have positive real part. A homogeneous decaying solution on the half-strip has coefficients $u_n e^{-\kappa_n x}$. Its outward derivative acts on traces by multiplication by $\kappa_n$.

Fix a finite upper bound $M$ on $\operatorname{Re}z$ and choose $N\ge0$ with $M<((N+1)k)^2$. Let $G_N$ have entries $\int_{\rm cuts}Y_m Y_n\,dy$ for $0\le m,n\le N$. Write $g_N=1-\lambda_{\max}(G_N)$. A finite cosine polynomial vanishing on an open gap vanishes identically. Thus $g_N>0$. By duality the fraction of $\|u\|^2$ in modes through $N$ is at most $1-g_N$ for every trace supported on the cuts. Weighting by the increasing $w_n=\sqrt{1+(nk)^2}$ can only increase the fraction above $N$. It follows that
$$
 \operatorname{Re}\sum_n\kappa_n |u_n|^2
 \ \ge\
 g_N\frac{\sqrt{((N+1)k)^2-M}}{w_{N+1}}
 \sum_n w_n |u_n|^2 .
$$
Only the tail was used. This controls the full half-derivative trace norm even where an open mode has zero longitudinal wave number. At the saved quarter gap with $M=(Nk)^2$, the coefficients on the right are 0.52723, 0.51577, 0.43279, 0.11001 and 0.01590 for $N=0,1,2,4,8$. These are numerical checks of an exact inequality. No uniform high-frequency bound is assumed.

**From traces to decay.** For a smooth compactly supported interior source $f$, construct $(H-z)^{-1}f$ in the odd sector by first imposing zero value on the whole end. Its half-line kernel in mode $n$ is
$$
 \frac{e^{-\kappa_n|x-x'|}-e^{-\kappa_n(x+x')}}{2\kappa_n}.
$$
This is bounded on compact $x,x'$ sets even at $\kappa_n=0$ by integrating the exponential between the two distances. The end derivative is bounded there as well, and the source coefficients decay rapidly. Add the homogeneous solution above, canceling the derivative on the cuts in the weak trace equation. The inequality bounds the required trace by the source derivative in the dual norm, uniformly on compact energy intervals as $\operatorname{Im}z\downarrow0$. Hence $\langle f,(H-z)^{-1}f\rangle$ stays bounded there. Its imaginary part is the integral of $\epsilon/((\lambda-\operatorname{Re}z)^2+\epsilon^2)$ against the spectral measure, with $\epsilon=\operatorname{Im}z$. A uniform bound limits the measure of each interval of radius $\epsilon$ by a constant times its length. The measures are therefore absolutely continuous. Density extends this conclusion to all $L^2$ data.

The wave rotations of $(\sqrt H v,v_t)$ now tend weakly to zero by Fourier decay of integrable densities in $\sqrt\lambda$. To obtain strong local decay, restrict first to a compact spectral interval away from zero. Then $v,v_t$ are bounded in $H^1$ and $Hv$ is bounded in $L^2$. Compactness on each half of a finite strip gives local strong $L^2$ convergence of $v,v_t$ to zero. Testing the form against $\chi^2v$, with a smooth spatial cutoff $\chi$ equal to one on the observation region, gives the same for $\nabla v$ by Cauchy–Schwarz. Finally remove the spectral restriction using conserved energy. This applies to finite-energy data in the energy completion. The bounded far offsets of $\psi-x$ belong to that completion by tapering them over increasingly long intervals.

## Does the energy favor equal spacing globally?

Hold each length $\ell=b-a$ fixed. Translate the upper cut by $h$ from $a=(1-\ell)/2$, $b=(1+\ell)/2$, and mirror the lower cut. The previous [tip variation](spike_flow.md#a-restoring-sign-with-a-precise-restriction) gives $E_0'=2\pi(D_b-D_a)$ for the passive field and positive curvature at $h=0$. We can strengthen the sign to **every** interior offset.

Put $A=\sin^2(ka)$, $B=\sin^2(kb)$, $\beta=B(1-B)$,
$r=[A(1-A)/\beta]^{1/4}$ and $d=(A+B-2AB)/\beta$. For $h>0$ we have $A+B>1$, $r>1$ and $d>2r^2$ by the strict arithmetic–geometric mean inequality on $A(1-B),B(1-A)$. The tip formula gives $E_0'>0$ exactly when $(C-A)/(B-C)<r$ for the saved passive numerator $C$.

In its [integral formula](spike_flow.md#a-local-comparison-on-the-accessible-side) set $\tan\theta=\sqrt r\,x$. The sign of $(C-A)-r(B-C)$ becomes the sign of
$$
 \int_0^\infty \frac{x^2-1}{(1+rx^2)\sqrt{P(x^2)}}\,dx,\qquad
 P(X)=r^4+drX+r^2X^2 .
$$
Pair $x>1$ with $1/x$ including the Jacobian. The negative term dominates because for $X=x^2>1$,
$$
 (1+rX)^2 P(X)-(X+r)^2 X^2 P(1/X)
 =r(r^2-1)(d-2r^2)X(X^2-1)>0 .
$$
Hence $E_0'>0$. Reflection $a,b\mapsto1-b,1-a$ interchanges the tip intensities and gives $E_0'<0$ for $h<0$. Centering is the unique global energy minimum in this family. Free shortening is still energetically favored. A stationary energy slope alone supplies no law for moving the obstacles.

## How much protection does this give?

For a **static** divergence-free current with the same far flux, no penetration and a decaying finite-energy difference from the passive solution $j_0$, let $q$ be its net middle flux. Set $L=I/J$ from the [saved opposite periods](spike_period.md). Let $p$ be the decaying harmonic increment for one extra unit of middle flux. Then
$$
 E(j)-E_0=\frac{(q-q_0)^2}{2L}
       +\frac12\|j-j_0-(q-q_0)p\|_2^2 .
$$
Indeed $j_0$ is a single-valued gradient orthogonal to all such differences by integration by parts. Write $j-j_0=(f_y,-f_x)$ with $f$ zero on both walls and constant on each cut. There is no normal flux through any obstacle, so the stream function is single-valued. Its upper minus lower cut value is $q-q_0$. Integrating against the harmonic stream function of $p$ gives $(q-q_0)/L$ from the two periods $\pm1/L$. Taking the difference itself to be $p$ gives $\|p\|_2^2=1/L$. The identity extends from regular traces by energy completion. It allows vorticity and does not require mirror symmetry of the trial current.

At the quarter gap it costs at least **0.627605** extra quadratic energy to stop net middle flow and **1.092091** to stop net bypass. Equality is attainable with the respective harmonic increments. These comparisons have no wave accumulation term.

**The local force is more sensitive.** In the opposite-period family the fixed-flux tip slope vanishes between $A$ and $B$ at $C_*=(A+rB)/(1+r)$. The corresponding period $2J(C_*-C)$ is −0.003919 at the quarter gap. The middle flux is still 0.860072, yet the extra energy is only **0.00000454919**. The period is a separate circulation datum. In the source-free wave law $\partial_t j=\nabla B_z$ preserves any existing periods on fixed circuits. A single-valued launch starts with zero periods. Arbitrary topological memory cannot be assumed to decay.

Even this small cost does not protect the leading tip intensity against general static currents. On a slit disk about one tip add the stream function
$$
 f=\lambda\sqrt{\rho}\cos(\theta/2)(1-\rho/\epsilon)_+^2 ,
 \qquad -\pi<\theta<\pi ,
$$
with the slit behind the tip and $\epsilon$ smaller than the separation from other boundaries. It vanishes on every cut and changes no net flux. It changes the leading square-root coefficient by $\lambda$ at a cost $\tfrac12\int|\nabla f|^2=\pi\lambda^2\epsilon/15$, which tends to zero. Such a vortical perturbation lies outside the single-valued scalar wave law.

The established recovery concerns the open field around a held geometry. A finite parent can return waves, and a deformable contact must carry the actual directional stress. Neither a physical size, an independently generated circulating charge nor a stable electron follows from the strip alone.
