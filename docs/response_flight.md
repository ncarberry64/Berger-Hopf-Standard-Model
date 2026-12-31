# Two launch times on the moving surface

[Moving response](BHSM_MOVING_RESPONSE.md) · [Forward calculation](../src/bhsm/systems/response_flight.py) · [Numerical record](../artifacts/systems/moving_response.json) · [Checks](../tests/test_systems_moving_response.py)

## What is responding?

The [incoming histories](../artifacts/systems/charged_channels_history.json) contain a charged column and a reflected vacancy, Maxwell data, the deforming material and the preceding paths of angular and pressure disturbances. Only the electron continues the original release. The muon and tau inherit the alternate preparations at 1152. Their prior preparation work remains in the earlier ledger. The three are separate initial value problems.

Let $h_k(y)=\sqrt{2k+1}P_k(2y-1)$ and $M_k=X\otimes C[h_k]$ be the [projected spatial multipliers](response_projection.md). $X$ exchanges the charged rows. Put $A=Z\otimes\sigma_3$ for the bare Hopf current generator. The Pauli signs act on the row and spatial spin indices respectively. In the first-order column equation the external probe is

$$
 \delta H_f(t)=\sum_{k=0,2}(\delta a_k(t)+t_f\delta b_k(t))M_k-\delta B(t)A .
$$

$a$ probes the gauge auxiliary vertex and $b$ the intrinsic vertex scaled by the tau Yukawa. The family weight $t_f$ is retained from [Operation Muon](../artifacts/systems/operation_muon_family_pauli_20261215.json). The magnetic input $B$ is the coefficient of the same [Hopf potential](lepton_optical.md) used for the stationary current comparison, with charge removed. It acts directly on the matter column. The induced Maxwell field evolves independently. The probe is neither an incident free Maxwell wave nor an applied torque on the parent.

For a pulse with generator $O=M_0,M_2,-A$ and area $\theta$, apply $e^{-i\theta O}$ to the complex column. Leave all canonical parent data and incoming traces alone. Recalculate Gauss and both angular constraints immediately. This preserves the column norm and rigid inventory. The nonconstant projection need not preserve individual angular or local density components. The measured conjugate quantities are

$$
 S_k=2c^\dagger M_k c,\qquad J=2c^\dagger A c .
$$

The immediate change of $2c^\dagger Lc$ per unit area is $2i c^\dagger[O,L]c$. The first variation of **total** energy is $-d(2c^\dagger O c)/dt$ at the unperturbed cut by Hamiltonian variation. At finite area use the full energy difference, including the changed strain coupling, field energy and shift square. Subsequent energy loss to mixing is tracked separately.

## Follow the disturbance through the parent

The [inherited equations](preparation_dynamics.md) update all fields, including the pressure work, outgoing trace and incident history on the next trip. In the [radial Maxwell basis](../src/bhsm/systems/selection_radial.py) the constant profile has value $\sqrt2$. Denote the transverse coefficient and canonical rate by $p_0,v_0$. Record $P=\sqrt2 p_0$ and the effective source

$$
 J_{\rm drive}=\frac{\sqrt2}{\lambda}(\dot v_0+4p_0)
 =J-\frac{\sqrt2}{2}(\mathrm{cross}^T\rho)_0+
   \frac{\sqrt2}{\lambda}(\mathrm{flow}_v)_0 .
$$

The cross term contracts the instantaneous shift with the Gauss improvement. The last term is the reciprocal [stress variation](../src/bhsm/systems/preparation_force.py). The same variation also affects $\dot p$, so $v$ is not generally the coordinate velocity. $P$ measures a transverse potential with nonzero curl. Matching a current at one instant does not fix that potential.

Define $K_f(t,s)$ to map the three effective impulse areas to the recorded outputs at $t\ge s$. If $D_f$ maps $(a_0,a_2,b_0,b_2,B)$ to $(a_0+t_fb_0,a_2+t_fb_2,B)$, the complete small input response is $K_f(t,s)D_f$. For the scalar and magnetic conjugates it is

$$
 D_f^T\,\mathrm{diag}(1,1,-1)\, K_f^{[S_0,S_2,J]}(t,s)\,D_f .
