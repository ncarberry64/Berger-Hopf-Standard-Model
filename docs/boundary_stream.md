# From moving contact to the current and stress

[Study](BHSM_MOVING_BOUNDARY.md) · [Torque](boundary_drag.md) · [Recovery](boundary_recovery.md) · [Implementation](../src/bhsm/systems/boundary_stream.py) · [Checks](../tests/test_systems_moving_boundary.py)

## Which motion is being tested?

The saved [material surface](BHSM_AETHER_MATERIAL_SKIN_VARIATION_V15_15.md) has normal velocity $V_\Sigma=-u_{\rm frame}\cdot\nabla F/|D_\Sigma F|$ on a regular level $F=0$. For the local trial $F=\phi-\Phi(\tau)$ in the [optical chart](boundary_faces.md), this gives $V_\Sigma=\sqrt y\,\Omega$, with $\Omega=\dot\Phi$. Use one branch modulo $2\pi$, both illuminated sides, and free propagation around the other half. The geometry tests one accessible face. Its edges, embedding in a complete smooth surface and backreaction on its shape are unresolved.

The [moving interface law](BHSM_AETHER_MOVING_INTERFACE_TRANSFER_V15_12.md) balances the flux relative to the surface. We test one way of exchanging this flux. A small fraction $\epsilon$ of the passing optical population reflects elastically in the local rest frame at each encounter. The rest continues. Include the opposite reaction on the support. This trial involves only the passing paths. No boundary condition is added to the particle wavefunction.

## The force left behind a turn

Use the [saved population](circulation_streams.md) with intensity $I(u,v)$ per normalized sky direction. Write $(v_r,s,v_\psi)$ for the orthonormal components of a unit direction in order of increasing $y,\phi,\psi$. Put $u=\sqrt y\,s$ and $v=\sqrt{1-y}\,v_\psi$. The incident energy intersecting the face per optical time is
$$
 d\mu=I(u,v)\frac{|s-\sqrt y\,\Omega|}{2\pi\sqrt y}\,dy\,\frac{d\Omega_v}{4\pi}.
