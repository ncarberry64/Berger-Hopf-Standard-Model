# Which spatial patterns can the transverse field carry?

[Parent patterns](BHSM_PARENT_PATTERNS.md) · [Calculation](../src/bhsm/systems/pattern_action.py) · [Checks](../tests/test_systems_pattern_action.py) · [Saved cuts](../artifacts/systems/moving_response_history.json)

**A varying pattern along the Hopf direction produces a second, perpendicular pattern in the optical Maxwell equations.** Keeping only a scalar strength along those paths loses part of the returning field. We can compute that part and the resulting dependence on earlier motion without fitting a feedback coefficient.

## From a scalar profile to two coexact components

Use the [linked optical geometry](circulation_moving.md), the normalized spatial measure $dy$ after angle integration and the unit Hopf one-form $\eta=y\,d\phi_1+(1-y)d\phi_2$. The [real scalar exchange profiles](response_projection.md) are $h_k=\sqrt{2k+1}\,P_k(2y-1)$ for even $k$. Test the component of a physical transverse potential along $\eta$ by pairing it with $U_k=h_k\eta$. This is a spatial projection of a vector field. It leaves the chirality-changing interaction to the action.

In the [retained Maxwell basis](../src/bhsm/systems/selection_radial.py) put $p_j(y)=\sqrt{2(j+1)}P_j^{(0,1)}(2y-1)$ and

$$
 E_j=\frac{y p_j(y)\,d\phi_1+(1-y)p_j(1-y)\,d\phi_2}{\sqrt2}.
$$

These forms are smooth, divergence-free and orthonormal with squared curl eigenvalues $4(j+1)^2$. The fields are independent of both angles and have no radial leg. On this closed three-sphere the co-closed forms are coexact. The constant $U_0=E_0$ is an eigenform. For each positive even $k$ put

$$
 a=\sqrt{\frac{k}{2k+1}},\qquad b=\sqrt{\frac{k+1}{2k+1}},\qquad
 U_k=aE_{k-1}+bE_k,\quad V_k=-bE_{k-1}+aE_k.
$$

Indeed $\langle E_j,U_k\rangle=\sqrt2\int y p_j h_k\,dy$. Jacobi orthogonality kills $j>k$. Ordinary Legendre orthogonality kills $j<k-1$. Matching the leading coefficient gives $b$, and the remaining coefficient is positive from the leading term of $y p_{k-1}$. $V_k$ is pointwise perpendicular to $\eta$ since its contraction with $\eta$ is an even polynomial orthogonal to all even $h_j$. The scalar exchange basis through degree 24 sees thirteen profiles in its first-order compression. The 27 transverse coordinates resolve $U_0$ and thirteen **pairs** through $k=26$.

## Continuous generation and memory

Set $q=k(k+1)$, $d=4\sqrt q$. Rotating the two squared curl eigenvalues gives the spatial matrix
$$
 K_k=\begin{pmatrix}4(q+1)&d\\ d&4q\end{pmatrix}.
$$

The constant-profile sector closes under the free operator. For every $k>0$ in this decomposition, the off-diagonal entry is nonzero. Even if the initial potential lies along $U_k$, its spatial force has a $V_k$ component. In the absence of other sources, keeping $V_k$ zero for an interval forces $U_k$ zero there too. An imposed compensating source would need to balance this term.

For each pair let $P,W$ be the potential and canonical rate expressed in these unit forms. They are the rotated stored coefficients times $\sqrt2$. Use the existing [moving field equations](response_flight.md#follow-the-disturbance-through-the-parent),

$$
 \dot P=W+H,\qquad \dot W=-K_k P+G .
$$

$H$ is the material correction to the rate. $G$ includes the bare current, the angular Gauss correction and the magnetic stress force. All may change with the charged column and parent. With $\nu=2\sqrt q$, direct elimination gives

$$
 \begin{aligned}
 P_v(t)={}&P_v(0)\cos\nu t+W_v(0)\frac{\sin\nu t}{\nu}\\
 &+\int_0^t\left[
 \cos(\nu(t-s)) H_v(s)
 +\frac{\sin(\nu(t-s))}{\nu}\left(G_v(s)-d P_u(s)\right)
 \right]ds .
 \end{aligned}
$$

This contributes $-d P_v(t)$ to $\dot W_u$. The history dependence follows from the retained action even if no fresh signal enters. The eliminated frequency $\nu$ is the frequency with $P_u$ prescribed. The free coupled pair retains frequencies $2k$ and $2(k+1)$. The equation is an identity along the coupled motion. If $H$ or $G$ themselves depend on $P_v$, the integral is implicit. Conversely, instantaneous data including the momentum rate recover the companion by $d P_v=G_u-\dot W_u-4(q+1)P_u$.

The distinction also applies to the [historical static cap operator](BHSM_AETHER_ROUND_CAP_MAXWELL_DTN_V15_65.md). In this basis its shape is $K_k^{1/2}$. The exact projected inverse has entries
$$
 (K_k^{-1/2})_{uu}=\frac{1}{2k+1},\qquad
 (K_k^{-1/2})_{vu}=-\frac{1}{2\sqrt q(2k+1)} .
$$
These follow by rotating $1/(2k),1/(2k+2)$. The local optical static inverse instead gives $(K_k^{-1})_{uu}=1/(4q)$, while suppressing the companion before inversion would give $1/[4(q+1)]$. The [current-C2 comparison](../theory/ae31_c2_v1566_dynamic_dtn_recovery.md) precludes adding the cap kernel as another independent gauge force. The [lepton auxiliary rewrite](../theory/ae31_c2_lepton_composite_mixing_structure.md) specifies the group weight, leaving the finite mixed scalar response and its physical projection open.

## What the saved parent already carries

Use only the six unforced cuts at trip 1158. In the occupied electron comparison, the degree-two momentum rate along $U_2$ is $+0.0011786863$. Its contributions are

| Current | Angular | Stress | From $P_u$ | From $P_v$ |
|---:|---:|---:|---:|---:|
| +0.0044785441 | −0.0000044981 | +0.0000087433 | −0.0042472053 | +0.0009431023 |

The companion has a small potential amplitude but makes a large contribution to the net rate because of the cancellation between the first and fourth terms.

Minimize the squared curl norm of the residual after approximating the actual transverse field by arbitrary combinations of $U_0,U_2,\ldots,U_{24}$. Minimizing over the retained $U_k$ amplitude leaves $(K_{vv}-K_{vu}^2/K_{uu})P_v^2$ per included pair. Add the whole degree-26 pair and divide by the original squared curl norm. The [independent test](../tests/test_systems_pattern_action.py) checks this by weighted least squares in the original Jacobi coordinates.

| Preparation | Occupied field | Matched empty field | Occupied minus empty field |
|---|---:|---:|---:|
| Electron | 0.6853% | 0.7466% | 3.0020% |
| Muon | 0.6841% | 0.7460% | 3.1415% |
| Tau | 0.5220% | 0.6115% | 79.3726% |

Each column has its own denominator. The last column first subtracts the two potentials and then computes the squared curl norm of that difference. A large percentage can arise when shared contributions cancel. These are projection errors in the free magnetic norm, distinct from dissipated energy or a magnetic anomaly. They constrain a description using scalar strengths along the Hopf direction. They do not exclude the full two-channel interaction or prove restoration.
