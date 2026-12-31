# When does renewed spacetime pressure restore a local envelope?

[Study](BHSM_SM_SURFACE.md) · [Surface law](equilibrium_surface.md) · [Shape test](sm_surface_shape.md) · [Calculation](../src/bhsm/systems/sm_surface_response.py) · [Checks](../tests/test_systems_sm_surface.py)

**The same pressure response can resist expansion, compression and elongation while the flow changes continuously.** This is a conditional result on a regular skin. It requires enough pressure on the inside and a range of responses to changing size. Neither the charge table nor a measured constant fixes that response.

## Keep the three contributions distinct

The seed constrains what can pass and return. The local spacetime differential may therefore retain a population different from the ambient one even while its constituents change. The moving hypersphere receives and returns the outgoing energy and provides pressure on the outside. Use the [existing optical paths](circulation_streams.md) as a test of that interpretation. The identification of their distribution with spacetime remains conditional.

Consider an isotropically redistributed part of the local null paths, separate from the Maxwell field and the skin's rest energy. Integration over directions gives $\langle n_i n_j\rangle=\delta_{ij}/3$. If $U$ is their energy in moving volume $V$ and the pressure is spatially uniform, their load is $p=U/(3V)$. Count only distinct energy. A component present identically on both sides cancels from the load difference. Rays already used to model a stress cannot be counted a second time.

Let $\mathcal F$ be net energy per time entering this part from crossings and any conversion after separating the normal pressure work. Local conservation yields

$$
 \dot U=-p\dot V+\mathcal F,\qquad
 I=UV^{1/3},\qquad \dot I=V^{1/3}\mathcal F,\qquad
 p=I/(3V^{4/3}).
$$

Equal through-flow in and out can preserve $I$ without preserving any subset of particles. Forward time corresponds to a persistent pressure in Norman P. Carberry's proposal. At constant external pressure $p_0$, a closed volume cycle gives zero total work from that pressure. Sustained net losses would require an additional identifiable flux. A larger ambient pressure alone cannot explain a balanced local excess. $p_0$ below denotes the remaining constant inward load after any shared component has been accounted for.

## Derive the size before comparing any particle data

Take the [regular interface law](../theory/bhsm_covariant_bubble_interface_mechanics.md) with positive constant tension $\sigma$ and the [electric comparison](sm_surface_shape.md) as a separate possible exterior response. On a flat patch define $C_E=Q^2/(8\pi)$ in canonical field units and $C_f=I/(4\pi/3)^{1/3}$. A reversible change at fixed $I$ and charge has work potential

$$
 W(R)=4\pi\sigma R^2+\frac{C_E+C_f}{R}+\frac{4\pi}3p_0 R^3.
$$

The final term tracks work relative to the exterior reservoir. It cannot automatically be assigned to a rest mass. For $p_0\ge0$ and $C_E+C_f>0$ there is exactly one positive stationary radius, since

$$
 8\pi\sigma R^3+4\pi p_0R^4=C_E+C_f
$$

has a strictly increasing left side from zero to infinity. Either charge sign yields the same radius. In particular the conditional branch does not require charge to generate all pressure. No value of $Q$, $I$, $\sigma$ or $p_0$ was chosen to reproduce the electron.

The first two powers of the area and volume alone cannot select this result. The $1/R$ energy and how the returning flow changes it are essential. If one equates $\sigma$ to the existing [support-ratio rule](BHSM_SUPPORT_PULSE.md) times a reference inverse volume, the ratio and the reference length still need independent derivations and a check of the constant-tension approximation during dilation.

## The same branch on a hypersphere

Let $x=r/L$, $s=L\sin x$, $c=\cos x$, $A=4\pi s^2$ and $V=2\pi L^3(x-\sin x\cos x)$ at fixed hypersphere radius $L$. Use dimensionless pressures

$$
 z=\frac{s p_E}{\sigma},\qquad w=\frac{s p}{\sigma},\qquad b_0=\frac{s p_0}{\sigma}.
$$

At equilibrium $z+w=2c+b_0$. The dimensionless stiffness against uniform radial expansion at fixed $I$ follows by differentiating the net outward load with respect to $r$ and multiplying by $-s^2/\sigma$,

$$
 K_A=4cz+\frac43 w\frac{As}{V}-2.
$$