$$
For a reflected path let $\delta=\Delta p_\phi/E$ and $\alpha=E'/E$. The [normal impulse](boundary_faces.md#one-collision) gives
$$
 \delta=\frac{-2(u-y\Omega)}{1-y\Omega^2},\qquad
 \alpha=1+\Omega\delta>0,\qquad
 (u',v',v'_r)=\frac{(u+\delta,v,v_r)}{\alpha}.
$$
This changes the labels that determine the subsequent radial excursion even though the radial momentum at contact is unchanged. The support receives $F(\Omega)=-\int\delta\,d\mu$ in angular momentum and $\Omega F$ in energy per unit time, with $\epsilon$ divided out. The second angular component receives no direct impulse.

From the point of incidence, free flight for age $a$ gives
$$
 Z(a)=2y(a)-1=u^2-v^2+(2y-1-u^2+v^2)\cos(2a)
        +2\sqrt{y(1-y)}\,v_r\sin(2a).
$$
This follows by squaring the modulus of $\sqrt y\cos a+(\sqrt{1-y}\,v_r+i s)\sin a$. Evaluate $Z'$ with the post-contact labels at the same initial position. This comparison subtracts the history that would have existed if the path had passed through.

Use the earlier [angular](transfer_band.md) and [transverse strain](directional_flow_equations.md) symbols. For current position $Y=(1+Z)/2$ they are
$$
 \begin{aligned}
 k_j&=\sqrt{j+1}\left[uP_j^{(0,1)}(Z)+vP_j^{(0,1)}(-Z)\right],\\
 t_j^{D}&=-\left[(1-3(u^2+v^2))g+
            2((1-Y)u^2-Yv^2)g_Y\right]/n_D,\\
 t_j^{S}&=-2uvg/n_S,\qquad g=P_j^{(1,1)}(2Y-1).
 \end{aligned}
$$
Here $g_Y$ is the derivative in $Y$. The divisors are the spatial tensor norms of the [previous shapes](../src/bhsm/systems/directional_vertices.py), counting both shear entries. Retain $j=1,\ldots,J$ for $k$ and odd $j$ through $J$ for both strains. Stack these rows in $L=(k,t)$. A cohort hitting at rate $\Omega$ contributes the source
$$
 S_\Omega(a)=\int\big[\alpha L(Z'(a),u',v')-L(Z(a),u,v)\big]\,d\mu
             =\sum_{\ell=0}^J S_\ell(\Omega)\cos(2\ell a).
$$
Each row is polynomial of degree at most $J$ in the propagated position. Opposite radial directions have the same incident weight and cancel every sine term. The cosine representation therefore needs only $2J+1$ equally spaced samples over the period $\pi$. The sky integral splits at grazing, uses Gaussian quadrature in $\sqrt y$ and $s$, and averages the remaining velocity angle with both radial signs. Orders 22 and 27 agree to within $10^{-9}$ on the source coefficients through degree nine.

As an independent check, right at the hit the factor $\alpha$ cancels every angular energy denominator. Thus
$$
 (S_\Omega(0))_j=-\sqrt{j+1}\int_0^1 P_j^{(0,1)}(2y-1)T(y,\Omega)\,dy
$$
for angular rows, with $T$ the torque on the face per $dy$. The integral of $T$ is zero at $\Omega_*$, yet these weighted moments survive. The tests also propagate a path directly in the two complex coordinates at an off-grid age. An isotropic intensity at rest gives zero for every source row by reflection symmetry.

## What is measured

Keep the [earlier response](transfer_rays.md) odd under $(y,\phi,\psi)\mapsto(1-y,-\psi,-\phi)$ and averaged in the two angles. The direct pair of sources $U=(B,P)$ contains angular current and tensor stress. Let $C_V,C_T$ be the saved angular and strain factors for the same passing coordinates $r$. With $\gamma=1/(96\pi^2)$ and strain coefficients $d$,
$$
 \omega=A(B+C_Vr),\qquad A_{jj}=\frac{\gamma}{2j(j+2)},\qquad
 d''+\Lambda^2 d=-\gamma (P+C_T r),\qquad \Lambda_j^2=4(j+1)(j+2)+0.8.
$$
The [renewal law](boundary_recovery.md) determines $r$ and $U$. This retains the feedback of the induced shift and strains on the passing modes. At first order the scatterer acts on the reference intensity. A change of order $\epsilon$ to its incident intensity first changes the scattered source at order $\epsilon^2$. The projection assumes the support can carry the torque with no other projected source. It omits its constitutive cost, the even response, spatial variations in the two angles, and charged and scalar dynamics. It cannot locate the differential on a physical seed.

For the vector fields $K_j$ with symbols $k_j$, set $w=(\partial_\phi-\partial_\psi)\cdot\sum_j\omega_jK_j$. The inherited measure is
$$
 D=16\int_0^1 w y(1-y)(1-2y)\,dy=c^T\omega,\qquad
 c=(-8\sqrt2/15,8\sqrt3/35,16/35,0,\ldots)^T .
$$
This is the projected drift $d_{N,2}-d_{N,1}/3$ from the [earlier obstruction](seed_beats.md). Selecting the other angular plane by the above symmetry preserves the incoming intensity and reverses $D$. No absolute sign or charge follows from the orientation choice. The squared norm of the weight in the integral is $128/105$. Thus the saved pressure contribution obeys $\eta\int w^2dy\ge(105\eta/128)D^2$, with $\eta=0.84386914$ from the [induction record](../artifacts/systems/seed_induction.json). At the degree-nine example equilibrium this gives $2.26369\times10^{-7}\epsilon^2$ in the model units. This lower bound on one component leaves the full pressure balance open.
