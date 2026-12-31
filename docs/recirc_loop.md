# Recovery with the same paths and a recoiling support

[Study](BHSM_RETURNING_FLOW.md) · [Implementation](../src/bhsm/systems/recirc_loop.py) · [Checks](../tests/test_systems_returning_flow.py) · [Flight at finite rotation](recirc_flight.md)

**The closed angular model forgets an imposed reversal, yet remembers a maintained spatial source.** This section derives that distinction. It uses the [angular constraint](boundary_stream.md) and [passing transport](transfer_rays.md) in a small disturbance limit. The angular part of the parent responds to the flow and acts on it again at each encounter. The seed state, the remaining matter sources and the shape of the support are held fixed.

## Normalize the linear comparison

Keep the previous unit optical chart, a single meridian, and the positive time direction. Write the [saved sky](circulation_streams.md) as $C+\lambda(I-C)$ with $C=1.5/\gamma$. Take first variations at $\lambda=0$, including a face speed of order $\lambda$. All subsequent values are coefficients. At this order only the part odd in $u=p_\phi/E$ and even in $v=p_\psi/E$ feeds the first angular constraint. The second angular field and the even and shear strains have zero coupling to this sector by sign symmetry of the base sky. We retain the two-angle average of the angular field, allowing the population itself to vary around the flight. Extending the same angular constraint to both parity combinations lets the contact feel the entire first-plane shift. This is a projected closure. It drops nonaxisymmetric fields, deformation, charged dynamics and higher orders in the preparation.

Put $Z=4C=6/\gamma$. Use $h$ for the intensity coefficient divided by $\sqrt Z$, $h_0=-u\,{\rm odd}(u^2)/\sqrt Z$ from the saved sky polynomial, $s=\sqrt Z\Omega$ for the speed coefficient and $w=\sqrt Z\omega$ for the angular field. Write $a$ for flight age on $[0,T]$, $T=2\pi$. At the stationary cut the flux per period is the probability measure
$$
 d\nu=\frac{|v_\phi|}{\sqrt y}\,dy\,\frac{d\Omega_v}{4\pi}.
$$
The bulk average $\langle\,\rangle$ uses $d\nu\,da/T$. This follows by tracing each regular ray once around its closed orbit. Fold the two signs of $u$ by odd symmetry. The normalized first-plane symbols and response are
$$
 k_j=\sqrt{2(j+1)}uP_j^{(0,1)}(2y(a)-1),\qquad
 w=A\langle k(h-\xi h_0)\rangle,\qquad
 A_{jj}=\frac{3}{j(j+2)},\quad 1\le j\le J .
