# The condition for an electric surface to create a magnetic field

[Gap study](BHSM_GAP_FLOW.md) · [Source calculation](geometry_sources.md) · [Earlier axial comparison](compact_twist.md) · [Scale calculation](../src/bhsm/systems/gap_metric.py) · [Field checks](../tests/test_systems_gap_metric.py)

## Choose a physically defined flow

A displacement between sheets is a material observable. A metric shift is a relation between time evolution in the chosen laboratory and observers normal to the spatial slice. We use the local weak-field limit of the **same vector Einstein constraint and Maxwell equation** as in the earlier surface study. We specify stationary coordinates tied to the supported lattice, nonrotating falloff, vanishing homogeneous shift and no applied magnetic field. The normal observers define the reported fields. An arbitrary boost of the laboratory cannot select a source. A static twist angle of the lattice is distinct from rotation of the local inertial frames.

Use $c=\hbar=1$, metric $ds^2=-dt^2+|d\mathbf x-\mathbf v\,dt|^2$, and Maxwell energy coefficient $Z>0$. Keep the stationary vector perturbation to first order in $\kappa$ and no leading spatial charge current. The scalar metric, mechanical supports and higher orders remain outside this comparison. For initial spinors with real envelopes and a common Pauli polarization $\mathbf s=s\hat z$, $s=\pm1$, the flat version of the [symmetric momentum density](geometry_sources.md#which-part-of-the-momentum-actually-bends-the-metric) is

$$
 \mathbf P_c=\frac{\nabla\rho\times\mathbf s}{4q},\qquad
 \nabla^2\mathbf v=-2\kappa\mathbf P_c,\qquad
 \mathbf D=-Z\nabla\Phi,\quad \nabla\cdot\mathbf D=\rho .
$$

Here $\rho$ denotes a signed excess including any deficit in the same charge representation $q$. The factor $1/4$ is the spin term of the symmetric stress. There is no spatial phase gradient in this source. A positive ion with an independent stress cannot be merged into $\rho$ with the same spin coefficient. The energy flow of an independent direct current would also require its own source term. The old round-space connection term has no counterpart in this flat comparison.

Since $\nabla^2\mathbf D=\nabla\rho$, transversality and the boundary conditions give

$$
 \boxed{\mathbf v=\lambda\,\hat z\times\mathbf D,\qquad
         \lambda=\frac{\kappa s}{2q}.}
$$

This specifies a shift **given** the polarized source. The earlier spinors supply admissible instantaneous data. A steady comparison must hold the sources or solve for matter that sustains them. Terms in the momentum proportional to the induced vector potential and electromagnetic momentum enter the shift equation at second order here. In the presence of an order-one magnetic field that simplification fails.

## Which current is measured?

Write $\mathbf j_{\rm lab}=\mathbf j_\perp+\rho\mathbf v$, where $\perp$ here denotes the normal observer's spatial current. Raising the indices of $F$ gives $ZF^{ij}=Z\epsilon_{ijk}B_k+v_iD_j-v_jD_i$ through this order. Thus

$$
 Z\nabla\times\mathbf B=\mathbf j_{\rm lab}+\nabla\times\mathbf M_g,\qquad
 \boxed{\mathbf M_g=-\mathbf v\times\mathbf D
       =\lambda(\hat z D^2-\mathbf D D_z).}
$$

The curl of $\mathbf M_g$ is an effective source in Ampère's equation. No charge crosses a terminal just because this curl is present. In the pinned comparison $\mathbf j_{\rm lab}=0$, so $\mathbf j_\perp=-\rho\mathbf v$. Then $Z\mathbf B=\mathbf M_g-\nabla\psi$ with $\nabla^2\psi=\nabla\cdot\mathbf M_g$. This subtraction is required by magnetic flux conservation. With free advection $\mathbf j_\perp=0$ one must first test $\nabla\cdot(\rho\mathbf v)=0$. The [symbolic test](../tests/test_systems_gap_metric.py) gives a smooth local example where it fails. The [stripe solution](gap_counterflow.md) passes it.

For a localized sample the moment of a curl is $\frac12\int \mathbf r\times(\nabla\times\mathbf M_g)=\int\mathbf M_g$ by integration by parts. The axial contribution is therefore $\lambda\int D_\parallel^2$, where $\parallel$ denotes directions **in the sheet**. A purely vertical electric field with the spin normal gives zero. For a periodic interior we quote this source per area assuming a large finite patch with returning edge currents and negligible edge energy per area. A periodic cell by itself does not determine the far field of a finite sample.

## The work identity and its boundary conditions

For smooth localized fixed charges, dilate their vertical coordinates by a factor $h$ carrying the charge measure along. Let $U=\int D^2/(2Z)$ and $F_h=-\partial_h U$. The stress identity $\partial_j(D_iD_j-\delta_{ij}D^2/2)=\rho D_i$ yields

$$
 h F_h=\int z\rho D_z/Z
      =\int(D_\parallel^2-D_z^2)/(2Z).
$$

Consequently $2U_\parallel=U+hF_h$, $2U_z=U-hF_h$, and

$$
 m_{g,z}=\lambda Z(U+hF_h).
$$

When the advective contribution is separately stationary and localized, its additional axial moment is $\lambda\int\rho\,\mathbf r_\parallel\cdot\mathbf D_\parallel/2=\lambda Z(U-hF_h)/2$. This follows by tracing the stress in the two in-plane directions. Do not add it for pinned charges. In particular a rigid change of the mean gap holding the ripple amplitudes fixed is **not** the affine deformation. The fixed-voltage [stack calculation](gap_stack.md) varies the appropriate electrical potential and treats twist and opening independently.

## Ordinary gravity gives a stringent scale test

For the ordinary rationalized normalization $Z=1$, $\kappa=8\pi G$, $|q|^2=4\pi\alpha$ and $\mu_B=|q|/(2m_e)$. With the unreduced Planck energy $E_P$ the pinned magnitude satisfies

$$
 \frac{|m_{g,z}|}{\mu_B}=
 \frac{4m_ec^2}{\alpha E_P^2}\, U_\parallel
 \le 1.8792\times10^{-48}\,\frac{U}{\mathrm{eV}} .
$$

For allowed advection replace $U_\parallel$ in the equality by $U_\parallel+U_z/2$. The same bound holds. The numerical conversion uses [CODATA 2022](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=45) and the [electron rest energy](https://physics.nist.gov/cgi-bin/cuu/Value?mec2mev). The structural parameters of the old round model cannot be read as SI values for carbon.

Even the low end of the [different magnetic bilayer's peak](https://arxiv.org/pdf/2006.08053#page=2), after its one-hole spin allowance, leaves roughly one Bohr magneton per repeating cell. Formal inversion of the coefficient would require at least $5.32\times10^{47}$ eV of field energy in a cell. That extrapolation is outside the weak-field calculation. It exposes a scale mismatch and supplies no actual estimate of the cell energy. The ordinary shift term in this comparison cannot plausibly explain the observed moment. This bound does not apply to the ordinary orbital current of occupied bands or to a different electromagnetic coupling independently derived from the BHSM action.
