# How the charged components exchange amplitude on the moving surface

[Encapsulation study](BHSM_ENCAPSULATION_RESPONSE.md) · [Motion](../src/bhsm/systems/encapsulation_flight.py) · [Stationary response](../src/bhsm/systems/encapsulation_stationary.py) · [Checks](../tests/test_systems_encapsulation_response.py)

## Which part of the moving geometry changes the mass coupling?

In the [retained spatial basis](../src/bhsm/systems/circulation_moving.py) write the normalized charged column as $(u,d)$. Each row is a spatial spinor. Both belong to the same occupation. The reflected deficit is accounted for by the pair equations. The equal part $V$ and opposite part $D$ of the two diagonal blocks include the returned fields. The [vertices](../src/bhsm/systems/exchange_levels.py) have no other off-diagonal block between these rows. With optical time and $x=m_fR$,

$$
 i\partial_t\binom u d=
 \begin{pmatrix} V+D & x I \\ x I & V-D \end{pmatrix}\binom u d .
$$

The fields depend on the column, the Maxwell data, the parent and its history. At each instant $V,D$ are Hermitian. Put $p=u^\dagger u$, $q=d^\dagger d$, $z=u^\dagger d$. Direct differentiation gives

$$
 \dot p=-\dot q=2x\,\mathrm{Im}\,z,\qquad
 \dot z=2i u^\dagger D d+i x(q-p).
$$

The equal part cancels from the instantaneous overlap derivative. It still affects the evolving spatial profiles. The pressure and angular sources in turn depend on those profiles. The pair's instantaneous mass energy is $4x\,\mathrm{Re}\,z$. This is why the rate of exchange, the mass energy and the pressure can behave differently.

### Two new returns

At saved trips 144, 288, 432, 864 and 1152 the original electron's instantaneous $|z|/\sqrt{pq}$ is 0.53577, 0.24904, 0.65041, 0.70697 and 0.74983. The first four values are samples along the inherited history. Trip 1152 uses the [finer reconstruction](BHSM_EQUILIBRIUM.md) after the energy inconsistency at 864. These five points give no monotone convergence law.

Keep all incoming data, spatial columns, field momenta and angular inventories at 1152. Change $x$ only in separate initial value problems. The charge column is continuous. All other instantaneous energy terms agree. Therefore the preparation costs $4(x-x_e)\mathrm{Re}\,z_0$, or 0, 0.0000120774 and 0.000201980 optical units for the three original slots. The old electron and muon variants have costs $-2.19134\times10^{-9}$ and 0.0000119527. This change is externally accounted work. It supplies no mechanism of family conversion.

Propagate the [returned fields and surface](../src/bhsm/systems/preparation_history.py) through trips 1153 and 1154, so departures on the first trip reenter on the second. Each value below uses averages over one whole trip. For an interval $I$ define $C_I=|\langle z\rangle_I|/\sqrt{\langle p\rangle_I\langle q\rangle_I}$. This compares the two space and time profiles. Their relative phase can lower $C_I$ even when the profiles line up at each instant.

| Preparation | $C_{1153}$ | $C_{1154}$ | Mean second-row population on 1154 | Mixing loss on 1154 |
|---|---:|---:|---:|---:|
| Electron | 0.627072 | 0.626770 | $1.694\times10^{-9}$ | 0.00089400 |
| Muon | 0.562584 | 0.562283 | $8.610\times10^{-5}$ | 0.00089356 |
| Tau | 0.547155 | 0.556927 | 0.023253 | 0.00076730 |

Multiplying the original weights by $C_I$ would give muon/electron 181.29 and 181.28. Both move away from the saved 206.76828. Such an operation lacks a stationary pole interpretation. The positive mixing losses come from the two [material contact terms](parent_contact_energy.md). Including them closes the enlarged energy balance. They exclude exact return of the full live state over these trips under the current loss law. They do not exclude later equilibrium.

### Stationary alignment

Solve the [moving stationary layer](parent_stationary_energy.md) separately for each $x$ with all forces returned. Only summaries were saved previously. The new projections need the actual column. We reconstruct it on the same positive branch, verify its frequency and strain against the archive, and solve the two changed historical inputs independently. The tau is unchanged.

On a real stationary ray of frequency $\omega$, let $a=u^Td/(u^Tu)>0$, $w=d/a-u$ and let $Q$ have orthonormal columns spanning $u^\perp$. Then $w\perp u$. Substitute the first row equation into the second and project. This gives exactly

$$
 Q^T[(\omega-xa)I+D-V]Q\,Q^Tw=2Q^TVu .
$$

Thus only the part of $Vu$ outside the occupied spatial direction directly drives this stationary mismatch. A common scalar shift cannot drive it. The opposite field and the motion affect the inverse on the left and the ray itself. If $\gamma$ is the least absolute eigenvalue of the projected matrix,

