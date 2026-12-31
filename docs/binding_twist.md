# Which charge can stay in contact with the same electric direction?

[Binding study](BHSM_BINDING.md) · [Electric twist](mixed_induction.md) · [Angular motion](relaxation_spin.md) · [Calculation](../src/bhsm/systems/binding_twist.py) · [Tests](../tests/test_systems_binding_twist.py)

**If the field stays on the same closed paths, every path needs its own return.** On the saved contact this would move at least 25.62% of the proposed compensation between paths. A construction below satisfies that requirement and keeps the electric direction everywhere inside the cap. The child can still spread while retaining this direction.

## Test a stronger version of twist retention

The author puts electric twist in the geometry of the excitation. Its [spacetime representation](BHSM_MIXED_FLOW.md) starts with one of the two signs of angular curl. Here the *entire tangential electric field*, including the adjustment required by Gauss's law, follows the same oriented Hopf direction as the saved common electric field at launch. Its magnitude can change with position. This direction restriction is a test assumption. Handedness alone does not require it.

For any positive multiplier $l$, the normalized twist of $lE$ equals that of $E$ since $E\cdot(\nabla l\times E)=0$. This holds with the metric of each angular section. On the unit unstrained chart its value is $+2$ in the selected sector. The stronger vector equation $\operatorname{curl}E=2E$ would imply zero divergence there. Multiplying by a positive nonconstant function keeps the normalized twist while permitting a divergence. Conversely, a pure angular gradient added to a nonzero constant-curl eigenfield cannot in general preserve that normalized twist. At fixed section, equality for $E+\nabla\phi$ requires $E\cdot\nabla\phi+|\nabla\phi|^2=0$. Integrating over the closed orbit forces $\nabla\phi=0$. A changed transverse displacement can therefore be essential.

The following calculation uses the [tied depth profile](renewal_profile.md) with $\Lambda$ from the 40-mode solution, the same reference as the comparison of angular arrangements. The changed weight in the [alternative pressure calculation](relaxation_tip.md) requires a new calculation.

## The return required on each path

Take the signed direction of the common electric field along the second invariant axis. Write $t=\operatorname{Re}g$ and $n_y$ for the corresponding imaginary component of the quaternion. Choose the phase $\theta$ increasing with the field on a circle, so $u=t^2+n_y^2$, $t=\sqrt u\cos\theta$. The other two components rotate as well. In these adapted Hopf coordinates $u$ is uniform on $[0,1]$, and the phase and the remaining circle label are uniform. The latter can be ignored for densities depending only on $t,u$.

Use $F(t)=(t-1/2)_+^4/N$ for the added probability and $G_0(t)=16(-t)_+^4$ for the old compensating probability. Here $F$ is an angular density, distinct from the depth label in the pressure study. $N$ normalizes $F$ with Haar measure. Denote by $G$ a possible replacement. Define

$$
 m(u)=\int_0^{\pi/2} F(\sqrt u\cos\theta)\,d\theta .
$$

The [Gauss normalization](localization_field.md) uses $D=(64\pi^2/3)r\zeta^2$, $p=\Lambda\cos x$, $P$ the unit depth probability, $h$ the second principal shape ratio and $V$ the positive common wave momentum coefficient on the open cap. In the electric direction, the displacement is $d_0=\sqrt D\,pV$ before adjustment. Let $d$ be the new displacement along this axis. With allowance for radial flux $d_x$, the constraint in these units is

$$
 \partial_\theta d+\partial_x d_x=P(x)(G-F).
$$

Integrate over depth and a whole circle with no external radial flux. The added and compensating angular probabilities must have equal integrals on **each** circle. For the trial pair their respective circle means were $m(u)/\pi$ and $3u^2$. Their difference has one interior sign change at $u=0.7779412$. Indeed $m(u)/u^2$ is strictly increasing above $1/4$ because its integrand there is proportional to $(\cos\theta-1/(2\sqrt u))_+^4$. Grouping by circles can only reduce total variation, so

$$
 \tfrac12\int|G-G_0|\,d\mu
 \ge\tfrac12\int_0^1|m(u)/\pi-3u^2|\,du=0.25621556\ldots .
$$

The least displacement of probability is attained by $G=G_0 m(u)/(3\pi u^2)$ for $u>1/4$ and zero elsewhere. This preserves the far-side support. It is a redistribution within the unit compensating population. The real amplitude $\sqrt{G}$ has finite angular gradient, since $m$ starts at order $(u-1/4)^{9/2}$.

If instead the compensation must depend only on $t$ and lie entirely on $t\le0$, it is uniquely $G(t)=F(-t)$. To see this, the integral of a difference $H(t)=G(-t)-F(t)$ over a half-circle is proportional to $\int_0^u H(\sqrt v)\,dv/\sqrt{v(u-v)}$. Integrate once more against $(z-u)^{-1/2}$ up to $z$. The inner integral is $\pi$, so $\int_0^z H(\sqrt v)\,dv/\sqrt v=0$ for every $z$. This proves uniqueness. The mirrored option keeps the point-fixing rotation law of both original zonal envelopes. The least-rearrangement option singles out the electric axis. Its compensation need not have the same orbital Casimir. Both options keep the real-envelope mean orbital generator zero and preserve the two integrated spin readings. Neither selects spin or charge.

