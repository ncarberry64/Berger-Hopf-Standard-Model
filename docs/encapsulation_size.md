# When does the size return?

[Encapsulation](BHSM_ENCAPSULATION.md) · [Pressure response](forward_tube.md) · [Equation and energy](seed_balance.md) · [Calculation](../src/bhsm/systems/encapsulation_size.py) · [Checks](../tests/test_systems_encapsulation_size.py)

**In the uniform, reflecting comparison, pressure can bound a size error while preserving the wrong size.** Each returning path remembers the displacement at which its population was prepared. A second memory is an undamped collective oscillation. We can calculate exactly which incoming preparations remove both effects in the linear model. No physical contact or source of those preparations is assumed.

## The two memories in the saved trials

Use the same unit optical sphere, the central reflecting tube, the same uniform intensity on both sides and all continuous flight directions. Let $q$ be the uniform displacement away from the original tube, with a common infinitesimal factor suppressed. Positive $q$ means expansion of the inside. Take $q(0)=1$, $v(0)=\dot q(0)=0$, with no initial radiation perturbation. The previously [saved size load](../artifacts/systems/forward_pressure.json) per unit intensity is $A\simeq2.617631951468$. Put $\lambda=IL/\sigma$ as in the [first angular test](seed_balance.md).

| $\lambda$ | Response to the initial displacement | Long-time mean of $q$ | Persistent cosine amplitude | Least incoming norm squared for return |
|---:|---|---:|---:|---:|
| 1 | Grows at rate 0.958811 | Unbounded | — | — |
| 4 | Bounded, angular frequency 1.399543 | 1.61819 | −0.57574 | 24.56105 |
| 16 | Bounded, angular frequency 1.851020 | 1.10559 | −0.08747 | 14.04672 |

The last column changes the launch by supplying an initial perturbation in the surrounding rays. The minimum concerns return of size and speed to zero. The perturbation energy can remain elsewhere. The static threshold is $\lambda_c=4/A\simeq1.528099$. Exactly there the unprepared displacement grows quadratically. The two positive loads above threshold keep the size error **at least as large as at launch** for all times. A temporary extra force on the wall alone cannot correct the long-time mean.

These results concern the uniform change in size only. The [angular bends](seed_balance.md) have different return phases. Neither the numerical $\lambda$ values nor these incoming patterns were extracted from the charged history at trip 1432.

## What an individual flight retains

