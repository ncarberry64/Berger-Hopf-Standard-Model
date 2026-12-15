# Charged mass thresholds and the state test

**Conditional comparison.** At the frozen shape, a common energy-independent mass matrix \(\alpha Y+\beta I\) with canonical kinetics misses the two archived ratios even with complex coefficients and arbitrary unitary changes of left and right frame. This restricts the affine ansatz. The same vertices can enter more general self-energies. The [finite-time charged response](systems_charged.md) tests one such contribution. Only compatible dressed poles belong in the [physical pole consumer](../theory/charged_lepton_pole_observable_bridge.md).

## Freeze the action before comparing

The [intrinsic action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) and [two scalar vertices](../theory/ae31_c2_lepton_composite_mixing_structure.md) fix the family directions. At \(s=1.157054135733433\) use \((n,j)=(0,0),(5,2),(9,3)\), in high-to-low order. The shape retains its historical charge anchor. Set

\[
 Y_{nj}=\frac{16\sqrt{2\pi}}{3969}
 \exp\left[-\frac{n(n+2)+(s^2-1)(n-2j)^2}{4\pi}\right],
 \qquad (a,b,c)=(Y_\tau,Y_\mu,Y_e),\qquad
 k=\frac{b-c}{a-c}=0.05979495637428097\ldots
\]

[Integration](../src/bhsm/systems/integration.py) computes the shape ratios before `comparison_only` reads the middle and light charged-lepton `SCREEN` rows of the [ledger](../theory/bhsm_prediction_ledger.json). In units of the comparison tau mass their values are \(x=0.05946353426831603\) and \(y=0.0002875853753250115\). [Rational bounds](../src/bhsm/systems/phase_bounds.py) use the shape directly, independently of the rounded kernel inputs. The decimals below describe this frozen screen. No confidence level or fitted action parameter follows.

## Exact phase obstruction

The diagonal complex amplitudes satisfy \(z_\mu=kz_\tau+(1-k)z_e\). Conversely this relation determines an affine interpolant from the endpoints. At fixed endpoint magnitudes the possible middle magnitudes fill the triangle interval from the absolute difference to the sum of the two weighted lengths. Opposite phases attain the lower endpoint. The required cosine is

\[
 \frac{x^2-k^2-(1-k)^2y^2}{2k(1-k)y}=-1.22458643228\ldots
\]

For sorted singular values \(t_1\ge t_2\ge t_3\), every assignment obeys
\(kt_1\le t_2+(1-k)t_3\). Indeed the coefficient of the largest magnitude is at least \(k\), and the two remaining coefficients in descending order are at most \(1,1-k\). The code checks all six permutations. The smallest allowed middle ratio at these endpoints is \(0.0595245671539274\ldots\), leaving

\[
 g=k-x-(1-k)y=0.00006103288561137\ldots,\qquad g/x\simeq0.10263918\%.
\]

## Sharp correction sizes

Use the spectral norm. The bounds are attainable in the indicated enlarged matrix classes with free orientations. They are requirements on a candidate correction, not estimates of its physical size.

| Allowed correction | Minimum for the frozen comparison |
|---|---:|
| Arbitrary additive matrix, canonical kinetics | \(g/2\simeq0.0000305164428057\) |
| Largest absolute singular-value change divided by its own target | \(g/[k+x+(1-k)y]\simeq0.00051061204356\) |
| Positive kinetics alone, product of the two condition numbers | \([k/(x+(1-k)y)]^2\simeq1.00204453557015\) |
| Off-diagonal entries alone in an affine singular basis | \(0.0073594532433874\ldots\) |

An additive perturbation of norm \(d\) moves each singular value by at most \(d\), by min–max. Hence \(g\le2d\). For \(d=g/2\), the affine signed triple \((1-d,x+d,-y-d)\) lies exactly this far from \((1,x,-y)\). For a relative allowance \(\eta\), substitute changes \((\eta,\eta x,\eta y)\) into the same inequality. The affine triple \((1-\eta,x(1+\eta),-y(1+\eta))\) attains equality at the tabulated minimum. Both witnesses retain their order.

### Kinetic, diagonal and mixing budgets together

