# How the levels reorganize during motion

[Study](BHSM_MOVING_LEVELS.md) · [Measured history](../artifacts/systems/motion_history.json) · [Observer](../src/bhsm/systems/motion_live.py) · [Analysis](../src/bhsm/systems/motion_path.py) · [Checks](../tests/test_systems_moving_levels.py)

## What falling energy can protect

Let $w_i=|c_i|^2$ in the [same 42 free levels](exchange_price.md), $p=\sum_{E_i>0}w_i$, $g=w_{6.5}$ and $s=w_{7.5}$. These are weights of a single normalized column in two mass blocks. All charged energy terms below include the reflected partner. Define the two nonnegative excesses
$$
 B_+=2\sum_{E_i>0}(E_i-6.5)w_i,\qquad B_-=2\sum_{E_i<0}(-E_i-6.5)w_i .
$$
The free energy is $F=26p-13+B_+-B_-$. Positive levels above +6.5 cost at least four more per unit of weight except +7.5 in the second block, which costs two. Thus $B_+\ge4(p-g)-2s$. The [energy envelope](exchange_budget.md) gives $\mathcal H\ge F-0.111$ for live energy $\mathcal H$. Together,
$$
 g\ \ge\ p-\tfrac14(B_++2s)\ \ge\
 G=\tfrac14(30p-13-\mathcal H-0.111-B_--2s).
$$

| Trip | $p$ | $B_+$ | $B_-$ | Measured $g$ | Level bound | Budget bound $G$ |
|---:|---:|---:|---:|---:|---:|---:|
| 432 | 0.849104 | 0.887521 | 0.914022 | 0.724599 | 0.627224 | 0.532892 |
| 864 | 0.849072 | 0.274599 | 1.311814 | 0.821215 | 0.780422 | 0.639654 |

As live energy falls, $G$ rises if transfer to the deeper negative levels and changes of the sign weights allow it. Write $\Delta$ for changes since trip 864, and $L=-\Delta\mathcal H$ for further mixing. At the recorded endpoint $4(G-0.625)=0.058618$ to rounding. Hence a **sufficient condition** at a later time is
$$
 \boxed{\Delta B_-+2\Delta s-30\Delta p\le L+0.0586 .}
$$
Under this inequality $g\ge0.625$. The [motion bound](motion_speed.md) then protects charge separation and forces continued relative motion. Maintaining it at all later times also gives a nonzero mean geometric differential. A long-window version by averaging gives mean protection only. The inequality is conditional on the recorded margin, the optical energy envelope and the closed equations. It is not a new conservation law. For example, with $B_-$ and $s$ fixed and no further loss, a decrease in $p$ of about 0.00195 uses up this sufficient margin. The actual $g$ bound from measuring $B_+$ is stronger.

The budget estimate exceeded 0.625 at all measured endpoints from 692 through 864. For an independent check throughout the continuation, apply the interaction-picture [two-step rotation estimate](recurrence_levels.md#check-between-samples-without-assuming-a-smooth-looking-curve) directly to the amplitude. The absolute change of its modulus over a grid subinterval is at most the integral of the speed after removing the free and common phases. Subtract each trip's largest two-step integral from its smallest sampled $\sqrt g$ and square the positive part. This estimates $g>0.7162$ on trips 433–864. The integrated speed uses numerical quadrature and carries no interval guarantee.

## Which levels are doing the work?

The [antisymmetric currents](exchange_price.md) include the same seven interactions as before. The total positive weight changed by only $-0.00003237$. Its integrated current agrees to within $4\times10^{-9}$. Exchanges within each sign were much larger. Net weight 0.061762 moved from +8.5 to +6.5 and 0.029958 from +10.5 to +6.5. The reflecting angular interaction alone added 0.107221 to +6.5, partly offset by other channels. Meanwhile −11.5 gained 0.022357 from −9.5 and 0.009312 from −7.5. A move deeper among the negative levels lowers the signed energy too.

For each frequency split the [periodic work vector](exchange_price.md#a-work-measure-for-joint-interference) into the resonant positive-positive products $u$, negative-negative products $v$ and everything else $r$. The last term includes opposite signs, off-frequency contributions and electromagnetic corrections. Evaluate $\|u+v+r\|^2$ **before** summing over frequencies. The entries below are sums over 144 consecutive trips, each treated separately as a hypothetical periodic drive.

| Trips | $\|u\|^2$ | $\|v\|^2$ | $2\Re(u^\dagger v)$ | Full periodic cost | Actual loss |
|---|---:|---:|---:|---:|---:|
| 433–576 | 0.41330 | 0.04402 | +0.01679 | 0.47496 | 0.48183 |
| 577–720 | 0.17847 | 0.03468 | +0.00198 | 0.21503 | 0.21838 |
| 721–864 | 0.09135 | 0.04098 | −0.00377 | 0.12853 | 0.12560 |

The main reduction comes from weakening positive-positive beats as weight accumulates at +6.5. Cancellation between the two groups helped in the last block, but the negative-negative cost grew again. The last 36 trips averaged 0.001051 actual loss compared with 0.000872 for the last 144. Future decay rates cannot be inferred from these block averages.

## Relative phase without choosing a clock

For the +6.5 level $i$ and each $j=-7.5,-9.5,-11.5$ in energy notation, remove the free gap $n=E_i-E_j$ from the product,
$$
 z=2e^{-int}\bar c_i c_j,\qquad
 \dot z=2i e^{-int}\sum_h\left(\overline{(V_h c)_i}c_j-\bar c_i(V_h c)_j\right).
$$
Integrate each term for one trip. Multiplying the individual increments by $\log(z_{\rm end}/z_{\rm start})/(z_{\rm end}-z_{\rm start})$ assigns the complex log change along the straight endpoint chord. The real parts add to the change of log magnitude. The imaginary parts give the accumulated principal phase steps between trips. This attribution avoids division by a small instantaneous product. It does not count possible hidden full turns within a trip. All three endpoint magnitudes exceeded 0.21, individual principal steps stayed below 0.065 radians, and the summed complex log residual was below $4\times10^{-7}$.

| Free gap | Initial magnitude | Final magnitude | Total phase drift in radians | Magnitude of full-window mean product |
|---:|---:|---:|---:|---:|
| 14 | 0.38744 | 0.24461 | −16.428 | 0.04160 |
| 16 | 0.43597 | 0.40402 | −0.770 | 0.42643 |
| 18 | 0.23386 | 0.41186 | +8.835 | 0.08572 |

At gap 16 the two angular terms together contributed +16.050 radians. Diagonal and shear changes gave −12.849, transverse and scalar electromagnetic terms −3.970, and mass less than 0.0001. These compensations explain why 16 remained particularly coherent even though 18 grew to a similar endpoint amplitude. Phase drift at 16 continued over the last 36 trips.

Finally, evaluate the nine angular moments of the evolving charged and Maxwell states, retaining their actual degree-seven dynamics. For gaps 14, 16 and 18 the mean one-trip distances of the full drives from the [degree-nine allowed spaces](cycle_source.md) are 0.11023, 0.03033 and 0.003115 respectively. The isolated products alone give only 0.00000315, 0.000229 and 0.000288. The remaining matter terms are substantial. Projecting after combining all trips yields smaller distances because phases change. This is a diagnostic of the measured source, not a higher-resolution evolution or a proof that a different degree-nine solution is impossible.
