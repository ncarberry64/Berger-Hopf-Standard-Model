# Second-order pressure and momentum supplied by the passing paths

[Timing study](BHSM_TIMING.md) · [Calculation](../src/bhsm/systems/timing_pressure.py) · [Tests](../tests/test_systems_timing_pressure.py)

The two first angular motions force the mean, both second harmonics, and both mixed harmonics. The following coefficients record the **path contribution** to the next geometric equations in the same phase and amplitude convention as the timing calculation. The charged and electromagnetic terms, gravitational self-interaction and the linear response to the new geometry still have to be included in that solve.

## Derive the optical rows

At a fixed reference covector with unit direction $v$, let $Q$ be the first shear, $h$ the lapse perturbation, $\beta$ the shift and $I=I_0+I_1+I_2$ the optical brightness through second order. Products in this section are angular convolutions, with conjugates included. The [Hamiltonian](coupled_rays.md) uses $L=\sqrt{v^T\exp(-Q)v}$ and $H/P=(1+h)L-\beta\cdot v$. Writing $u=Qv$ gives
$$
 L_1=-v^T u/2,\qquad L_2=u^T u/4-L_1^2/2 .
$$

The lapse row is $E_2=I_2+I_1 L_1+I_0 L_2$. The shift row is $-I_2v$ since canonical momentum is held fixed in the metric variation. Use $F=I(1+h)/L$, so $F_1=I_1+I_0 h-I_0 L_1$ and $F_2=I_2+I_1 h-F_1 L_1-I_0 L_2$. Differentiating the exponential with respect to a symmetric test strain gives the Hamiltonian derivative
$$
 T_2=\frac12\operatorname{sym}\left[-F_2 vv^T+F_1vu^T-
 \frac{I_0}{6}(2v(Q u)^T+uu^T)\right].
$$
In this sign convention the physical stress contribution at zero strain is minus twice the strain derivative. As a check, a pure trace strain multiplies $L$ by its inverse half-exponential, giving $\operatorname{tr}T_2=-(E_2+h E_1)/2$. The solver checks this identity before spatial integration. A finite matrix exponential derivative independently checks the direct lapse and pressure terms.

The return to the first $\phi$ harmonic only needs one of the two second harmonics. For the missing $(0,2)$ source the same transport operator acts on the $(0,1)$ pair at frequency $-2\bar\omega_\phi$. Comparing the two independent doubles checks conjugation, reversal of momentum, exchange of planes and radial parity.

## Read the saved profiles

Each profile array has dimensions $5\times7\times8\times2$, in the following order.

1. The angular numbers are $(0,0),(2,0),(0,2),(1,1),(1,-1)$. The other coefficients are their real-field conjugates.
2. The seven rows are the population $I_2$, lapse $E_2$, two shifts tested on $K_\phi=\partial_\phi,K_\psi=\partial_\psi$, and three strain derivatives tested on the trace-free parts of $K_\phi K_\phi$, $K_\psi K_\psi$, $\operatorname{sym}(K_\phi K_\psi)$. In the reference frame these two vectors have lengths $\sqrt y,\sqrt{1-y}$. All rows are **unscaled** optical projections. The first row is diagnostic.
3. Radial indices run from zero to seven. Multiply each test by the conjugate of the normalized scalar harmonic from the angular basis, proportional to $e^{i(m\phi+n\psi)}y^{|m|/2}(1-y)^{|n|/2}P_j^{(|n|,|m|)}(2y-1)$. These are regular tests of the sources. They do not span the full set of transverse vector and tensor fields.
4. Each coefficient is a pair containing its real and imaginary parts.

For unit dominant charged coefficient per axis the constant spatial projection of the population change is about $-1.999785$, while the actual lapse row is $-2.016244$. The two constant shift projections are approximately $-1.000074$ and $+1.000074$. Their signs are opposite to the canonical angular momenta. Multiplying the first angular momentum by twice the growth rate recovers the independent torque integral in the [orbit calculation](timing_orbits.md). The corresponding diagonal strain rows are both about $-11.28191$ and the mixed strain row is $+0.06829$. The mean and the two second harmonics carry substantial spatial structure despite cancellation of the integrated angular momenta. These coefficients scale with the squared perturbation amplitude. They are forcing terms and cannot by themselves determine the ensuing change of shape.
