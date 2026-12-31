# Which magnetic observations resolve the charged response?

[Moving response](BHSM_MOVING_RESPONSE.md) · [Calculation](../src/bhsm/systems/response_occupation.py) · [Tests](../tests/test_systems_response_occupation.py) · [Saved cuts](../artifacts/systems/charged_channels_history.json)

**The initial slope of the scalar response can be reconstructed from a magnetic current, four directional loads and the imbalance between the two charged rows.** This is an exact identity of the retained spatial operators. Even all the magnetic profiles together can miss part of the subsequent scalar response. A radial derivative in the pressure detects that part.

## Forward calculation on the unforced states

Use the [moving row equation](encapsulation_rows.md) $H=I\otimes V+Z\otimes D+xX\otimes I$. The Pauli matrices $X,Y,Z$ here refer to the two mass rows. For a pair, write $\langle O\rangle=2c^\dagger O c$. For a spatial operator $G$ set $J_G=\langle Z\otimes G\rangle$. The scalar $S=\langle X\otimes I\rangle$ has rate $\dot S=-2\langle Y\otimes D\rangle$. A short homogeneous exchange pulse of area $\theta$ rotates $c$ by $\exp(-i\theta X\otimes I)$. At the cut it preserves the charge and angular sources and leaves the Maxwell potential and strain in place. Hence $D$ stays fixed there. For the scalar impulse response $\chi$ one obtains

$$
 \dot\chi(0^+)=4J_D,\qquad \dot S=-\partial_\theta J_D(0).
$$

The first expression multiplies $v_fv_f^T$ for the [two homogeneous channels](channel_impulse.md). The second uses a rotation of the state, with $D$ fixed during the rotation. Neither identity assumes stationarity.

| Trip 1156 | Bare Hopf current | Magnetic part of slope | Pressure part | Row imbalance part | Total slope | Unforced scalar rate |
|---|---:|---:|---:|---:|---:|---:|
| Electron | 1.483046 | 106.727095 | −63.426392 | −12.000000 | 31.300703 | 0.000540 |
| Muon comparison | 1.483325 | 106.747133 | −63.446831 | −11.999930 | 31.300372 | −0.078208 |
| Tau comparison | 1.359938 | 97.867563 | −58.353831 | −11.243326 | 28.270406 | 4.889779 |

The magnetic part uses the varying spatial profile below. The pressure part uses the row-odd matter contribution to the directional loads with the even-row and pure-field terms removed. These terms decompose a single derivative. They are neither independent applied forces nor separate masses. The reconstructed slope and unforced rate agree within $10^{-9}$ with direct [energy and time variations](../src/bhsm/systems/channel_impulse.py). These are optical currents and derivatives. A spin frequency relative to a moving orbit requires further information.

## The spatial identity

Let $F$ be the free spatial block at winding $n=5$, $G[f]$ the positive bare current operator of a Hopf probe with profile $f(y)$, and $A=G[1]$. For the [linked basis](../src/bhsm/systems/circulation_moving.py) set $z=1-y$ and $r=\sqrt{yz}$. The entries of $G[f]$ before spatial projection are $\pm(y f(y)+z f(z))$ on the diagonal and $r(f(z)-f(y))$ off diagonal. Denote the applied strain coefficients by $d$, the retained transverse potential by $p(y)$ and the row-odd [strain vertices](../src/bhsm/systems/directional_vertices.py) by $Q_i=P_i+M_i[p]$. Here $P_i$ is the derivative at zero potential and $M_i$ its mixed term. Then

$$
 D=F-G[p]+\sum_i d_iQ_i.
$$

In the stored order of the four normalized shapes put $h=\sqrt3(-1,1,0,0)$. Then
$$
 F=3(n+1)A-\tfrac32 I+\sum_i h_i P_i.
$$

