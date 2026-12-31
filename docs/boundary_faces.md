# What two reflecting faces can redirect

[Study](BHSM_MOVING_BOUNDARY.md) · [Earlier direction test](transfer_band.md) · [Calculation](../src/bhsm/systems/boundary_faces.py) · [Checks](../tests/test_systems_boundary_faces.py)

The [previous transfer](transfer_band.md) reversed both angular components for selected passing paths. A pair of perpendicular faces can do this when a path meets both. A finite opening also admits paths that meet just one face. Those paths affect the momentum and cannot be discarded.

## One collision

Take a null ray in the saved optical chart
$$
 -d\tau^2+\frac{dy^2}{4y(1-y)}+y\,d\phi^2+(1-y)\,d\psi^2 .
$$
The two control faces are meridian planes of fixed $\phi$ and $\psi$ modulo $\pi$. For a moving first plane take $\phi=\Phi(\tau)$, $\Omega=\dot\Phi$ and covector $N=d\phi-\Omega d\tau$. A timelike face requires $y\Omega^2<1$. The comparison assumes specular reflection, with no absorption in the instantaneous rest frame. Reversing the normal momentum gives
$$
 P'=P-2\frac{P\cdot N}{N\cdot N}N,\qquad
 \frac{\Delta p_\phi}{E}=-\frac{2(u-y\Omega)}{1-y\Omega^2},\qquad
 \Delta E=\Omega\Delta p_\phi ,
$$
where $E=-P_\tau$ and $u=p_\phi/E$. The other angular momentum and the radial momentum are unchanged at this hit. For fixed $\Omega$ the helical energy $E-\Omega p_\phi$ is invariant. Positive incident relative motion $u-y\Omega>0$ with $\Omega>0$ reduces the ray energy. The opposite incidence raises it. The support must receive opposite work and angular momentum. Exchange $y,\phi,u$ with $1-y,\psi,v$ for the second plane.

The exact target $\Delta p_\phi=-2Eu$ requires $\Omega(1-u\Omega)=0$. The nonzero root violates the timelike condition because $|u|\le\sqrt y$. In particular matching the angular rate at the old crossing $y=|u|$ by choosing $\Omega=\operatorname{sign}u$ gives grazing incidence and zero impulse. For one hit on each face the second cannot correct the first angular momentum. This restricts the earlier equal-energy transfer to stationary angular planes in this family. Moving an aperture radially along a plane can change access. Its edges and the work required to move them are outside the ideal face law.

## Finite angular acceptance

With stationary planes, a reflection reverses one angular momentum and leaves the entire radial trajectory unchanged. On one outward leg write
$$
 y=y_-+(y_+-y_-)\sin^2 t,\quad 0\le t\le\pi/2,\qquad
 y_\pm=\tfrac12(1+u^2-v^2\pm\sqrt{(1-(u+v)^2)(1-(u-v)^2)}) .
$$
The two angular rates have magnitudes $|u|/y,|v|/(1-y)$. Each full outward sweep is $\pi/2$ for nondegenerate paths. A path can hit each plane at most once. For common spatial access $a<y<b$ take differences across the clipped portion of the leg. Independent uniform initial azimuths give probabilities
$$
 p=\frac1\pi\Delta\arctan\left(\sqrt{y_+/y_-}\tan t\right),\qquad
 q=\frac1\pi\Delta\arctan\left(\sqrt{(1-y_+)/(1-y_-)}\tan t\right).
$$
The first flip leaves the second sweep untouched. Thus $P_{\rm both}=pq$ and $P_{\rm single}=p+q-2pq\ge2pq$ since $p,q\le1/2$. At full width each of neither, first only, second only and both has probability $1/4$. For $u=0.3$, $v=0.2$, using the old angular endpoints as spatial bounds $a=0.176369817873$, $b=0.712731941473$ gives $P_{\rm both}=0.01553$ and $P_{\rm single}=0.23666$. Reinterpreting a label interval as a spatial aperture is solely a control.

## Why opening both faces together leaves a torque

Use the saved [stationary sky](circulation_streams.md). Let $A(y)\ge0$ denote the common exposure, equal to the aperture indicator in the fixed case. The contributions of **all** outward encounters are
$$
 \Delta J_\phi=\int_0^1 A(y)f(y)\,dy,\qquad
 \Delta J_\psi=-\int_0^1 A(y)f(1-y)\,dy,\qquad
 f(y)=\sqrt y\int_0^1 t^3 o(yt^2)\,dt ,
$$
where $o$ is the earlier odd intensity polynomial. To see the normalization, multiply the first angular kick $-2u$ by the sweep rate $|u|/(\pi y)$ and integrate over one outward leg. The stationary orbital phase measure is $d\tau/\pi$. Change to the local sky at each $y$. The outward half gives a factor $1/2$ because the initial intensity is even in radial velocity. Thus the first density is the negative sky average of $v_1|v_1|I$, with $u=\sqrt y\,v_1$. Integrating the second angular velocity at each $v_1$ eliminates the shear and all but the first odd contribution. An earlier flip of the other component cannot change the present sweep rate or kick. The same argument applies to a time-averaged common exposure with a stationary incoming sky and no previous change of those encounter rates.

For the reconstructed population, put $y=\sin^2 s$ and $g(s)=f(y)+f(1-y)$. On 4,097 uniform nodes in $[0,\pi/2]$ the minimum is about 2.4784. With coefficient sums of the Chebyshev expansions on $[0,1]$,
$$
 |g'(s)|\le2\left(\|o\|_1/4+\|o'\|_1/6\right)<893 .
$$
The maximum distance to a node is $\pi/16384$. Subtracting the corresponding change leaves $g>2.30$ under the numerical reconstruction. Hence any common exposure of positive width has $\Delta J_\phi-\Delta J_\psi>2.30\int A$. Full exposure gives $(5,-5)$, exactly canceling the original integrated ray momenta to numerical precision. The clipped example gives $(0.55607,-1.75622)$. A support must carry the corresponding angular recoil.

This bound assumes two angularly fixed planes and the stated incoming population. It leaves independent openings, changed illumination, multiple encounters and normal boundary motion to their own dynamical tests. The calculation gives no physical identification of either face with an electron.