$$

This reconstructs both charged vertices, their mixed entries and the magnetic entries at the tested launches. A general history would require integrating $K_f(t,s)D_f$ over all launch times. These two columns in time do not specify that integral. The intrinsic and auxiliary fields still need their own finite dynamics. A separate free oscillator for the auxiliary vertex would change the action.

At the same elapsed delay $T=2\pi$, the current derivatives per unit pulse area are

| Preparation | Launch | Uniform exchange | Degree two exchange | Magnetic |
|---|---:|---:|---:|---:|
| Electron | 1156 | −0.00005385 | −0.00007593 | +0.009657 |
| Electron | 1157 | −0.00005625 | −0.00007820 | +0.011569 |
| Muon | 1156 | +0.015254 | +0.012865 | +0.011079 |
| Muon | 1157 | +0.018422 | +0.015341 | +0.013234 |
| Tau | 1156 | −1.205564 | −1.028665 | −0.167966 |
| Tau | 1157 | +0.031032 | +0.025139 | +0.287157 |

All three tau signs reverse. Even in the electron trial the magnetic result changes by almost 20%. A response depending on elapsed time alone cannot reproduce these data on the moving history. No physical decay, permanent mass change or anomalous magnetic moment follows from this finite delay.

## The matched parent moves too

Remove the pair only at 1156 by the [coordinate-velocity match](parent_contact_energy.md). Keep the transverse Maxwell data and compensate both angular inventories. Add the corresponding uniform rigid shift to every sample of the incoming angular trace. Its rotation generator vanishes. From this point the empty parent takes its own departures and receives its own returns. At 1157 we **do not** reset it to match the occupied surface again. The charged column stays zero, so the external matter rotations do nothing on the empty branch. This comparison excludes polarization by an additional quantum reference sea.

For each trajectory remove the earlier mixing integral from further comparisons. $L_o,L_b$ are the incremental material and shear losses on the occupied and empty branches. $E$ is the difference between the live energies. The budget gives

$$
 E(t)=E(0)-L_o(t)+L_b(t),\qquad
 E(0)-L_o(2T)\le E(t)\le E(0)+L_b(2T).
$$

Both losses are nondecreasing in the retained equations. The comparison can therefore gain energy even as both live energies fall. In optical units,

| Preparation | Initial excess | Occupied loss | Empty loss | Final excess | Mean excess |
|---|---:|---:|---:|---:|---:|
| Electron | 7.84518337 | 0.00187372 | 0.00379644 | 7.84710610 | 7.84712831 |
| Muon | 7.84518744 | 0.00187279 | 0.00379859 | 7.84711323 | 7.84713455 |
| Tau | 7.84215488 | 0.00150014 | 0.00417182 | 7.84482656 | 7.84458936 |

Allowing $10^{-7}$ numerical slack at the endpoints, even independent positive averages over these trips give $E_\mu/E_e<1.000724$. This excludes assigning the entire matched excess directly to mass with one common conversion. It does not address a separate rest pole. The absolute parent support cost remains unspecified.

## Numerical checks and data

The integrator uses 384 cells per trip, the saved fifth-degree interpolation and relative tolerance $10^{-10}$. New pulse trials start at 1156 and 1157 and end at 1158. Use centered differences at $2h,h$ with $h=10^{-4}$ and the combination $(4D_h-D_{2h})/3$. Peak changes on halving are below $4\times10^{-7}$ over the recorded components. All work-derivative discrepancies are below $1.3\times10^{-8}$. The maximum unscaled energy drift is below $5.1\times10^{-11}$. These are numerical checks on a fixed spatial and temporal representation. They provide no continuum error bound.

In [the results](../artifacts/systems/moving_response.json) the output axis is listed in `outputs`. The names `uniform` and `quadrupole` mean degree zero and degree two of the even radial Legendre expansion. The latter describes a spatial multiplier. It carries no assigned external particle multipole. Each trace saves 48 intervals per trip. Integrals and maxima use all knots. `background.excess` is occupied minus empty in every component, including mixing. `launches` records derivatives for each effective input. Only the [unforced states](../artifacts/systems/moving_response_history.json) are restart data.