To verify this, the combined radial, two diagonal and shear components are $(-1,3y-1,2-3y,3r)$. Their diagonal matrix elements in the two spatial spins are $-2n$ and $2n+4$. In the off-diagonal element between the radial spin basis functions $u_j,d_k$, integration by parts gives $\int_0^1 [2r u_j'-n\sqrt{z/y}\,u_j]d_k\,dy$. The endpoint term vanishes. Differentiating the Jacobi polynomial in $u_j$ gives $2\sqrt{j(j+n+1)}\,\delta_{k,j-1}$, the free off-diagonal entry. The diagonal entries reduce to $n+3/2$ and $-(n+1/2)$ as required.

The mixed term $\sum_i h_i M_i[p]$ has twice the diagonal and the negative of the off-diagonal of $G[p]$. Thus the magnetic part simplifies to a **single even profile**,

$$
 D=G[f_*]+\sum_i(d_i+h_i)Q_i-\tfrac32 I,\qquad
 f_*(y)=3(n+1)-3(yp(y)+zp(z)).
$$

At the retained order $p$ has degree at most 26. The odd highest power of the symmetrized polynomial cancels, so $f_*$ belongs to the same 27 magnetic profiles. Its projection uses the original Jacobi quadrature. No coefficient is inferred from a mass or current comparison.

## Working backward from the delay

For a different test, count one complex charged leg and use the [occupation contrast](channel_covariance.md) $\Delta N_i=r_iY\otimes L$. The three weights satisfy $A_k=\sum_i r_i t_i^k$, $A_0=A_1=0$, $A_2>0$, $A_3=A_2\sum_i t_i$. Any Hermitian $L$ of operator norm at most one works. Diagonalize it and replace $r_i$ by $r_i\lambda$ in the two pure projections for each eigenvalue $\lambda$. This realizes the desired difference with pure occupations. We take $\mathrm{Tr}\,L=0$ below.

Let $P^{[j]}=\sum_i t_i^j N_i$, $x=x_\tau$, and $J_G=\mathrm{Tr}[(Z\otimes G)P^{[0]}]$ with the matter probe held at its cut value. The differences in the summed currents vanish through second order. At third order,

$$
 \Delta J_G'''=-16x^3 A_3\,\mathrm{Tr}(GL),\qquad
 \lim_{s\downarrow0}\frac{\Delta\Pi^R_{01}(s)}{s^2}
 =8x A_2\,\mathrm{Tr}(DL)
 =-\frac{\Delta J_D'''}{2x^2\sum_i t_i}.
$$

To see the first formula, use $\Delta P^{[j]}=A_jY\otimes L$ in the [moment equations](channel_moments.md). Terms with fewer than two factors of $x t_i$ cancel on summation. Terms with exactly two retain an off-diagonal row matrix and vanish against the current. Three exchanges give $-8x^3 A_3 Z\otimes L$ in the diagonal blocks, followed by the row trace factor two. The second formula uses the earlier mixed commutator, now applied to arbitrary $L$.

This cubic argument also allows the [smooth common feedback](channel_covariance.md#does-adjustment-of-the-fields-erase-this-difference) from the diagonal blocks of $P^{[0]}$, the two scalar sources and common parent data. Indeed $\Delta\dot P^{[0]}=0$ and $\Delta\ddot P^{[0]}=-4x^2 A_2 Y\otimes L$. The two scalar differences vanish through second order by the same row algebra. With equal incoming data the responding fields and their first two derivatives agree at the cut. Common field derivatives use fewer than three exchanges and obey the same cancellations. Coupling to additional occupation data could change this result. The probes here are frozen matter projections. Differentiating a total measured stress with time-dependent probe coefficients would also require their derivatives.

## What the currents miss

On the unforced electron geometry at trip 1156 the original signed spatial projector $L=P_{6.5}-P_{-7.5}$ gives $\Delta J_A'''=-5.62846149$. Its mixed scalar coefficient **9.42762382** decomposes into **21.22185394** from the current and **−11.79423012** from directional pressure. The trace term vanishes.

A second contrast has zero response in **every** such magnetic third derivative. In the radial spin basis let the only nonzero entries of the upper-right spin block of $L$ be $L_{1,0}=1/2$, $L_{0,1}=-\alpha/2$, $L_{0,0}=-\beta/2$. Complete by transpose. With the normalized Jacobi basis,

$$
 \alpha=\frac{n+2}{n+4}\sqrt{\frac{2(n+3)(n+2)}{(n+1)(n+5)}},
 \qquad \beta=-\frac n{n+4}\sqrt{\frac{n+3}{n+1}}.
$$

The first degree polynomials give $u_1d_0-\alpha u_0d_1-\beta u_0d_0=0$ pointwise. Thus all multiplicative magnetic profiles, including the mixed magnetic strain vertices, pair to zero. The off-diagonal derivative survives, with $\mathrm{Tr}(FL)=2\sqrt7$. The mixed coefficient is now **3.56874211**, recovered entirely from directional pressure. The corresponding first directional load has third derivative difference 9.82584794.

This demonstrates an ambiguity at the specified derivative order, with no assertion about all later measurements. The reconstruction recovers the leading mixed contrast in this class. It does not establish either trial occupation as the physical state or determine a finite mass pole.
