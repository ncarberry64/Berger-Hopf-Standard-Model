# Can the electric pressure hold the shape as well as the radius?

[Study](BHSM_SM_SURFACE.md) · [Earlier surface criterion](equilibrium_surface.md) · [Calculation](../src/bhsm/systems/sm_surface_shape.py) · [Checks](../tests/test_systems_sm_surface_shape.py)

**An outward electric force can restore the radius and still favor elongation.** In a locally flat comparison where charge can redistribute freely, positive excess pressure on the outside makes a quadrupole disturbance grow energetically favorable. At zero excess pressure a volume-preserving elongation lowers energy at third order. On a hypersphere the opposite charge changes the answer. Holding that charge at the antipode opens a narrow range for the quadrupole but destabilizes displacement of the center.

This tests one possible boundary response. The electric monopole fixes total flux. It leaves charge mobility on the proposed envelope undetermined. Take the regular [thin interface](../theory/bhsm_covariant_bubble_interface_mechanics.md) with constant positive tension $\sigma$, fixed total charge $Q$, vanishing interior electric field and quasistatic redistribution to an equipotential. Use a canonically normalized Maxwell field, in units with permittivity one. Ignore magnetic, radiative, gravitational and delayed stresses here. A physical electron has no established conducting surface. Its long-distance charge gives no justification for extending the Maxwell field down to such a surface. No radius, pressure or tension is inferred from data.

## Charge at a displaced boundary

Let $x=r/L$, $h=\sin x$, $c=\cos x$, $s=Lh$ for a geodesic sphere of radius $r$ in a spatial three-sphere of curvature radius $L$. Take $0<x<\pi/2$ and treat $x=0$ in the calculation as the flat limit at fixed $s$. In the compact comparison place a fixed charge $-Q$ at the far pole. Its singular self energy is independent of the interface displacement. The exterior has no other sources. Write $p_b$ for the **net** constant inward pressure from all non-electric volume loads and set $b=p_b s/\sigma$ at the reference radius. The radial balance and dimensionless restoring stiffness are

$$
 E=Q/(4\pi s^2),\qquad p_E=E^2/2,\qquad
 w=\frac{p_E s}{\sigma}=2c+b,\qquad K_0=4cw-2 .
$$

Indeed $d p_E/dr=-4c p_E/s$. Measure normal stiffness as minus the derivative of outward force per area times $s^2/\sigma$, holding $Q,p_b,L,\sigma$ fixed. Both charge signs give the same result. At $c>0$ radial stability alone requires $b>1/(2c)-2c$.

Let $uY_{\ell m}$ be a normal displacement with $\ell\ge1$. Since the mean displacement vanishes, no change in the monopole is needed to preserve charge at first order. Expanding the constant potential condition at the perturbed boundary gives a potential perturbation $EuY_{\ell m}f(y)$ at angular radius $y$, where

