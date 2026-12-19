# One inverse kernel and three responses

Can the environmental change of a rest energy fix both the inertial response and the magnetic moment? It can under extra symmetry and coupling assumptions. Two exact matrix tests below agree on the rest energy, its first change, the original inertia and the original magnetic response. Their inertia and magnetic **changes** differ.

[The projector](../src/bhsm/systems/pole_inertia.py) differentiates one supplied real inverse kernel through total order three. It selects no history, state, mode or physical coefficients. The [saved family response](../artifacts/systems/shared_response.json) is used separately for the conditional local shell.

## What must be held together

Use a common state prescription, action, subtraction, spatial frame, clock, field calibration and perturbation $x$ for every derivative. Use $c=\hbar=1$ and physical momentum $p$ conjugate to proper spatial distances in the chosen frame. The magnetic field $B$ is signed along one specified axis. The convention here is the inverse symbol $D(E,x,B,p)$ with real energy conjugate to time through $e^{-iEt}$. A family label, a history coordinate and a radial spectral parameter do not by themselves determine this energy.

Supply a differentiable dispersion branch with a simple real zero after constraints and spin resolution. Pull varying domains and physical units back before differentiation. Include the complete response of eliminated modes, fields and contacts. In particular, the [charged short-time calculation](systems_charged.md) supplies a useful kernel contrast but no global dispersion. On a compact slice, discrete labels alone do not define a momentum derivative. A local momentum chart or justified continuous limit is required.

If the supplied symbol uses an invariant $z=E^2-|p|^2$, substitute $z-z_0=2E_0 e+e^2-|p|^2$, $e=E-E_0$, before extracting the jet. This includes the direct momentum term and $D_E=2E_0 D_z$ in the absence of other energy dependence. A pole declared as $z=M^2-iM\Gamma$ in the [three-pole consumer](../theory/charged_lepton_pole_observable_bridge.md) does not establish that off-shell substitution. For finite lifetime a complex root needs a separately defined dispersive readout, attenuation and time window. Taking the real part of the symbol before solving can change both the root and the response. The projector accepts real rational coefficients only.

## Kinetic normalization and mixed derivatives

At $x=B=p=0$, let $D_0 r=0,\ l^T D_0=0,\ n=l^TD_E r\ne0$. Let $w=(x,B,p)$. Expand $D(e,w)$, the energy shift $e(w)$ and right leg $r(w)$ in ordinary Taylor coefficients. For each positive multi-index degree through three, evaluate the residual coefficient $b_\alpha=[w^\alpha]D(e(w),w)r(w)$ using only lower orders of the unknowns. Then

$$
 \begin{pmatrix}D_0&D_E r\\ r^T&0\end{pmatrix}
 \binom{r_\alpha}{e_\alpha}=-\binom{b_\alpha}{0},
 \qquad e_\alpha=-l^Tb_\alpha/n .
$$

Only the two displayed linear terms can contain a new unknown at that degree. Simplicity and $n\ne0$ give an invertible border. The last row fixes the leg scale. A single inverse serves all right-hand sides, and the code checks every energy coefficient against the left contraction. Multiply by the multi-index factorial to recover derivatives. Thus, for instance, a kinetic perturbation $D_{Ex}$, motion of the pole through $D_{EE}$, and returns through both momentum vertices contribute without independently assigning a residue.

## Follow the moving minimum

For group velocity $v=\nabla_p E$, assume $v=0$ at the reference point and $K=E_{pp}>0$. The dispersion inertia is the tensor $\mathcal M=\partial p/\partial v=K^{-1}$ at that minimum. For the rest momentum $p_*(x)$ at zero field, implicit differentiation gives

$$
 p_*'=-\mathcal M E_{px},\qquad E_*'=E_x,\qquad
 \mathcal M'=-\mathcal M\big(E_{ppx}+E_{ppp}[p_*']\big)\mathcal M .
$$

The energy shift is stationary against motion of the minimum. Its curvature generally is not. This explains the need for a cubic jet. Directional velocity response along a unit vector $u$ to a collinear impulse uses $u^TKu$. Its reciprocal need not equal $u^T\mathcal M u$ in an anisotropic medium. These derivatives describe dispersion in the chosen frame. Relating them to an accelerated body or a boosted frame needs a translation generator and the corresponding complete stress and boundary response.

For an isolated spin branch, after separating orbital effects, take

$$
 \mu=-E_B,\qquad \mu'=-E_{Bx}-E_{Bp}\cdot p_*',\qquad
 (E_*\mu)'=E_x\mu+E_*\mu'.
$$

Here `energy_times_moment_change` means the last product derivative. If the two spin branches have been resolved, the derivative of $E_- - E_+$ in field is $\mu_+-\mu_-$. A degenerate pair must first be diagonalized in the properly normalized subspace with all complement terms included. A uniform field generating orbital terms of order $\sqrt{|B|}$ or a cusp cannot be inserted as an ordinary analytic field jet. A branch slope becomes a magnetic moment only with the physical field, spin identification and orbital subtraction. For a spin-half rest particle with fixed charge magnitude and the usual conventions, $2E_*|\mu|/|q|-1$ tests the anomaly. This identification requires its own normalization and [transverse response](lepton_response.md).

## Exact controls and application

In dimensionless test units put $E=1+e$. The first scalar control is $E^2-p^2-(1+x)^2+2B$. The second is

$$
 \begin{pmatrix}
 2e-2x+2B-2xe-xp^2-p^3-2Bp & p+x\\
 p+x & 1+e
 \end{pmatrix}.
$$

Eliminating the lower channel subtracts $(p+x)^2/(1+e)$ from the upper entry. The dispersion therefore has $E_{px}=1,\ E_{ppx}=1,\ E_{ppp}=3,\ E_{Bx}=-1,\ E_{Bp}=1$ at the origin. The fixed-momentum and moving-minimum derivatives differ.

| Exact test | $E_*$ | $E_*'$ | $\mathcal M$ | $\mu$ | $p_*'$ | $\mathcal M'$ | $\mu'$ | $(E_*\mu)'$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Scalar shell | 1 | 1 | 1 | 1 | 0 | 1 | −1 | 0 |
| Coupled return | 1 | 1 | 1 | 1 | −1 | 2 | 2 | 3 |

These are algebraic controls only. For the [existing local lepton symbol](../theory/ae31_c2_intrinsic_m4_lepton_action.md), the canonical Lorentz shell gives $\mathcal M_f=M_f I$. With [minimal local coupling](../theory/muon_minimum_pauli_readout_20260930.md), $|\mu_f|=|q|/(2M_f)$. In the saved order of the two common family perturbations, the log inertia-ratio rows for muon/electron and muon/tau are then $(64,8)$ and $(-35,-1)$. The log tree moment-magnitude ratios have the opposite rows. This reuses the saved derivatives without a fitted mass or magnetic input. Nonminimal response supplies the extra term $\delta\log|1+a_f|$ under the same spin convention.

Run `python -B -m pytest -q tests/test_systems_pole_inertia.py`. The [tests](../tests/test_systems_pole_inertia.py) include a non-diagonal inertia tensor, a nonsymmetric moving kernel rescaling, and rejection of degenerate, drifting or non-minimum reference points. The supplied jet is local. A uniform remainder or persistence over a finite environmental change requires independent bounds.
