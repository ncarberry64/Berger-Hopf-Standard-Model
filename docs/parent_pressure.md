# What the charged state pushes on

[Parent motion](BHSM_MOTION.md) · [Charged modes](passage_modes.md) · [Shared scalar](shared_higgs.md) · [Calculation](../src/bhsm/systems/parent_pressure.py) · [Tests](../tests/test_systems_parent_pressure.py)

**Moving energy between matter and the field changes the push on the parent even at a fixed radius.** In the [saved tau example](BHSM_PASSAGE.md) at initial scale 1, a unit of heavy-state probability and a unit in the first field channel cost the same free energy at the first match. They have different radius and scalar derivatives. These derivatives give the mechanical response of the evolving state.

## The two work terms

Let $r=R/R_i$, $s=v/v_0>0$, $z=\log r$, $u=\log s$ and $A=vR$. The charged projection takes $\alpha=\alpha_i r^6$, $m=A^2/4$ and $\beta=\alpha/m$. Thus
$$
 x=\log A,\qquad l=\log\beta,\qquad
 dx=dz+du,\qquad dl=4dz-2du .
$$
At each evaluation the path reference for $A$ is $sv_0R_i$, with unchanged $\alpha_i$. This gives the instantaneous $A$ and $\beta$ and keeps $r$ equal to the geometric radius ratio. A scalar change at fixed radius changes the load without changing the proper clock.

