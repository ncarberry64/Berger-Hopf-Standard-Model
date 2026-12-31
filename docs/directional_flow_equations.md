# Coupling directional pressure and angular motion to the charged state

[Study](BHSM_DIRECTIONAL_FLOW.md) · [Radial equations and normalization](radial_induction_feedback.md) · [Local stress](circulation_stress.md) · [Outgoing and returning work](directional_flow_return.md) · [Vertices](../src/bhsm/systems/directional_vertices.py) · [Evolution](../src/bhsm/systems/directional_flow.py)

## What is varied

Use the normalized unit optical chart, $y=|z_1|^2$, $z=1-y$, and $dy$ after angular integration. A dot denotes optical time and a prime denotes $d/dy$. Keep the earlier real canonical data $X=(\Re c,\Im c,p,w)$, the reflected pair at $n=5$, the longitudinal Gauss solution and the full transverse field dynamics. The mass and energy moments relative to the stationary solution are $m$ and $e=H_q(X)-H_q(X_*)$. Use the earlier $q=\sqrt5 P_2(2y-1)$, $s=1+uq$, $F=1+hq$, $\lambda=1/(32\pi^2)$, $\gamma=\lambda/3$, $b=6/\gamma$, $D=48/\gamma$, $K=132/\gamma$.

Allow a spatial metric $\exp(2T)$ in the orthonormal frame, $T=\sum_i d_i T_i$, inside the same conformal factor. Replace $dx$ by $dx-\sum_j\omega_j W_j\,d\tau$. This sign gives a **positive** shift term in the particle Hamiltonian. Keep the gravity terms through quadratic order in the selected modes about the unit reference. Keep the charged couplings linear in each metric change and nonlinear in the charged amplitudes and fields. Subtract the stationary sources for every new mode. The same parent that balances the reference supplies those subtractions. All evolving corrections vanish there.

This is a projection. The mean scale, other scalar and vector profiles and nonaxisymmetric stresses remain outside it. The static tensor stiffness below keeps the leading isotropic parent term. The retarded transport uses the anisotropic distribution. Terms of second order in the metric multiplying the charged or subleading anisotropic sources and the tiny conformal correction of the stationary reconstruction are omitted.

## Differential rotation from local angular momentum

Take divergence-free shifts

$$
 W_j=F_j\partial_1+G_j\partial_2,\qquad
 F_j=\sqrt{j+1}\,P_j^{(0,1)}(2y-1),\quad G_j(y)=-F_j(1-y).
$$

The phase derivatives are $\partial_{\phi_1},\partial_{\phi_2}$. Jacobi orthogonality gives $\int(yF_i F_j+z G_i G_j)\,dy=\delta_{ij}$. The only nonzero symmetric gradient entries mix the radial direction with either phase. Thus

