# When contact fixes a density instead of just a direction

[Binding study](BHSM_BINDING.md) · [Spatial zero](hopf_zero.md) · [Two connections](knot_lift.md) · [Calculation](../src/bhsm/systems/binding_contact.py) · [Checks](../tests/test_systems_binding_contact.py)

**Work backward from an occupied state that cannot freely spread.** If the child selects a complete contact field and a particular spatial state, deforming the surrounding volume can change the proper density while leaving the occupation fixed. One can find the precise electric force, compensation and sustaining current this would require. The example fails two physical source tests.

This is a new conditional comparison in the compact, local, vectorlike model. The [previous motion](relaxation_motion.md) uses folded depth and a different metric and state. None of its measured pressures or trajectories transfer to this calculation. The child is still a pure-energy geometry. A metric describes the spacetime around it. Using linked paths to represent accessible routes is a hypothesis, with no inference of a round seed, a particular number of spikes or a metric inside the seed.

## What would have to stay in contact

Use a unit three-sphere as an optical reference with unit-normalized Haar measure $d\nu$. Set

$$
 ds^2=R^2N^2(-d\tau^2+d\Omega_3^2),\qquad N(\tau,x)>0 .
$$

Local clocks advance by $RN\,d\tau$. The same factor changes lengths. This equality is an extra restriction. The conformal coframe changes the contracted spin connection by $3\,d\log N/2$ inside the reference Dirac operator. Indeed the connection increment in an orthonormal coframe is $\omega_{ab}\mapsto\omega_{ab}+e_b(\log N)\theta_a-e_a(\log N)\theta_b$ in frame notation. Contracting with $\gamma^a[\gamma^b,\gamma^c]/8$ leaves $(4-1)\gamma^a e_a(\log N)/2$. Absorb it into $\psi=\sqrt{2\pi^2 R^3}\,N^{3/2}\psi_{\rm proper}$. The electromagnetic one-form is unchanged. In Maxwell's divergence the $N^4$ volume factor cancels two inverse metrics, and charge per optical volume is unchanged by this rescaling.

Let $T=\sigma_z\otimes I$, $M=\sigma_x\otimes I$, $S_i=I\otimes\sigma_i$, $\alpha_i=TS_i$. Using potentials weighted by the signed child coupling, write the dimensionless evolution as

$$
 i\partial_\tau\psi=[T(3/2+2\sigma\cdot J)-\boldsymbol\alpha\cdot A+\mu NM+V]\psi .
$$

The angular expression in parentheses acts on the spin index. Use the saved $mR=\mu=0.0004459366$ and stiffness $Z=16$, giving $\lambda=1/(2\pi^2 Z)$ for unit charge and $\beta=\mu/\lambda=0.14083897$. These are comparison inputs from [the earlier calculation](../artifacts/systems/electron.json). In the invariant frame $\operatorname{curl}K_i=2K_i$. Choose $A_*=-3K_3/2$, corresponding to $t=+3/2$ in the earlier spatial convention. Then $B_*=-3K_3$. Reversing the selected orientation exchanges the spin labels.

The [complete spectrum](hopf_zero.md) gives one spatial zero, the constant down spinor. The unpaired eigenvalues are $n+3/2\pm3/2$ and the paired ones avoid zero. Select the positive rest mass leg $M=+1$. This fixes the occupied ray $\chi$ and gives $\chi^\dagger\boldsymbol\alpha\chi=0$. Its point-fixing axial eigenvalue is $-1/2$ in the supplied representation. There is no second angular momentum on the seed. Spatial rest and the coupling are imposed. They do not follow from an integer linking number or from the orientation of the intrinsic electric twist.

A solution $\psi_*=e^{-i\int\epsilon\,d\tau}\chi$ now exists **if and only if**

$$
 V=\epsilon(\tau)-\mu N,\qquad E_*=\mu\nabla N .
$$

The electric force cancels the spatial variation of the rest energy. The normalized proper density is

