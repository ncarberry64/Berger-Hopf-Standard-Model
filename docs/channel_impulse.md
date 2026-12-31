# What returns after a scalar impulse?

[Charged channels](BHSM_CHARGED_CHANNELS.md) · [Calculation](../src/bhsm/systems/channel_impulse.py) · [Tests](../tests/test_systems_channel_impulse.py) · [Incoming states](../artifacts/systems/encapsulation_history.json)

**Delayed response changes the relative importance of the tau.** The tau response is positive at the first return and negative at the second. Integrating the first two trips favors the tau much more than the stationary pressure calculation did. Even that change fails the joint mass test below.

## One input direction per occupied family

Use the [two charged vertices](../theory/ae31_c2_lepton_composite_mixing_structure.md). In the coordinates of the [earlier response study](encapsulation_channels.md), let $v_f=(1,t_f)^T$ with $t_f=Y_f/Y_\tau$. For a common spatial profile and real scalar perturbations $\delta h=(\delta a,\delta b)^T$, the occupied family sees $M v_f^T\delta h$. Here $M$ exchanges the two spatial rows $u,d$ of the normalized column $c$. The pair's conjugate scalar observable is

$$
 S_f=2 c^\dagger M c=4\,\mathrm{Re}(u^\dagger d).
$$

As long as the evolution preserves this family and the two probes enter only here, the retarded variation of $v_f S_f$ factors as $v_f\chi_f(t,s)v_f^T$. The input $(-t_f,1)^T$ is invisible to this column even after the surrounding fields respond. The two-dimensional sum below compares independent preparations. It does not describe simultaneous occupations or a full quantum scalar propagator.

Only the electron continues the original formation trial. The muon and tau retain the [preparation work at 1152](encapsulation_rows.md). At the cut after trip 1154 leave every incoming ray, material momentum, strain and Maxwell datum intact. Apply a short scalar impulse of area $\theta$ in the visible direction. The exact jump in the column is

$$
 c_\theta=(\cos\theta-iM\sin\theta)c .
$$

The scalar is unchanged immediately. Charge and the improved angular sources are unchanged because their bilinear matrices have equal blocks on these rows. The magnetic source and stress can change. To compute the work, keep the charged energy, the coupling to the instantaneous strain and the constrained angular energy. Other energy terms cancel across this cut. The angular source is fixed, and the varying terms are quadratic in the column. With $H$ the energy at the cut, the sinusoidal dependence gives

$$
 H(\theta)-H(0)=-\dot S_f(0)\sin(2\theta)/2
               -\dot\chi_f(0^+)\sin^2\theta/2,\qquad
 \dot\chi_f(0^+)=2[H(0)-H(\pi/2)].
$$

Indeed $dH/d\theta=-\dot S_f$ by the Hamiltonian variation at fixed other data. The implementation checks both derivatives using exact rotations by $\pm\pi/4$, then verifies the energy jump against the full returning budget. The impulse is an external probe. Its signed work is separate from subsequent pressure work, angular work and mixing.

## Two new trips

Evolve each sign of the impulse with the [existing moving layer](../src/bhsm/systems/preparation_history.py). The first new departures reenter during the second trip. No pre-1154 trajectory is reintegrated. With $T=2\pi$ in optical time, calculate $\chi_f(t,0)$ by centered differences, with the cut as time zero.

| Preparation | Initial slope | At $T$ | At $2T$ | Integral to $T$ | Integral to $2T$ |
|---|---:|---:|---:|---:|---:|
| Electron | 31.34873 | −0.22935 | −0.46987 | 0.000729 | 0.002803 |
| Muon | 31.34863 | −0.20574 | −0.42303 | 0.001132 | 0.003329 |
| Tau | 28.40287 | 2.34315 | −2.60009 | 1.205971 | 2.105456 |

The outgoing spline uses the inherited 384 cells per trip. The time solver uses relative tolerance $10^{-10}$. Halving the impulse from $10^{-4}$ to $5\times10^{-5}$ changed the sampled derivative by less than $2.1\times10^{-8}$. The two-trip Simpson integral changed by less than $1.4\times10^{-6}$ on subsampling every other knot. This checks quadrature on the same solution. The stored trace takes every eighth knot, 48 intervals per trip with both endpoints. The largest norm discrepancy is below $2.8\times10^{-9}$, angular discrepancy below $8.1\times10^{-14}$, and work and budget discrepancies below $5.1\times10^{-11}$. These are numerical checks on the retained model.

## What would a static inverse of this response predict?

Take $w_f=\int_0^{2T}\chi_f(t,0)\,dt$ and $G=\sum_f w_f v_f v_f^T$. For these positive integrals the determinant is $\sum_{i<j}w_iw_j(t_i-t_j)^2>0$. In auxiliary, intrinsic order,

$$
 G\simeq\begin{pmatrix}2.111588&2.105657\\2.105657&2.105468\end{pmatrix}.
$$

Test equal left and right kinetic factors with unchanged tree numerators and a common additive kinetic coefficient plus any signed multiple of $q_f=v_f^T G^{-1}v_f$. Normalization by the tau preserves this affine form. Its nonconstant quadratic in $t$ has center $G_{01}/G_{00}=0.997191$. The earlier [necessary bound](encapsulation_channels.md) was 0.504296 under separate hypotheses. Passing a lower bound does not match both ratios.

After calculating the response, use only the archived comparison masses $p_f$ in tau units. The required kinetic ratios $d_f=t_f/p_f$ interpolate to a quadratic centered at 0.544349. Equivalently,

$$
 R=(q_e-q_\tau)/(q_\mu-q_\tau)=1.131647,\qquad
 (d_e-1)/(d_\mu-1)=3.284839.
$$

No offset or common strength repairs the mismatch. If both predicted mass ratios have fractional error at most $\epsilon<1$, the corresponding kinetic ratio errors are at most $d_f\epsilon/(1-\epsilon)$ in absolute value. The affine identity gives, with $D=|d_e-1-R(d_\mu-1)|$,

$$
 \epsilon\ge \frac{D}{D+d_e+|R|d_\mu}=0.01005945\ldots .
$$

This bound concerns the reported numerical integrals and this time-independent readout. Inverting the integral of a causal response is a diagnostic. It does not invert a kernel depending on both times. An occupied reference that changes in response to the fields, coherent simultaneous occupations, or an energy-dependent pole requires the corresponding full response.
