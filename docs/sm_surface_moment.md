# How much support can the magnetic moment explain?

[Study](BHSM_SM_SURFACE.md) · [Calculation](../src/bhsm/systems/sm_surface_moment.py) · [Independent checks](../tests/test_systems_sm_surface_moment.py)

**The measured electron moment constrains the far field. It cannot supply a law for the pressure on the local skin.** In a classical comparison with one sign of charge moving at most at light speed, the exterior electric monopole and magnetic dipole can carry at most 0.487% of a spin projection of one half. A BHSM account of spin in the differential would need to include the local flow, other contributions or a departure from these hypotheses.

## What the Standard Model provides

Work in units $\hbar=c=1$ in a local flat patch. Write $q$ for signed charge and $Z$ for Maxwell stiffness, so $\alpha=q^2/(4\pi Z)$. For spin projection $+1/2$ along $z$, the weak-field magnetic moment is $\mu=qh/(2m)$ with $h=F_1(0)+F_2(0)=1+a_e$. The charge factor is outside the vertex, and $a_e$ is the magnetic anomaly. See [Knecht, lepton magnetic form factors, p. 3](https://s3.cern.ch/inspire-prod-files-b/b782c98e914a5f5f571077d4be76b5d8#page=3) and the [BHSM family and Pauli analysis](knot_families.md). The [CODATA 2022 tables, pp. 45–46](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf#page=45) give central comparison inputs $\alpha=0.0072973525643$ and $h=|g_e|/2=1.00115965218046$. They enter no vacuum solve or choice of radius.

## Exterior inventory

Continue the [saved dipole convention](knot_current.md#the-part-that-reaches-the-surface-as-a-magnetic-dipole) outside a hypothetical radius $R$. Assume only a stationary electric monopole and axial magnetic dipole in an unbounded flat exterior. This is a local comparison. The compensated optical parent does not have this global boundary condition. At distance $r\ge R$ put

$$
 E_r=\frac{q}{4\pi Zr^2},\qquad
 (B_r,B_\theta)=\frac{\mu}{4\pi Zr^3}(2\cos\theta,\sin\theta).
$$

Integrate $Z(E^2+B^2)/2$ and $r\sin\theta\,Z E_r B_\theta$. Using $\int\sin^2\theta\,d\Omega=8\pi/3$ gives

$$
 U_E=\frac{q^2}{8\pi ZR},\quad
 U_{B,\mathrm{out}}=\frac{\mu^2}{12\pi ZR^3},\quad
 J_{z,\mathrm{out}}=\frac{q\mu}{6\pi Z R}=\frac{\alpha h}{3mR}.
$$

This is exactly the exterior difference in the [canonical angular inventory](compact_twist.md#how-the-surface-creates-a-differential-rotation) with $Q=q$ and $a(R)=\mu/(4\pi ZR)$. Reversing both charge and moment preserves the energy and this angular momentum. Reversing spin alone reverses the angular momentum. For fixed $mR$ and $h$, both field energies divided by $m$ and the angular inventory are independent of family mass. Thus the [common family rescaling](knot_families.md) cannot distinguish the three branches through these quantities alone.

Assigning all the spin projection to this exterior requires $mR=2\alpha h/3\simeq0.004871$, well outside the long-distance regime $mR\gg1$. There is also a direct classical contradiction. For a compact current supported inside $R$ with one sign of charge and $|\mathbf j|\le|\rho|$,

$$
 |\mu|\le\frac12\int|\mathbf x\times\mathbf j|\,d^3x\le\frac{R|q|}{2}.
$$

Hence $mR\ge h$ and $|J_{z,\mathrm{out}}|/(1/2)\le 2\alpha/3$. The opposite sign of the compensating population, neutral circulating currents, extra multipoles and quantum field correlations all limit where this argument applies. It supplies no measured electron size.

## A two-sided surface calculation

As a separate control, put the uniform charge on a spherical sheet carrying $K_\phi=3Z b\sin\theta$, where $b=\mu/(4\pi ZR^3)$. The regular interior field is $2b\,\hat z$ and the interior electric field vanishes. Normal magnetic flux is continuous. If the charge itself carries that current causally, $3|\mu|\le |q|R$, strengthening the spin fraction limit to $4\alpha/9$. Define $p_E=ZE_r(R)^2/2$, $p_B=Zb^2$ and $P_2(x)=(3x^2-1)/2$. The surface charge times the mean electric field plus the surface current crossed with the mean magnetic field gives the full traction

$$
 f_r=p_E+p_B(1-P_2(\cos\theta)),\qquad
 f_\theta=6p_B\sin\theta\cos\theta .
$$

Here $p_B/p_E=2(\mu/qR)^2\le 2/9$ under the sheet speed condition. The magnetic term gives outward mean pressure **and** a quadrupole and shear. A uniform isotropic tension cannot hold this precise round static surface unaided. If tension alone cancels the tangential load, then $\partial_\theta\sigma=-Rf_\theta$ gives $\sigma=\sigma_0+2Rp_B P_2$. Its inward curvature force adds $-4p_B P_2$ to the radial traction, leaving a required outward reaction $+5p_B P_2$ from elsewhere. The [electric contact](electric_contact.md) would need to account for the opposite load too.

For the mean radial test hold the external pressure $p_t$ and mean tension fixed. At balance $2\sigma_0/R=p_E+p_B-p_t$. With $\eta=d\log|\mu|/d\log R$ and fixed $q$, the [restoring stiffness](equilibrium_surface.md) for this branch is

$$
 -R\partial_R(p_E+p_B-p_t-2\sigma_0/R)=3p_E+(5-2\eta)p_B+p_t.
$$

The magnetic energy **including the interior** is $U_B=\mu^2/(4\pi ZR^3)$. In a quasistatic variation the required source work is $dU_B+p_B\,dV=2(\eta-1)p_B\,dV$. Conserved hemispheric magnetic flux gives $\eta=1$. Holding the dipole fixed gives $\eta=0$ and requires an exchange of work. Equating $-dU_B/dV$ at fixed moment to the mechanical pressure overstates it threefold. The isolated moment value does not specify this derivative.

## Why the quantum test is different

Within a spin doublet the moment operator is proportional to the Pauli matrices. In a spin-up state $\langle\sigma_i\rangle\langle\sigma_j\rangle=\operatorname{diag}(0,0,1)_{ij}$, whereas $\langle\{\sigma_i,\sigma_j\}/2\rangle=\delta_{ij}$. The latter has zero traceless part. Squaring the mean polarized dipole thus introduces a quadrupole that the symmetrized spin product lacks. Neither operation computes a renormalized electromagnetic stress. Even an isotropic state can have unequal radial and tangential stress.

An independent stress calculation must use the electron and photon energy-momentum tensor matrix elements, including their momentum dependence. [Metz, Pasquini and Rodini](https://arxiv.org/abs/2104.04207) compute the electron's stress form factor at one loop. [Freese and collaborators](https://arxiv.org/abs/2212.12197) discuss angular momentum and the long-range sensitivity of radius definitions. A BHSM comparison additionally needs the response of the combined seed, local spacetime and moving parent under displacement. The classical sheet obstruction and the radial stiffness above are conditional checks on a proposed representation, with no claim that the electron is a rotating sheet.