$$
 (\sin^2 y\, f')'=\ell(\ell+1)f,\quad f(x)=1,\quad f\text{ regular at }\pi.
$$

The direct radial change of the background field is $-2c EuY_{\ell m}/s$. Adding the potential response gives $\delta E_n=EuY_{\ell m}g_\ell/s$ with $g_\ell=-h f'(x)-2c$. The pressure change is $2p_EuY_{\ell m}g_\ell/s$. Subtract this from the [curvature restoring term](equilibrium_surface.md#a-spatial-test-on-the-hypersphere) to obtain

$$
 K_\ell=(\ell-1)(\ell+2)-2w g_\ell .
$$

A positive value supplies static resistance. No time evolution or damping is specified. If a further independent response is present, it must add stiffness greater than $-K_\ell$ in each failing direction without duplicating the applied loads.

## Flat limit and the marginal case

The decaying exterior harmonic in flat space is proportional to the inverse distance to power $\ell+1$. Hence $g_\ell=\ell-1$ and $K_\ell=(\ell-1)(\ell-2-2b)$. Translation is free. At $\ell=2$ the zero occurs at $w=2$, equivalently $Q^2=64\pi^2\sigma s^3$, the [classical conducting drop limit](https://ocw.mit.edu/courses/res-6-001-continuum-electromechanics-spring-2009/c9d76a3c97a61cc79c2d53b41a8df101_chap08_sec_811.pdf#page=46). Thus $K_0=6+4b$ can be positive even when $K_2=-2b$ is negative.

At $b=0$ test a spheroid of semiaxes $s(a,a,d)$ with $a=e^{-u/2}$, $d=e^u$. This path preserves volume exactly. Write $z=1-a^2/d^2$. The area and exterior field energy divided by their respective spherical values are

$$
 A_*=\tfrac12(a^2+ad\,\arcsin\sqrt z/\sqrt z),\qquad
 U_*=d^{-1}\operatorname{atanh}\sqrt z/\sqrt z .
$$

The first follows by integrating the area element. For the second, in units of $s$, define the exterior coordinate $\lambda$ by $\sum_j X_j^2/(a_j^2+\lambda)=1$ where $a_j=(a,a,d)_j$. Implicit differentiation gives $\Delta\lambda/|\nabla\lambda|^2=\tfrac12\sum_j(a_j^2+\lambda)^{-1}$. A harmonic potential constant on confocal spheroids is therefore proportional to $\int_\lambda^\infty dt/[(a^2+t)\sqrt{d^2+t}]$. Its leading far-field term is $2/|X|$, so half the integral at zero is the fixed-charge energy ratio. The series in $z$ also give the oblate continuation near $u=0$.

At $w=2$ the spherical field energy $Q^2/(8\pi s)$ is twice $4\pi\sigma s^2$. Combining both powers with exact rational coefficients gives

$$
 \frac{\Delta W}{4\pi\sigma s^2}=A_*+2U_*-3
 =-\frac4{35}u^3+\frac3{35}u^4+O(u^5).
$$

Small positive elongations thus have lower energy. Any term depending only on volume is constant along this path. The test uses an independent quadrature of the two energies as well as the expansion.

## Compact exterior and the compensation

Put $z=\cot y$ and $A=\pi-y$. The harmonic equation becomes $(1+z^2)f_{zz}=\ell(\ell+1)f$. For degrees one and two the regular solutions before normalization are $(1+z^2)A+z$ and $z(1+z^2)A+z^2+2/3$. Thus at the cut, writing $a=\pi-x$,

$$
 g_1=\frac{2h^3}{a+ch},\qquad
 g_2=\frac{3a+ch(5-2c^2)}{3ca+h(2+c^2)}.
$$

For all higher degrees, let $t=\ell(\ell+1)$. Multiplication by $f$ and integration by parts show that $-hf'(x)$ equals the minimum over functions $F(x)=1$ of
$$
 \frac1h\int_x^\pi(\sin^2 y\,|F'|^2+t|F|^2)\,dy.
$$
This is increasing and concave in $t$ as an infimum of increasing affine functions. Subtracting $2c$ preserves those properties. Since the result is positive at $t=2$, its ratio to $t-2$ decreases for $t>2$. The quadrupole therefore controls every degree $\ell\ge2$. The strict test is

$$
 \boxed{b<b_2=\frac2{g_2}-2c=\frac{4h^5}{3a+ch(5-2c^2)}} .
$$

At $x=0.1$ radians, $b_2=4.21\times10^{-6}$. As $x\to0$ it is asymptotic to $4x^5/(3\pi)$. At $x=1.2$ radians, the upper bound 0.379 is already below the radial lower bound 0.655. These angles are comparison inputs. No physical scale has been selected.

At every positive angle and nonzero charge, $K_1=-2w g_1<0$. The displacement changes the separation from the fixed opposite charge. Moving both together by an isometry preserves the energy. A distributed, responsive compensation needs its own perturbation equation. Neither the compact point comparison nor an isolated conductor describes the [saved two-column motion](BHSM_EQUILIBRIUM.md).

The numerical check integrates $v=\sin t\,\partial_t\log f$ from $t=\pi-y=0$ using $\sin t\,v'=\ell(\ell+1)-v^2-v\cos t$ and $v=\ell+\ell t^2/(4\ell+6)+O(t^4)$. At the six tested positive angles the two closed gains agreed with that integration to within $10^{-9}$. The needed BHSM input is the angular change of electric traction when the seed, local spacetime and parent compensation all respond to the same deformation.
