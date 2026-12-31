# How the charged state and its fields respond to angular shear

[Coupled response](BHSM_COUPLED_RESPONSE.md) · [Earlier shear](formation_shear.md) · [Calculation](../src/bhsm/systems/coupled_vertex.py) · [Tests](../tests/test_systems_coupled_vertex.py)

**A single variation of the charged Hamiltonian determines the pressure on the shear and the force returned to the charged amplitudes.** This calculation evaluates that variation on the smooth stationary pair at finite mass and electromagnetic coupling. It keeps both signed columns, the potential and the electric displacement. An additional rotation of the spin frame enters the time and shift equations.

## Metric and charge conventions

Use the [signed angular sectors](selection_modes.md#resolve-both-signs-and-both-polarizations) at angular number one, in the orthonormal frame $(r,\phi,\psi)$ with $e_r=2xz\partial_y$, $x=\sqrt y$ and $z=\sqrt{1-y}$. Write the spatial metric in this frame as $S^2\exp(h)$, $h=qT+\bar q\bar T$. The tensor has positive phase $\exp(i\phi)$, is symmetric and has only

$$
 T_{r\psi}=-ia,\quad T_{\phi\psi}=b,\qquad a=(1-y)/2,\quad b=z(1-5y)/2
$$

after suppressing the phase. The [trace, divergence and normalization](formation_shear.md#a-propagating-component-of-the-missing-shape) give $N=\langle \bar T:T\rangle=5/8$. The Hamiltonian derivative for $\bar q$ at fixed canonical variables is $-\langle \bar T:P\rangle/2$ for spatial stress $P$ in optical units. There is no factor of $1/N$ in the Hamiltonian column. The conjugate equation contains its transpose. This supplies the direct charged coupling to the projected geometry. The ambient population and gravity have their own terms.

## Differentiate the mechanical stress

Use the [mechanical derivative and stress](circulation_stress.md) of each column. For an added or subtracted background $U$ of weight $w=+1,-1$ and upper phases $(r_0,s_0)$, define

$$
 U_r=e_rU,\quad U_\phi=\left[(r_0+k)/x-xp(y)\right]U,\quad
 U_\psi=\left[(s_0+k)/z-zp(1-y)\right]U .
$$

Here $k=0,1$ for the upper and lower spin rows. $U_r$ includes the minus sign from differentiating a reflected radial function. Let $j_j(L,R)$ be the charge current bilinear without $w$, and $j_r=i\tilde j_r$ with the real radial factor $\tilde j_r$ of the [mode calculation](selection_modes.md). For the transition $W$ in sideband $\sigma=\pm1$ the Hamiltonian column has component

$$
 \frac w2\int_0^1\left[
 \sigma a\{\tilde j_r(U_\psi,W)+j_\psi(U_r,W)\}
 -b\{j_\phi(U_\psi,W)+j_\psi(U_\phi,W)\}\right]dy .
$$

The integrated stress derivative can act on either spinor because $\nabla_i T^{ij}=0$ and the slice closes at both axes. The symmetric trace-free contraction removes the explicit background spin connection. Conjugating the lower sideband reverses the radial imaginary factors. Differentiating the perturbed column instead reproduces every coefficient to within $10^{-11}$ in the test. Applying the vertex to the [previous phase example](formation_phase.md) and multiplying by $-2/N$ gives 0.0738802064212. The separate initial pressure projection gives 0.0738802064210. That projection includes the small background scale factor in the angular curvature equation. This comparison uses the earlier input to check normalization. The simultaneous evolution uses the [corrected momentum constraint](coupled_shift.md#correct-the-phase-launch).

## Electromagnetic contributions

Write $D_0=(E_r,0,0)$ and $B_0=(0,B_1,B_2)$ for the background canonical electric and magnetic densities in the reference frame. The two transverse vector polarizations are $(0,0,t)$ and $(iR,L,0)$, with the normalization of the [Maxwell modes](selection_modes.md). Curl interchanges them with factor $\Omega$. Let $J_\phi=xJ^1$ and $J_\psi=zJ^2$ be the stationary orthonormal currents. For each frequency, the potential entries are the sum of the two rows

$$
 V_B=\frac{\Omega}{\lambda}
 \left\langle\big(B_2(b L-a R),\ b B_1 t\big)\right\rangle,\qquad
 V_J=\tfrac12\left\langle\big(bJ_\phi t,\ J_\psi(bL-aR)\big)\right\rangle .
$$

The positive sign of $V_J$ follows from the covariant momentum $-A$ in the negative stress derivative. In the canonical convention $\delta D=iP_{\rm wave}$ in the transverse basis. The electric displacement entries are

$$
 V_P=\lambda^{-1}\left\langle(-a E_r t,\ 0)\right\rangle .
$$

The longitudinal electric term $\bar T^{ij}D_{0,i}(-\nabla_j\delta V)$ vanishes since $\partial_\psi\delta V=0$. Gauss still contributes to charged evolution and other metric equations. These tests contract the full complex tensor with each field directly.

## Fixed-data terms

At fixed canonical spinor the reciprocal spatial frame is $\exp(-h/2)$. The spin-independent derivative term at second order is the kinetic stress contraction with $h^2/8$. The extra spatial spin connection has an axial contraction of $h$ with its curl. This vanishes for this shear since both factors have one $\psi$ index, the profiles are independent of $\psi$ and the axial contraction reverses under $\psi$ reflection. Equivalently, in a reference normal frame with $C=\exp(h/2)$ and $B=C^{-1}$, the only possible spatial connection contraction is proportional to $\epsilon_{abc} B_{ai} C_{bk}\nabla_i B_{ck}$. Its quadratic term is proportional to $\epsilon_{abc} h_{bk}\nabla_a h_{ck}=0$.

The canonical Maxwell energy uses $\exp(h)$ on the two field densities, since $\det\exp(h)=1$. Put $d=(a^2,b^2,a^2+b^2)$. The coefficient of $q^*q$ is

$$
 H_{qq}^{\rm charged}=
 \left\langle\sum_j d_j\left(
 P^{\rm matter}_{jj}/4+(D_{0,j}^2+B_{0,j}^2)/(2\lambda)\right)\right\rangle .
$$

This gives 0.859739230315. A finite exponential deformation averaged over the two real tensor phases independently checks the coefficient. The mixed scale entry is zero because the mass term is the only explicit scale-dependent term and is independent of $h$. For a lapse harmonic $H_j$ the direct mixed entry is $-\langle H_j b P_{\phi\psi}\rangle$ including matter and Maxwell. The opposing path stress must be counted separately. Their sum vanishes at the joint stationary state.

## Spin rotation and shift

Let $\mathcal S_d$ denote the Pauli spin density summed with the two occupation signs. The mass-leg chirality matrix used in the electric current is absent from this density. With $C,B$ as above and shift $\beta$ in the convention $H_\beta=-\beta\cdot J_{\rm momentum}$, the antisymmetric part of the spatial frame connection along the normal comes from

$$
 C_{bi}\left[(\partial_t-\beta\cdot\nabla) B_{ci}
                  +B_{cj}\nabla_j\beta_i\right] .
$$

This follows by taking the spatial frame commutator with $\partial_t-\beta$ since the remaining extrinsic curvature term is symmetric. Derivatives are relative to the reference connection. The reference-frame momentum coupling is already in the shift operator. The spinor kinetic term contracts the expression with $-\epsilon_{bcd}\mathcal S_d/4$. Expanding gives a Lagrangian contribution $\epsilon_{bcd}\mathcal S_d h_{bi}\dot h_{ci}/16$ and a Hamiltonian contribution $\epsilon_{bcd}\mathcal S_d h_{bi}(\nabla_c\beta_i+\nabla_i\beta_c)/8$. In the frequency convention $iG\dot u=Hu$ the resulting tensor entries are

$$
 G_{qq}^{\rm spin}=\tfrac14\langle ab\mathcal S_\psi\rangle,\qquad
 H_{q\beta}^{\rm spin}=\tfrac18\left\langle
 \epsilon_{bcd}\mathcal S_d\bar T_{bi}(\mathcal L_\beta g_0)_{ci}
 \right\rangle .
$$

The [paired rotation formulas](coupled_frame.md) retain these terms for both tensor families. The first time coefficient is $-0.02603587718$. Finite changes of the moving frame check both the time and shift signs. These contributions are linear response coefficients in the selected metric and matter projection. They do not determine the physical formation state or rule out unresolved gravitational harmonics.
