# Pressure work and energy returned to a moving parent

[Main study](BHSM_PARENT_ENERGY.md) · [Cycle solver](../src/bhsm/systems/parent_energy_cycle.py) · [Supply balance](../src/bhsm/systems/parent_energy_supply.py) · [Field evolution](../src/bhsm/systems/parent_energy_motion.py) · [Checks](../tests/test_systems_parent_energy.py)

Use the existing [regular interface action](../theory/bhsm_covariant_bubble_interface_mechanics.md) with the [flat shared load](lepton_dilation.md). This comparison assigns the optical length to one dilation coordinate. It tests one moving scale of the surrounding differential and implies no spherical shape for the seed. The neutral population $C/R$ must be distinct from the electromagnetic energy. The same pressure and material remain when the pair is absent. An interface created only at occupation would require a different reference.

## Compare motion at equal radial action

Write $p$ for canonical radial momentum, $T=4\pi\sigma R^2$ for surface rest energy and $P_0$ for exterior pressure. Keep $\sigma=P_0=1$ in the previous tau units. With no renewal hold $C=1$. For $\nu=0,1$ use
$$
 \mathcal E_\nu=\sqrt{T^2+p^2}+\frac{4\pi P_0}3R^3+\frac{C+\nu H(mR)}{R}.
$$
The pressure term tracks external work. At $\nu=0$ remove both legs and their induced field. Keep $H$ from the [lowest screened pair](lepton_pressure.md) when occupied. Its dimensionless pressure work is $L=H-xH_x$ with $x=mR$. Hamilton's equations give
$$
 \dot R=\frac{p}{\sqrt{T^2+p^2}},\qquad
 \dot p=\frac{C+\nu L}{R^2}-4\pi P_0R^2-\frac{2T^2}{R\sqrt{T^2+p^2}}.
$$
For a closed cycle let $V$ contain everything after the square root in $\mathcal E_\nu$. The turning points satisfy $E=V+T$. On the outgoing arc
$$
 p_+(R)=\sqrt{(E-V)^2-T^2},\qquad
 I=\frac1\pi\int_{R_-}^{R_+}p_+\,dR,\qquad
 \mathcal T=2\int_{R_-}^{R_+}\frac{E-V}{p_+}\,dR .
$$
The force equation at zero momentum has one positive equilibrium per branch. Invert $I(E)$ separately. Matching the canonical action compares motion relative to each system's own minimum. It is a preparation choice.

| Action | Empty energy | Electron energy | Muon energy | Ratio after empty subtraction |
|---:|---:|---:|---:|---:|
| 0 | 4.548035 | 11.661622 | 11.662833 | 1.00017022 |
| 1/4096 | 4.550066 | 11.662997 | 11.664208 | 1.00017025 |
| 1/16 | 5.028965 | 12.005226 | 12.006465 | 1.00017774 |
| 1/2 | 7.469897 | 14.090157 | 14.091529 | 1.00020726 |
| 2 | 13.032056 | 19.450955 | 19.452536 | 1.00024623 |

The occupied minima come from checkpoint `94730436`. For each new orbit integrate on the sine parameter of the turning interval at 48 and 80 nodes. An independent time integration checks return, work, phase area and the average mass derivative. Speeds on the largest orbit exceed 0.98. Instantaneous optical adjustment is especially questionable there. The [bound on the whole class](parent_energy_bound.md) is independent of the illustrated amplitudes.

## Account for the renewing population

Use the previous unit logarithmic slope and equilibrium amount $C_*=R$. The earlier linear test fixed the response at equilibrium only. For a finite displacement choose
$$
 \dot C=\lambda(R-C)/R,\qquad \lambda=1 .