Use the [same reflection equations and age inner product](seed_balance.md#the-same-moving-surface-launches-and-receives-the-rays) with $(m,n)=(0,0)$. The returns now have no angular phase. Let $e=\pm1$ label the two sides, $\mu$ be the absolute normal direction cosine and $l$ the age on a flight of duration $T=T_e$. Use $d\nu$ for hemisphere measure normalized to a full sphere. Write $F$ for the fractional perturbation in intensity. Then

$$
 \partial_t F=-\partial_l F,\qquad F(0)-F(T)=8e\mu v,\qquad
 \dot v=4q-\lambda d,\qquad
 d=\sum_e\int_+ e\mu^2[F(0)+F(T)]\,d\nu .
$$

The arguments $0,T$ refer to age at a common time. Denote the age mean on each path by a bar. Define

$$
 H=\frac{8e\mu}{T},\qquad C=\overline F-Hq,\qquad G=F-\overline F,\qquad
 \langle F_1,F_2\rangle=\frac14\sum_e\int_+\mu\int_0^T F_1 F_2\,dl\,d\nu .
$$

Integrating transport in age gives $\dot C=0$ separately for every direction. The static coefficient is precisely $\|H\|^2=A=16\sum_e\int_+\mu^3/T\,d\nu$. Put $k=\lambda A-4$ and $b=\langle C,H\rangle$. The conserved twice-energy becomes

$$
 v^2-4q^2+\lambda\|F\|^2
 =v^2+kq^2+2\lambda bq+\lambda\|G\|^2+\lambda\|C\|^2.
$$

For $k>0$ it controls $q-q_*$ with $q_*=-\lambda b/k$. The unprepared launch has $C=-H$, $G(0)=0$ and $q_*=1+4/k$. Completing the square gives $1\le q(t)\le1+8/k$.

To prove the mean even with a finite extra impulse, define the zero-mean functions

$$
 L=8e\mu(1/2-l/T),\qquad M=8e\mu T[1/12-(l/T)(1-l/T)/2].
$$

Here $L$ denotes an age function, distinct from the radius in $\lambda$. The ramp has the unit-speed jump, $L'=-H$ and $M'=-L$. Integrating by parts yields

$$
 P=v+\lambda\langle L,G\rangle,\qquad
 \dot P=-kq-\lambda b,\qquad
 (1+\lambda\|L\|^2)v=P+\lambda\frac{d}{dt}\langle M,G\rangle .
$$

Since the two durations sum to $\pi$, $\|L\|^2=\pi/6$. A force acting only on the wall adds to $\dot P$ and leaves $C$ fixed. After it ends the energy bound for $k>0$ makes $P$ bounded. Time averaging gives the same $q_*$.

At $k=0$ the unit release has acceleration coefficient $a=4/(1+\lambda\pi/6)$. One exact solution has $q=1+at^2/2$, $G=Lv+Ma$, $C=-H$. Subtracting this solution from the actual release leaves $C=P=0$ for the difference. Energy bounds its $G$, and the second identity above then bounds the displacement difference. Thus the initial release has $q(t)=1+at^2/2+O(1)$ even with the full returns.

## The undamped frequency

For complex $s$ of positive real part the [original response](forward_tube.md#how-motion-and-tilt-alter-the-returning-pressure) gives

$$
 D(s)=s^2-4+8\lambda\sum_e\int_+\mu^3 s\coth(sT_e/2)\,d\nu .
$$

The initial unit release has $\widehat q(s)=1/s+4/[sD(s)]$, first for sufficiently large real part. For $k<0$, $D(0)=k$, $D(2)>0$ and $s\coth(sT/2)$ increases on the positive real axis. The resulting unique positive real root is a genuine growth pole.

For $k>0$, use $s=i\omega$. Below the first nonzero free return frequency $2$, each $\omega\cot(\omega T/2)$ is strictly decreasing. The two flight times sum to $\pi$ and hence their cotangents cancel at $\omega=2$. The integral there is finite since $\mu/\sin T$ is bounded. Consequently $D(0)=k>0$ and $D(2i)=-8$. There is exactly one frequency $\omega$ in $(0,2)$ with $D(i\omega)=0$.

The mode with $q=e^{i\omega t}$ has radiation amplitude

$$
 U=\frac{8e\mu i\omega e^{-i\omega l}}{1-e^{-i\omega T}},\qquad
 R+iO=U-H .
$$

$R$ is even and $O$ odd about the midpoint of each flight. Both have zero age mean. For $Q=q-q_*$ the two real quadratures of $(Q,v,G)$ start at $(1,0,R)$ and $(0,\omega,O)$. Conservation gives their common squared energy norm $N=k+\lambda\|R\|^2=\omega^2+\lambda\|O\|^2$. Their projections at launch are

$$
 c=\frac{kQ(0)+\lambda\langle R,G(0)\rangle}{N},\qquad
 h=\frac{\omega v(0)+\lambda\langle O,G(0)\rangle}{N}.
$$

For the unprepared release $c=-4/N$ and $h=0$. For a temporary forcing use the same projection at the time it ends and measure elapsed time from there.

## Why the rest of the local motion fades

This step uses the continuum of directions. A finite list of rays can give additional discrete oscillations. For $k>0$ take the Hilbert norm $k|Q|^2+|v|^2+\lambda\|G\|^2$ on the centered states and use its complexification. Let $B=-\partial_l$ with periodic boundary condition on the zero-mean functions of each flight, with square-integrable derivative in the direct integral. It is skew-adjoint by the periodic Fourier expansion. The equations are

$$
 \dot Q=v,\qquad
 \dot G=B(G-Lv),\qquad
 \dot v=-kQ-\lambda\langle L,B(G-Lv)\rangle .
$$

$G-Lv$ is periodic by the jump condition. The generator is the bounded skew wall matrix $(v,-kQ,0)$ plus $S^*\mathrm{diag}(0,0,B)S$ for $S(Q,v,G)=(Q,v,G-Lv)$. Since $S$ is bounded and invertible, the latter operator is skew-adjoint on the inverse image of its diagonal domain. The full generator thus gives a unitary group, including finite-energy data with unmatched initial traces.

For the unit velocity state the scalar velocity resolvent is $s/D(s)$ by solving the same transport equation with zero initial displacement and radiation. By the spectral theorem its real part at $s=x+iy$, $x>0$, is the integral of $x/[x^2+(y-\eta)^2]$ against the velocity state's positive spectral measure. In the open gap $|y|<2$ the resolvent continues analytically with imaginary boundary values except at the two simple poles just found. At the edges $s=x\pm2i$, $|\coth(sT/2)|\le1/\sin T$ gives the finite limit of the denominator, so neither edge is an atom.

To exclude singular measure elsewhere, write the reciprocal as

$$
 D(s)/s=s+k/s+\lambda\int_{2}^{\infty}\frac{s a^2}{s^2+a^2}\,d\rho(a).
$$

Here $\rho$ is the squared norm distribution of $L$ over absolute flight frequencies. By its periodic Fourier coefficients each pair $j,\!-j$ for $j\ge1$ contributes $8\mu^3 T/(\pi^2 j^2)\,d\nu$ at $a=2\pi j/T$. This also follows by solving the $G$ equation in the periodic basis. All terms have nonnegative real part for $x>0$.

Near **every** frequency $y_0>2$ the first pair alone supplies a density bounded below by a positive constant on a neighborhood. Indeed at the central tube $\cot T=-(1-\mu^2)\cos(2\varphi)/(2\mu)$ on the inner side, with $\varphi$ the azimuth of the two tangential velocities. For sufficiently small positive $\mu$ one can reach $T=2\pi/y_0$ with nonzero azimuthal derivative. Restrict to a small regular patch with $\mu$ bounded away from zero. The real part of the integral over that patch contains the positive kernel $a^2 x/[2(x^2+(y-a)^2)]$. This gives a uniform lower bound on $\operatorname{Re}(D(s)/s)$ near $iy_0$ as $x$ tends to zero. Reflection gives the same result for $y_0<-2$.

Thus the velocity resolvent is locally bounded there. Its positive kernel representation bounds the spectral mass of an interval of radius $x$ by a constant times $x$, proving local absolute continuity. The unit displacement state maps to $-k$ times the velocity state under the generator. There is no centered zero eigenvector since $B$ has trivial kernel. Consequently both wall observables have absolutely continuous spectral measure apart from the two mode atoms. By Cauchy–Schwarz this also holds for their cross measures with any finite-energy launch. The Fourier transforms of the integrable continuous densities tend to zero. Hence

$$
 q(t)=q_*+c\cos(\omega t)+h\sin(\omega t)+o(1),\qquad
 v(t)=-\omega c\sin(\omega t)+\omega h\cos(\omega t)+o(1).
$$

The wall can settle even while energy remains in increasingly out-of-phase flight populations.

## What a preparation must supply

For $k>0$ return of both size and speed to zero is equivalent to $b=c=h=0$. With unit displacement and zero speed this requires

$$
 \langle H,F_0\rangle=A,\qquad
 \langle R,F_0\rangle=-k/\lambda,\qquad
 \langle O,F_0\rangle=0 .
$$

Orthogonality gives the unique minimum in radiation norm,

$$
 F_0=H-\frac{k R}{\lambda\|R\|^2},\qquad
 \|F_0\|^2=A+\frac{k^2}{\lambda^2\|R\|^2}.
$$

This is a target for testing formation. It cannot be inserted as a freely available source. The calculations use the existing static coefficient and three loads. Increasing polar quadrature from 64 to 128 nodes with four times as many azimuths changes the new tabulated entries by less than $10^{-7}$. Direct age quadrature checks the projections. No occupied trajectory was advanced. The proof assumes the original elastic return law and fixed travel geometry. A changed contact, additional stress or moving geometry requires its own invariants.
