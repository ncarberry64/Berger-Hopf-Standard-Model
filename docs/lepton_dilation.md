# The current and the size of its path

[Family study](BHSM_LEPTON_ENVIRONMENT.md) · [Stationary variation](lepton_optical.md) · [Load law](sm_surface_response.md) · [Calculation](../src/bhsm/systems/lepton_dilation.py) · [Tests](../tests/test_systems_lepton_pressure.py)

**The response of a circulating pattern to a field has two parts.** The current can change around a fixed path. The path itself can also expand or contract. In the shared load comparison these contributions carry opposite signs. The second one dominates in all six cases.

## What is being joined

The linked Maxwell calculation gives a dimensionless pair energy $H(x,b)$, with $x=mR$, $S=H_x$ and $J=-H_b$. Keep the spatial winding 5 and the induced electric and magnetic fields. Here we **test** identifying its optical length with a single adjustable scale $R$ in the earlier flat work law. This is a virtual uniform dilation. No spherical seed or local boundary of the tori has been inferred. Resolving a nonuniform normal force on a moving skin would require more than the integrated stress trace.

Use the [finite curl convention](slice_current.md). An external field of signed amplitude $B$ has dimensionless coefficient $b=BR^2/2$. Charge is absorbed in the field convention. The shape of this applied mode follows the dilation and its source is external. Its own energy is excluded. Keep the occupied pair and its induced Maxwell energy once. A separate, electrically neutral population contributes $C/R$, with the same definition as the retained flow term of the [surface calculation](sm_surface_response.md). No electric monopole is added to the compensated state. In the units $m_\tau=1$ set $\sigma=p_0=1$ as mechanical controls. At each instant hold the retained amount $C$ fixed in the virtual work
$$
 W=4\pi\sigma R^2+4\pi p_0 R^3/3+(C+H(x,b))/R .
$$
The reservoir supplies the pressure work in the second term. It is excluded from the contained energy. For a fixed amount use $C=1$. For renewal use the existing unit logarithmic slope and rate as a control, extending the slope by $C_*(R)=R$ in these units. The actual supply function is unknown. The load uses a partial derivative at fixed $C$ even when the final stationary value is $C_*(R)$. Differentiating the supplied population inside $W$ would treat exchange work as a pressure.

## Read the same field in both derivatives

Write $A=4\pi\sigma R^3$, $P=4\pi p_0R^4$, $f=d C_*/d\log R$ and $L=H-xS$. At a fixed applied $B$ the force vanishes when
$$
 2A+P=C+L+2bJ .
$$
The last term follows from $d b/d\log R=2b$. At zero field set $h=x^2 S_x$, $K=6A+4P+h$ and $q=J+xJ_x$. Since $S_b=-J_x$, differentiating the right hand side at fixed $R,C$ gives $R^2 q/2$ per unit $B$. Hence on a regular branch
$$
 \frac{d\log R}{dB}=\frac{R^2 q}{2(K-f)},\qquad
 \frac{dJ}{dB}=\frac{R^2}2 J_b+xJ_x\frac{d\log R}{dB}.
$$
The instantaneous moment conjugate to the applied mode at fixed $R,C$ is $\mathcal M=-W_B=RJ/2$. Its change along the responding branch is
$$
 \boxed{\frac{d\mathcal M}{dB}=\frac{R^3}4
 \left[J_b+\frac{(J+xJ_x)^2}{K-f}\right].}
$$
Positive relaxed stiffness makes the second term nonnegative. The effect is observable even if the fixed-radius slope is very small. For $J_b<0$ the total slope is positive precisely when $0<K-f<q^2/(-J_b)$. At fixed $C,R$ and $B=0$, any nonnegative split of the load into tension and external pressure gives $K-f\le4(C+L)+h$ when $f\ge0$. In the renewal examples this ceiling is below 56 for all three. The sign thresholds are about $1.15\times10^{10}$, $2.80\times10^5$ and 996 for electron, muon and tau. The sign margin concerns these states, without asserting it for all choices of scale.

## What responds in the numerical test

| Renewing comparison | Electron | Muon | Tau |
|---|---:|---:|---:|
| Equilibrium scale | 0.736466169 | 0.736461147 | 0.735089769 |
| Contained energy | 25.466926 | 25.467362 | 25.587285 |
| $dJ/dB$ with readjustment | −1.225 × 10⁻¹⁰ | −5.007 × 10⁻⁶ | −0.0013461 |
| Moment slope at fixed size | −3.483 × 10⁻¹¹ | −1.425 × 10⁻⁶ | −0.00038370 |
| Moment slope with readjustment | +0.00904377 | +0.00904099 | +0.00829532 |

At fixed amount the two moment slopes after adjustment are 0.00887841 and 0.00887559. The same sign change survives. Their near equality depends on the chosen controls. The high ratio of the two current slopes is consistent with near saturation of the electron current. It does not imply that the muon has a larger magnetic moment in the laboratory. The physical moment and its derivative in an applied field are different observables.

**Scope update.** In the separate lowest screened mode, [evolving the matter and field freely](parent_energy_stability.md) reveals growth absent from the radius-only projection. The coupled result does not transfer a rate to the winding-five modes in this study.

## What can recover

Use the earlier interface inertia and time in units of the equilibrium scale. Project all matter and electromagnetic variables onto their instantaneous stationary response. If $u=\delta R/R$ and $v=\delta C/C$, the retained perturbation satisfies
$$
 u''=-(K/A)u+(C/A)v,\qquad v'=-\lambda(v-fu/C).
$$
The [existing stability criterion](sm_surface_response.md#when-does-a-disturbance-decay) gives decay precisely for $0<f<K$ when $K,C,\lambda>0$. The fixed-amount case has $f=0$ and $v=0$ and permits undamped motion. For $f>0$ track
$$
 D=(u')^2+(K-f)u^2/A+C^2(v-fu/C)^2/(Af).
$$
Starting with a small size displacement normalized to one, zero speed and no supply change, $D(400)/D(0)$ is 0.00269801 for the electron and 0.00269802 for the muon at unit rate. This is a measure of a linear perturbation. It is neither a surviving probability nor a decay rate. Full transport and negative-energy matter directions have not been tested for stability here.

Both spatial resolutions solve the pressure equation with the Maxwell fields readjusted. An independent four-point derivative solves again at $B=\pm0.001,\pm0.002$. The absolute moment and radius slope differences are below $10^{-9}$. The current slopes agree within $10^{-5}$ relative error using a projection onto the small opposite-current component to avoid subtraction near saturation. The fixed-amount test also differences the minimized work itself. The source [results](../artifacts/systems/lepton_environment.json) retain both mechanical controls.
