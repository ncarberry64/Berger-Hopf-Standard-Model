# Does a rounded intensity contour hold a contact in place?

[Study](BHSM_SPIKES.md) · [Route law](spike_flow.md) · [Circulation](spike_period.md) · [Calculation](../src/bhsm/systems/spike_skin.py) · [Tests](../tests/test_systems_spikes.py)

**A tip can organize a nearly circular local pattern while exerting a force mainly in one direction.** The distinction matters when interpreting the spacetime differential. A level of flow intensity, a material contact and a closed interface in mechanical balance require separate checks.

## Local force before averaging

Keep the quadratic comparison and take $T=|\mathbf j|^2 I/2-\mathbf j\otimes\mathbf j$ in the [virtual work convention](spike_flow.md). Let $z_0$ be one tip, $\xi=z-z_0=r e^{i\theta}$, $w=j_x-i j_y$. At an uncanceled end $w^2=D e^{2i\alpha}/\xi+O(1)$ with $D>0$. Consequently $|j|^2=D/r+O(1)$, while the traction against a radial normal $n=e^{i\theta}$, in complex vector notation, is
$$
 Tn=-\tfrac12\overline{w^2}\,\bar n
    =-\frac{D}{2r}e^{-2i\alpha}+O(1).
$$
Its leading direction is **fixed in the plane**. In the local radial and tangential frame the components are $-D\cos(2\alpha+\theta)/(2r)$ and $D\sin(2\alpha+\theta)/(2r)$. The normal load changes sign. The shear is of the same order. This conclusion also holds at leading order along the actual intensity arc because its relative radius and normal corrections are $O(r)$.

The square $w^2$ is meromorphic across the cut. On a circle terminating on its two faces, the complex integral of the traction picks out exactly $-\pi\overline{\operatorname{Res}_{z_0} w^2}$. The angular mean of $n\cdot Tn$ is exactly zero since a second-order pole would be needed to supply that mean. At the upper inner and outer ends of the quarter-opening example the integrated loads in the $y$ direction are respectively **−0.337890 and +0.333562**. Reflection accounts for the other two in the energy derivatives. Numerical integration of the actual tensor at three radii independently checks the signs and magnitudes. These are dimensionless comparison loads.

## What a closed differential would require

In the [resolved material equations](BHSM_AETHER_MATERIAL_SKIN_VARIATION_V15_15.md), smooth total stress has zero jump and the interface follows its material level set. Electric pullback and opposite normal flux match across the two regular sides. Allowable passages around a spike do not impose a vacuum separation at the [electric contact](electric_contact.md).

There is a separate [regular interface action](../theory/bhsm_covariant_bubble_interface_mechanics.md). Only on that branch, or under an independently derived thin limit with its own excess stress, test a static convex planar loop with constant positive tension $\gamma$. Take the total effective load $P=\operatorname{jump}(T_{nn})-I_{\rm bulk,response}$, including the reaction of the surroundings. For the positive curvature convention the equations require $P=\gamma\kappa$ and zero tangential jump. We do not add this tension to the fully resolved material stresses. Its dimensional scale stays on the regular spacetime side.

Use the outward normal angle $\theta$, tangent $t$, and support function $h=X\cdot n$ of the unknown curve. Then $X=h n+h't$, and differentiation gives
$$
 h+h''=\frac{ds}{d\theta}=\frac{\gamma}{P(\theta)}.
$$
This is an exact inverse shape test for a smooth positive load specified as a function of the normal angle. A loop can close only when both first harmonics of $\gamma/P$ vanish. Conversely those two conditions give a periodic solution, unique up to translation, with positive curvature radius. Indeed the Fourier coefficients satisfy
$$
 h_m=\frac{(\gamma/P)_m}{1-m^2},\quad |m|\ne1 .
$$
A uniform positive load gives a circle. For the test input $\gamma/P=R[1+\tfrac12\cos(m\theta)]$ the fractional support amplitudes at $m=2,4,8$ are $-1/6,-1/30,-1/126$. Thus strong small-scale variation in the required curvature can leave a comparatively smooth outline locally. No distant averaging is involved. An unbalanced first harmonic instead obstructs a closed static solution.

The tip tensor by itself fails the positive normal load and tangential tests. Joining the two faces, ignoring shear or interpreting $|j|^2/2$ as an isotropic pressure would lose the reaction. A carrier can still be supported by the full stress on both sides. Even if its shape passes the static test, restoration after displacement needs the change of the bulk response with that displacement. The one fixed-length centering result does not establish that stability.
