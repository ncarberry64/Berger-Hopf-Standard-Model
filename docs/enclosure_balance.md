# What balances a particle as its envelope forms?

Follow the excitation, its supporting environment and the region outside the moving envelope together. A change of state can leave a deficit in the reference population, put angular momentum into the electromagnetic field and transfer energy through an interface, all at once. Each contribution enters the total once. The [envelope terminology](BHSM_ENVELOPE_CLARIFICATION_20261110.md) leaves the actual partition to the local dynamics.

## Count the same generators on both sides

Use the matched composite-minus-parent prescription on both slices. Keep a common charge normalization, rotation axis, proper clock, orientation, boundary ensemble and pullback. Write each increment as $(Q,L,E)$, with $L$ the momentum along the dimensionless rotation generator $R K$ of the [lowest angular mode](slice_stress.md). This tests one rotation. A general configuration must also satisfy the constraints for the other generators.

On the closed round slice, Maxwell Gauss balance requires zero net electric charge. The ordinary electromagnetic field can carry momentum and energy but has no electric charge. Charged matter on the supporting surface can carry charge. Electric flux through an internal surface measures the enclosed charge in the chosen normalization. Adding that flux to the charge inventory would count it twice. Under the compact Killing constraint in the [stress calculation](slice_stress.md), the total angular momentum along $R K$ vanishes as well. Energy changes require a separate work balance. An expanding slice need not have a time translation symmetry.

## A simultaneous partition

For the positive signed $n=0$ harmonic, $p=3/(2R)$, deposit its normalized positive projector. Remove a negative projector from the reference population, with fraction $w$ in the same spin orientation and $1-w$ in the reversed spin orientation. This is a diagonal mixture. A hole already represents the opposite charge. Adding the corresponding conjugate particle again would count it twice.

For an independent field control choose an oriented orthonormal Killing frame $(K_1,K_2,K)$ on the round three-sphere. Use canonically normalized transverse initial data $\mathbf E=aK_1/\sqrt V$, $\mathbf B=bK_2/\sqrt V$. The fields are divergence free. Integrating their Poynting vector and energy density gives

$$
(Q,L,E)_{\rm EM}=(0,Rab,(a^2+b^2)/2),\qquad |L_{\rm EM}|\le R E_{\rm EM}.
$$

The deposited mode has $L=1$. The deficit has $L=1-2w$, so balance fixes $w=1+Rab/2$. This split exists only for $-2\le Rab\le0$. These are initial projections in test units. The transverse data do not establish an interacting Maxwell solution, a physical field normalization or a dressed occupation.

At $m=4$, $p=3$, $R=1/2$, $(x,y,z)=(4/5,0,3/5)$, $a=1$ and $b=-1$ the [exact calculation](../src/bhsm/systems/enclosure_balance.py) requires $w=3/4$.

| Matched change | Charge | Rotation | Energy |
|---|---:|---:|---:|
| Excitation | −1 | 1 | 5 |
| Deficit | 1 | −1/2 | 5 |
| Electromagnetic field | 0 | −1/2 | 1 |
| Required change elsewhere if no external work | 0 | 0 | −11 |

The last row is an inferred requirement. Its negative energy is a decrease relative to the parent. No reservoir or binding mechanism has been selected. With zero field the same budget requires $w=1$. The global harmonics are extended over the slice.

## Local transfer through a moving enclosure

For any of the three projected currents, take density $d$, normal flow $j_n$ and proper wall speed $u$ relative to the slice observer. The outward transfer integrates $(j_n-u d)\,dA\,d\tau$. The second term accounts for material swept across the moving cut even when its normal flow vanishes. The code evaluates the integrand. Integrate on the actual evolving area and time interval before using it in the inventory.

Let $F_1$ run from the interior into the wall and $F_2$ from the wall to the exterior. With matched changes $D_i$ and energy work $W_i$ excluding any transfers already counted, require

$$
D_{\rm in}+F_1=(0,0,W_{\rm in}),\quad
D_{\rm wall}+F_2-F_1=(0,0,W_{\rm wall}),\quad
D_{\rm out}-F_2=(0,0,W_{\rm out}).
$$

Internal transfers cancel on addition. For a homogeneous total with only expansion work, the summed work rate is $-H\Pi$ with $\Pi$ the integrated spatial stress trace. Local force and torque exchange must be assigned consistently, including all coupled sectors. A material cut with no independent surface storage requires $F_1=F_2$. A finite supporting layer can store a difference. This does not endow an ideal seam with a new action or a surface charge.

An independent unit-area, unit-time control with $u=1/2$ gives $F_1=(1,-1,-5)$ and $F_2=(3/4,-3/4,-6)$. The wall stores $(1/4,-1/4,1)$. Equating the transfers incorrectly leaves all global sums unchanged but fails the wall and exterior equations. The local values are illustrative signed integrals. They do not locate the extended mode in the preceding example.

## Which quantities remain to derive?

At an actual [AE4 event](../theory/ae4_c2_stratified_event_flux_assembly.md) the parent traction, returned child traction, source and constraint multiplier enter the same variation. Project their sum on an admitted symmetry tangent using $2\Re\langle Tq,\Pi_i\rangle$ for each term. The child return is retarded. Its transfer is internal to the complete balance. An ordinary moving envelope need not be such an event.

The [boundary charge analysis](../theory/bhsm_boundary_improved_event_mode_envelopment_charge_map_adjudication.md) identifies missing common generator, domain and boundary data for a full reset. To evaluate a physical split, supply the formed state and matched reference, field and carrier response, wall trajectory and support stress, and the normalized fluxes and work on that common domain. The constraints above test those inputs. They cannot choose a partner, field amplitude or enclosure speed independently.

Run `python -B -m pytest -q tests/test_systems_enclosure_balance.py` for the [replay and rejection tests](../tests/test_systems_enclosure_balance.py).