The three contributions come from the electric flux, the volume response and the derivative of the curvature load. Since $As\ge3cV$ on the smaller cap, $K_A\ge8c^2+4cb_0-2$. This inequality follows by differentiating $As-3cV$ with respect to $r$, obtaining $3sV/L^2$. Radii with $x<\pi/3$ have positive radial stiffness under these assumptions.

An elongation has zero first-order volume change. In the isotropically redistributed comparison its internal pressure remains uniform at that order. Substitute $b=b_0-w$ in the [angular condition](sm_surface_shape.md). All shape degrees $\ell\ge2$ have positive linear stiffness exactly when $b_0-w<b_2(x)$ on that branch. This gives a sharp flat-limit result,

$$
 K_A=6+4b_0,\qquad K_2=2(w-b_0).
$$

**A flat charged envelope can pass the radius test while failing the shape test.** Positive stiffness for both requires $p>p_0$. At equality the volume-preserving cubic test still applies, since the internal energy depends on volume alone. In the compact comparison the fixed opposite point charge destabilizes the relative center for $z>0$. Restoring the center requires the actual compensating flow or another justified response. A translation of the entire system is a different motion.

## When does a disturbance decay?

Restoring stiffness permits oscillation. To check decay, linearize the energy exchange of the same population. This test assumes that, at the observation scale, $\mathcal F$ is a differentiable function of local radius and $I$ with no separate velocity dependence or memory. That is a diagnostic restriction. The fully delayed system may give different answers.

At equilibrium require $\mathcal F=0$ and $\partial_I\mathcal F<0$. Define $I_*(r)$ by zero net supply nearby. With $s$ evaluated at the equilibrium, use time in units of $s$, $u=\delta r/s$, $v=\delta I/I$, $\lambda=-sV^{1/3}\partial_I\mathcal F>0$, and $\beta=s I_*'(r)/I$. The linearization using the interface inertia $\sigma$ is

$$
 u''=-K_A u+w v,\qquad v'=-\lambda(v-\beta u).
$$

For $w>0$, $K_A>0$ the characteristic polynomial is

$$
 z_f^3+\lambda z_f^2+K_Az_f+\lambda(K_A-w\beta).
$$

All roots have strictly negative real part precisely when

$$
 \boxed{0<w\beta<K_A}.
$$

Indeed a stable real cubic can be written $(z_f+a)(z_f^2+bz_f+d)$ with $a,b,d>0$. Its constant is positive and the product of its first two non-leading coefficients exceeds its constant by $b(a^2+ab+d)>0$. This proves necessity. For sufficiency write $K_D=K_A-w\beta$ and use

$$
 \mathcal E=\tfrac12\left[(u')^2+K_Du^2+\frac w\beta(v-\beta u)^2\right],
 \qquad \mathcal E'=-\frac{w\lambda}{\beta}(v-\beta u)^2 .
$$

The only motion remaining in the zero-derivative subspace has $v=\beta u$ and $u'=0$, hence $u=v=0$. Thus the positive quadratic form decays to zero. It is a stability functional. Physical work still has to close in the full parent accounting. For $\beta=0$ the oscillator can retain motion. Excessively strong growth of the supplied amount with size removes the static restoring force. Negative slope can amplify oscillation despite positive static stiffness.

The tests use dimensionless controls to verify the sign changes. For $x=0,b_0=0.25,w=0.75$ the radius and quadrupole stiffnesses are 7 and 1. At $\lambda=1$ the slopes $-1,0,1,4,10$ give growth, marginal motion, decay, decay and growth. The code checks the cubic, energy identity and a forward perturbation. These coefficients are controls with no physical calibration.

## What the current checkpoint can decide

The [frozen charged and Maxwell trace](sm_surface_flux.md) scales with the fourth inverse power of a **global** length. The local relation above has the same power on a flat patch at fixed $I$. The shared power does not identify two energy reservoirs. The measured global stress cannot be copied into $p$, $p_E$ or $p_0$. The earlier mixing ledger also measures transfer at the parent meridian, away from the proposed local surface.

To turn this into a formation test, measure normal stress and crossing work on the same moving child surface while varying the seed's gap geometry and allowing the parent to respond. Determine whether an approximately isotropic excess exists. Derive $\mathcal F$ and its derivatives or its delayed response, test the nonspherical loads and resolve the relative center. A fitted radial pressure or a known particle mass cannot replace these steps.