$$
Here $k$ is a column. The spatially fixed opposing moment is $-\xi\langle k h_0\rangle$. Using $\xi=1$ is the earlier convention of measuring changes about a balanced source. Setting $\xi=0$ removes just that nonrigid source. It changes neither the prepared population nor the rigid angular inventory. We do not derive a physical agent that maintains $\xi$. The observable from the [previous projection](boundary_stream.md#what-is-measured) is
$$
 D=d^Tw/\sqrt Z,\qquad d=(-8/15,\ 8\sqrt{3/2}/35,\ 16/(35\sqrt2),\ 0,\ldots)^T .
$$
The factor $1/\sqrt2$ relative to the previous two-plane weights projects back onto that same combination. Jacobi orthogonality and the isotropic directional average give $\langle kk^T\rangle=1/3$ times the identity, $\langle ku\rangle=0$ and $\langle u^2\rangle=1/6$.

## Follow one return

Let $\ell=h+k^Tw$ and give the support positive scaled inertia $i=I_{\rm support}/Z$. Use subscripts $-$ for arrivals at $a=T$ and $+$ for departures at $a=0$. The equations are
$$
 \partial_t h=-\partial_a\ell,\qquad
 \ell_+=q\ell_-+(1-q)us,\qquad
 i\dot s=\frac{1-q}{T}\int u(\ell_--us)\,d\nu,\qquad q=1-2\epsilon.
$$
To obtain the first equation, the first-order angular Hamiltonian adds $E k^T\omega$ to free energy. Linearizing free transport about an isotropic occupation $f(E)$ gives a source $E f'(E)\partial_a(k^T\omega)$. Integration with $E^3dE$ gives $-4C\partial_a(k^T\omega)$ for decaying endpoint data. At the cut the conserved energy in the instantaneous face frame is $H-\Omega p_\phi$. The [Doppler term](boundary_echo.md) for reflection is therefore $2(us-k^Tw)$ in normalized intensity. The incident odd part changes sign. Transmission leaves it unchanged. The resulting jump in $h$ supplies the opposite impulse to the support. Using the bare face speed in the Doppler term while omitting the shift would spoil this balance of the perturbation cost.

A first variation uses the unperturbed flights. A change in return time multiplies an already first-order history, since the isotropic base is constant and has no jump. This argument applies on regular paths at fixed finite times, with the linear return equations treated as their own model. It provides no uniform expansion for arbitrarily many finite-speed crossings or for a singular grazing law. The [separate calculation at prescribed rotation](recirc_mean.md) takes the long-time average first.

For $t\ge T$ the actual incident perturbation is
$$
 h_-(t)=h_+(t-T)-\int_{t-T}^t k'(a=T+\tau-t)^T w(\tau)\,d\tau.
$$
For the first interval replace the departure by the prepared data at age $T-t$ and start the integral at zero. The history contains both branches of the previous encounter. There is no independently specified residence time.

## What can survive?

The rigid angular coefficient $\sqrt Z(\langle uh\rangle+i s)$ is conserved. It starts at $-5$ for launch from rest. The second angular label receives no impulse. At a stationary state $\partial_a\ell=0$ and the partial split imposes $\ell=us$. Thus
$$
 s_*=\frac{-5}{\sqrt Z(i+1/6)},\qquad
 w_*=-\xi(A^{-1}+\mathbf 1/3)^{-1}\langle kh_0\rangle,\qquad
 h_*=us_*-k^Tw_* ,
$$
where $\mathbf 1$ denotes the identity. This separates the motion of the whole population from its spatial variation. For equal inertias the rays and support each carry $-2.5$. For every positive inertia the projected $D_*=-0.0004981465185\,\xi$. A rigid motion by itself has zero projection. With $\xi=1$ the saved positive pressure term has coefficient at least $105\eta D_*^2/128=1.71778\times10^{-7}$ up to rounding. This is one contribution to pressure.

At each hit the work received by the support is $\Omega$ times its angular impulse. Its integrated work coefficient is $i(s^2-s_{\rm initial}^2)/2$. This includes work it later gives back. For deviations $(H,S,W)=(h-h_*,s-s_*,w-w_*)$ define the positive quadratic cost
$$
 V=\frac12\langle H^2\rangle+\frac12 W^TA^{-1}W+\frac i2 S^2 .
$$
Multiply the transport equation by $H+k^TW$ and add the support term. Only the cut survives integration by parts, giving
$$
 \dot V=-\frac{1-q^2}{2T}\int(\ell_--us)^2d\nu .
$$
The square measures contrast lost when the two intensities mix. Microscopic energy need not disappear as this contrast falls. The optical work and the variation cost are separate accounts. A physical energy for the supporting material and charged source is still needed.

## Why there is no undamped angular remainder in this linear model

Here is a convergence argument for any fixed finite $J$, $i>0$ and $0<\epsilon<1$. Restrict to the finite span of cut-label functions consisting of $u,h_0$ and the age Fourier coefficients of all $k_j$. This span contains the preparations below and is invariant. Age itself remains continuous. Orthogonal label components simply multiply by $q$ once per traversal.

The characteristic formula gives a causal linear evolution. On each interval of length $T$ the incoming history is known up to the displayed Volterra integral of $w$. The moment equations below close that integral by a finite linear initial value problem. Smooth compatible data give a contraction in the $V$ norm by the cut identity. Such data are dense, since endpoint corrections can be confined to thin layers with arbitrarily small moment changes. Equivalently use $\ell$ as the unknown, related to $h$ by a bounded invertible positive linear part and a fixed source. For data in the generator domain, time derivatives have bounded norm by contraction of time differences. Then $\partial_a H=-\partial_t H-k'^TW$ is bounded in $L^2$. Compactness on the finite age interval for finitely many label components gives a precompact orbit. Every limiting orbit has constant cost, hence vanishing cut mismatch at all times in the trace sense. The same conclusion follows for limits of domain data by the integrated cut identity.

On such an orbit $s$ is constant and $\ell$ is periodic in age across the cut. Projecting onto age modes $m=0,\pm2,\ldots,\pm 2J$ gives a closed finite system, since only these modes occur in $k$. It conserves a positive norm under the free periodic boundary condition, so its time dependence is a finite sum of harmonics. The other age modes translate freely with period $T$. Consider any nonzero temporal frequency $n>0$, writing its amplitudes with time factor $e^{int}$. The cut value of $\ell$ at this frequency must vanish.

* For noninteger $n$, integrate $(\partial_a+in)\ell_n=in k^T w_n$ from cut to cut. The result requires $\int_0^T e^{ina} k^T w_n\,da=0$ at almost every label. At fixed regular $(u,v)$ the initial radial phase runs through a full circle with positive density. The radial harmonics $e^{2im a}$ carry distinct phase factors $e^{im\theta}$. Each integral multiplier $(e^{inT}-1)/(i(n+2m))$ is nonzero. Thus every radial harmonic of $k^Tw_n$ vanishes. The bulk norm identity forces $w_n=0$.
* For positive integer $n$, write $p=k^Tw_n$ and denote its age Fourier components by $p_m$. The transport equation gives $(n+m)H_m=-m p_m$ at this time frequency. At $m=-n$ it forces $p_{-n}=0$, so the undetermined resonant $H_{-n}$ makes no contribution to the field inner product. The two signs of each age frequency have equal integrated squared amplitudes by radial reversal of the cut measure. Pairing them in $w_n^* A^{-1} w_n=\langle\bar p H\rangle$ bounds the right hand side above by
$$
 \sum_{0<m<n}\frac{m^2}{n^2-m^2}
  \big(\|p_m\|_\nu^2+\|p_{-m}\|_\nu^2\big)
 \ \le\ \sum_{j=1}^J j |w_{n,j}|^2/3 .
$$
Indeed the factor is at most $m/2$ and only $m=2l$ occurs. Write the weight $l$ as a sum of ones for $b=1,\ldots,l$. For each $b$, the tail $l\ge b$ uses only degrees $j\ge b$ and is bounded by their full bulk norm. The left side of the field identity is $\sum_j j(j+2)|w_{n,j}|^2/3$, forcing $w_n=0$.

Thus the field is stationary. With $\ell$ now translating freely, its constant imposed value at the cut fixes it throughout the orbit. The angular inventory fixes the unique equilibrium. Precompactness then gives convergence, extended by density and contraction. This proves no uniform rate and makes no assertion about convergence in the nonlinear parent. Perfect transmission and perfect reflection remove the strict cut loss.

## Reversal, sign protection and numerical checks

The least cost to move $D$ to zero is $V_0=D_*^2/(2\chi)$ with
$$
 \chi=\frac1{3Z}\sum_j\frac{d_j^2 A_{jj}^2}{1+A_{jj}/3}.
$$
The dual sky direction is $p=k^T(\mathbf 1+A/3)^{-1}Ad/\sqrt Z$. It has no rigid moment and its inner product with a deviation in the cost metric gives the change in $D$. Starting at equilibrium add $-2D_*p/\chi$ to $h$, holding the speed fixed. This reverses $D$ at cost $4V_0$. The comparison is an instantaneous preparation in $L^2$, with the first encounter determined by the incoming trace. Once $V<V_0$ the sign cannot cross again. In the numerical trial the reversal is on the restored side with $V/V_0\simeq0.867$ at one full period. Times saved at a stricter 0.98 threshold are sampled estimates. There is no interval enclosure of the integration error.

To compute the history, let $F$ be a row of cut functions containing $u,h_0$ and the constant, cosine and sine coefficients of the $k_j$. Write $k^T=F e^{Ra}B$ with two by two rotation blocks of frequency $2m$. Let $Q=\int F^TF\,d\nu$ and $G$ be the age average of $e^{-Ra}Qe^{Ra}$. With $M=\langle e^{-Ra}F^T(h-h_0)\rangle$ and $w=AB^TM$ for $\xi=1$,
$$
 \dot M=-R(M+GBw)+T^{-1}\int F^T(h_+-h_-)\,d\nu .
$$
The history integral in the arriving value is $F b(t)$ with
$$
 \dot b=R[B(w(t)-w(t-T))-b],\qquad b(0)=0
$$
using zero past field on the first interval. This avoids discretizing a ray at every spatial point. The implementation integrates each interval separately, passes the outgoing coefficients and field by a quintic interpolant, and keeps both one-sided endpoints. The step in the prepared trace never needs interpolation through a discontinuity.

The cut variables $\sqrt y$, $v_\phi^2$ and the remaining direction angle have uniform measures. The Gram integral uses 24 Gaussian nodes on each unit interval and 48 azimuths. The age harmonics are finite since the [propagated latitude](boundary_stream.md) is a sinusoid plus a constant. The checks compare degrees three and nine, and 160 and 320 history intervals per traversal. Across the sampled launch and reversal runs the respective maximum changes in signal ratio, speed ratio, support work and normalized cost are below $2\times10^{-4}$ and $2\times10^{-7}$. An independent integration backwards over flight age reconstructs every final moment and the cost directly from the last outgoing history. Errors against the time-integrated moments and the cost in threshold units are below $10^{-8}$ and $10^{-7}$. These are numerical comparisons within the stated model.

## If the opposing current is allowed to move

Replace $\xi\langle kh_0\rangle$ by an arbitrary differentiable opposing moment $p(t)$, so $w=A(\langle kh\rangle-p)$. No response law for $p$ is assumed. For the **absolute** version of the quadratic cost,
$$
 {\cal C}=\tfrac12\langle h^2\rangle+\tfrac12 w^TA^{-1}w+\tfrac i2 s^2,\qquad
 \dot{\cal C}=-\frac{1-q^2}{2T}\|\ell_--us\|_\nu^2-w^T\dot p .
$$
The last term is the missing exchange with the supporting source in this normalization. A reciprocal source balance must account for the opposite term. At a fixed angular inventory $L=\langle uh\rangle+is$, minimization over $h,s$ gives the settled values above and
$$
 \min {\cal C}=\frac{L^2}{2(i+1/6)}
       +\frac12 p^T(A^{-1}+\mathbf 1/3)^{-1}p .
$$
The second term is a positive cost for every maintained spatial pattern. If the source is allowed to relax to a minimum of this cost plus an independent differentiable convex cost minimized at $p=0$, and no constraint prevents that motion, the only stationary minimum is $p=0$. This is a necessary check on proposals that use relaxation alone. A conserved pattern, a displaced source minimum or a continuous supply could change the result. A periodic proposal with cyclic $\mathcal C$ must pay exactly the integrated cut loss through $-\oint w^Tdp$. Both statements concern this perturbation cost. The physical energy must be derived when the charged state and material are evolved.
