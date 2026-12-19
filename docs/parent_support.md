# How the parent geometry can maintain a differential

[Main study](BHSM_KNOT_RESPONSE.md) · [Formation](knot_formation.md) · [Calculation](../src/bhsm/systems/parent_support.py) · [Checks](../tests/test_systems_parent_support.py)

The surface already carries spacetime flow in Norman's account. The knot changes which paths that flow can take. The electric field responds, and the parent receives the reaction. A shape can be stationary on average with continuing transmission. The following two calculations separate a surviving difference in flow from a restoring force on the surface contact. They use different coordinates. No angular speed or force is transferred between them.

## Can the electric response eliminate an existing differential?

Use the [saved axial spacetime equations](compact_twist.md) with $u=\sin\chi$, spatial radius $R$, charge profile $Q=q u^3$, prescribed total canonical angular source $J_c=S u^5$, constant stiffness $Z>0$, and $\kappa>0$. Here $S$ is an oriented source amplitude. Its sign and strength are controls. It can be held before the charge is introduced. This uses differential inertial rotation as one measurable component of the proposed pre-existing flow.

The unloaded derivative is $\omega_0'=-3\kappa S u/(4\pi R^3)$. A constant angular velocity can be removed by changing coordinates. Its spatial derivative cannot. A normal observer measures a combination of the mode frequency and local rotation as in the [core and surface amendment](BHSM_NORMAN_CORE_SURFACE_AMENDMENT_20261022.md). For zero direct current in that normal frame, a regular magnetic potential $a$ satisfies

$$
 (-\partial_\chi^2+2/u^2+\lambda u^2)a=f u^4,\qquad
 \lambda=\kappa q^2/(8\pi^2 ZR^2),\qquad f=3\kappa q S/(16\pi^2 ZR^2).
$$

The field carries angular momentum. Its return leaves $J=J_c-2Qa/3$, so $h=\omega'/\omega_0'=1-\lambda a/(f u^2)$ on the interior when $qS\ne0$. Substitution gives

