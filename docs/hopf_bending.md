# Can the proposed shape supply its own magnetic field?

[Study](BHSM_SURFACE_FLOW.md) · [Observer and source conventions](compact_twist.md) · [Code](../src/bhsm/systems/hopf_bending.py) · [Independent checks](../tests/test_systems_hopf_bending.py)

There are two different tests. First isolate how much magnetic moment a weak gravitational twist can produce through the electric field of a local packet. Then work backward from the actual [earlier magnetic zero](hopf_zero.md). The local fields are taken to decay in a flat asymptotic region. The tests are distinct from the closed polar and Hopf examples.

## Flow around an obstacle with the spin supplied

The [transmission calculation](obstacle_flow.md) permits an arbitrary tangential circulation, invisible to the normal throughput. The [Dirac current and symmetric stress](spin_magnetism.md) fix that circulation in a particular local control. Choose $m b\gg1$, a fixed spin $\mathbf S=S\hat z$ and zero convection. For a unit density $n$,

$$
 \mathbf j=(q/m)\nabla n\times\mathbf S,\qquad
 \mathbf g=\tfrac12\nabla n\times\mathbf S .
$$

Thus for $n=4/[\pi^2 b^3(1+r^2/b^2)^3]$ both have the **same** spatial pattern $\hat z\times\mathbf r/(1+r^2/b^2)^4$. Their coefficients are $24qS/(\pi^2mb^5)$ and $12S/(\pi^2b^5)$ respectively. The integrated charge circulation gives $\mu_{\rm direct}=qS/m$ and the momentum circulation gives angular momentum $S$. Both are independent of width. This realizes the adjustable tangent term of the obstacle problem with a specified spinor. It leaves the origin of the sign and magnitude of $S$ open.

## The additional effect of the twist alone

Let $F(r)=4\pi\int_0^r n(t)t^2\,dt$, with smooth nonnegative localized density. At leading order $\kappa=8\pi G$, $Q=qF$ and the momentum above gives

$$
 J(r)=-\frac{4\pi S}{3}\int_0^r n'(t)t^3\,dt=S(F-rF'/3),
 \qquad \omega'=-6GJ/r^4,\qquad \omega=2GS F/r^3 .
$$

This follows from the [angular constraint](compact_twist.md) with zero rotation at infinity. Isolate the term $-Q\omega'/(4\pi Z)$ in the Maxwell equation. Holding the zeroth-order charge and momentum fixed and suppressing the direct spatial electric current is a source comparison, not a new Pauli state. Any field momentum from the induced field changes this particular response at higher order. A full correction to the direct field would also require the direct electromagnetic stress, changes of the packet, lapse and spatial metric, and all supports.

The radial operator $L=-\partial_r^2+2/r^2$ has regular and decaying solutions $r^2,1/r$ and Green function $r_<^2/(3r_>)$. Define $\mu$ by $a\sim\mu/(4\pi Zr)$. For $j_\perp=0$ this gives

$$
 \mu_{\rm bend}=-\tfrac13\int_0^\infty r^2Q\omega'\,dr
 =2G\int_0^\infty QJ\,\frac{dr}{r^2}
 =\frac53 GqS\int_0^\infty F^2\,\frac{dr}{r^2}.
$$

The last equality uses $\int FF'/r=\tfrac12\int F^2/r^2$. For coordinate-fixed charges use $-(Q\omega)'$ instead. The coefficient $5/3$ becomes $4/3$. Outside a bounded source the particular solution is $-3GqS/(8\pi Zr^2)$ in addition to the dipole term. The far dipole cannot be read off from the exterior twist alone. It needs an interior matching condition.

For the smooth obstacle density above $\int F^2/r^2\,dr=5/(2\pi b)$. Generally $0\le F\le1$ so, with a common Newtonian mass profile $mn$,

$$
 \left|\frac{\mu_{\rm bend}}{qS/m}\right|
 \le\frac53 Gm\int F\,\frac{dr}{r^2}
 =\frac53 Gm\int F'\,\frac{dr}{r}=\frac53 |U(0)|.
$$

In this weak-field regime the effect is too small to replace the direct moment. Extending that inequality as a physical prediction at strong bending would be unjustified. Also, the saved electron has $mR=0.00044594$. There is **no** width $1/m\ll b\ll R$ on that slice. The local approximation cannot supply a numerical moment for that experiment.

