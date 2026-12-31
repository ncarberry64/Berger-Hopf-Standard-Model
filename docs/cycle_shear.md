# Which changing pressures can repeat without shear loss?

[Cycle test](BHSM_CYCLE_TEST.md) · [Angular analogue](organize_flow.md) · [Material and strain equations](preparation_dynamics.md) · [Calculation](../src/bhsm/systems/cycle_shear.py) · [Independent checks](../tests/test_systems_cycle_shear.py)

**A lossless repeat permits changing shear pressure.** Both retained shear strains must repeat every optical flight. The degree-two strain must skip two harmonics. The degree-two **pressure** can still contain both, because the degree-zero strain sends an intensity wave through the same rays.

For the two reflected shears alone, the test below is necessary and sufficient given a smooth pressure history. A coupled solution must generate that history from its own charged and electromagnetic state. Nothing here fixes the transparent diagonal modes or proves a complete cycle.

## What the cut can detect

Keep the [continuous flight equations](preparation_dynamics.md#check-energy-and-memory-on-the-way-forward) with raw tensor pressure as in the [unsteered release](organize_flow.md#remove-the-selected-column). Let $a=(a_0,a_2)$ be the two shear displacements in units of $\sqrt\gamma$, $P=(P_0,P_2)$ the corresponding stress derivatives, $r$ the flight age and $T=2\pi$. Use $K$ for the shear symbols and $h$ for their intensity sector. Angle brackets average over both cut labels and age. Then
$$
 \ell=h+K^Ta,\quad \partial_t h=-\partial_r\ell,\quad
 \ell(0,t)=q\ell(T,t),\quad q=1-2\epsilon,\quad 0<\epsilon<1,
$$
$$
 \ddot a+\operatorname{diag}(44/5,244/5)a+\langle K h\rangle
 =-\sqrt\gamma P .
$$
With $g(t)=\ell(T,t)$ the contribution to the loss rate is $2\epsilon(1-\epsilon)\|g(t)\|_\nu^2/T$. Integrating $\ell$ along a flight gives
$$
 g(t)-qg(t-T)=\int_0^T K(r)^T\dot a(t-T+r)\,dr .
$$

The [tensor vertices](../src/bhsm/systems/directional_vertices.py) reduce here to
$$
 K_0=-6\sqrt2\,uv,\quad
 K_2=K_0\,\frac{\sqrt{14}}4(5z^2-1),\quad
 z=b+c\cos(2r)+s\sin(2r).
$$
At the meridian $u,v$ are the angular ray labels, $b=u^2-v^2$, $c=2y-1-b$ and $s=2\sqrt{y(1-y)}v_r$ with $v_r$ the radial direction cosine. The regular labels cover an open set in $b,c,s$ as in the [angular flight argument](organize_flow.md#what-a-repeating-flow-must-do). Away from $uv=0$ divide the six real age columns by $K_0$. They are independent. Up to nonzero factors these are
$$
 1,\quad 5(b^2+(c^2+s^2)/2)-1,\quad bc,\quad bs,\quad c^2-s^2,\quad cs .
$$
The distinct monomials force every identity coefficient to vanish. The face Gram in the original constant, cosine and sine normalization has numerical minimum eigenvalue 0.176576.

Thus the squared norm of the right side bounds below the sum of squares of its six coefficients times the Gram minimum. Those coefficients are the two differences $a_j(t)-a_j(t-T)$ and the cosine and sine integrals of $\dot a_2$ at 2 and 4. The left side squared is at most $(1+|q|)(\|g(t)\|_\nu^2+|q|\|g(t-T)\|_\nu^2)$. This also controls departures from the conditions during a window with small loss.

An exact repeat of the full state with no fresh work has zero loss. On any complete zero-loss history, $g=0$ and both displacements are $T$-periodic. With temporal convention $e^{int}$,
$$
 a_{2,2}=a_{2,4}=0
$$
and likewise at the negative harmonics. The cut sets the entire outgoing trace to zero. Transport from it fixes $h$, so $h$ and both pressures must also be $T$-periodic. This holds even if a longer period was allowed beforehand.

## Which pressure is necessary?

Write $K(r)=\sum_m \widehat K_m e^{imr}$ for age harmonics $m=0,\pm2,\pm4$, using the subscript $j,m$ for both degree and age. For a temporal coefficient $a_n$ put $p_m=\widehat K_m^Ta_n$. Transport and the zero outgoing trace require
$$
 (n+m)h_m=-m p_m,\qquad \sum_m(h_m+p_m)=0 .
$$
Here $h_m$ may also have a free age term at $m=-n$ outside the five harmonics of $K$. For $n=0$ the trace sets $h=-K^Ta_{\rm mean}$. For $n>0$ solve at every $m\ne -n$ and set the remaining homogeneous coefficient to enforce the trace. Exactly at $n=2,4$ the forcing $p_{-n}$ must vanish, as already required by the flight integral.

The age-averaged squares for degree zero and two are $4/5$ each. The degree-two contributions for the mean, the pair $\pm 2$ and the pair $\pm4$ are respectively $8/35,8/21,4/21$. The face average of the degree-zero symbol times the degree-two mean vanishes. Its product with **each** degree-two complex coefficient at 2 and 4 averages to $c_*=\sqrt{14}/105$. To check these numbers take independent uniform $R,Z$ in $(0,1)$ and uniform azimuth $\theta$. The [cut quadrature](../src/bhsm/systems/preparation_waves.py) uses
$$
 y=R^2,\quad u=R\sqrt Z,\quad
 v=\sqrt{(1-R^2)(1-Z)}\cos\theta,\quad v_r=\sqrt{1-Z}\sin\theta .
$$
Odd sine terms integrate to zero. All surviving products are polynomials in $u^2,v^2,v_r^2,y$. The tests integrate these exactly with beta moments and independently integrate the transport equation from the face.

The resulting pressure rules are as follows.

* At zero frequency, $-\sqrt\gamma\,P_{\rm mean}=\operatorname{diag}(8,48)a_{\rm mean}$.
* At positive integer $n\ne2,4$ the free age wave is orthogonal to the vertices. Combining each sign pair gives $-\sqrt\gamma P_n=\operatorname{diag}(D_0,D_2)a_n$ with
$$
 D_0=44/5-n^2,\qquad
 D_2=244/5-n^2-\frac{32}{21(4-n^2)}-\frac{64}{21(16-n^2)} .
$$
* At $n=2,4$ only $a_{0,n}$ remains. Since $K_0$ is constant along a flight, the zero departure trace requires $h=-K_0a_{0,n}e^{-inr}$ at that temporal frequency. Its degree-zero age average vanishes while its degree-two stress is $-c_*a_{0,n}$. Hence
$$
 -\sqrt\gamma P_n=\binom{44/5-n^2}{-c_*}a_{0,n},\qquad
 \boxed{P_{2,2}=-\frac{\sqrt{14}}{504}P_{0,2},\quad
        P_{2,4}=+\frac{\sqrt{14}}{756}P_{0,4}} .
$$

The boxed equations constrain complex coefficients, including their relative phase. If either degree-zero coefficient vanishes, its partner must vanish too. Dropping the homogeneous age term would give the wrong restriction.

## Uniqueness and recovery with a given source

No allowed diagonal entry vanishes at an integer. For $D_2$ check $n=1,3,5,6,7,8$ directly. For $n>4$ it decreases strictly as a function of $n^2$. Its values at 6, 7 and 8 are $13,-767/10395,-136/9$. The seventh harmonic has a strong but finite forced response. At the two exceptions $D_0\ne0$.

Conversely, take any smooth $T$-periodic pressure satisfying the boxed equations. Solve the allowed strain coefficients above, then the age equation with the homogeneous term fixed by the trace. The series converge since the large-frequency stiffness grows quadratically in magnitude and the age forcing has only five harmonics. This gives a unique complete zero-loss shear response. A constant pressure supports only static shear on that branch.

For the **same given pressure** every finite-energy shear solution approaches this response. Subtract it and complete the homogeneous energy square to obtain
$$
 2E=\|\dot a\|^2+8|a_0|^2+48|a_2|^2+\|h+K^Ta\|^2 .
$$
The difference satisfies the unforced dynamics and its energy drops at the cut loss rate. Characteristics and the oscillator give a contraction evolution by successive flights. Outside the six face columns the intensity contracts by $q$ each flight. On their span, for differentiable compatible data, contraction of time differences bounds time derivatives. The transport equation then bounds the age derivative. Compactness on the finite age interval gives precompactness in the energy norm. Each limiting complete orbit has constant energy and zero loss, hence is zero by the pressure test with $P=0$. Compatible smooth data are dense by correcting the two endpoint traces over arbitrarily short age intervals. Contraction extends the convergence to finite energy.

This final argument compares two motions subject to identical pressure. When the charged state responds, their pressure difference can do work. Existence or attraction of a cycle in that coupled system still requires the charged and electromagnetic equations.