$$
 -\frac{(u^4 h')'}{u^4}+(4+\lambda u^2)h=4,\qquad
 \boxed{\quad \frac{4}{4+\lambda}\le h\le1 .\quad}
$$

The two constants are respectively a subsolution and a supersolution. Test the weighted difference against its wrong-sign part. The endpoint flux vanishes for regular $h$, and both derivative and potential terms have positive sign. This proves the bound for any finite $\lambda\ge0$ within the linear orientation equation. **The return can weaken the differential but cannot erase it.** The saved example gives $h=0.99860246$ at the equator, above the global floor 0.99840319. This is a dimensionless control, not a measured fraction for the electron.

If a direct current is admitted, forcing $\omega'=0$ instead requires $a=3S u^2/(2q)$ and $j_\perp=6ZS/(qR^4)$ in this convention. The magnetic field then remains. Forcing both $a=0$ and $\omega'=0$ requires $J_c=0$. This is the sense in which the imposed geometry can prevent complete equalization. The physical parent source must still be derived. Axial symmetry and a static radial gradient alone cannot supply an orientation.

The [surface flow archive](../artifacts/systems/surface_flow.json) also contains an example with identical throughflow and opposite circulations. In a smooth closed domain a purely passive current $j=K\nabla p$ with positive $K$ and $\nabla\cdot j=0$ would give $\int\nabla p\cdot K\nabla p=0$ by parts. A circulating sector, time dependence or exchange is needed to evade that restriction. Persistent flow does not by itself imply a pump consuming energy.

## A displacement carried by the parent, with electric contact intact

Now use signed depth $x$ across the two [parent caps](joint_caps.md), $c=\cos x$, $s=\sin x$, $F=(2x+\sin 2x)/\pi$ and $\Lambda=1-F^2$. All signed integrals have measure $dx/2$ on $[-\pi/2,\pi/2]$, equivalent to a folded integral on even functions. Take the [saved normalized probability](volume_source.md) $P=15c^2\Lambda^2/(2\pi)$, $\zeta=\int P/c$, $\beta=P/(\zeta c)$. For the independent field gradients all integrals below use that same convention.

Move the occupied profile and what it samples on the electric surface together relative to the prescribed material geometry. This is a virtual displacement of the contact inside a smooth parent. It leaves no empty gap. It relaxes the earlier requirement that $P$ remain locked to a fixed material label. The test is conditional because the microscopic normal state could restrict such motions.

Use $dx_\epsilon/d\epsilon=\cos x_\epsilon$, $x_0=x$. The poles stay fixed. Since $\operatorname{arsinh}\tan x_\epsilon=\operatorname{arsinh}\tan x+\epsilon$,

$$
 \sec x_\epsilon=\sec x\cosh\epsilon+\tan x\sinh\epsilon,\qquad
 r_\epsilon=r\,\operatorname{sech}\epsilon,\qquad
 \langle\beta_\epsilon,v\rangle=
 \int\beta(1+s\tanh\epsilon)v(x_\epsilon).
$$

The inverse angular length grows under displacement to either side. The geometry alone therefore gives the matter pressure trace $\Pi=2P_t+P_l$ as the second derivative of the energy with respect to dimensionless $\epsilon$. This follows from $\partial_{\log r}H_m=-\Pi$. The electric contact is carried through the same normalized projection.

Let $L=-(\Lambda c\,\partial_x)'+4\Lambda/c$ act on the radial profiles and $v=L^{-1}\beta$ on the even sector. Write $\gamma=\sum_i D_i^2/C_i$ for the squared total field load of the occupied state divided by the two kinetic coefficients, as in the [static comparison](electron_equilibrium.md). The field solution is $u_i=-D_i v/C_i$. Differentiating at the symmetric state gives

$$
 \dot\beta=2s\beta-c\beta',\qquad
 H_2=\langle\ddot\beta,v\rangle
 =\int c(s\beta+\dot\beta)v',\qquad
 H_1=\langle\dot\beta,L_{\rm odd}^{-1}\dot\beta\rangle .
$$

Dots here denote displacement derivatives. The first load is odd and the first variation of an even field reading vanishes. The changing field in this sector is $-D_i L_{\rm odd}^{-1}\dot\beta/C_i$. Substitution into the second variation gives

$$
 K_{\rm held}=\Pi-\gamma H_2,\qquad
 \boxed{K_{\rm adjusted}=\Pi-\gamma(H_2+H_1).}
$$

This includes the field cost once. Equivalently, the relaxed susceptibility has second derivative $2(H_2+H_1)$ and the stationary energy derivative with respect to susceptibility is $-\gamma/2$. Scalar and occupation coordinates have no first-order cross term with this odd variation by reflection symmetry. No physical oscillation rate follows without a normal kinetic term.

## A positive restoring force with a remaining load

The saved even solution decreases toward a pole, giving $H_2\le0$. The odd field is continuous through the median and vanishes there. Dropping its positive gradient energy in the variational bound gives

$$
 H_1\le\int_0^{\pi/2}\frac{c\dot\beta^2}{4\Lambda}\,dx<2.9.
$$

Indeed $\dot\beta=K c\Lambda(3s\Lambda+16Fc^3/\pi)$, $K=15/(2\pi\zeta)$. Use $\Lambda\le c^3$, $F\le4s/\pi$ and $\int_0^{\pi/2}s^2c^{12}\,dx=33\pi/4096$. The resulting upper bound is $K^2(3+64/\pi^2)^2\,33\pi/16384<2.9$.

Here $S=\sum z_i$ denotes the occupation sum in the cap problem, unrelated to the axial amplitude above. For $t=Wa^2(w-b)/(4rS)$ the [shared equations](joint_caps.md) give $0\le t\le1/4$ and

$$
 \gamma r^2/S^2=\frac{(1/2+t)^2/8+3(3/2-t)^2/40}{\pi^2}.
$$

The endpoint maximum gives $\gamma<0.0206 S^2$. With $S<3$ and $\Pi>2.99S$ on the stated branches, $K_{\rm adjusted}>2.81S>0$. The pressure bound follows by writing $\Pi=SB+S^2/(2Wa^2)-3U-Wa^2(w-b)^2/(8r^2)$, $B>2.99$ and $U=Wk(a^2-1)^2/4$ using the stationary boxes. The remaining angular term exceeds $3U$.

| Occupation and deficit | Geometry term | Fields held | Fields adjusted | Outward broadening derivative |
|---|---:|---:|---:|---:|
| Electron | 3.00818 | 3.01800 | 2.99793 | 0.32123 |
| Muon | 3.00275 | 3.01254 | 2.99254 | 0.32065 |
| Tau | 2.12680 | 2.13171 | 2.12168 | 0.22690 |
| All three | 8.09821 | 8.17000 | 8.02331 | 0.86961 |

The numbers use 16 functions of each parity. They give $H_2=-0.51194646$, $H_1=1.04612338$. A separate calculation transports the measure first, solves the two-sided field equations and checks centered differences. The figures illustrate the continuum sign and are not a validated bound on every digit.

For the last column, instead broaden symmetrically with $\tan x_\epsilon=e^\epsilon\tan x$. The first derivative of the energy is $\Pi b-\gamma\int\beta[(s^2-b)v+scv']$ with $b=\int\beta s^2$. The integral is nonpositive because $v$ decreases and $s^2$ increases on the folded interval. Hence broadening costs energy even after allowing the fields to respond. Narrowing lowers it. A state that can vary in this direction requires an opposing load from normal motion or material response.

This supplies a geometric reason to return toward the median. It does not yet balance the width or the pressure at a pole. Translating the contact, varying its normal spread and changing the local lateral footprint in the [electric test](electric_contact.md) are different variations. Converting one into another needs the moving state and the parent metric. The work and flux identities in [normal balance](normal_balance.md) keep that reaction on the parent side. If the surface continually replaces energy lost locally, the incoming power must equal the outgoing power on average. A conservative motion can carry stress and circulating flux with zero net replacement power.