Write the conformal Hamiltonian as $h=\sum_k h_k$ in the [saved five sectors](passage_cycle.md). The integrated proper energy operators are $B_k=h_k/r$ in units $R_i^{-1}$. The real skew matrix $G$ in the [moving frame](passage_modes.md#transport-of-the-field-basis) is the connection per unit $z$ at fixed scalar. Only the load changes the shape of those modes. A common kinetic rescaling cancels from the skew part, giving the connection $G\,dl/4$. In conformal time,
$$
 \dot\psi=-ih\psi-(\dot z-\dot u/2)G\psi.
$$
For any operator $B$ this adds $(\dot z-\dot u/2)\langle[G,B]\rangle$ to the derivative of its expectation. Define
$$
 C_k=4\partial_l h_k+[G,h_k],\qquad
 \Pi_k=\frac{h_k-\partial_x h_k-C_k}{r},\qquad
 F_k=\frac{-\partial_x h_k+C_k/2}{r}.
$$
Here $\Pi=3pV$ is the **integrated spatial trace** for isotropic variation and $F$ is conjugate to $\log s$. The source conjugate to $s$ is $F/s$. The expectation evolution is
$$
 \frac{d}{d\tau}\langle B_k\rangle
 =i\langle[h,B_k]\rangle-\dot z\langle\Pi_k\rangle-\dot u\langle F_k\rangle .
$$
The first term sums to zero because $\sum_k B_k=h/r$. The other terms have opposite signs in the parent and scalar energy budgets. A positive $\Pi$ means expansion costs this state energy. A constant scalar can have a nonzero force while doing zero work. The connection affects both forces and contributes no separate stored energy. This variation is restricted to a round scale and real scalar. It does not determine individual directional pressures, local currents or the junction stress.

## Differentiate the entire projected Hamiltonian

Use the notation of the [mode calculation](passage_modes.md). The free charged-lepton energy $e_i=\sqrt{9/4+Y_i^2 A^2/2}$ has $e_{i,x}=Y_i^2 A^2/(2e_i)$. It contributes $9/(4e_i r)$ to the trace and $-e_{i,x}/r$ to the scalar force. Every massless spectator contributes its full energy to the trace and zero scalar force.

For each retained charged field frequency $q_j$ put $y_j=q_j^2$ and write $w_j$ for its loaded boundary fraction. The exact finite radial problem gives
$$
 y_{j,l}=-w_j(y_j-3),\qquad q_{j,l}=y_{j,l}/(2q_j).
$$
Its pure-mode trace is $(q_j-4q_{j,l})/r$. A coherent superposition also feels off-diagonal entries $-G_{ij}(q_j-q_i)/r$. The whole field obeys $\Pi_{\rm field}=B_{\rm field}-2F_{\rm field}$, while free matter obeys $\Pi_{\rm matter}=B_{\rm matter}+F_{\rm matter}$.

### The weight derivative includes the omitted radial modes

Let $\lambda_k,b_k$ be the **full free radial** eigenvalues and traces, $H(y)=\sum_k b_k^2/(\lambda_k-y)$ and $f_*(y)=1/H(y)=3f(y)$. At the loaded pole, $f_*(y_j)=\beta(y_j-3)$ and $w_j=\beta/(\beta-f_*'(y_j))$. Differentiation gives
$$
 \partial_l\log w_j=1-w_j+\frac{w_j}{\beta}f_*''(y_j)y_{j,l}.
$$
To evaluate this without a nearly singular denominator, set $T_{jk}=w_j(y_j-3)/(\lambda_k-y_j)$. Use the pole equation to obtain the diagonal by
$$
 b_j^2 T_{jj}=w_j/\beta-\sum_{k\ne j}b_k^2 T_{jk}.
$$
Substituting $f_*''=2(H')^2/H^3-H''/H^2$ then gives
$$
 \partial_l\log w_j=(1-w_j)
 \left(2w_j-1+2\frac{\sum_k b_k^2 T_{jk}^3}{\sum_k b_k^2 T_{jk}^2}\right).
$$
This uses the saved free radial basis with no new diagonalization. Only the retained modes enter the coherent state. The complete finite basis enters their slopes.

### Vertices, anchor motion and pole subtraction

Let $\sigma_h=1$, $\sigma_a=-1$ and $t_i=3\sigma_i/(2e_i)$. For the saved leg amplitude $d_i$ and signed coupling $V_{ij}$,
$$
 a_i=\partial_x\log d_i=(t_i-1)(t_i+2)/2,\qquad
 V_{ij,x}=a_i V_{ij},
$$
$$
 V_{ij,l}=V_{ij}\left[
 \frac{q_{j,l}}{\sigma_i+q_j}
 +\frac12\left(\partial_l\log w_j-\frac{q_{j,l}}{q_j}\right)\right].
$$
The interaction contribution to $C$ in the matter-to-field block is $4V_{,l}-VG$. Dropping the second term would change the work for a superposition.

For a matter pair $i,k$, set $\omega=\omega_{ik}$, $Z_i=1+\sigma_i\omega$, $D=f_*(\omega^2)+\beta(3-\omega^2)$ and $L=-3\beta d_i d_k/D$. Write $T$ for the entire matched entry, including the local heavy contraction correction. Its frequency-dependent term is $N=L Z_i Z_k$. Write $P_j=V_{ij}V_{kj}/(\omega-q_j)$ and $J=T-\sum_j P_j$ for the regular interaction. Then
$$
\begin{aligned}
 J_{,x}={}&(a_i+a_k)J+\omega_{,x}\left[
 L(\sigma_i Z_k+\sigma_k Z_i)
 -N\frac{2\omega(f_*'(\omega^2)-\beta)}{D}
 +\sum_j\frac{P_j}{\omega-q_j}\right],\\
 J_{,l}={}&N\,\frac{f_*(\omega^2)}{D}
 -\sum_j\frac{V_{ij,l}V_{kj}+V_{ij}V_{kj,l}+P_j q_{j,l}}{\omega-q_j}.
\end{aligned}
$$
A fixed anchor has $\omega_{,x}=0$. An exit anchor contributes its charged-lepton slope, and two exits use their mean slope. Differentiating the subtracted poles prevents counting their response twice. The implementation factors out the first Neumann denominator when evaluating $f_*$ and $f_*'$ at the anchors.

## Checks on the saved states

The table gives integrated values in $R_i^{-1}$ for the prescribed tau example with initial scale 1 and no extra turn delay. Every row uses the saved complex amplitudes. The total includes the interaction.

| Station | Total $\Pi$ | Field $\Pi$ | Total $F$ | Field $F$ |
|---|---:|---:|---:|---:|
| Launch | 1.060660 | 0 | −1.060659 | 0 |
| After field hold | 1.169533 | 0.646880 | −0.757252 | −0.086756 |
| Arrival at electron match | 0.724841 | 0.368521 | −0.720115 | −0.022998 |
| Turn | 0.712764 | 0.361695 | −0.720863 | −0.021714 |
| After inward field hold | 1.909168 | 1.207570 | −0.244273 | −0.162228 |
| Finish | 4.758507 | 3.284508 | −0.420695 | −0.357570 |

The audit checks 100 archived complex states at 18 distinct points across four paths. It verifies their probabilities, field coherence and proper energies. The largest change to the integrated trace from omitting the moving frame is 0.010336, at the finish of the example above.

At each point the audit varies the two coordinates separately, conjugating the shifted energy by the local frame exponential. Freezing the connection at the center gives the correct first derivative. A symmetric fourth-order difference with spacing 0.001 agrees with both analytic matrices to absolute error below $2\times10^{-9}$ entrywise and below $10^{-11}$ in the interaction. The [independent tests](../tests/test_systems_parent_pressure.py) also differentiate the complete loaded eigenvectors and integrate both work terms plus all five internal transfers along a path with changing scalar and radius. These checks test the projection and its numerical implementation. They do not select a physical parent history or bound omitted physical sectors.
