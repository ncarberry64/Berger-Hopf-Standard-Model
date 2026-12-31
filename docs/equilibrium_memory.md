# Recovering one flow from its history and energy

[Equilibrium study](BHSM_EQUILIBRIUM.md) · [Prior discrepancy](motion_memory.md) · [Implementation](../src/bhsm/systems/equilibrium_memory.py) · [Checks](../tests/test_systems_equilibrium.py)

**The saved ray moments require more energy than their recorded budget permits at trips 432 and 864.** The inconsistency belongs to the numerical representation. We keep those records intact. The comparison starts at 864 and uses the preceding trip already saved in its trace.

## A necessary energy test

Let a sky be the distribution of transported intensities over age and direction in a sector. Its measured moments are inner products with the retained angular or tensor functions. If $G$ is their bulk Gram matrix and $l$ their measured moments, the orthogonal projection has coefficients $G^+l$. The moment must lie in the range of $G$. Any unobserved orthogonal component has nonnegative energy. Consequently the two angular skies and one tensor sky require at least

$$
 E_{\min}=\tfrac12(l^TG^+l+b^TG^+b+m^TG_s^{-1}m).
$$

Use the bulk norm here. The face norm measures flux at the cut. This test uses the ray energy before adding the angular shift and interaction energies.

| Trip | Recorded sky energy less minimum |
|---:|---:|
| 36 | +0.0020760 |
| 144 | +0.0006540 |
| 288 | +0.0003656 |
| 432 | −0.0028291 |
| 864 | −0.0006784 |

A surplus permits unmeasured components. It cannot verify that the measured moments have the right history. Sparse snapshots cannot date the first error. At 864 the stored energy is 0.451388021 and the minimum is 0.452066404. The previous live-energy ledger can still close when two redundant representations drift apart.

## Use the preceding departure and driving fields

For the angular sky in contact and the reflecting tensor shear, use the saved degree-five spline. At flight age $r$ let $o(t-r)$ be the departing coefficient, $R$ the skew generator, $k$ the coupling and $f$ the driving field. The incoming distribution at that age and the measured moment follow by integration along the characteristic,

$$
 h(r)=o(t-r)-e^{Rr}\int_0^r e^{-Ru}Rk f(t-u)\,du,\qquad
 l=T^{-1}\int_0^T e^{-Rr}Q h(r)\,dr.
$$

$Q$ is the face Gram. Use the same integrand for the full delay integral and $\int h^TQh/(2T)$ for the energy. The uniform angular component needs a shift of $1.62834\times10^{-9}$ to restore the saved rigid inventory. The transparent angular and diagonal tensor skies start in the finite age span and their forcing and unrestricted transport preserve it. Use their projected energies and reconstruct the redundant diagonal departure from its moments and driving field. This choice assumes no hidden free waves outside that span in the transmitting sectors.

The first reconstruction costs 0.01256504 in the contacting angular sky, 0.42826272 in the transparent sky, 0.01129298 in the diagonal tensor and 0.00002134 in the shear. Including the changed angular field energy and strain coupling raises total live energy by $\delta=0.000755145071$. Preserve this case as `trace`.

## A comparison at the original total energy

The transparent nonconstant moments have room for a change invisible to the instantaneous shift. Let $K$ be the angular coupling with constant rows set to zero, and $b_m$ the nonconstant part of the transparent moments. Define

$$
 r=b_m-GK(K^TGK)^{-1}K^Tb_m,\quad E_r=\tfrac12 r^TG^+r .
$$

Then $k^Tr=0$, the rigid moment is unchanged and $r^TG^+ b=r^TG^+r$. Thus $b\gets b+(\sqrt{1-\delta/E_r}-1)r$ lowers sky energy by precisely $\delta$ without changing the reconstructed instantaneous shift. Here $E_r=0.37446455$ and the multiplier is 0.998991191. The original column, Maxwell data, material velocity, strain and both angular inventories survive. The final sky energy is 0.451386932 and the live-energy error is below $10^{-12}$. The adjustment changes the future transparent response. This is one admissible choice, with no claim of unique physical reconstruction.

For each subsequent flight on the corrected branches reconstruct from its own trace and **record** the signed live-energy change. No further rescaling is performed. This is numerical synchronization, never a physical supply of work. The maximum absolute difference in the starting state or trace between six and eight Gauss nodes per cell was below $10^{-12}$. Applying the reconstruction again without rescaling had the same accuracy. Synchronizing a past trace and current moments can leave a small jump in the outgoing boundary relation. At 1152 the two-sided discrepancy is $4.30\times10^{-7}$ at 192 cells and $7.34\times10^{-9}$ at 384. The forward estimate uses the incoming side. We allow distinct one-sided limits.

## Compare four paths

All start from the same saved trip. Each advances 288 trips. The fine branch bisects the same spline after the energy adjustment.

| Path | Cells | Start live energy | Mixing | Final +6.5 share | Sum of absolute subsequent numerical changes |
|---|---:|---:|---:|---:|---:|
| `reference`, original | 192 | 8.490719 | 0.309208 | 0.836914 | None applied |
| `trace`, trace only | 192 | 8.491474 | 0.303619 | 0.837726 | $9.38\times10^{-8}$ or less |
| `matched`, energy preserved | 192 | 8.490719 | 0.303599 | 0.837725 | $9.38\times10^{-8}$ or less |
| `fine`, energy preserved | 384 | 8.490719 | 0.303600 | 0.837725 | $6.25\times10^{-10}$ or less |

All 288 untouched endpoints failed the necessary energy test. All reconstructed branches passed at every new endpoint before synchronization. Between the two energy-matched grids the largest difference in a trip's mean contrast was $1.5\times10^{-8}$, compared with $0.000710$ between the original and matched branches. The controls support robustness of the observed coarse behavior. They cannot correct earlier trajectory error, prove interval accuracy, or replace tests of higher angular resolution.