$$
 r=\|w\|/\|u\|\le 2\|Q^TVu\|/(\gamma\|u\|),\qquad
 C=\frac{|u^Td|}{\|u\|\|d\|}=\frac1{\sqrt{1+r^2}} .
$$

The matrix element of $xI$ between normalized spatial rows has magnitude $xC$. All five trials give $\gamma>0.998$, forcing $\|Q^TVu\|/\|u\|<0.00638$ and $C>0.999918$ by the bound. Direct $r$ is about 0.002238.

To test whether this factor accounts for both ratios, write the starting weights as $s_f$ and the comparison ratios as $p_f$, both with tau equal to one. A match would require $C_f=(p_f/s_f)C_\tau$. Since every $C_f\le1$, necessarily

$$
 C_f\le(p_f/s_f)/\max_i(p_i/s_i).
$$

On original inputs this requires $r_e\ge0.261986$ and $r_\mu\ge0.143714$. On historical inputs it requires $r_\mu\ge0.088162$ and $r_\tau\ge0.089320$. The stationary bound excludes both sets. For a genuinely periodic ray the same projection identity holds on periodic row functions after removing the common phase, replacing $V$ by $V-i\partial_t$. The integrated population identity makes the mean overlap real. For complex profiles the projection uses adjoints. A nonzero overlap and a gap on the periodic complement would be needed there. No stationary gap is transferred to the moving history.

## Two ways to vary the state

**Vary the frequency at fixed returned fields.** Retain the two original unpaired spatial columns and partition the one-body Hamiltonian into $A,B^T,B,H_c$, with $A$ on this two-dimensional space. Eliminate the other spatial columns exactly. At the solved frequency,

$$
 W=(\omega I-H_c)^{-1}B,\qquad
 F=\omega I-A-B^T W,\qquad K=\partial_\omega F=I+W^T W .
$$

If the retained part is $b$, then the remaining column is $Wb$, $Fb=0$ and $b^TKb=1$. The coefficient of row exchange in the symmetrically normalized linearization is $-(K^{-1/2}FK^{-1/2})_{12}$. Dividing by $x$ gives 0.999990137027, 0.999990137019 and 0.999990134816. The relative muon-to-electron change is below $10^{-9}$ in both trials. This is a diagnostic in a specified basis. A frequency-dependent collective response of the parent and its occupied reference would require additional terms.

**Vary the mass with the parent free to adjust.** Let $c$ be the whole normalized real column and $P$ the transverse Maxwell coefficients. Use the stationary equations for $(c,P,\omega)$ including the readjusted shifts, all four strains and the field terms in their loads. Stack the matter residual $(\omega-H)c$, the Maxwell acceleration divided by $2\lambda$ for its optical coupling $\lambda$, and $(c^Tc-1)/2$. Their derivative $J$ is symmetric in these variables. With $M$ the exchange of mass rows and $F_{\rm pair}$ the stationary occupied energy,

$$
 J\begin{pmatrix}c'\\ P'\\ \omega'\end{pmatrix}=
 \begin{pmatrix}Mc\\0\\0\end{pmatrix},\qquad
 F_{\rm pair}'=2c^TMc,\qquad F_{\rm pair}''=4c^TMc'.
$$

Here the derivative is with respect to $x$. The second identity uses stationarity at fixed total angular inventories. The empty state has no added occupation. The calculation differentiates the polynomial residual in real coordinates using its complex extension. It checks symmetry, normalization and the differentiated equations. Independent neighboring mass solves test the muon derivative.

| Family | Norm of pressure derivative | Norm of strain derivative | $F_{\rm pair}''$ |
|---|---:|---:|---:|
| Electron | 0.000103894 | $1.2020\times10^{-8}$ | 0.30803155 |
| Muon | 0.0209881 | $2.4281\times10^{-6}$ | 0.30794248 |
| Tau | 0.323223 | $3.7394\times10^{-5}$ | 0.28489730 |

The derivative norm uses the same basis of four directional pressures throughout. The muon-to-electron sensitivity ratio of 202.014 uses the retained family inputs. It supplies no independent measurement of their mass ratio.

## Numerical scope

The [driver](../scripts/bhsm_encapsulation_response.py) compares angular degree 7 and radial order 10 with 9 and 12. The largest change among the six checked stationary quantities is below $3.2\times10^{-10}$. The [matched and fine continuations](../artifacts/systems/encapsulation_response.json) use 192 and 384 cells per trip. Their largest $C_I$ difference is below $1.1\times10^{-6}$, and their pressure distances change by less than $9.6\times10^{-5}$ optical units. In the finer histories the integrated work error is below $5.5\times10^{-11}$ and the largest numerical quadrature discrepancy in the first population transfer is below $5.1\times10^{-7}$. These resolution checks are numerical evidence for the retained equations. They provide no continuum error certificate. All [five final states](../artifacts/systems/encapsulation_history.json) include incoming history for continuation.