Let \(T\) be affine and \(P=Z_L^{-1/2}(T+B_0+F)Z_R^{-1/2}\), with \(Z_L,Z_R\) positive definite. In one singular basis of \(T\), take \(B_0\) diagonal and \(F\) zero-diagonal. Let \(K\ge1\) bound \(\sqrt{\operatorname{cond}(Z_L)\operatorname{cond}(Z_R)}\). Divide the matrices inside the parentheses by the target tau mass times \(\sqrt{\lambda_{\min}(Z_L)\lambda_{\min}(Z_R)}\). In these units let \(\|B_0\|\le B\). The singular values \(s_i\) of the sum obey \(p_i\le s_i\le Kp_i\) for \(p=(1,x,y)\) by the extremal singular bounds on both kinetic factors and their inverses.

Set
\[
 A=1-Kx,\quad G=k-K[x+(1-k)y]-2B,\quad q=G/(1+k).
\]

For \(G>0\) and \(0<q<A/2\) the sharp mixing cost is \(\|F\|_{\min}=\sqrt{q(A-q)}\).

**Lower bound.** Sort and rephase the diagonal of \(T+B_0\) to \(t_i\ge0\), preserving the zero diagonal of \(F\). The additive argument gives \(kt_1-t_2-(1-k)t_3\le2B\). Set \(d_1=s_1-t_1,\ d_2=t_2-s_2,\ d_3=t_3-s_3\). The nuclear norm bounds the absolute trace, so \(d_2+d_3\le d_1\). It follows that
\[
 G\le k d_1+d_2+(1-k)d_3\le d_1+k d_2.
\]
At least one of \(d_1,d_2\) reaches \(q\). Write \(e=\|F\|\). If \(e\ge A/2\) the lower bound follows. Otherwise \(|d_i|\le e\). In the Hermitian dilation of the sum, with that matrix above the diagonal and its adjoint below, the vector \((e_i,e_i)/\sqrt2\) has mean \(t_i\) and variance at most \(e^2\) because \(F_{ii}=0\). For this dilation \(H\), \((H-s_2 I)(H-s_1 I)\) is positive semidefinite by adjacency of the top eigenvalues. Taking the expectation on the slot reaching \(q\) yields \(e^2\ge d_i(s_1-s_2-d_i)\ge d_i(A-d_i)\ge q(A-q)\).

**Attainment.** Take signed affine entries \((1-q-B,Kx+q+B,-Ky-B)\), add \(B_0=\operatorname{diag}(B,-B,B)\), and use \(F_{12}=F_{21}=\sqrt{q(A-q)}\) only. The upper block has trace \(1+Kx\) and determinant \(Kx\), giving singular values \(1,Kx,Ky\) for the whole matrix. Choose \(Z_L^{1/2}\) with eigenvalues \(1,K,K\) in the resulting left frame and \(Z_R=I\). Rephasing the third slot preserves the allowances.

For independent ordered comparison rectangles centered at the frozen point with jointly available upper endpoints, use those endpoints in \(x,y\). If \(G\le0\), vary the allowed ratios and budgets continuously from the original positive deficit to the first zero. The same witness needs no mixing there. Setting \(B=0\) gives the kinetic threshold. This interpolation requires the initial deficit to be nonnegative. A distant target can violate another triangle side. For a single total additive allowance \(d\), the simpler strict exclusion is \(k>K[x+(1-k)y]+2d\).

## Which family component survives inversion?

For a diagonal complex amplitude define \(\mathcal C z=z_\mu-kz_\tau-(1-k)z_e\) and \(P_Y=(a-b)(b-c)>0\). Interpolation on three distinct slots gives \(z_f=A_0+A_1Y_f+A_2Y_f^2\), so \(\mathcal C z=-P_Y A_2\). At the frozen magnitudes the reverse triangle requires \(|A_2|\ge g/P_Y\simeq10.63842656\) in raw \(Y\), or \(a^2g/P_Y\simeq0.00108626312\) in \(Y/a\). This is a coordinate identity on three slots. For \(v_f=(Y_f,1)^T\), a common contraction \(v_f^T Jv_f\) contributes exactly \(-P_YJ_{11}\). A family-dependent \(J_f\) requires the three full contractions.

For a constrained invertible operator \(H\) on a common domain, \(G_H=H^{-1}\) gives
\[
 \delta G_H=-G_H(\delta H)G_H,\qquad
 G_{H_1}-G_{H_0}=-G_{H_1}(H_1-H_0)G_{H_0}.
\]
Pull moving domains back first and include every induced term. A two-channel inverse requires closure or elimination of the other fields, spacetime modes and boundary variables. Inverting two smeared response entries cannot establish closure.