## Use the actual earlier spinor as a second, independent test

Set $x=r/L$, $d=1+x^2$. Take the normalized [flat Hopf spinor](hopf_zero.md#can-a-field-gradient-define-the-local-boundary) in the positive rest leg of the massive Dirac block. In the convention $\pi=-i\nabla-q\mathbf A$ the held seed, density and cumulative charge give

$$
 qa_0=\frac{6x^2}{d^2},\qquad
 n=\frac{1}{\pi^2 L^3d^2},\qquad
 F=\frac2\pi(\arctan x-x/d).
$$

The seed also has other components. Its azimuthal component $A_\phi=a_0\sin^2\theta$ is already a necessary test. The upper spinor alone gives zero direct spatial Dirac current. The symmetric momentum density instead contains $\operatorname{Re}\psi^\dagger\pi\psi/2$. Applying $-i\partial_\phi-qA_\phi$ and integrating over the angles gives

$$
 \frac{dJ_m}{dx}=\frac{4x^4(x^2-5)}{3\pi d^4},\quad
 J_m=-\frac{4x^5}{3\pi d^3},\quad
 J_c=F/2+\frac{2x^3(x^2-1)}{3\pi d^3},\quad
 J=J_c-\tfrac23 Q a_0 .
$$

The identity $J_c'=J_m'+(2/3)Q'a_0$ uses the same radial variable on both sides. At infinity $J_m=0$. With the electrostatic field required by this density the electromagnetic momentum contributes $1/2$, recovering the canonical angular label in these data. The [Cartesian check](../tests/test_systems_hopf_bending.py) also verifies the eigenvalue of $-i\partial_\phi+\sigma_z/2$ independently. This is an inventory of trial data. The spatial spinor was computed in a prescribed magnetic connection. A radial electric potential changes its evolution, and any apparatus maintaining the seed can carry additional momentum.

### Reverse the field equation

Since $a_0$ decays as $r^{-2}$, the held seed has no asymptotic magnetic dipole. More strongly,

$$
 qL^2 L_{\rm radial}a_0=\frac{24x^2(5-x^2)}{(1+x^2)^4}.
$$

For a regular center, $Q=O(r^3)$ and $\omega'=O(r)$. A purely induced source $-Q\omega'/(4\pi Z)$ starts at order $r^4$. The seed needs a nonzero term of order $r^2$. In this flat radial operator, the required twist satisfies

$$
 \lim_{r\to0}r\omega'=-\frac{360\pi^2 Z}{q^2 L},\qquad
 \lim_{r\to\infty}r^4\omega'=\frac{96\pi ZL^2}{q^2}.
$$

The first limit violates regularity. The second has the opposite sign from $-6GJ(\infty)=-3G$ for the displayed orientation with only the counted sources. For charges held at coordinate rest, $\int_0^\infty (Q\omega)'dr=0$ for a regular center and a decaying frame, but $qL\int L_{\rm radial}a_0\,dr=3\pi$. Thus neither current convention supplies the exact seed in this test. Nonflat radial coefficients, new direct current, other sources or a changed profile would require another calculation.

### What happens if the imposed magnetic seed is removed?

The shape of the remaining momentum matters. For the same normalized $F$, $\int F^2/x^2\,dx=1/\pi$. The following are independent prescribed-source controls. Each uses $\mu_{\rm bend}=2Gq\int FJ\,dx/(Lx^2)$ for normal-frame charge at rest.

| Fixed source for a fresh weak-field calculation | $\pi L\mu_{\rm bend}/(Gq)$ |
|---|---:|
| Common aligned density, $S=1/2$ | $5/6$ |
| Previous canonical profile $J_c$ | $13/12$ |
| Previous mechanical profile $J_m$ | $-1/4$ |

To reproduce the last two rows use $F'=4x^2/(\pi d^2)$ and integrate by parts, giving $\int Fx/d^3=1/32$ and $\int Fx^3/d^3=3/32$ on the positive half-line. Keeping one profile after removing the seed does not keep the original Dirac solution. These different outputs are a check on what must be derived from the actual moving surface. Charge density by itself does not specify the motion.
