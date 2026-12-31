# Electric handedness induced by a moving charge

[Selection study](BHSM_SELECTION.md) · [Moving pair](circulation_moving.md) · [Earlier twist test](binding_twist.md) · [Calculation](../src/bhsm/systems/selection_twist.py) · [Checks](../tests/test_systems_selection_twist.py)

**The same charge distribution can begin to produce a handed electric field without an incident transverse wave.** On the torus-invariant branch there is a limit. A smooth electric field that never vanishes on either collapsed circle cannot return the magnetic field to its starting value. Large and persistent charge separation also limits how long the electric field can remain close to the original Hopf twist.

The [charge clarification](BHSM_HANDEDNESS.md) distinguishes this field measurement from the handedness of the spacetime differential that manifests as charge. The stable electromagnetic seed itself has no left or right hand. The duration bound below applies only to the specified electric pattern. The phase power $n$ labels an angular sector of a charged state in the surrounding geometry. Electric handedness measures the actual field on that spacetime. The calculation tests a possible relation among them. It supplies no rule selecting the sector or the child's intrinsic orientation.

## A local measurement

Use the [stationary pair's optical chart](circulation_moving.md) with $y=|z_1|^2$, phase angles $\phi_i$, $K=y(1-y)$ and unit sphere metric $dy^2/(4K)+y\,d\phi_1^2+(1-y)d\phi_2^2$. Average with normalized Haar measure, which reduces to $dy$ on invariant functions. Let $e_y=2\sqrt K\,\partial_y$. For a smooth torus-invariant electric field write

$$
 E=e\,e_y+a\partial_{\phi_1}+b\partial_{\phi_2},\qquad
 f=ya,\quad g=(1-y)b .
$$

The angular components $a,b$ are coordinate velocity coefficients. They differ from the orthonormal components by the factors $\sqrt y,\sqrt{1-y}$. Use the orientation with curl $+2$ for $\partial_{\phi_1}+\partial_{\phi_2}$. Exterior differentiation of $E^\flat=e\,dy/(2\sqrt K)+f\,d\phi_1+g\,d\phi_2$ gives, with primes denoting $y$ derivatives,

$$
 W=\tfrac12 E\cdot\operatorname{curl}E=gf'-fg'
   =ab+K(ba'-ab'),\qquad |E|^2=e^2+T,\quad T=ya^2+(1-y)b^2 .
$$

A radial electric field changes the denominator of the normalized reading $2W/|E|^2$. It drops out of $W$ exactly. Reversing both electric arrows preserves $W$. Reflecting just the second angular direction reverses $W$. A signed integral alone can hide regions of opposite hand.

## Let the moving pair start the twist

The saved $n=5$ solution has nonzero toroidal charge current $J=j(y)\partial_{\phi_1}+j(1-y)\partial_{\phi_2}$, stationary magnetic field and only radial electric field. Keep that initial electromagnetic data. Prepare both charged columns by the same unitary mass rotation

$$
 U_\theta=\exp(-i\theta M/2),\qquad M=X\otimes I .
$$

This commutes with the phase and spin rotations and preserves both charge densities and orthogonality. It is a change of preparation. It mixes energy signs, and the fixed background is held during the local test. No process generating this rotation or maintaining the parent stress after it is assumed.

In the [existing real reduction](circulation_moving.md), at zero angular coordinates the upper spin coefficients are real and the lower ones imaginary, up to a common phase. The two tangential velocity matrices are real linear combinations of $Z\otimes\sigma_2$ and $Z\otimes\sigma_3$. Conjugating by $U_\theta$ replaces $Z$ by $Z\cos\theta+Y\sin\theta$. The terms with $Y$ have zero expectation for both columns by their relative phases. Thus the angular current becomes $\cos\theta\,J$. The radial current can change. The initial spatial Dirac energy changes by $(\cos\theta-1)$ times approximately 12.99650 in the optical energy convention, since the same real reduction kills the $Y$ terms in its expectation. The mass and charge terms do not change. This release is not an energy-conserving perturbation of a closed parent.

The initial Maxwell constraints still hold. With the old field obtained from the unrotated current, Ampere's equation gives

$$
 E_{\rm tor}(0)=0,\qquad
 \partial_t E_{\rm tor}(0)=\lambda(1-\cos\theta)J,\qquad
 W(E(t))=\lambda^2(1-\cos\theta)^2 t^2 W(J)+O(t^3).
$$

Here $\lambda=1/(32\pi^2)$ and $t$ is forward optical time. The radial charge field contributes no cross term. For the finite preparation used here **$W(J)>0.09$ everywhere**, including the two axes. The mean coefficient $\int 2W(J)\,dy$ is 13.13670. Hence for any fixed nontrivial rotation, every smooth torus-invariant evolution from these data has strictly positive electric handedness for some short positive time. Neither a duration nor an amplitude independent of the perturbation follows. The angular current itself comes from the moving pair. There is no added electric wave.

For this sign check the code takes the numerical stationary solution with its small spatial correction, freezes the represented binary amplitudes multiplying the Jacobi polynomials, and normalizes the resulting polynomial trial exactly. The field at launch is defined by Maxwell inversion of that trial. The power series of $j$ and $W(J)$ use rational arithmetic, including reflection $y\mapsto1-y$. For $p=\sum c_k y^k$ of degree $m$, Bernstein coefficients are $\sum_{k\le i}c_k\binom{i}{k}/\binom{m}{k}$. The minimum bounds $p$ below everywhere by positivity of the Bernstein basis and its partition of unity. The bounds used here are $j>0.19$ and $W(J)>0.09$. This certifies the sign for the specified smooth initial data. It does not enclose the continuum stationary eigenfunction.

## Hindsight from Faraday's law

On the collapsed circle at $y=0$, an invariant smooth vector can only point along $\partial_{\phi_2}$. Nonvanishing contact there retains the sign of $b(0,t)$. The electric line integral $2\pi b(0,t)$ then has fixed nonzero sign. That circle bounds a disk on the three-sphere. Faraday's law makes its magnetic flux strictly monotone, excluding exact field recurrence. The other collapsed circle gives the same test with $a(1,t)$. This argument allows any number of turns of the electric direction between axes. It does not exclude a cycle with zeros, an integrated handedness that stays positive while local zeros occur, or a field with broken torus symmetry.

## How close can the normalized field remain to Hopf twist?

For the next two bounds restrict to the sector connected to the positive Hopf field through strictly positive $W$, with no extra turn of the angular direction between the axes. Indeed $W>0$ makes $\arg(g+if)$ strictly increasing. In this sector it advances by $\pi/2$. Up to a global sign $a,b>0$ everywhere. Extra turns require a separate estimate.

Put $s=a+b$ and $u=(a-b)/(2s)$. Direct expansion gives

$$
 \frac{T}{s^2}=\frac14+(2y-1)u+u^2,\qquad
 \frac{W-|E|^2}{s^2}=(Ku)'-2u^2-(e/s)^2 .
$$

After integration the boundary term vanishes. Maintaining $2W/|E|^2\ge2$ everywhere would require $a=b$ and $e=0$, hence zero charge density by Gauss. In particular this full normalized value is incompatible with the charged pair. A weaker requirement $W\ge h |E|^2$, $0<h<1$, yields by completing the square in $u$

$$
 h\int (e/s)^2\,dy\le \frac{1-h}{4}+
 \frac{(1-h)^2}{12(1+h)}=:C_h.
$$

The equality of electric and intrinsic twist would be an additional assumption. The thresholds below are diagnostic choices.

## A time limit when charge stays separated

Use the signed charge density $\rho$ and the dimensionless dipole $D=|\int(y-1/2)\rho\,dy|$. The integrated charge $Q(y)=\int_0^y\rho$ has $|Q|\le1$ for one added and one subtracted unit, and $\int|Q|\ge D$. Gauss gives $2\sqrt K\,e=\lambda Q$. Since $T\ge K s^2$, Cauchy–Schwarz implies

$$
 \frac{\int T\,dy}{2\lambda}\ge\frac{\lambda D^2 h}{8 C_h}.
$$

For the projection $E_H=\int(ya+(1-y)b)\,dy$ put $d=\min(y,1-y)$. The common sign gives $|E_H|\ge\int d|s|$. Hölder's inequality and the preceding bound imply

$$
 |E_H|^{2/3}(C_h/h)^{1/3}
 \ge\int (d|e|)^{2/3}
 \ge(\lambda/2)^{2/3}\int d^{1/3}|Q|
 \ge(\lambda/2)^{2/3}\tfrac32(D/2)^{4/3}.
$$

The second step uses $d/\sqrt K\ge\sqrt d$ and $|Q|^{2/3}\ge|Q|$. The last step fills the cheapest intervals adjacent to the two ends first, at density one. Let $L$ denote the resulting lower bound on $|E_H|$, with $D$ replaced by any positive lower bound valid throughout the interval.

The [projected Maxwell equation](circulation_wave.md) is $\ddot A_H+4A_H=\lambda J_H$, $E_H=-\dot A_H$, $|J_H|\le q$ with $q=2$ for both causal carriers together. A fixed sign and $|E_H|\ge L$ over an interval of length $T_f$ imply

$$
 T_f\le\frac{\pi}{2}+\max\left(0,\frac{\lambda q}{2L}-1\right).
$$

To see this, center time on the interval and put $R(t)=[A_H(-t)-A_H(t)]/2$ after choosing the overall sign. This uses two samples of a forward trajectory. Then $\dot R\ge L$, $R(0)=0$ and $|\ddot R+4R|\le\lambda q$. If $T_f\ge\pi/2$, propagate from $t_0=T_f/2-\pi/4$ to the end. The homogeneous derivative equals $-2R(t_0)$ and the forced part is at most $\lambda q/2$ by integrating the cosine kernel. Therefore $L\le-2Lt_0+\lambda q/2$, as claimed.

The stationary dipole is about 0.71422. If it stays at least 0.70, maintaining at least half the normalized Hopf value everywhere requires transverse electric energy at least 0.0006981 and lasts **at most 5.255** in optical time, less than a $2\pi$ comparison cycle. This implication uses a continuous dipole bound. Sampled dipoles alone cannot certify it. The hypotheses allow arbitrary current histories subject to the stated capacity. They leave open other metric responses and less restrictive forms of contact.