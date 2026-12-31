# When does redirected flow preserve a spherical atomic envelope?

[Shared pressure study](BHSM_FORWARD_PRESSURE.md) · [Charge of a composite](systems_matter.md) · [Calculation](../src/bhsm/systems/forward_atom.py) · [Checks](../tests/test_systems_forward_atom.py)

**A spherical enclosure can resist elongation because paths meeting a bulge later encounter related parts of the same bulge.** In the flat limit, one quarter of the slow response to a uniform expansion survives in the elongation mode. If every passage completely redistributes directions, that part is lost. The two cases can have identical undisturbed pressure.

For a neutral composite, the [saved matter record](../artifacts/systems/baseline.json) cancels the electric monopole. Currents, internal binding stresses, polarization and directional loads remain possible. Here we ask what the existing optical paths would do **if** a neutral envelope obeyed the [regular area law](equilibrium_surface.md#a-spatial-test-on-the-hypersphere) and reflected them. The calculation assumes no other load for the reference state. It does not identify a reflecting wall in an atom, infer its size or transfer the electron's toroidal occupation to the nucleus. There are no fitted pressure, tension or atomic parameters.

## Which paths return?

Use a static spatial three-sphere of radius $L$, a concentric cap of geodesic radius $r=Lx$, $0<x\le\pi/2$, and areal radius $s=L\sin x$. The case $x=0$ below means a flat patch at fixed $s$. Use unit speed. The two sides have independent initially isotropic populations of [null paths](circulation_streams.md) with energy densities $3p_i$ and $3p_o$. They reflect specularly without absorption at a skin of positive tension $\sigma$. Denote $w_i=p_i s/\sigma$ and $b=p_o s/\sigma$. Radial balance requires

$$
 w_i-b=2\cos x .
$$

The common part of the pressure cancels in this static difference. Equal pressures alone cannot support a non-equatorial cap under this law. The two populations can both respond to motion. A component passing unchanged through both sides has no such impact here.

Write $c=\cos x$, $h=\sin x$. Start a ray at $(c,h\mathbf n)$ with inward unit direction $(\mu h,-\mu c\mathbf n+\sqrt{1-\mu^2}\,\mathbf t)$, where $\mathbf n,\mathbf t$ are perpendicular unit vectors and $0<\mu\le1$ is the normal incidence cosine. A great circle advances from $X$ along $V$ as $X\cos(t/L)+V\sin(t/L)$. The next crossing has first coordinate $c$. Substitution gives the interior flight time $d_i$ and exterior time $d_o$, both in units of $s$, and the angle between successive radial directions,

$$
 d_i=\frac{2}{h}\operatorname{atan2}(\mu h,c),\qquad
 d_o=\frac{2\pi}{h}-d_i,\qquad
 \cos\theta=1-\frac{2\mu^2}{c^2+\mu^2 h^2}.
$$

Reflection preserves the plane and incidence. At the $j$th return the angular dot product is $\cos(j\theta)$ on either side. In the flat limit $d_i=2\mu$, $d_o=\infty$ and $\theta=2\arcsin\mu$. The flat exterior has undisturbed incident paths from infinity. A path entering the flat exterior never returns.

## From one moving collision to a delayed restoring force

For one side use positive wall velocity $v$ when that region expands. In the instantaneous rest frame the normal momentum reverses. The [moving reflection law](boundary_faces.md#one-collision) gives the reflected energy ratio $(1-2\mu v+v^2)/(1-v^2)$. For energy integrated over momentum with the [optical intensity measure](selection_rays.md#an-imposed-change-the-rays-can-feel), the unchanged phase occupation gives the fourth power of that ratio. To first order, reflection adds $-8\mu v$ to the relative intensity. Changes in ray direction or flight time act on a constant isotropic base, so they introduce no other first-order intensity source.

Write $g$ for the relative incoming perturbation. The normal momentum lost per impact times the relative crossing rate gives the pressure from that side,

$$
 P=3p\int_v^1\frac{(\mu-v)^2}{1-v^2}(1+\langle g\rangle_{\rm az})\,d\mu,\qquad
 \delta P=-3p v+3p\int_0^1\mu^2\langle g\rangle_{\rm az}\,d\mu .
$$

Averaging a spherical harmonic of degree $\ell$ over directions at angular distance $j\theta$ multiplies its value by $P_\ell(\cos j\theta)$, with $P_\ell$ a Legendre polynomial. This follows by rotating the polar axis to the observation point and keeping just the azimuthal mean. Let $z$ be the Laplace rate in units of $1/s$ with $\operatorname{Re}z>0$. For zero prior disturbance, define $Z_\ell=-\delta P_\ell/(p v_\ell)$. Summing the changes from all earlier impacts gives

$$
 Z_\ell=3+24\int_0^1\mu^3\sum_{j\ge1}e^{-z j d}P_\ell(\cos j\theta)\,d\mu .
$$

Use $d_i$ or $d_o$ for the appropriate side. The exterior velocity is minus the interior velocity and the exterior force acts inward. The two responses therefore **add** in the force opposing motion.

To sum the history, factor the generating function $(1-2t\cos\theta+t^2)^{-1/2}$ into $(1-te^{i\theta})^{-1/2}(1-te^{-i\theta})^{-1/2}$. The resulting expansion is $P_\ell(\cos\theta)=\sum_m B_m e^{im\theta}$ with

$$
 m=2k-\ell,\qquad B_m=4^{-\ell}{2k\choose k}{2\ell-2k\choose\ell-k},\qquad 0\le k\le\ell .
$$

The coefficients are nonnegative and sum to one. Thus

$$
 Z_\ell=12\int_0^1\mu^3\sum_m B_m\coth[(zd-im\theta)/2]\,d\mu .
$$

For a flat exterior use $Z_\ell=3$. All these responses have positive real part for positive real part of $z$.

## What stays after a slow displacement?

Take $z$ to zero through positive real values. Each nonconstant angular phase contributes to $zZ_\ell$ only where $m\theta$ is a multiple of $2\pi$. For $x<\pi/2$ and $m\ne0$ those incidences have zero measure. Taking the limit inside the integral is justified by $z|\coth[(zd-im\theta)/2]|\le z+2/d$ and the $\mu^3$ weight. Define

$$
 C=24\int_0^1\frac{\mu^3}{d}\,d\mu,\qquad
 \lim_{z\downarrow0}z Z_\ell=C B_0=C P_\ell(0)^2 .
$$

This is the response to a slowly applied shape change with the initial ray population transported along its paths. Preparing a new isotropic population at the final shape can give a different answer. For example, in a flat interior $C_i=4$. Both paths and [complete redistribution](sm_surface_response.md) give the same change in mean pressure under slow expansion. A volume-preserving quadrupole has zero first-order pressure response under uniform redistribution. Preserving the returning directions gives $C_i B_0=1$.

In a curved cap the radial response to retained directions can also increase. For boundary area $A$ and volume $V$ on one side, the part of the uniform sky reaching the face has phase volume $V_{\rm hit}=(A s/2)\int_0^1\mu d\,d\mu\le V$ from incident flux integrated over flight age. All interior paths contribute. Some exterior great circles never meet a small cap. Since $s(d_i+d_o)=2\pi L$, the two accessible volumes together are $2\pi^2L^3\sin^2 x$, a fraction $\sin^2 x$ of the whole sky. Cauchy's inequality on $\int_0^1\mu^2\,d\mu$ gives $C\ge 4As/(3V_{\rm hit})\ge4As/(3V)$, the last term being the redistributed value. Equality throughout requires full access and $d$ proportional to $\mu$.

### Why the equator is different

At $x=\pi/2$ every non-grazing path reaches the antipode after half a great circle, $d=\pi$. All directions now share the same flight time. The even harmonics have $Z_\ell=3\coth(\pi z/2)$ and the odd ones have $Z_\ell=3\tanh(\pi z/2)$. Hence each side contributes $6/\pi$ per unit pressure to every slow even response and zero to odd ones. For the quadrupole this is four times the limit obtained by taking the slow response first and then approaching the equator. The factor of $\pi$ records a flight length on this geometry. No atomic constant is inferred from it.

## Stability of the coupled comparison

Set $q_\ell=u_\ell/s$ for outward displacement $u_\ell$ and let $f_\ell$ be a distinct applied outward force per area. The [surface inertia](identity_pressure.md#derive-the-moving-normal-force) and spherical area variation give

$$
 \left[z^2+(\ell-1)(\ell+2)+
 z(w_i Z_{\ell,i}+b Z_{\ell,o})\right]q_\ell=\frac{s f_\ell}{\sigma}.
$$

The slow stiffness $K_\ell$ is the constant term in brackets in the limit just derived. For $x<\pi/2$, let $H=w_i C_i+b C_o$. Then

$$
 (K_0,K_1,K_2,K_3,K_4)
 =(-2+H,\ 0,\ 4+H/4,\ 10,\ 18+9H/64).
$$

Size requires $H>2$ for positive stiffness. The first harmonic moves the center, with no preferred location in a homogeneous parent. Higher shape modes resist deformation. At the equator replace the factors multiplying $H$ by one for even and zero for odd degrees. The radial condition there is $b>\pi/6$. This is a threshold on a dimensionless pressure for a hemisphere.

**An exponential test also includes the delays.** Subtract $C B_0/z$ from each $Z_\ell$ for an ordinary cap, or subtract its full zero-frequency pole at the equator. The remainder still has nonnegative real part for $\operatorname{Re}z>0$. For terms with no pole this follows directly from the hyperbolic cotangent. For a pole term put $a+it=zd/2$, $a>0$. Then

$$
 \operatorname{Re}\coth(a+it)=\frac{\sinh 2a}{\cosh 2a-\cos 2t}
 \ \ge\ \frac{a}{a^2+t^2}.
$$

Use $a\ge\tanh a$, $\sinh 2a\ge 2a$ and $1-\cos 2t\le 2t^2$. After division by $z$ the unforced characteristic expression becomes $z+K_\ell/z$ plus the two nonnegative weighted remainders. For $K_\ell\ge0$ it has strictly positive real part in that half-plane. For $K_\ell<0$ the original expression changes sign on the positive real axis and has a growing root. This rules out growing exponential modes on the passing branch. It does not prove decay of all perturbations, formation of the cap, or nonlinear stability. Free changes to the initial populations can force additional modes.

| Cap angle | Exterior $b$ | $K_0$ | $K_1$ | $K_2$ | $K_3$ | $K_4$ |
|---|---:|---:|---:|---:|---:|---:|
| Flat limit | 0 | 6 | 0 | 6 | 10 | 19.125 |
| Flat limit | 1 | 10 | 0 | 7 | 10 | 19.6875 |
| $\pi/3$ | 1 | 4.89750 | 0 | 5.72438 | 10 | 18.96996 |
| 1.45 | 1 | 2.34578 | 0 | 5.08645 | 10 | 18.61113 |
| $\pi/2$ | 1 | 1.81972 | 0 | 7.81972 | 10 | 21.81972 |

## How round would a neutral envelope look?

In the flat limit $K_2=6+b$. At fixed absolute directional forcing and fixed $s,\sigma$, increasing both pressures at balance reduces the relative quadrupole $s f_2/(\sigma K_2)$. The conclusion changes if the directional forcing grows with the pressure.

As a control perturb the incident exterior intensity by a relative $\epsilon P_2(\hat k\cdot\hat z)$ with $|\epsilon|\ll1$, direction $\hat k$ and axis $\hat z$. In the flat exterior this input can be distinguished from the departing rays. The incoming pressure perturbation is $(2/5)\epsilon p_o P_2(\mathbf n\cdot\hat z)$ since $3\int_0^1\mu^2P_2(\mu)\,d\mu=2/5$. Its force is inward. Under a slow application,

$$
 \frac{u_2}{s}=-\frac{2\epsilon b}{5(6+b)} .
$$

Even arbitrarily high common pressure leaves the limiting response $-0.4\epsilon$ to a fixed fractional anisotropy. A sphere requires the directional stresses to cancel or be small at the available resolution. Neutrality or an immense scalar pressure alone cannot establish that cancellation.

The [checks](../tests/test_systems_forward_atom.py) trace chords directly, differentiate the collision law, compare 600 explicit returns against the summation, and test the pressure signs and the angular forcing. At $z=0.5+i$, 128 and 256 angular nodes differed by $1.66\times10^{-8}$ for the interior at angle 1.45. The reported 256 and 512 node comparison differs by less than $7\times10^{-13}$ across the listed controls and both sides. These are numerical consistency checks. A physical assignment still needs the nuclear and electronic state, the directional pressure carried by that state, and the actual rules for passage, return and exchange at its edge.
