# Does the charge of a linked spinor produce the field it needs?

[Electromagnetic coupling](BHSM_KNOT_COUPLING.md) · [Saved seed](hopf_zero.md) · [Calculation](../src/bhsm/systems/knot_inverse.py) · [Independent checks](../tests/test_systems_knot_inverse.py)

**Even if its overall strength could be chosen freely, a current proportional to the saved flat spin texture would miss at least half the required magnetic field in relative spatial norm.** Allowing arbitrary local strength along the texture still leaves at least $2/\sqrt{19}\simeq46\%$ error. The numerical size of a single normalized charge current is a stronger constraint.

These conclusions concern the specific flat, positive-hand Hopf profile in the [earlier minimum calculation](hopf_zero.md#can-a-field-gradient-define-the-local-boundary). They do not classify all knots. Here we solve the reverse electromagnetic problem in flat space with no external field, no displacement current and constant stiffness $Z>0$. The spinor gives a candidate source. Making that spinor persist is a separate task.

## Invert the actual current

Use $\hbar=c=1$, physical coordinate $X$, width $L>0$, $r=X/L$, $d=1+r^2$ and spin axis $e_z$. Let $b=q B_{\rm req}$ be the signed field required for the spatial zero mode. At unit width its potential and unit field direction are

$$
 u=\frac{(1-r^2)e_z+2r z+2 e_z\times r}{d},\qquad
 A=\frac{3u}{d},\quad b_1=\nabla_r\times A=\frac{12u}{d^2}.
$$

At general width $b(X)=b_1(r)/L^2$ and the normalized density is $n(X)=1/(\pi^2L^3d^2)$. Retain the same two-component spin direction $u$ in both Weyl legs. Their signed velocity weight $v$ is the difference of chiral probabilities, $|v|\le1$. The prescribed current is

$$
 j=qv n u=\frac{qv}{12\pi^2L}b .
$$

At spatial rest for the massive state $v=0$. A constant nonzero $v$ gives a conserved test current by $\nabla\cdot b=0$. It does not by itself give a stationary solution with the electric potential included.

The [saved transform](knot_spacing.md#a-vector-overlap-including-the-sense-of-twist) has positive curl helicity at each nonzero wave vector, $i k\times\widehat b=|k|\widehat b$. With $p=L|k|$, the finite-energy solution of $Z\nabla\times B_s=j$ and $\nabla\cdot B_s=0$ is therefore

$$
 q\widehat B_s=\frac{g}{p}\widehat b,\qquad
 g=\frac{q^2 v}{12\pi^2 Z}.
$$

A change of overall strength cannot undo the different weights of long and short wavelengths. The normalized spectral measure for $\|b\|_2^2$ is proportional to $p^4 e^{-2p}dp$. Its first two inverse moments are $1/2,1/3$. Consequently

$$
 \frac{\|qB_s-b\|_2^2}{\|b\|_2^2}=1-g+g^2/3
 =\frac14+\frac{(g-3/2)^2}{3}.
$$

The minimizing gain is a mathematical lower-bound device. No value is selected from data. In position space the solution is $q B_s=(g/L^2)A_T(r)$ where

$$
 A_T=A+3\nabla_r[z f(|r|)],\qquad f(t)=\frac{t-\arctan t}{t^3},\quad f(0)=1/3 .
$$

Indeed $\nabla\cdot A=6z/d^2$ and $\Delta(zf)=-2z/d^2$. Using $A$ itself as the generated field would violate Gauss's law for magnetism. The tests differentiate the corrected field and integrate the squared error in position space.

## The changing far field

The [held seed](hopf_bending.md#reverse-the-field-equation) falls as $|X|^{-4}$. For the generated field the leading term instead is

$$
 A_T(r)=|r|^{-3}\left[
 \frac{3\pi}{2}(3\hat r_z\hat r-e_z)+6e_z\times\hat r
 \right]+O(|r|^{-4}).
$$

The poloidal dipole coefficient in $B_s$ corresponds to $\mu_z=qvL/2$. The same axial value follows from $\frac12\int (X\times j)_z\,d^3X$ using $\int_0^\infty t^4(1+t^2)^{-3}dt=3\pi/16$. The toroidal tail has the same order as the poloidal part. For nonzero $v$, the integral of $|X\times j|$ diverges logarithmically, so this is not a compact source with an ordinary dipole as its complete leading field. Only the axial projection is absolutely integrable. Matching a Dirac moment magnitude $|q|/(2m)$ in that projection would require $mL|v|=1$. This would still leave the field mismatch and the preparation problem.

## Changing the gain along the field lines

Any steady gain obeys $b\cdot\nabla v=0$. A stronger obstruction requires only that the source be parallel to $b$ pointwise. Scale to $L=1$ and define

$$
 Y_2=-2r\times b_1,\quad Y_1=dY_2,\quad C_i=\nabla\times Y_i.
$$

For any finite-energy field $F$ with curl parallel to $b_1$, integration by parts gives $\langle F,C_i\rangle=0$. This also holds for distributional alignment tested against compact cutoffs of $Y_i$. The derivative of the cutoff at radius $R$ times the slowest tail $Y_1=O(1/R)$ has $L^2$ norm $O(R^{-1/2})$. The test therefore extends to the full space.

Direct integration gives

$$
 \frac{\langle C_i,C_j\rangle}{\pi^2}=
 \begin{pmatrix}768&168\\168&108\end{pmatrix}=G,\qquad
 \frac{\langle C_i,b_1\rangle}{\pi^2}=\binom{48}{18}=a,\qquad
 \|b_1\|^2=18\pi^2 .
$$

The tests reproduce these constants by exact cylindrical integration. The projection onto the two excluded directions has squared relative norm $a^TG^{-1}a/18=4/19$. This supplies a lower bound for every aligned current, including one strengthened by an arbitrary amount. The bound need not be optimal.

## Allow any current direction consistent with a normalized charge

For $N$ total absolute occupation of normalized Dirac legs of charge magnitude $|q|$, the causal bound is $\int |j|\le |q|N$. It follows by projecting onto any unit direction, since the corresponding Dirac velocity operator has eigenvalues $\pm1$. Deficit contributions count in $N$ with positive weight. Countercurrents from a host or applied field would require their own terms.

**Exact source demand.** In dimensionless cylindrical coordinates $(\rho,\phi,z)$ the required curl magnitude is $24\sqrt{4+\rho^2}/d^3$ at $L=1$. Its integral is scale independent. Integrating in $z$ first and changing variables to $t=(1+\rho^2)^{-1/2}$ gives $18\pi^2\int_0^1 t\sqrt{1+3t^2}dt=14\pi^2$. Thus exact support requires $N\ge14\pi^2 Z/q^2$. If every leg has density $n$, the pointwise bound at the center strengthens this to $N\ge48\pi^2 Z/q^2$. Neither condition suffices.

**Approximation bound.** For a signed potential $A'$ of $b$,

$$
 \langle qB_s,b\rangle=\frac qZ\int j\cdot A',\qquad \|b\|_2^2=18\pi^2/L .
$$

At unit length choose $A'=A-\nabla[3z/(2d)]$. Its squared norm is $9[(9r^2+1)d-4z^2]/(4d^4)$, with maximum $243/64$ on the equatorial circle $|r|=1/\sqrt3$. On that circle the potential is tangent and its average along the circle is fixed by the flux, so no smooth gauge reduces the maximum. Restoring $L$ gives

$$
 \frac{|\langle qB_s,b\rangle|}{\|b\|_2^2}
 \le\frac{\sqrt3\,Nq^2}{16\pi^2 Z}.
$$

The relative norm error is at least one minus this ceiling. For a shared density $n$ one instead uses $|A|=3/(Ld)$ and $\int n/d=1/4$, improving the projection ceiling to $Nq^2/(24\pi^2 Z)$. A fully chiral aligned current attains the latter projection. With one leg the arbitrary-density error floor is 0.99931 for the [structural test](hopf_zero.md) at $q^2/Z=1/16$ and 0.99899 for the separate low-energy electromagnetic example $q^2/Z=4\pi\alpha$ using [CODATA 2022](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=45). Both are dimensionless, independent of width. These are necessary tests of the proposed source, not estimates of a missing population in nature.

## Test the new fields against the saved materials

The [earlier titanium test](titanium_spectrum.md) used the held fields. Supplying the current changes the overlap. For equal widths and the same spatial hand the factors $1/p$ on the two fields remove the $p^2$ in the spectral product. Let $u$ now denote the **scalar** separation divided by $2L$. The normalized trace over three directions becomes $f=(1+u^2)^{-2}$ by Fourier inversion of $e^{-2p}$. The resulting log slope $-d\log f/d\log u=4u^2/(1+u^2)$ stays below four. The [mixed Ti site fit](spin_spacing.md) needs at least 10.36 at the indicated reference distance even at its slow endpoint. The mismatch applies if the scalar overlap directly controls continuous exchange with fixed width and gain.

For the symmetric overlap tensor let $l,t$ be its longitudinal and transverse components. Transversality gives $u l'+2(l-t)=0$, while $l+2t=3f$. Thus

$$
 l(u)=\frac{3}{u^3}\int_0^u x^2 f(x)\,dx
 =\frac{3}{2u^3}\left(\arctan u-\frac{u}{1+u^2}\right),\qquad t=(3f-l)/2 .
$$

Try the same projected splitting comparison with this new tensor plus an independently scaled point dipole. For squared in-plane field fraction $1/2\le p\le1$ and squared angular factor $\eta$, the overlap projection is $t+p\eta(l-t)$. The dipole has angular dependence $1-3p\eta$. Both amplitudes are arbitrary signed constants, without an extra offset at each distance.

Use the two far points in [the saved spectrum](../artifacts/systems/materials.json) to determine the far angular line $Y(\eta)$, centrally $52.5-117\eta$ MHz. Vary both labels by the same **independent** ±20 MHz stress allowance used before. Linear interpolation between the measured angles bounds $|Y(1/2)|\le26$ and $|Y(1/(3p))|\le45.5$. The latter angle removes the dipole and fixes the scalar part of the far overlap. Let $a=3/\sqrt{13}$, $R=a^{-3}$ and $u$ be the far separation in units of $2L$. Subtract the far value multiplied by $R$ from the short label at $\eta=1/2$. With $Dg=[g(au)-R g(u)]/f(u)$ one obtains

$$
 Y_{\rm short}=R Y(1/2)+Y(1/(3p))
 \left[(3/2-3p/4)Df+(3p/4-1/2)Dl\right].
$$

Since $1\le f(au)/f(u)\le a^{-4}$, $|Df|\le\max(R-1,a^{-4}-R)$. In $Dl$ the integral from zero to $au$ cancels. The remaining interval gives $|Dl|\le3R\int_a^1 v^{-2}dv=3R(a^{-1}-1)$ using $f(vu)/f(u)\le v^{-4}$. The coefficients have magnitudes at most $9/8,1/4$. With $6/5<a^{-1}<601/500$ these bounds give **less than 95 MHz** in magnitude at the short bond, against **at least 900 MHz** in the stressed [Fig. 2b labels](https://arxiv.org/pdf/1712.04082#page=4).

Thus even the revised field fails this direct transfer. The comparison does not test a fully interacting carbon or Ti state. It permits neither a site-dependent host current nor a new exchange term. Material response, occupations and the field supporting the proposed knot have to be obtained jointly.
