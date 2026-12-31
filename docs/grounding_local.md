# Where field energy and momentum go at trip 1431

[Grounding study](BHSM_GROUNDING.md) · [Moving cuts](forward_transfer.md) · [Calculation](../src/bhsm/systems/grounding_local.py) · [Checks](../tests/test_systems_grounding_local.py)

**At the half-occupation cut energy flows outward and the electromagnetic energy inside still rises.** The effective current gives the field energy faster than the field sends it out. The electric field parallel to the magnetic lines accounts for most of the work there. It produces no direct outward energy flux and has no radial force component in this geometry.

## Reconstruct the two electric quantities

Follow the [stored cuts](identity_flux.md) of the electron and its four disturbances without advancing any of them. The tube $y\ge a$ surrounds the first axis. Use $y=\cos^2 x$, area $A=2\sqrt{y(1-y)}$, volume element $A\,dx$ and outward boundary speed $s=-\dot a/A$. Integrated amounts use the optical sphere of total volume one. The orthonormal directions in the tables are outward, first angle and second angle. Increasing $x$ decreases $y$, so the cross product in this order has the opposite sign from the usual right-handed array convention.

Use the [same canonical energy](sm_surface_flux.md#reconstruct-the-normal-force-and-electric-flux). Write $\mathcal A[p]$ for the angular potential, $B=\operatorname{curl}\mathcal A[p]$, $v$ for the canonical rate and $\lambda$ for the optical coupling. Distinguish the stored electric displacement $D$ and the reference field $E$ entering Faraday's law,

$$
 D_x=\lambda Q/A,\qquad D_{\rm tan}=-\mathcal A[v],\qquad
 E=D+\delta,\qquad \delta=\mathcal A[v-\dot p].
$$

Here $Q$ is the signed enclosed occupation and $\dot p$ includes [material response](response_flight.md#follow-the-disturbance-through-the-parent). The radial field uses the Gauss representative. Additional radial gradient terms in another decomposition of the parent Hamiltonian would change the local power split. The parallel component is unaffected by any radial change.

The projected equations give $\dot B=-\operatorname{curl}E$ and the effective current $J=(\operatorname{curl}B-\dot D)/\lambda$. Compute $\dot D_x$ from the fixed-cut charge rate, and use the stored squared curl eigenvalues $4(j+1)^2$ for the angular part. For comparison $J_0$ has the same continuity current and the bare angular current from the charged column. $J-J_0$ includes the shift and stress terms. Neither definition supplies a microscopic dissipation law.

## Energy in a moving tube

Let $U=(|D|^2+|B|^2)/(2\lambda)$ and $S_E=E\times B/\lambda$. Write $\int$ for integration over the instantaneous tube and a subscript $a$ for a rim value. Direct differentiation gives

$$
 \frac{d}{dt}\int U=-A_a(S_{E,x}-sU)_a-\int J\cdot E
 -\int\delta\cdot\dot D/\lambda .
$$

The last signed term corrects the stored energy convention. An independent form uses $S=D\times B/\lambda$, $J\cdot D$ and the correction $-\int B\cdot\operatorname{curl}\delta/\lambda$. Both give the same stored rate. Project $E_\parallel=B(E\cdot B)/|B|^2$ where the field is nonzero. Its cross product with $B$ vanishes. This work split cannot assign the outward Poynting flux itself to a parallel voltage.

All entries below are **$10^{-3}$ optical units per optical time** for the original arm. Positive work means energy given to the effective current. Net out subtracts the energy swept in by surface motion. Each row is a separate nested region.

| Occupation | Fixed out | Swept in | Net out | Parallel work | Other work | Correction | Stored rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.63559 | 1.04429 | −0.40870 | −1.19476 | +0.07525 | −0.00141 | +1.52680 |
| 0.50 | 1.59020 | 0.79999 | 0.79022 | −1.80906 | −0.10764 | −0.00195 | +1.12454 |
| 0.75 | 2.07943 | −3.33296 | 5.41239 | −1.97282 | −1.09160 | −0.00252 | −2.35049 |

At the half cut the bare reference gives parallel work $-1.80992$ in these units. The canonical fixed flux is $1.58704$. The magnetic part of the stored rate alone is $+0.08939$. All five cases have the same net flux and total stored rate signs at these cuts. Both additional stationary cuts also send energy outward.

## Momentum, angular transfer and pressure

For the reference Maxwell stress $T=U I-(DD^T+BB^T)/\lambda$ and momentum $S$, apply $L=\mathrm{diag}(1,\cos x,\sin x)$ to obtain a radial component and the two angular momenta. The local field balance is

$$
 \frac{d}{dt}\int LS =
 -A_a[L(T_{\cdot x}-sS)]_a
 -\int L(\rho D+J\times B)
 -\int L(D\times\operatorname{curl}\delta)/\lambda
 +\begin{pmatrix}\int(-\tan x\,T_{\phi\phi}+\cot x\,T_{\psi\psi})\\0\\0\end{pmatrix}.
$$

The geometric term comes from differentiating the outward frame. The angular rotation generators are Killing fields, so no such terms enter their balances. To isolate the electric torque split $\rho D+J\times B$ into $\rho E_\parallel$, $\rho E_\perp+J\times B$ and $-\rho\delta$.

At the half cut, in the same optical scaling, the net outward momentum and angular fluxes are $(1.34399,1.95062,0.06556)$. The integrated parallel electric force and torques are $(0,-1.89996,+0.18783)$. The corresponding stored momentum rates are $(1.55140,0.35746,-0.12262)$. These are bulk transfers. The moving normal stress $(T_{xx}-2sS_x+s^2U)/(1-s^2)$ is smooth across each surface. Its jump is zero, so it supplies no separate force on a thin wall here.

The numerical balance residuals, including the independent stored energy and magnetic checks, are below $3\times10^{-15}$ on the 25 cuts. Raising quadrature order from 96 to 192 changes the integrated parallel work by less than $10^{-15}$. These checks concern the retained smooth fields. They leave any physical transfer from the effective source to the parent, long-term recovery and localization of a reconnection region to separate tests.