$$
This keeps the rate constant per instantaneous crossing time. It is a diagnostic continuation. Take the partial radial force at fixed $C$. Then $\dot{\mathcal E}_\nu=\dot C/R$ when the other coordinates obey their equations. If the storage of a passive supplier is a differentiable function $U(C)$ alone, require $(1/R+U'(C))\dot C\le0$ for every nearby radius on both sides of $R=C$. The sign change forces $U'(C)=-1/C$. The common integration constant drops out. With $C=1$ as the reference,
$$
 \mathcal W=\mathcal E_\nu-\log C,\qquad
 \dot{\mathcal W}=-\frac{\lambda(R-C)^2}{R^2 C}=-\dot Q,\qquad
 \Delta\mathcal W(t)+\Delta Q(t)=\Delta\mathcal W(0).
$$
Here $\Delta$ subtracts the empty evolution at the same time. $Q$ measures accumulated energy removed from the modeled degrees of freedom. No microscopic identification with heat or outgoing radiation follows. A history-dependent supplier need not have this storage.

On the positive screened branch $C/R-\log C\ge1-\log R$, so finite sublevels keep $R,C$ away from zero and infinity and bound $p$. A forward orbit has a nonempty compact limit set with constant $\mathcal W$. Within it $C=R$ and hence $\dot C=\dot R=p=0$. The positive root of $4\pi R^2(2+R)=1+\nu L/R$ is unique. This proves convergence for the instantaneous screened comparison. It does not prove attraction for the full field evolution.

For both the lowest mode and the linked optical mode the unoccupied root is $R=0.1905960593$ and $\mathcal W=3.143097883$. The electron excesses after stationary readjustment are 8.196012 and 24.302917 respectively. Only the former has the convergence result just derived. The [numerical ledger](../artifacts/systems/parent_energy.json) separates material, volume work, supply storage and pair energy.

## Follow charge and the field independently

Use the electromagnetic direction of the [paired local equations](coupled.md) and a prescribed real scalar. Evolve a unit Bloch vector $(X,Y,Z)$ and the common connection $a$, with $v=R\dot a$, $d=1/(4\pi^2 Z_{\rm kin})$ and $Z_{\rm kin}=16$. The full weak and scalar equations are outside this test. Put $k=3/2+a$,
$$
 \dot{\boldsymbol n}=2(m,0,k/R)\times\boldsymbol n,\qquad
 \dot a=v/R,\qquad \dot v=-4(a+d Z)/R .
$$
Set the vector and the field to zero in the empty run. The occupied energy replacing $H/R$ is
$$
 E_{\rm pair}=2mX+\frac{2kZ+(a^2+v^2/4)/d}{R}.
$$
The numerator of the second term replaces $L$ in the radial equation. Matter receives $2Zv/R^2$ per time from the field. Maxwell storage loses the same amount after separating dilation work. The code checks both exchanges independently.

Start all branches at the empty equilibrium radius and amount with $p=T/20$ and a common clock. Prepare each occupied vector once on its own positive screened line. No field reset is made. Launching into the same small volume causes a large excursion, with sampled speeds above 0.98. This stress test does not supply a formation process.

| At time 270 | Initial excess | Extra outgoing energy | Remaining excess |
|---|---:|---:|---:|
| Electron | 15.73178832 | 7.53577676 | 8.19601156 |
| Muon | 15.73224735 | 7.53556753 | 8.19667982 |

The sampled muon-to-electron ratio spans about 0.99989 to 1.00009. No extremum between samples is claimed. The balance closes within $5\times10^{-7}$ in absolute units. Two integrations with relative tolerances $2\times10^{-11}$ and $2\times10^{-12}$ agree on the stored comparison variables within $2\times10^{-6}$. The plotted trace uses every 24th observation.

An unrestricted tau continuation encountered loss of numerical resolution as the radius approached zero near time 201.46. The signed matter part had already crossed zero near 197.77664. The checked calculation records the earlier event $mRX+kZ=0$ and stops that comparison there. Continuing would give up the positive matter interpretation. No terminal tau mass or physical destruction event is inferred. The [stability analysis](parent_energy_stability.md) explains how this can happen while the projected radius restores.