$$
 2\pi^2 R^3|\psi_{\rm proper}|^2=N^{-3}
 =\left(\frac{R^2|B_{\rm proper}|}{3}\right)^{3/2},
$$

where $B_{\rm proper}$ includes the signed coupling. Thus a change of density in this ray costs a change of the geometry or field. This is a constraint on admissible states, with no proof that the unconstrained system selects the ray. The longitudinal electric field alone has zero curl. A [second test with a transverse electric field](binding_feedback.md) allows the state to leave the ray.

## Invert the source equations

Measure optical charge in units of the child's charge so the occupied contribution is $+1$ and the compensator is $-g$ with $g\ge0$, $\int g\,d\nu=1$. In ordinary electron charge labels these signs reverse. Gauss and Ampere give

$$
 g=1-\beta\Delta N,\qquad
 J_{\rm ext}=\lambda^{-1}(\operatorname{curl}B_*-\partial_\tau E_*)
 =-6K_3/\lambda-\beta\nabla\dot N .
$$

Continuity follows by differentiation. The second term is the negative of the occupation flux of the compensation. The zero-mode particle carries no spatial current. The first term has integrated projection of magnitude $6/\lambda=1894.964$ on $K_3$ since any gradient integrates to zero against this divergence-free field. A single normalized causal compensator has projection at most one. Even a neutral medium of oppositely moving charges would have to supply that much absolute charge transport. A postulated holding field is a major physical cost.

## How much can one cut contain

Normalize $\int N^3\,d\nu=1$ at launch only. Let $y$ be cumulative optical volume of nested round caps or tubes about one Hopf circle. With $K=|\nabla y|^2$, cut averages obey

$$
 \beta K\bar N'=Q=y-\int_0^y\bar g(s)\,ds .
$$

This follows from the divergence theorem and the homogeneous cut measure. For caps $y=(\theta-\sin\theta\cos\theta)/\pi$, $K_{\max}=4/\pi^2$. For tubes $y=|z_1|^2$ in complex coordinates on the unit sphere, $K=4y(1-y)$, $K_{\max}=1$. If $q=Q(a)>0$, nonnegative compensation gives $Q(y)\ge y-a+q$ for $a-q\le y\le a$. Integrating and using positivity gives $\beta\bar N\ge(y-a+q)^2/(2K_{\max})$. Jensen's inequality on each cut and integration of the cube give

$$
 q^7\le7(2\beta K_{\max})^3 .
$$

The coarse ceilings are 0.5210 and 0.7672. [Using both sides of the cut](binding_cuts.md) strengthens them. These are bounds on a charge contrast in particular shapes at the given volume. They require neither symmetric sources nor a sharp charge edge.

## What changes with two linked openings

The two optical circles $y=0,1$ link once. Reserve $0\le y\le a$ and $1-a\le y\le1$ for compensation and set $g=0$ between them. The connected intermediate region has two torus boundaries and charge magnitude $1-2a$. It wraps the reference space. This is spatial separation from compensation, a much weaker claim than an electron concentrated inside a tiny ball.

Average the lapse over the angles and reflection. This keeps the equations and decreases or preserves the volume integral. The averaged flux vanishes at the midpoint, so $Q=y-1/2$ on the left half of the clear region. Below $a$ one has $Q\le y$. Hence with $L(y)=-\log[4y(1-y)]/8$ one needs

$$
 \beta\bar N(y)\ge F_a(y)=
 \begin{cases}
 \max(0,L(a)+\tfrac14\log((1-a)/(1-y))) & 0\le y<a,\\
 L(y) & a\le y\le1/2 .
 \end{cases}
$$

Consequently $2\int_0^{1/2} F_a^3\,dy\le\beta^3$. The left side decreases as $a$ increases. At equality the numerical root is $a=0.02159530833$, giving a supremum of **0.95680938** in this particular clear-band problem. The outer expression is positive at that root. Half a unit of compensation on each face attains the limiting profile with zero central lapse. For slightly larger $a$, smooth each sheet just inside its allowed tube and add a small positive constant to $N$ to restore unit volume. The limit is sharp, but the zero lapse itself is excluded. The reported root uses two quadrature orders, without interval certification.

