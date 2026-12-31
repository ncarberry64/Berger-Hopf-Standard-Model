# The depth pattern required by continuous angular balance

[Overview](BHSM_RENEWAL.md) · [Material](cycle_material.md) · [Angular inverse](support_formation.md) · [Curvature](renewal_stress.md) · [Code](../src/bhsm/systems/renewal_profile.py) · [Tests](../tests/test_systems_renewal_profile.py)

## Solve for the material that the circulating waves would need

Use the even folded coordinate $0\le x\le b=\pi/2$ from the middle, $s=\cos x$, tip distance $\rho=b-x$, time $\tau=t_{\rm proper}/r$ and energy $rH$. Integrals below use $dx$. Keep the fixed intrinsic length $r$, mass parameter, signed doublet, two neutral wave directions and electric twist sector of the [saved projection](return_contact.md). The seed carries no added spin.

Restore the [tied material law](cycle_material.md), a specific hypothesis about how the unresolved return is distributed. The material angle $f$ runs from $\pi/4$ to zero. Define

$$
 F'=\frac{\sin^2(2f)}{\int\sin^2(2f)},\qquad F(0)=0,\qquad
 \Lambda=1-F^2,\quad G(F)=15\Lambda^2/8,\quad P=G(F)F',\quad p=s\Lambda .
$$

Write $\Pi_i=pV_i$ for inertial canonical wave momenta and $U_i$ for positions in the two connections. A prime denotes a depth derivative. The signed rotational reading of the doublet is $-J=\operatorname{Tr}(\Delta S_z)/2$. Define $C=s\sum_i(U_i\times V_i)_z$. Exact local cancellation requires $\Lambda C=JP$. Hence for positive $C$,

$$
 \boxed{\quad F(x)-F(x)^3/3=\frac{2}{3}\frac{\int_0^x C}{\int_0^b C}\quad}
$$

with $J=4\int C/5$. The left side increases from 0 to $2/3$. Thus given such waves there is just one monotone label. Recover $\sin^2(2f)=F'(x)/F'(0)$ provided the derivative is maximal at the middle. Check the separate integrated generator equation in the rotating solve. This is a kinematic inverse. It gives no law for how quickly the differential approaches the result. $C$ need not stay positive for arbitrary incident data.

Unlike changing the readout on fixed material, changing $F$ now changes the wave weight $p$. With $T=1-F$ use $T^2(3-T)=2\int_x^b C/\int C$ to stabilize the tail. In particular $F'=2C/(3\Lambda\int C)$. Normalizations, the two field projections and $\zeta=R/r=\int P/s$ must be recomputed as the material changes.

## Which end behavior is possible?

Assume $\Lambda\sim l\rho^a$ and a nonzero leading transverse wave $U\sim u\rho^k$, with regular time dependence and strain tending to zero. Then $p\sim l\rho^{a+1}$. A common circular orientation gives $JP\sim\rho^{a+1+2k}$ while the tied material law gives $P\sim\rho^{3a-1}$. Thus $a=k+1$. The [wave equation](return_radial.md) has principal radial operator $-p^{-1}(pU')'+4U/s^2$. Its indicial equation is $k(k+a)=4$. The current source scales as $P/(ps)=O(\rho^{2k-1})$, lower order. Consequently

$$
 k=(\sqrt{33}-1)/4=1.18614066,\qquad a=2.18614066 .
$$

Now $\sqrt P/\Lambda\propto\sqrt{F'}\sim\rho^{k/2}$. Its trace vanishes and its squared derivative is integrable since $k>1$. This removes the [old input obstruction](normal_domain.md) under the changed carrier. It does not solve the normal eigenvalue equation. Also $f\sim\rho^{k/2}$, so $f'$ is unbounded. Requiring a smooth material angle with $f=O(\rho)$ would exclude this branch.

## Solve the waves and the mean pressure together

Use the volume-preserving angular metric with principal factors $h=(e^{-q},e^{-q},e^{2q})$ and [the same strain and contact variations](renewal_stress.md). The transverse factors coincide, so the rotation about the third axis remains a symmetry. In the continuum $\dot U_i=h^2 V_i$ componentwise. The radial and angular magnetic density contains $p[(U_i'/h)^2+(2h U_i/s)^2]/\zeta^2$. Keep the two neutral readings and the scalar response. No separate Maxwell energy is added.

The leading anisotropic wave force divided by $p$ is proportional to $(4-k^2)\rho^{2k-2}$. The geometric restoring operator on $q$ is proportional to $-p^{-1}(ps^2q')'+8q$ at leading order. Use the forced power $\beta=2k-2$ for the shear basis. It has finite weighted energy and an unbounded derivative. This test only enforces the angular mean equation. The radial metric, lapse, material force and time-dependent shear remain independent constraints.

1. Start with $C=s^{1+2k}$. Repeat with the positive multiplier $3-2s^2$ as an independent starting guess.
2. Recover $F,P,p$ from the integral. Diagonalize the radial mass and stiffness forms for trial waves $s^k P_n^{(-1/2,(a+2k)/2)}(\cos 2x)$ where $P_n$ is a Jacobi polynomial. Apply the changed principal factors to the canonical kinetic and magnetic matrices.
3. Solve for the rotating signed state, scalar, wave positions, momenta and frequency. Vary the strain at fixed material and canonical data, update it with the curvature stiffness, and recover the next label from the actual wave angular density. Stop only when the projected strain force norm and local generator residual are below $10^{-10}$.

| Quantity | 24 waves, 16 shear modes | 40 waves, 28 shear modes |
|---|---:|---:|
| Quadrature nodes | 192 | 288 |
| $R/r$ | 1.0938379674 | 1.0938379686 |
| Frequency | 2.0610523341 | 2.0610523327 |
| Wave, scalar, occupation and shear energy | 5.0725903978 | 5.0725903964 |
| Source axial gap | 1.8569851604 | 1.8569851624 |
| Integrated residual after curvature | $3.74\,10^{-8}$ | $1.72\,10^{-9}$ |

The refined shear stores 0.01109504. The common position reading is 0.05555174 and the projected canonical momentum reading is 0.11589965. The $s^2$-weighted planar half-contrast is still $-0.14170348$ and rotates at twice the field frequency. The tests also check an independent $s^4$ strain. The energy table excludes preparing the material and moving the parent to the new radius. No difference between projections is available as free energy. Numerical convergence from two guesses does not show dynamical attraction or validate a continuum solution.

[Disturb this pattern and check its pressure response](renewal_launch.md).
