# One boundary problem for two changing gaps

[Gap study](BHSM_GAP_FLOW.md) · [Saved shapes](graphene_registry.md) · [Kernel](../src/bhsm/systems/gap_stack.py) · [Independent shape expansion](../src/bhsm/systems/gap_series.py) · [Tests](../tests/test_systems_gap_stack.py)

## What is controlled

This is a vacuum electrostatic comparison with a **passive test screen** using the [existing interval kernel](surface_casimir.md). No vacuum determinant, fitted graphene permittivity or measured conductivity enters it. At fixed bias $V$ take the bottom and top boundaries at $z=-h_1$ and $H+h_2$, with potentials $-V/2,+V/2$. The middle plane is at $H/2$. Thus the two gaps are $H/2+h_i$. Both signed ripples have zero mean. Fix their amplitudes as the two mean gaps open equally. This choice makes it possible to test the geometry alone. Real sheets deform and screen.

Use the two sets of coefficients from [the prior record](../artifacts/systems/materials.json). Keep each mean separation as $H/2$. With $s$ the fractional registry coordinate, $h_1=\sum_j c_j S_j(s)$ and $h_2=\sum_j c_j S_j(s-\delta)$. Here $S_j$ are the three-cosine sums at reciprocal squared lengths $j$ defined [previously](graphene_registry.md#what-three-measured-heights-leave-unknown). Take $j=1,3$ or $1,4$, $k_j=\sqrt j\,4\pi/(\sqrt3\ell)$ and $\ell=a/[2\sin(\theta/2)]$. The positive angle $\theta$ changes all wavenumbers together. Physical in-plane gradients are set by these wavenumbers. The class means used as point values are examples of possible geometry.

Define a middle-sheet quadratic cost per projected area $Zg\langle(\Phi_m-\langle\Phi_m\rangle)^2\rangle/2$ with $g\ge0$ in inverse length. This is an imposed linear boundary condition with zero total induced middle charge. The mean potential floats. The limiting cases are no screen and an equipotential plane. There is no charge-transport law across the dielectric.

## Solve each mode

For the first-order change set $\Phi=V(z/H-1/2)+(V/H)R+\cdots$. The fixed-potential condition gives the first-order endpoint values $(h_1,-h_2)$. On each half, $R''=k^2 R$. Matching potential and the derivative jump $R'_+-R'_- =gR_m$ at nonzero $k$ gives

$$
 a_k=k\coth(kH/2),\quad b_k=k\,\mathrm{csch}(kH/2),\quad
 R_m=\frac{b_k(h_1-h_2)}{2a_k+g},\quad
 w_k=\frac{b_k^2}{2a_k+g}.
$$

The normal derivative matrix on the two outer faces is $a_k I-w_k\mathbf1\mathbf1^T$. It follows by eliminating the middle value from the sum of the two half-interval quadratic forms. In particular the first-order top charge wave per projected area is $-(ZV/H)[(a_k-w_k)h_2+w_k h_1]$.

To obtain total charge, the second-order endpoint potentials in units $V/H$ are $h_1 R'(0)$ and $-h_2 R'(H)$. Their mean difference is the boundary quadratic form. Gauss's law gives the same total charge on a flat cut inside the upper gap. Orthogonality gives $\langle S_j^2\rangle=3/2$ and $\langle S_j(s)S_j(s-\delta)\rangle=S_j(\delta)/2$. Thus capacitance **per projected area** through second order is

$$
 C=\frac ZH+\frac Z{H^2}\sum_j c_j^2
      [3a_{k_j}+w_{k_j}(S_j(\delta)-3)]+O(h^3).
$$

Here the remainder refers to scaling both ripples by one small parameter. At $g=0$, $w=k/\sinh(kH)$. As $g\to\infty$, $w\to0$ and the averaged slide response disappears. Even then each interface has a local field. This perfect-screen conclusion requires independent rigid patterns and averaging over full periods.

## Current, pressure and torque

The fixed-voltage mechanical potential including the source is $-CV^2/2$ per area. The conjugate electrode charge, charging current per area, opening pressure and internal slide traction are

$$
 Q=CV,\quad i=\dot Q=C\dot V+V\dot C,\quad
 P=V^2 C_H/2,\quad T_u=V^2 C_u/2 .
$$

Here $u$ is actual slide distance. A positive $P$ pushes the sheets apart. For a flat capacitor $P=-ZV^2/(2H^2)$. A closed reversible cycle gives zero net charge supplied to this electrode. Transport through the two gaps would require separate contact and transmission conditions. For a surface wave of charge $\sigma_{\mathbf k}$, if no lead injects locally at this wavenumber, continuity fixes the longitudinal current $\mathbf K_{\mathbf k}^{L}=i\mathbf k\dot\sigma_{\mathbf k}/k^2$ in projected coordinates. The transverse current remains free. Translate the control volume with the material when interpreting an actual cut.

Introduce $D_k=\partial/\partial\ln k$ for a common rescaling of all wavenumbers at fixed shape, registry, $g$ and $V$. On a fixed reference cell the electrostatic Dirichlet energy plus the screen cost is stationary in $\Phi$ and equals $CV^2/2$. Only the lateral gradient term depends explicitly on this rescaling. Thus, even before expanding in height,

$$
 D_k(CV^2/2)=Z\left\langle\int |\nabla_\parallel\Phi|^2\,dz\right\rangle=2U_\parallel.
$$

The **factor of two** matters. The screen cost has no explicit lateral length in this particular model. A nonlocal or state-dependent screen changes the identity. Put $\mathcal T=(V^2/2)\partial_\theta C$ with $\theta$ in radians. Since $d\ln k/d\theta=\cot(\theta/2)/2$, the [pinned shift contribution](gap_metric.md) per projected area is

$$
 \boxed{m_{g,z}=2\lambda Z U_\parallel
       =2\lambda Z\tan(\theta/2)\mathcal T .}
$$

The boxed relation uses natural units. The code converts the electric energy to eV before applying the ordinary-gravity comparison. It does not multiply an SI torque by a structural coefficient. $\mathcal T$ excludes adhesion, strain, domain switching and any explicit angle dependence of the electronic state. It is a partial derivative at fixed phase offset, which can require an accompanying translation in a finite device.

For reproduction the needed derivatives are

$$
 a_H=-b^2/2,\quad w_H=w(w-a),\quad
 D_k a=a+Ha_H,\quad D_k w=w[1+H(w-a)+g/(2a+g)] .
$$

The affine identity in [the work calculation](gap_metric.md#the-work-identity-and-its-boundary-conditions) cannot be applied to this opening derivative without varying the ripple heights too. For example at $g=0$ the quadratic piece $C_2$ obeys $D_k C_2=3C_2+H(C_2)_H$. Omitting the height adjustment would give the wrong sign in some cases.

## Which responses rise together?

For a nontrivial slide $S_j(\delta)-3\le0$. Each cross weight is positive, decreases with $H$ and also decreases with $k$ since

$$
 1/w=\sinh(kH)/k+g[\cosh(kH)-1]/(2k^2).
$$

Its power series has only nonnegative coefficients and is increasing for $k>0$. Consequently, to this order sliding from alignment reduces $C$, reduces the magnitude of the attraction and **increases** the lateral electric energy. The signed moment depends on $\lambda$. This separation of force and magnetic response would be missed by assigning all three the same local overlap.

The calculation compares two offsets from aligned outer sheets, $A=(1/3,1/3)$ and $S=(1/2,0)$. Below each entry is the change at $S$ divided by the change at $A$, with **no calibration at either slide**, for the transmitting comparison at 1°.

| Saved harmonics | Previous local product | Electrode charge | Pressure | Pinned metric moment |
|---|---:|---:|---:|---:|
| 1 and 3 | 1.134 | 1.123 | 1.130 | 1.580 |
| 1 and 4 | 0.795 | 0.800 | 0.797 | 0.621 |

These are comparisons of model derivatives. No ratio is defined if the denominator is zero. The magnetic column concerns a very small isolated contribution. It cannot be compared directly with the total moment in a graphene magnetometer.

## Independent checks and limits

For degree $n>0$ in the height expansion, let $R_0=z$ and $d_i=(-h_1,h_2)_i$. On the respective flat faces,

$$
 R_n(z_i)=-\sum_{m=1}^n\frac{d_i^m}{m!}\partial_z^m R_{n-m}(z_i).
$$

The [independent solver](../src/bhsm/systems/gap_series.py) propagates these traces through each horizontal Fourier mode with the zero mode floating. Fourier support is at most $2n$ in each primitive direction, so 24 samples on each axis suffice through order five. Tests repeat with 36. For $g=0$, 1°, including terms three through five changes the bond-slide capacitance difference by −0.932% and −0.269% for the two shapes. These are finite corrections, not a bound on the remaining series. Independent integration of the actual lateral field checks $U_\parallel$ at zero, finite and ideal screening. Finite differences check pressure, slide traction and torque. The [record](../artifacts/systems/gap_flow.json) distinguishes the 0.1 V test bias, prescribed heights and assumed screening from measured quantities.
