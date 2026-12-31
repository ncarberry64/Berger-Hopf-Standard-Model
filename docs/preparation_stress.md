# Does the launch pressure point toward circulation?

[Flow preparation](BHSM_FLOW_PREPARATION.md) · [Charged state](opposing_motion.md) · [Pressure vertices](directional_flow_equations.md) · [Calculation](../src/bhsm/systems/preparation_stress.py) · [Checks](../tests/test_systems_preparation_stress.py)

**Starting at rest, the shear changes the sign of the first contribution from pressure.** The normal stresses alone favor motion toward the circulating column in this initial derivative test. Including the shear opposes it. A deliberately chosen displacement can reverse the initial trend without adding to the total launch budget. Whether a moving parent produces such a displacement remains a separate question.

## Hold the launch and reference fixed

Use the real locally balanced launch of the [two-plane comparison](BHSM_OPPOSING_CURRENT.md), with only rigid angular momentum in the incident sky. Let $c$ denote its initial charged column and $\chi$ the real stationary comparison column of the same rigid inventory. Use angular degree nine and radial order 12. Both opacity and rotation act on the passing population. The initial charged generator $H$ includes the shifts from both directions. The Gauss and transverse electromagnetic fields vanish at this launch.

For the [normalized tensor profiles](directional_flow_equations.md#directional-pressure-and-shape), write $P_i$ for the pressure Hamiltonian at launch minus its value at the rigid-inventory stationary state. Use the same subtraction in the potential. The passing population initially carries no independent tensor correction. The shape displacement $d$ and speed $v$ change the initial combined budget by
$$
 \Delta E=P^Td+\frac{\|\Omega d\|^2+\|v\|^2}{2\gamma},\qquad
 \Omega_i^2=4(j_i+1)(j_i+2)+0.8 .
$$
Each $S_i$ is the real matter matrix of that strain vertex at the field-free launch. A displacement adds $\sum_i d_i S_i$ to $H$. The charged Hamiltonian includes both columns. Its factor two is already counted by the canonical bracket when computing the one-column generator. This control uses a fixed initial passing state. It does not prescribe a scattering or absorption law for subsequent encounters.

## When does each mechanical change first appear?

For $W(t)=|\chi^\dagger c(t)|^2$, set $a=\chi^Tc$ and $b=\chi^THc$. The real launch has $W'(0)=0$ and
$$
 C=W''(0)=2(b^2-a\chi^TH^2c).
$$
A change of common phase leaves these derivatives unchanged. Write $u_i=S_i c$, $z_i=\chi^T u_i$. Differentiating $i\dot c=H(t)c$ gives
$$
 g_{k,i}=2k b z_i-2a\chi^T[(k-1)S_iH+HS_i]c,\qquad k=2,3,4 .
$$
The contributions enter in a definite order.

* At fixed displacement $W''(0)=C+g_2^T d+d^T Qd$ with $Q_{ij}=2z_i z_j-a(u_i^TS_j\chi+u_j^TS_i\chi)$. This is exact for the generator linear in shape.
* At $d=0$, the change in $W'''(0)$ from an initial speed is $g_3^Tv$. At fixed kinetic allocation $E_v$ the largest increase is $\sqrt{2\gamma E_v}\|g_3\|$ with $v$ along $g_3$.
* At $d=v=0$, the initial pressure acceleration is $-\gamma P$. Its first contribution relative to a fixed shape is $\Delta W^{(4)}(0)=-\gamma g_4^T P$. Thus its leading change in $W$ is $\Delta W^{(4)}(0)t^4/24$. Other parts of the changing generator are common through the derivatives that enter this difference.

For degrees zero and two, the rows in order of diagonal then shear at each degree give
$$
 P=(-9.24834,\ 11.53007,\ 0.18000,\ -4.46228).
$$
The four contributions to $\Delta W^{(4)}$ are $+0.161395,-0.202076,+0.001456,-0.039796$. The shear terms outweigh the diagonal ones. The result is a difference of fourth derivatives. The negative initial curvature $C=-0.0112140$ still dominates at sufficiently early times.

## Best displacement with no added budget

At fixed pressure the potential minimum is $d_c=-\gamma\Omega^{-2}P$. Completing the square identifies a relaxation margin $E_r=\gamma\|\Omega^{-1}P\|^2/2$. This is an amount the displaced configuration could release under the frozen loading. The velocity comparison uses $E_v=E_r$ **as an added kinetic allowance** at zero displacement. It is not free energy at the unstrained launch.

For a displacement with $\Delta E\le0$ and $v=0$ put $d=d_c+Ru$, $R=\sqrt{2\gamma E_r}\Omega^{-1}$ and $\|u\|\le1$. The change in curvature relative to $d_c$ is $2f^Tu+u^TKu$ with $f=R(g_2/2+Qd_c)$ and $K=RQR$. Solve
$$
 u_*=(\mu\mathbf 1-K)^{-1}f,\qquad
 \|u_*\|=1,\qquad \mu>\max(0,\lambda_{\max}(K)).
$$
In the reported cases the scalar root is bracketed above the largest eigenvalue. Subtracting the objective at any other allowed $u$ from the value at $u_*$ yields
$$
 \mu(1-\|u\|^2)+(u-u_*)^T(\mu\mathbf 1-K)(u-u_*)\ge0 .
$$
This proves optimality for this launch question. No single subsequent trajectory is used to select the displacement.

| Retained profiles | Pressure contribution to fourth derivative | Relaxation margin | Curvature at $d_c$ | Best equal-budget curvature |
|---|---:|---:|---:|---:|
| Diagonal 0, 2 | +0.162851 | 0.005129 | −0.005069 | +0.001200 |
| Diagonal and shear 0, 2 | −0.079020 | 0.013317 | −0.013008 | +0.001304 |
| Diagonal and shear 0, 2, 4 | −0.088288 | 0.013380 | −0.013033 | +0.001319 |

With both kinds of stress through degree two the maximizing displacement is approximately $(0.00234839,-0.00014651,-0.00010745,-0.00001642)$. The pressure minimum and that displacement act differently. The optimal displacement is a control on the initial curvature in a truncated model. The calculation does not derive a history that prepares it, a transfer of the relaxation margin into the charged state, or a sustained excitation. The higher-degree comparison tests sensitivity and supplies no general truncation bound.
