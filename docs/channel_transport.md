# Separating motion from the fields it induces

[Charged channels](BHSM_CHARGED_CHANNELS.md) · [Impulse and energy](channel_impulse.md) · [Calculation](../src/bhsm/systems/channel_transport.py) · [Unforced restart](../artifacts/systems/charged_channels_history.json)

## Which parent is being compared?

At trip 1154 remove the classical pair using the [coordinate velocity match](parent_contact_energy.md). Keep the transverse Maxwell data, the material position and strain, and compensate both angular inventories with the corresponding change to the incoming rigid component. The longitudinal field follows its constraint. The occupied and empty parents have identical coordinate velocity at the cut. For the electron the live optical energy changes from 8.185380871 to 0.312879602. The difference 7.872501269 has instantaneous rate +0.002495357 because the two mixing rates differ. This is an instantaneous moving subtraction.

On this empty reference the additional charged column is zero. Its equation is homogeneous in the column for any mass perturbation. It remains zero and contributes zero scalar response, even though the other fields are moving. This removes only the explicitly added classical pair. An occupied quantum reference could polarize even without an added particle.

## Follow the same initial disturbance twice

1. Continue the undisturbed state through 1156 with the inherited incoming data. At every knot of the 384-cell grid per trip record the complete unperturbed charged Hamiltonian, including the moving strain, flow and fields.
2. Hold that time-dependent Hamiltonian fixed for both the original column $c$ and the initial variation $-iMc$. Evolve both with the same propagator $U$. The prescribed response of $S=2c^\dagger M c$ is $4\,\mathrm{Re}[(Uc)^\dagger M U(-iMc)]$. The reconstruction of the original column differs from the coupled trajectory by less than $8.5\times10^{-11}$ in norm. Switching from fifth to seventh degree interpolation within each trip changes the sampled response by less than $7.5\times10^{-11}$.
3. In the [paired impulse trials](channel_impulse.md) let the magnetic field, electric constraint, stresses and returning motion evolve with the disturbed column. For prescribed propagation the exact difference $S(+h)-S(-h)$ is the linear response times $\sin(2h)$ because the rotation is exact and the observable quadratic. Subtract the prescribed response after removing that factor from the coupled difference,

$$
 d_h=\frac{S_{\rm coupled}(+h)-S_{\rm coupled}(-h)}{\sin(2h)}-\chi_{\rm prescribed},
 \qquad d=\frac{4d_h-d_{2h}}{3},\qquad h=5\times10^{-5}.
$$

Here $d$ estimates the change through the **induced** fields. It contains all channels of their response together. The two resolutions share a trajectory discretization. Their difference tests sensitivity to the impulse size only.

| Trial | Prescribed at $T$ | Prescribed at $2T$ | Induced at $T$ | Induced at $2T$ | Peak absolute induced | Peak change on halving impulse |
|---|---:|---:|---:|---:|---:|---:|
| Electron | −0.2293511 | −0.4698687 | unresolved | unresolved | $3.1\times10^{-10}$ | $7.5\times10^{-9}$ |
| Muon | −0.2057374 | −0.4230306 | $-3.31\times10^{-7}$ | $1.74\times10^{-7}$ | $1.20\times10^{-5}$ | $7.5\times10^{-9}$ |
| Tau | +2.3427048 | −2.5832593 | +0.0004445 | −0.0168283 | 0.0188333 | $5.7\times10^{-9}$ |

$T=2\pi$ in optical time. Peaks are over the sampled grid. The electron's residual is below the impulse-size check. The sign change of the tau at the two returns is already present in prescribed propagation. At the second return, allowing the fields to respond increases its magnitude by about 0.65%. A response measured at these two instants is neither a permanent shift nor an oscillation period.

## Why small masses can have little induced response

There is a conditional symmetry check in the [two-row equation](encapsulation_rows.md). The row sign $Z=\mathrm{diag}(I,-I)$ changes $M$ to $-M$. All field sources other than the probed scalar use row-diagonal bilinears. A change $(x,h,c)\mapsto(-x,-h,Zc)$ therefore reverses $S$ while preserving those sources. Both scalar derivatives with respect to impulse area, and hence their difference, are even in $x$ for preparations related by this sign change.

If the lower row vanishes at $x=0$, it remains empty without an impulse. Its first variation under a scalar pulse is entirely in that row. All first variations of the row-diagonal sources then vanish. The induced response is zero there. For a smooth sign-related preparation through zero the induced term is therefore $O(x^2)$ on a fixed finite time window. This argument does not impose such a preparation on the saved histories or estimate the long-time coefficient.

## What is safe to continue?

The [saved file](../artifacts/systems/charged_channels_history.json) contains unforced data only. The added mixing over both trips is 0.00207181, 0.00207064 and 0.00169207 in electron, muon and tau order. Minimum sampled torus contrasts exceed 0.681 in all three. Persistent contrast over this short interval is compatible with ongoing loss. It does not establish restoration or final encapsulation. Only the electron continues the original release.