In a closed symmetric two-channel problem the inverse contraction varies by \(-w_f^T(\delta H)w_f\) with \(w_f=G_H v_f\). On symmetric entries \((11,12,22)\) the unsigned bare dual rows are \((Y_f^2,2Y_f,1)\), of determinant \(2P_Y(a-c)\). Congruence multiplies the determinant by \(\det(G_H)^3\) by expansion. Nonzero fixed row factors preserve rank three and hence rank two after the two log differences. For different legs \(u,v\) the row becomes \((u_1v_1,u_1v_2+u_2v_1,u_2v_2)\). Pairing \((Y_f,1)\) with \((Y_f,-1)\) erases the mixed entry even though both transforms are invertible. Check the actual legs, signs and real projection.

If \(\delta J_{11}=L^T(\delta H)W\) with common unit complex legs, test the three inputs \(\delta H=v_jv_j^T\). Their responses sample the quadratic \(p(z)=(L_1z+L_2)(W_1z+W_2)\). Its symmetric coefficient matrix has squared Frobenius norm \((1+|L^\dagger W|^2)/2\ge1/2\). Each Lagrange numerator has matrix norm at most \(1+a^2\), and the absolute reciprocal denominators sum to \(2/P_Y\). Thus \(\max_j|p(Y_j)|\ge P_Y/[2\sqrt2(1+a^2)]\). This bound precedes any real projection or physical leg normalization.

## Nine evaluations per orbit, 25 for three families

The [pure covariance orbit](../theory/ae31_c2_state_observable_audit.md) has \(C=C_*+\sum_i r_i C_i\), \(r\in S^2\). With evolution and probes fixed, the ordered trace \(\operatorname{Tr}[CB(I-C)A]\) is quadratic. Its linear coefficient is \(\operatorname{Tr}[(C_iB(I-C_*)-C_*BC_i)A]\), and its quadratic coefficient is the symmetric part of \(-\operatorname{Tr}(C_iBC_jA)\). Use relative traces at separated insertions or a common justified subtraction. Any fixed real linear readout has the unique form
\[
 h(r)=c_0+\ell\cdot r+r^T Qr,\qquad Q=Q^T,\quad\operatorname{tr}Q=0.
\]
The isotropic trace has been absorbed into \(c_0\). At the six signed axes use half-differences for \(\ell_i\) and half-sums for \(h_i=c_0+Q_{ii}\). Their mean gives \(c_0\). For \(i<j\), evaluate \(m_{ij}=h((3e_i+4e_j)/5)\). Then
\[
 Q_{ij}=(25m_{ij}-15\ell_i-20\ell_j-9h_i-16h_j)/24 .
\]
Thus constancy on this orbit is equivalent to \(\ell=0,\ Q=0\). For three additive, independently variable families, evaluate all outputs together at the all-\(+z\) reference and eight further directions per family. This uses \(1+3\cdot8=25\) evaluations. Cross-family products can require nine additional coefficients per pair. A nonlinear inverse or state-dependent external legs require a degree proof or a uniform remainder. The cubic \(r_xr_yr_z\) vanishes at all nine points.

Uniform-sphere averaging gives variance \(\|\ell\|^2/3+2\|Q\|_F^2/15\) by the second and fourth sphere moments. This is an algebraic test. For independent additive orbits, sum the variances and sum the separate sampled spans. The full width is at least the larger of that summed span and twice the square root of the summed variance, by the midpoint bound. Subtract \(2\epsilon\) if the difference from the reconstructed readout is uniformly bounded by \(\epsilon\) over the entire tested set. Sample errors alone give no such guarantee.

## Physical handoff

For an isolated simple positive rest pole of a pencil \(\mathcal P_f(E)\) with left and right null legs \(l_f,r_f\), differentiating the null equation gives
\[
 \delta\log M_f=-\frac{l_f^\dagger\delta\mathcal P_f r_f}
 {M_f\,l_f^\dagger(\partial_E\mathcal P_f)r_f}.
\]
Require a nonzero denominator, a common clock and state, and all kinetic, boundary, vertex and contact responses. Treat resonances, degeneracies and nonstationary readouts separately. Form \(t=\log(M_\mu/M_e)\), \(u=\log(M_\mu/M_\tau)\) and \(R=-t-8u-54/\pi\). The spacing ratio \((M_\mu-M_e)/(M_\tau-M_\mu)\) is distinct from the pole consumer's exponential \(\exp(R)\). A magnetic mass sensitivity \(p\,\delta t+q\,\delta u\) can survive \(\delta R=0\) along \((8,-1)\). The same-state transverse vertex and remaining contributions must be included before claiming independence of a physical magnetic moment.
