# How the same paths react to a change in clock, shear and shift

[Coupled response](BHSM_COUPLED_RESPONSE.md) · [Original optical transport](selection_rays.md) · [First transverse deformation](formation_shear.md) · [Implementation](../src/bhsm/systems/coupled_rays.py) · [Tests](../tests/test_systems_coupled_rays.py)

**There is one perturbed population.** Each ray receives the sum of the geometric effects along its path. Its redistribution changes energy density, angular momentum and shear stress together. The preexisting angular bias makes the cross responses nonzero. Giving each change its own independent bath would miss those contributions.

## What the paths experience

Take the [stationary passing distribution](circulation_streams.md) with labels $X=p_\phi/P$, $Y=p_\psi/P$, where $P$ is the magnitude of the spatial canonical covector in the reference sphere and $v$ its unit raised direction. Write $y=|z_1|^2$ for position. The conformal spatial metric relative to this reference is $\exp L$ with $L=qT+\bar q\bar T$, where $T$ is the symmetric [first shear](formation_shear.md#a-propagating-component-of-the-missing-shape). With lapse factor $1+h$ and coordinate shift $\beta$, solving the null condition for positive energy gives

$$
 {\cal H}=P(1+h)\sqrt{v^T\exp(-L)v}-\beta^i p_i .
$$

The common conformal scale cancels pointwise. The phase volume and covectors are held fixed when differentiating this Hamiltonian. For a positive Fourier harmonic plus its complex conjugate, the coefficients of $\delta{\cal H}/P$ are the lapse profiles, $-T(v,v)/2$ and $-\beta_j\cdot v$ for each shift shape $\beta_j$.

Write $z=z_1$, $\dot z=Dz$ with $D$ the great-circle generator. Let $b_n(y)$ be orthonormal in $y(1-y)\,dy$. For the [two transverse vector families](selection_modes.md#resolve-both-signs-and-both-polarizations) take $m=1$ and use the unit orthonormal radial direction toward increasing $y$. The vector of coefficients $V$ has entries in this order,

$$
 \begin{aligned}
 V_{h,j}&=\sqrt{2j+2}\,zP_j^{(0,1)}(2y-1), &&j=0,\ldots,N,\\
 V_q&=-Y(-i\dot z-5Xz)/2,\\
 V_{\rm tor,n}&=-Yzb_n,\\
 V_{\rm pol,n}&=-\frac{i\dot z b_n+Xz[3b_n-2(1-y)b_n']}{3+2n}.
 \end{aligned}
$$

The first lapse term is the dipole. In each shift family $n=0,\ldots,M-1$. The poloidal formula follows by inserting $\dot z=e^{i\phi}(\dot y/(2\sqrt y)+iX/\sqrt y)$ and the radial coefficient $i\sqrt{1-y}\,b_n/(3+2n)$ into the contraction. These polynomials are regular across the axes. For $M=0$ both shift families are absent.

## Compute the common response

In the static reference the occupation is a function of $P,p_\phi,p_\psi$. In the Poisson bracket with a perturbation $P V_j$ the spatial derivatives in these three directions are $D$, $\partial_\phi$ and $\partial_\psi$. This holds even when $V_j$ depends on direction. Changing the momentum variables to $P,X,Y$ and integrating by parts in $P$ gives the [brightness equation](selection_rays.md#an-imposed-change-the-rays-can-feel)

$$
 (\partial_t+D)\delta I=(-Z D+i I_X)\,V^T a,\qquad
 Z=4I+XI_X+YI_Y ,
$$

where $a$ contains the geometric amplitudes and $I=\int P^3 f_0\,dP$ in the original optical energy units. The radial momentum endpoint term vanishes for the inherited distribution class. Normalize the orbit measure with $p=X+Y$ and $r=X-Y$ independent uniform variables on $[-1,1]$. Up to a phase and time origin one can take

$$
 z(t)=\tfrac12\sqrt{(1+p)(1+r)}e^{it}
     +\tfrac12\sqrt{(1-p)(1-r)}e^{-it}.
$$

The common phase drops out of products with the conjugate test function. Expand $V(t)=\sum_k V_k e^{ikt}$. Only odd $k$ with $|k|\le 2\max(N+1,M)-1$ occur and the displayed phase convention gives real Fourier coefficients. For dependence $e^{-i\omega t}$, the retarded part of the Hamiltonian response is

$$
 \chi(\omega)=\sum_k\frac{B_k}{\omega-k},\qquad
 B_k=\left\langle \overline{V_k}V_k^T(kZ-I_X)\right\rangle .
$$

Both frequency signs are kept. A signed factor of each real symmetric residue realizes the same causal time evolution as in the [scalar comparison](selection_joint.md#let-the-rays-respond-rather-than-reassigning-their-weights). With zero initial ray perturbation, the response to an impulse at earlier delay $s$ is $-i\sum_k B_k e^{-iks}$. In this convention the matrices contain the actual optical intensity and no extra factor of $\gamma$.

## Include the direct metric variation

At fixed canonical data the square root through second order is

$$
 1-\tfrac12L(v,v)+\tfrac14v^TL^2v-\tfrac18L(v,v)^2 .
$$

Thus the direct Hamiltonian matrix $K$ has only

$$
 K_{h_j q}=\langle I\overline{V_{h,j}}V_q\rangle,\qquad
 K_{qq}=\left\langle I\left(\tfrac12|Tv|^2-\tfrac14|T(v,v)|^2\right)\right\rangle
$$

and the conjugate entries. Here the orbit average includes phase. The shift enters linearly at fixed covector. For $U=-i\dot z-5Xz$ one finds
$4|Tv|^2=(1-y+(1-5y)^2)Y^2+(1-y)|U|^2$.
The full optical response to the geometry is $K+\chi(\omega)$, with no refit of the stationary population.

## Checks on the signs and the two axes

For uniform $I=3/(2\gamma)$ and $\mathcal N=\langle T^*:T\rangle=5/8$, isotropic second and fourth moments give $\gamma K_{qq}=\mathcal N/5$ and $\gamma (B_{\pm1})_{qq}=\pm\mathcal N/10$. There are no other shear poles. At $\omega=is$ the combined shear entry divided by the reference inertia $\mathcal N/(4\gamma)$ is $4s^2/[5(s^2+1)]$. This reproduces the earlier two-quadrature flow reaction and vanishes at zero frequency. Omitting the direct metric variation would change that static result.

The stored population satisfies $I(Y,X)=I(-X,-Y)$. Exchange the two coordinate planes and use the exchanged radial frame. Velocity reversal changes $k$ to $-k$, leaves the scalar and tensor contractions even and reverses the shift contractions. For $D_\pm$ diagonal with $+1$ on lapse and shear and $-1$ on shifts, the exchanged residue satisfies $B'_{-k}=-D_\pm B_kD_\pm$. The response at $-\bar\omega$ is therefore the conjugate response at $\omega$ with the two shift signs applied. Independent angular translations supply each real phase. These identities use the stationary opposed pair. A state lacking that exchange symmetry would need the two orbit populations separately.

A further static check is that $K_{h_j q}$ cancels the direct lapse–shear coefficient from the charged and electromagnetic stress. Their sum vanishes because the total equilibrium has zero shear. At six higher lapse profiles the numerical residual is below $10^{-11}$ in optical units.

The tests recover the prior dipole-inclusive lapse matrices, verify the velocity reversal rule, and compare all entries of the response to an impulse with an independent local position and sky integral. That calculation traces rays backward over a fixed delay, differentiates the local contractions along the trajectory and uses no orbit Fourier interpolation. A separate local integration of the direct Hessian checks the spatial metric convention. This is a collisionless linear calculation on the smooth comparison, with no added material reflection or occupation source.
