# Where is the winding when both spins are occupied?

[Parent study](BHSM_PARENT_RESPONSE.md) · [Calculation](../src/bhsm/systems/parent_location.py) · [Checks](../tests/test_systems_parent_location.py)

A basis change among the two occupied states leaves their projector unchanged. Individual spin directions need not agree after that change. Use a relative map for the entire occupied space in a specified rest frame.

## A relative map independent of the occupied basis

Write $A,B$ for the upper and lower two-by-two matrices whose columns are the occupied spinors rescaled by $\sqrt V$. Where they are invertible define
$$
 {\cal U}(A)=A(A^\dagger A)^{-1/2},\qquad T={\cal U}(B)^\dagger{\cal U}(A).
$$
An electromagnetic phase or a local rotation of the spatial spin frame multiplies both matrices on the left and cancels. A spatially constant unitary change of occupied basis conjugates $T$. On the spatial three-sphere $\det T$ has a continuous square root. The lift $Q=T/\sqrt{\det T}$ lands in $SU(2)$. The two choices differ by the antipodal translation and have the same degree. The region
$$
 {\cal D}=\{|\operatorname{tr}T|^2\le2\}
$$
is the preimage of group angles $\pi/4\le\theta\le3\pi/4$ for either choice. The integral of the pullback of unit-normalized group volume there is **degree times $1/2+1/\pi$**, by integrating $2\sin^2\theta/\pi$ on the interval. The formula follows by smooth approximation of the indicator and the degree identity. It is a signed integral. It does not require the pullback to have one sign. No electromagnetic connection correction is needed for this relative map.

## The compensated lowest level

For the [two-spin construction](parent_recoil.md), use the plus frame with $W=U_+^\dagger U_-$ of degree $-1$. The comparison matrices are $A=uI+vW$, $B=wI+tW$ in the [saved notation](finite_state.md). The first is dominated by its $W$ term and the second by its constant term. Both minimum singular values exceed $\mu_0/25$. Shrink the subdominant terms to obtain degree $-1$. Through eight periods of the displaced solution the two-column operator error is at most $e=1.5(0.06)\delta$, with $\delta\le10^{-4}$. This preserves rank during linear interpolation and hence the degree.

Let $a,b$ be the normalized positive-spatial-sign rest components, $z=|a|^2-|b|^2$, $\lambda=\arg(ab)$ and $\rho=\sqrt{1-d^2}$. For an eigenvalue $e^{is}$ of $W$, $s=\pm\chi$, the relative phase is the argument of $(u+ve^{is})(w+te^{is})^*$. Twice this product after removing the common phase $\arg a-\arg b$ is
$$
 \sqrt{1-z^2}+\rho[\cos(\lambda-s)+iz\sin(\lambda-s)] .
$$
The cancelling angle is $s=\lambda+\pi$. Fold it to $\chi_* =|\arg(-ab)|$ in $[0,\pi]$. Outside $|\chi-\chi_*|<L=4\mu_0$ both eigenvalues are at least angular distance $L$ from cancellation. The ratio of the imaginary part to the real part is bounded in absolute value by
$$
 \frac{2\mu_0/L}{1-\mu_0^2/(1-\cos L)} .
$$
Here the real part is positive, $|z|<\mu_0$, and $|\sin r|/(1-\cos r)\le2/r$ for angular distance $r\le\pi$. Each singular value squared is at least $0.48(1-\cos L)$ from the two summands' magnitudes. Hence each exceeds $1.9\mu_0$.

For invertible matrices $A,C$, the norm difference of their unitary polar factors is at most $2\|A-C\|/(\sigma_{\min}(A)+\sigma_{\min}(C))$. Set $D=I-{\cal U}(A)^\dagger{\cal U}(C)$ and expand $|A|D+D|C|$. The two terms on the right each have norm at most $\|A-C\|$. Integrating between the contracting exponentials of $-|A|,-|C|$ gives the bound. Perturbing both blocks adds at most $4e/(3.8\mu_0-e)$ to the distance from a common scalar unitary. The sum with the phase bound is below $0.6$. Both eigenvalues after rotation then have real parts above $1-0.6^2/2$, excluding the trace region.

The shell volume fraction is at most $4L/\pi$ by the spherical measure. Each occupied probability density is below $2.02$ times the mean. Consequently $\mathcal D$ carries less than **0.5%** of the occupied probability, including under a constant change of occupied basis.

## Compare with the signed charge

At positive displacement the free signed density is a dipole with amplitude between $0.99\delta$ and $\delta$. Its mean absolute value is the amplitude times $4/(3\pi)$. Apply the [integrated error comparison](parent_transport.md) to four legs. Each leg's root mean square error divided by $\delta$ is bounded by the positive series with $a=1.5/1800$, $b=18/900$, $c=18/600$. The free transverse source vanishes here. These constants use the norm ceiling $1.5$ and combined density or current difference at most 12 times the maximum leg error. Through eight periods the bound is below $0.01$. The mean absolute signed charge density in units $|q|/V$ therefore exceeds $0.30\delta$. The pointwise density is at most $(1+12\cdot0.06)\delta$. Multiplying by the shell volume bounds the fraction of integrated absolute signed charge in $\mathcal D$ by **1.4%**.

The integral of signed charge over the entire sphere is zero, so it cannot be used as a denominator. At exact screening even the integrated absolute difference vanishes and only the probability comparison applies. The shell moves. This diagnostic locates changes in orientation. It does not identify a material boundary or a measured electron radius.
