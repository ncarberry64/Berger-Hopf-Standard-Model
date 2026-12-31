# Charged motion and fields in both tensor polarizations

[Coupled response](BHSM_COUPLED_RESPONSE.md) · [Single component](coupled_vertex.md) · [Calculation](../src/bhsm/systems/coupled_tensor.py) · [Checks](../tests/test_systems_coupled_tensor.py)

**The second polarization couples to the longitudinal electric field and to the spatial spin connection.** Both terms vanish in the single odd component used in the first shear calculation. The same stress derivative supplies the force on each geometric component and its reaction on the charged columns and Maxwell waves.

## Project the signed pressure and electromagnetic fields

Take $g_{\rm space}=S^2\exp h$ in the reference orthonormal frame and $h=\sum_p q_p T_p+\mathrm{c.c.}$ at angular number one around $\phi$. Each basis tensor is transverse and trace free on the reference sphere. The order is the family with one $\psi$ index followed by its curl partners. Their [basis functions](../src/bhsm/systems/coupled_geometry.py) satisfy

$$
 \mathrm{curl}\,T_n=(4+2n)T_{n+c},\qquad
 \mathrm{curl}\,T_{n+c}=(4+2n)T_n,\qquad 0\le n<c ,
$$

where $c$ is the radial count per polarization and $(\mathrm{curl}\,T)_{bk}=\epsilon_{bac}\nabla_a T_{ck}$ with orientation $(r,\phi,\psi)$. Each tensor has norm squared $5/8$. The two polarizations at fixed angular number are distinct from exchange of the two spatial angles.

Use the stationary fields, signed occupations $w$ and sideband signs $\sigma$ from the [angular calculation](selection_modes.md). The stress contribution to the Hamiltonian coefficient paired with $\bar q_p$ is $-\langle \bar T_p:\delta P\rangle/2$. As in the [single tensor calculation](coupled_vertex.md#differentiate-the-mechanical-stress), move the derivative onto the background by integration by parts. For its row $U$ define $U_j$ by the radial derivative or the two angular mechanical derivatives. Strip the radial factor $i$ off the current and denote the three resulting real bilinears by $j_i^{\rm real}$. For the perturbed spinor $W$ define $d=(i\sigma,1,1)$. The matrix element is

$$
 -\frac{w}{2}\int \sum_{ij}\bar T_{p,ij}\,d_i d_j\,j_i^{\rm real}(U_j,W)\,dy .
$$

One radial phase comes from the current and the other from the bra derivative. The conjugate transition reverses both. The terms with two radial indices and the diagonal angular pressures are retained. Directly differentiating the other spinor reproduces the integrated result in both families.

Let $D_0,B_0,J$ be the reference electric displacement, magnetic density and orthonormal angular current. For a transverse wave profile $A$ and a unit canonical momentum in that profile, the two Hamiltonian entries are

$$
 V_{A,p}=\left\langle \bar T_p:\left[B_0\otimes\mathrm{curl}\,A/\lambda+
              J\otimes A/2\right]\right\rangle,\qquad
 V_{P,p}=\left\langle\bar T_p:(D_0\otimes i A)/\lambda\right\rangle .
$$

Terms antisymmetric in the two tensor indices drop out. The $J$ term comes from the explicit $-A$ in the mechanical momentum. For the longitudinal field solve the Gauss equation with the existing charge projection $R$ and scalar eigenvalues $L_j$. Its addition to the signed transition matrix is

$$
 -\sum_j R_{j\ell}\left\langle \bar T_p:(D_0\otimes\nabla g_j)\right\rangle/L_j .
$$

The factor $\lambda$ from the potential cancels the one in the electric stress. The odd family contracts a radial background field with a $\psi$ derivative, which is zero here. Its partners have radial and first-angle components and the longitudinal term survives. A direct Gauss solve checks this contraction. A common phase perturbation of both columns accompanied by the corresponding pure-gradient vector potential gives zero net shear forcing. This cancellation tests the sign and factor of the explicit $J$ term.

## Vary the same Hamiltonian a second time

At fixed canonical data set $D=(D_0D_0^T+B_0B_0^T)/\lambda$. The Maxwell stress is $(\operatorname{tr}D)I/2-D$. Subtract it from the full charged stress to obtain $P_{\rm matter}$. Variation of the reciprocal frame $\exp(-h/2)$ and the Maxwell metric $\exp h$ gives the direct coefficient of $\bar q_p q_l$,

$$
 K^{\rm direct}_{pl}=\left\langle
 \operatorname{tr}\!\left[\bar T_p T_l(P_{\rm matter}/4+D/2)\right]\right\rangle .
$$

The mixed lapse entry for radial profile $g_j$ is $-\langle g_j\bar T_p:P_{\rm total}\rangle/2$ with $P_{\rm total}$ the charged and Maxwell stress. The opposing population contributes separately. The shear has no direct mixed scale entry from these sectors, since the mass term uses the scale alone.

A nonzero spatial spin connection term remains for the pair of polarizations. Put $C=\exp(h/2)$, $B=C^{-1}$ and let $\chi$ be the signed expectation of the mass-leg chirality matrix, summed over both spin rows. In a reference normal frame the connection correction to the energy is

$$
 \frac{\chi}{4}\epsilon_{abc} B_{ai}C_{bk}\nabla_i B_{ck}.
$$

The torsion-free Christoffel term drops out by symmetry of the two indices contracted against the alternating symbol. Terms in $\nabla B$ alone vanish by frame symmetry. The leading nonzero term is $-\chi\epsilon_{abc}h_{bk}\nabla_a h_{ck}/16=\chi\, h:\mathrm{curl}\,h/16$. Therefore add

$$
 K^{\rm spin}_{pl}=\frac1{16}\left\langle\chi
 \left(\bar T_p:\mathrm{curl}\,T_l+
       T_l:\mathrm{curl}\,\bar T_p\right)\right\rangle .
$$

Keep both derivative placements since $\chi$ varies in space. This term couples the two polarizations. Rotation of the spin frame in time and the shift contribution have their own [spin rotation convention](coupled_vertex.md#spin-rotation-and-shift).

## Check the sign independently

Take a spatially invariant diagonal trace-free $h$ and the oriented invariant frame on the unit sphere with $\nabla_a e_b=-\epsilon_{abc}e_c$. A constant positive-chirality spinor has unperturbed energy $3/2$. Under $\exp h$ the orthonormal brackets acquire factors $\exp(h_{ii})$ along each output axis because $\operatorname{tr}h=0$. The corresponding constant spinor energy is $\operatorname{tr}(\exp h)/2$. The test evaluates the finite connection above against this expression.

At quadratic order the reciprocal frame contributes $\operatorname{tr}(h^2)/16$ and the spin term contributes $3\operatorname{tr}(h^2)/16$ since $\mathrm{curl}\,h=3h$. Their sum gives the required $\operatorname{tr}(h^2)/4$. For five profiles per polarization the first Hamiltonian column, first lapse projection and first diagonal also agree with the single tensor formulas to better than $10^{-12}$. These consistency tests concern the charged and electromagnetic operators, without an assumption about which flow formation selects.