## A regular forward example

Take $a=1/32$ as an illustrative member of the recorded width scan. Write $b=a(13-\cos\tau)/16$ and $S(u)=10u^3-15u^4+6u^5$ clamped to 0 and 1 outside the unit interval. For $0\le y\le1/2$ set

$$
 Q=(y-1/2)S((y-b)/(a-b)),\quad g=1-Q',\quad
 N=c-\int_y^{1/2}\frac{Q(s)}{\beta K(s)}\,ds .
$$

Reflect $N,g$ evenly, $Q$ oddly. The prime denotes a $y$ derivative. At launch solve the volume equation for $c=0.064035284$ and keep that central value fixed. Throughout $0\le\tau\le2\pi$, $N>0$, $g\ge0$ and the two halves each return half a unit. The unsigned normal flux is $\dot Q/\sqrt K$, since $\partial_\tau g=-\partial_y\dot Q$. Wherever $g>0$, its speed is bounded by $|\dot b|/\sqrt{K(3a/4)}<0.00646$ using $g\ge(1/2-y)S'/(a-b)$. This verifies the moving return distribution only. The much larger circulating current is separate.

The fixed intermediate region contains 0.9375 of a charge unit in 0.464943 of the initial proper volume. Its proper volume remains fixed while the whole volume ratio changes from 1 to 0.958654 and back. The proper child density at the center is about 33,004 times its value at the ends. Pressure varies in the return tubes. In units of $1/(2\pi^2R^4)$ the electromagnetic normal stress across $y$ is $(9-|E_*|^2)/(2\lambda N^4)$. The other horizontal direction has a plus sign in front of $|E_*|^2$ and the fiber stress is the negative of the normal stress. The outer normal value goes from 79.84 to 89.98 and back. The metric and redistribution are prescribed together. This is the field contribution alone.

Optical energy and its transfer obey

$$
 U_E=\frac{\lambda}{2}\int_0^1 Q^2/K\,dy,\qquad
 \dot U_E=\lambda\int_0^1 Q\dot Q/K\,dy=-\int E_*\cdot J_{\rm ext}\,d\nu .
$$

Magnetic energy is constant. The electric field gives $9.70505\times10^{-6}$ to the prescribed sources in the first half and receives it back in the second. This checks reversible work. There is no inferred loss into a distant reservoir and no energy account for a dynamical metric.

## Hindsight from the gravity equation

In the [local four-dimensional gravity comparison](axis_gravity.md), the Hamiltonian constraint on this conformal metric gives

$$
 R^2N^2G_{\hat0\hat0}
 =3-2\Delta\log N-|\nabla\log N|^2+3(\partial_\tau\log N)^2 .
$$

The spatial terms are half the scalar curvature of the slice times $R^2N^2$. The last term follows from three equal principal expansion rates $\dot N/(RN^2)$. At a spatial minimum with $\dot N=0$, a nonnegative total energy density and nonnegative cosmological term require

$$
 g\ge1-\tfrac32\beta N.
$$

If $N\le1$, the local compensation would have to be at least 78.87% of the optical child density. This is a pointwise requirement. At the example midpoint $g=0$, $R^2G_{\hat0\hat0}=(3-2/(\beta c))/c^2=-53349.94$. Even releasing $c$ there would require $|\dot c|\ge\sqrt{2c/(3\beta)-c^2}=0.54682$ at this value. A periodic positive central minimum below $2/(3\beta)$ cannot remain free of compensation at its temporal minimum. These obstructions concern a conformal metric with the assumed rest condition. A different response of clock rates and spatial lengths, nonzero shift, or another state requires its own constraint calculation. No negative-energy source has been assumed to repair this example.