## Where alignment would fail and how to preserve it

Choose either replacement, set $d_x=0$, and let $Q$ be the odd, periodic primitive of $G-F$ in $\theta$, with $Q(0)=0$. On $[0,\pi/2]$ its value is the negative cumulative integral of $F$. On $[\pi/2,\pi]$ it is minus the integral of $G$ from that point to $\pi$. The minimum is $-m(u)$ and the circle mean vanishes. For contrast $0\le\lambda\le1$, use squared amplitudes $1+\lambda(F-1),1+\lambda(G-1)$. The signed charge on the original collar of cuts is $-\lambda$. These are alternative preparations. They are not consecutive instants of a trajectory.

If each circle must keep its original mean displacement at each depth, Gauss now fixes $d=d_0+\lambda P Q$. Strict positivity requires

$$
 \lambda\, m(1)\sup_x P/d_0<1 .
$$

Here $m(1)=18.01536$ and the numerical threshold for $\lambda$ lies between 0.90513 and 0.90516. For the family $(t-c)_+^4/N_c$, full contrast with the same return symmetry would need an angular radius above about **63.58°**, wider than the trial 60°. The peak $m_c(1)$ increases with $c$ because the normalized phase weight $(\cos\theta-c)_+^4$ shifts toward smaller angles, reducing its mean $\sin^2\theta$. The ratio of the two unnormalized weights for larger and smaller $c$ is decreasing in angle on their common support. These thresholds assume zero radial displacement, reflection symmetry of the far-side profile on each circle and no change of individual circle means.

The ratio at vanishing depth weight is evaluated by cancelling the tied factors. For neutral wave position and momentum $Z,W$ and common position $Y$, the ratio is $(Y+ZW/V)/(\sqrt D J)$, $J=\int p(YV+ZW)$. Each wave is $\cos^{(\sqrt{33}-1)/4}x$ times a polynomial in $\cos(2x)$. The calculation checks the coefficients and uses the derivative bound $\sum j|a_j|$ for the Chebyshev expansion as a function of $2x$ on 8192 intervals. The threshold estimates use floating-point quadrature and this polynomial envelope, without interval certification.

If the environment can redistribute the electric mean between circles, take

$$
 d=d_0+\lambda P\,[Q+m(u)-\pi].
$$

Since $\int_0^1m\,du=\pi$, the whole angular mean stays fixed at each depth. The lower envelope is $d_0-\lambda\pi P$, at least **80.73%** of the original field in the numerical comparison. This keeps the electric direction and the contact frame throughout the open depth range. The prescribed magnetic position and the rigid mean wave angular generator are unchanged. Local stress and frame reaction can change.

## Work and pressure required

At fixed angular mean the electric cost above the prepared homogeneous field is $\int h^2(d-d_0)^2/(2Dp)\,dx\,d\mu$. This includes the common Gauss electric term once. Define $L=\int_0^1du\int_0^{\pi/2} Q^2\,d\theta/\pi=12.69035$. Even allowing radial displacement internally, the integrated displacement on the near half of each circle is $Q$ plus a circle constant. Its squared integral there is minimized at constant zero by oddness. Cauchy across depth then requires an increment at full separation of at least

$$
 L/(2D\int p/h^2\,dx)\simeq0.038540 .
$$

This bound assumes no external radial flux, the unchanged angular mean and compensation exclusively on the far half. In $rH$ units, the explicit redistribution costs 0.113077 for the least probability transfer, or 0.115872 for the mirror. The integrated electric stress change in the invariant frame is $\Delta U\,\operatorname{diag}(1,-1,1)$ by the [electric stress variation](mixed_induction.md). These are field terms, excluding the readjusted angular constraint and other material work. They replace the electric part for this launch.

**There is still a path to broaden both distributions.** The displacement change is proportional to $\lambda$. Its cost and integrated electric stress change therefore scale as $\lambda^2$ down to zero. The angular source also scales linearly with $\lambda$ at the same held wave positions, by linearity in canonical momenta and the signed fixed-column densities. The restricted shift energy has the same quadratic scaling. The normalized twist, the mean field and the handedness survive even at zero net charge on every cut. Keeping direction supplies a constraint on where compensation must go, with no reason here to keep the child narrow.

## What about the older winding invariant?

The [relative polar degree](parent_location.md) uses **two occupied columns** and two invertible rest blocks $A,B$. The current addition and absence have different occupation signs. Counting them as an occupied pair would change the state. Also, compact support would make an individual column vanish on open sets. The earlier degree cannot simply be assigned to this preparation.

There is an independent rank-preserving check where the degree is defined. For a smooth $SU(2)$ map $Q_*$ of any degree take two occupied columns with upper and lower blocks $A=a I/\sqrt 2$, $B=a Q_*^\dagger/\sqrt 2$, $a>0$, $\int a^2=1$. They are orthonormal after integration and the relative polar map is exactly $Q_*$. For $a_\lambda^2=1+\lambda(a^2-1)$ the degree stays fixed all the way to uniform density, including for degree $-1$ from quaternion inversion. This is a kinematic statement about the invariant. It neither supplies the energy of that separate sector nor shows that a physical history can perform the deformation. The missing task is to derive additional local binding or an admissibility restriction from the child geometry.