$$
 S_j=\int|\nabla_{(a}W_{j,b)}|^2\,dy
     =4\int y^2z(F_j')^2\,dy=2j(j+2).
$$

The last equality follows by multiplying the Jacobi equation by $y F_j$ and integrating by parts. The rigid combination $j=0$ has no stiffness. Its charged source is $5-(-5)=10$ throughout and is canceled by the original parent inventory. Rigid rotation changes only the overall phase in each fixed angular sector. No division by $S_0$ is made.

For a nonconstant $W=F_j\partial_1+G_j\partial_2$, integrate the symmetrized momentum against $W$ before truncation. In the invariant spin frame the mechanical term is $-iW-A(W)+\sigma(W)/2$. Symmetrizing the time and space legs, substituting the Dirac time derivative and integrating the spatial derivative by parts adds $\sigma(\operatorname{curl}W)/4$ in this orientation. Equivalently, for the phase-stripped spin rows $(U,iD_s)$ write $f=|U|^2+|D_s|^2$, $s_3=|U|^2-|D_s|^2$, $s_2=2\Re(U^\dagger D_s)$. After adding the reflected column the part independent of the electromagnetic potential is

$$
 2\int\left[
 ((n+\tfrac12)F_j+\tfrac12G_j)f+
 \tfrac{yz}{2}(F_j'-G_j')s_3+
 \tfrac{\sqrt{yz}}{2}(yF_j'+zG_j')s_2
 \right]dy .
$$

The tangential field momentum is the longitudinal electric field crossed with the magnetic field. Insert $B_2=2\sqrt z(yp(y))'$ and its reflection, where $p(y)$ is the vector polynomial. Integrating the potential part by parts and using Gauss cancels $-A(W)$, leaving

$$
 -\lambda^{-1}\int4yz\,V'\,[yF_j'p(y)+zG_j'p(1-y)]\,dy .
$$

Call the sum $J_j$. The [tests](../tests/test_systems_directional_flow.py) also integrate the previous stationary momentum density directly. They agree for all three shifts, including the spin and field contributions. For $j=1$, $J_{1*}=11.10537952$ and the original launch changes it by $-20.13450316$.

Let $\mathcal J=J-J_*+C_V r$ include the passing rays defined below. With $S$ diagonal the shift part of the Hamiltonian before elimination is

$$
 \omega^T\mathcal J-\omega^TS\omega/(2\gamma).
$$

The second term comes from the square of the trace-free extrinsic curvature in the action. The shift has no conjugate velocity. Its constraint gives $\omega=\gamma S^{-1}\mathcal J$ for $j\ge1$ and leaves **$+\omega^T\mathcal J/2$**. Taking a second derivative of this term requires the variation of $\omega$ itself. This positive contribution is the change to the previous budget.

## Directional pressure and shape

Use transverse trace-free tensors in the $(r,1,2)$ frame. Set the two radial off-diagonals to zero. The trace and radial divergence equations give

$$
 (T_{rr},T_{11},T_{22},T_{12})=
 (g,(1-3y)g+2yzg',(3y-2)g-2yzg',\sqrt{yz}\,t).
$$

Choose either $g$ or $t$ equal to $P_j^{(1,1)}(2y-1)$, the other zero. Keep even $j$ by reflection. Normalize each tensor using $\int T:T\,dy=1$ counting the off-diagonal twice. In the unit three-sphere frame the spatial wave operator $-\nabla^2+2$ reduces on the $rr$ and rescaled $12$ components to

$$
 -4yz f''-8(1-2y)f'+8f=4(j+1)(j+2)f .
$$

The other components follow from the two constraints. The kinetic term is $|\dot d|^2/(2\gamma)$ from the same curvature action. At fixed canonical momentum, expanding $|\exp(-T)v|$ for a unit ray gives the second derivative $2|Tv|^2-(v^TTv)^2$. With isotropic intensity $C_0=3/(2\gamma)$ the average is $C_0(2/3-2/15)T:T$. Consequently the squared frequencies used here are $\Omega_i^2=4(j+1)(j+2)+0.8$.

The charged source is $P_i=-\int T_i:(\Pi(X)-\Pi(X_*))\,dy$. The sign follows from varying the inverse spatial frame at fixed canonical data. Use the [directional stress](circulation_stress.md) with real Hermitian products, the instantaneous covariant derivatives and the canonical electric displacement. Isotropic terms vanish under contraction. The Maxwell part contributes the contraction with $(EE^T+BB^T)/\lambda$. Use $\mathcal P=P+C_T r$. Then

$$
 \ddot d_i+\Omega_i^2 d_i=-\gamma\mathcal P_i,\qquad
 \frac{d}{d\tau}\frac{\dot d_i^2+\Omega_i^2d_i^2}{2\gamma}
 =-\dot d_i\mathcal P_i .
$$

The same pressure term changes the charged Hamiltonian by $d^TP$. A separate force chosen to recover the initial pattern would double count the feedback.

## One passing population for all three responses

Keep the [saved intensity](circulation_streams.md) $I(L_1,L_2)$ and [unperturbed characteristics](selection_rays.md). The two independent labels $p_\pm=L_1\pm L_2$ are uniform on $[-1,1]$ under the normalized reference measure,

$$
 2y-1=p_+p_-+\sqrt{(1-p_+^2)(1-p_-^2)}\cos 2\theta,\qquad\dot\theta=1.
$$

For the clock, angular motion and strain take the ray energy symbols $q$, $F_jL_1+G_jL_2$ and $-T_i(v,v)$. Before normalization the tensor contraction is

$$
 T(v,v)=(1-3(L_1^2+L_2^2))g+2(zL_1^2-yL_2^2)g'+2L_1L_2t.
$$

At $j=0$ this is constant on each path. Such pressure modes can oscillate while producing no retarded ray signal at this order. The $j=2$ shapes are the first retained modes that drive the passing population.

Let $a_k$ be the vector of complex Fourier coefficients of these even-in-$\theta$ symbols, real in this phase choice. Write $Z=4I+L_1 I_1+L_2 I_2$. Each symbol is angle independent in the two spatial phases, so the linear transport source is the path derivative of the symbol times $-Z$. For each positive frequency form one **joint** matrix

$$
 B_k=2k^2\langle Z a_k a_k^T\rangle=C_k C_k^T,\qquad
 C=[C_2,C_4,\ldots]=\begin{pmatrix}c_R\\ C_V\\ C_T\end{pmatrix}.
$$

Here $c_R$ is a row, unrelated to the charged column $c$. The scalar entries reproduce 8732.682 and 36338.480. At $k=2$ the first clock and shift entry is $-162.6052$. Separate scalar, rotation and pressure baths would lose this correlation. The retained blocks have no negative eigenvalue below $-10^{-7}$ and we keep eigenvalues above $10^{-7}$. This factorization cannot be extended uncritically to [finer angular combinations](directional_flow_return.md).

With unit mass oscillators and diagonal frequency matrix $N$, use

$$
 \ddot r+N^2r=-C^T(h,\omega,d)^T,\qquad
 \dot E_R=-\dot r^TC^T(h,\omega,d)^T,\qquad
 E_R=(|\dot r|^2+|Nr|^2)/2 .
$$

## Close the clock and measure transfer

Set $E=e+c_R r$ and

$$
 G=H_0+um+E_R+\tfrac12\omega^T\mathcal J+
 \frac{|\dot d|^2+|\Omega d|^2}{2\gamma}+d^T\mathcal P,\qquad
 \mathcal H=G-\tfrac12(Ku^2+b\dot u^2)+h(E-Du).
$$

Use the previous charged brackets, ray momentum $\dot r$, tensor momentum $\dot d/\gamma$ and scale momentum $-b\dot u$. In the following brackets hold $u$ fixed and include $X,r,d$ and their momenta. Differentiate the lapse constraint twice, using $b\ddot u=m-Ku-Dh$,

$$
 Du=E,\qquad D\dot u=L=\{E,G\},\qquad
 h=\frac{D(m-Ku)/b-\{L,G\}-\{E,m\}\dot u}
 {D^2/b+\{L,E\}} .
$$

These equations solve one clock constraint. Multiple clock profiles require their mutual brackets. The [implementation](../src/bhsm/systems/directional_flow.py) includes the shift curvature, tensor velocity and ray forces when differentiating $L$.

For $W=|c_*^\dagger c|^2$ evaluate $2\Re[(c_*^\dagger c)^* c_*^\dagger\dot c]$ along this same trajectory, splitting $\dot c$ by the four Hamiltonian contributions. The earlier [free decomposition](radial_induction_feedback.md) places about 44% in the 8.5 row. The absolute bare matrix elements from that row to the 6.5 target are 3.19144 for the first shift, zero for both $j=0$ shapes, 3.09524 and 1.66667 for the two $j=2$ shapes. Thus differential rotation and spatially varying pressure have an explicit route to change the circulating share. Its sign and persistence depend on phase.
