# Can the same passing streams supply both angular motion and pressure?

[Overview](BHSM_ANGULAR_SUPPORT.md) · [Orbit convention](support_flux.md) · [Local stress](axial_drive.md) · [Calculation](../src/bhsm/systems/support_streams.py) · [Checks](../tests/test_systems_support_streams.py)

This comparison uses positive null streams with uniform orbital phase on the **frozen spacetime differential** of the earlier projection. It gives a way to infer which paths would have to be occupied. It supplies no microscopic scattering rule.

## From the desired pattern back to the paths

For a great circle with minimum $s=\cos x$ equal to $a$, its energy distribution per $dx/2$ is $2s/(\pi\sqrt{s^2-a^2})$ where $s>a$ and zero elsewhere. Let $E(a)$ denote its population energy density per unit impact parameter. Write $n_z$ for the signed direction cosine of the angular motion, $j=E\,\overline{n_z}$ and $d=E(3\overline{n_z^2}-1)/2$. With the same Hopf generator and $\zeta=R/r$ as before, the angular density $\ell$ and axial pressure excess $g$ satisfy

$$
 \ell=T(\zeta a j/2),\qquad s^2 g=T(a^2 d),\qquad
 (Tf)(s)=\frac{2s}{\pi}\int_0^{\pi/2} f(s\sin\theta)\,d\theta .
$$

Substitute $a^2$ as integration variable and apply the Abel inverse. For $F=Tf$ vanishing at zero this gives

$$
 f(a)=\int_0^{\pi/2} F'(a\sin\theta)\sin\theta\,d\theta .
$$

Use the saved [angular density](axial_shift.md) and the field plus occupation axial stress. Specifically, with $p=\Lambda s$ and $A=(-1/2,-1/2,1)$ contract the following vector componentwise for each wave, then sum,

$$
 g_{\rm old}=p\sum_i A\cdot\left[(U_i'/\zeta)^2-
 (2U_i/(\zeta s))^2-V_i^2-\frac{15\Lambda}{2\pi\zeta}U_i J_i\right].
$$

Here $J_i$ is the corresponding projected current, including the scalar term for the difference connection. Pressure means the axial component minus the mean transverse component. The inversion interpolates the smooth factors after removing $s^6$ from $-\ell_{\rm old}$ and $-s^2 g_{\rm old}$. Forward integration reconstructs the targets to within $10^{-9}$ at the checked depths. The mean gap is $\int a d\, da$.

A nonnegative population requires $E\ge d$ and $E(E+2d)\ge 3j^2$ by the first two direction moments. The least energy density is therefore

$$
 E_{\min}=\max\{d,\sqrt{d^2+3j^2}-d\}.
$$

For positive $E$ take the two latitudes $n_z=\pm\sqrt{(1+2d/E)/3}$, mixing their weights for the specified mean and averaging around the axis. At zero latitude the mean must vanish. This realizes the moments. Smoothness at shrinking orbits is a separate condition.

## Two different questions

**Resolve the existing signed return.** Invert the original $-JP$ alone, then compare it with the return that cancels the wave term everywhere. Both have the same sign throughout the sampled paths and total generator $-0.99833425$. The angular condition alone requires energies 2.13620 and 2.24865 respectively in $rH$. A common inventory costing 2.47436, the integral of the larger absolute directional density at each $a$, can realize either. Split oppositely directed paths at fixed speed. This retains energy and spatial pressure between those two stream assignments. It does not establish equality to the original matter stress.

Now replace **all** matter, scalar and interaction stress by these streams while keeping the pure fields. Give them all of the saved non-wave energy plus the larger disturbance, $E_{\rm tot}=3.007417$. Put $B=2J/\zeta=|\int a j\,da|$ and $M=\int aE\,da\le E_{\rm tot}$. Weighted Cauchy gives

$$
 \int a d\,da \ \ge\ (3B^2/M-M)/2\ \ge\
 (3B^2/E_{\rm tot}-E_{\rm tot})/2=0.26181 .
$$

The fields require $-2.01830$ to balance. Even the weaker mean condition would require at least 5.85143. This rules out the stated passive replacement at the saved energy. An interacting, stressed parent has additional degrees of freedom.

**Add an independent missing flow.** Only applicable if the earlier signed return is already accounted for and a further population really exists. Invert the two full negative targets above. The additional signed generator integrates to zero. Its $\sin^2 x$ moment is $-0.026774292$, from $\zeta\int a(1-a^2)j\,da/4$. The required bias changes sign near $a=0.871545$.

| Additional requirement | Minimum stream energy |
|---|---:|
| Angular distribution alone | 0.563882 |
| Same distribution and zero added axial gap at every depth | 0.976672 |
| Same distribution and cancellation of the old gap at every depth | 5.072971 |

The last construction still carries integrated radial pressure $\int(1-a)E\,da=0.857994$. Neither its supply nor a regular tip solution follows from reproducing the two moments. None of these costs belongs on top of the first comparison.
