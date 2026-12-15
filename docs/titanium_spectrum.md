# Does the earlier knot profile reproduce a measured magnetic spectrum?

[Materials overview](BHSM_MATERIALS.md) · [Profile](knot_spacing.md) · [Code](../src/bhsm/systems/titanium_spectrum.py) · [Tests](../tests/test_systems_titanium_spectrum.py)

## Three labeled readings and a fourth geometry

[Yang et al., Fig. 2b,d](https://arxiv.org/pdf/1712.04082#page=4) report electron spin resonance of hydrogenated Ti on MgO at 1.2 K with 0.9 T mostly in plane, projected along [110]. Use their **signed total longitudinal splitting** $Y=J+2D_{\rm paper}$ in MHz. This high-field, large-detuning comparison isolates neither the exchange nor a particular microscopic field. For lattice labels $(n,m)$ put $k=n^2+m^2$, $d=2.88\sqrt{k}$ Å and $\eta=(n+m)^2/(2k)$. Let $p$ be the squared in-plane field fraction.

| Pair | $k$ | $\eta$ | $Y$, MHz |
|---|---:|---:|---:|
| (2,−3) | 13 | 1/26 | +48 |
| (3,2) | 13 | 25/26 | −60 |
| (0,3) | 9 | 1/2 | +920 |

The first two spectra use 50 mV, 1 pA and 22 mV RF. The last uses 40 mV, 7 pA and 30 mV RF. We test transfer across these settings with no tip correction. Figure 2d provides a further check at $k=10,\eta=1/5$. Red markers around 300–370 MHz motivate a deliberately broad reading interval of 290–380 MHz. These are plot readings. Symmetry copies do not add independent measurements.

For reproduction, the PDF used has SHA-256 `d1af3fdd88eecaa3b800e4a090674e033d1186ff071b4d08f87b2240deb01d04`. In the embedded 1299 by 1047 Fig. 2 image, the vertical pixels near 595.5 and 918.5 correspond to 1000 and 0 MHz. Zero and 180 degrees lie near horizontal pixels 880.6 and 1111.5. Centers around horizontal pixels 732, 800, 962 and 1030 lie at vertical pixels about 799–822. Rounding and the broad bracket are visible assumptions.

## Transfer the held overlap

Project the equal-hand, equal-width magnetic tensor of `f29a0352` onto the field at both sites. The antisymmetric term vanishes in this projection. Take a common conversion $C$ to splitting, and optionally add an ordinary point dipole with amplitude $D$ in our convention. With $t=k/13$ and $x=d_{13}^2/(4L^2)$,

$$
 Y=C\frac{1-2tx+3txp\eta}{(1+tx)^4}
     +D t^{-3/2}(1-3p\eta).
$$

Axis locking and this conversion are extra assumptions. In the far shell the two readings determine $A+B\eta$, $A=52.5$, $B=-117$ MHz. Without the dipole we have $Cx/(1+x)^4=B/(3p)$ and $C/(1+x)^4=A+2B/(3p)$. Hence

$$
 Y_{9}=(12-24/p)\left(\frac{117-52.5p}{105-52.5p}\right)^4<0,\qquad 0<p\le1 .
$$

At $p=1$ this gives −27.34 MHz versus +920. Unknown overall sign and scale cannot rescue the third reading.

## Let both amplitudes be free

Put $y=x/(1+x)$, $c=C/(1+x)^3$, $R=t^{-3/2}$, $v=[1-(1-t)y]^{-4}$. Subtracting the far line times $R$ eliminates $D$ exactly. Write

$$
 H_t=(1-y)(v-R)-(2-3p\eta)y(tv-R),\quad
 Y-R(A+B\eta)=cH_t,\qquad pA+B/3=pc(1-2y).
$$

Stress each labeled reading independently by ±20 MHz, an analyst-selected perturbation. With $\Delta=Y_9-R_9(A+B/2)>0$ a necessary condition is $(pA+B/3)H_9=p(1-2y)\Delta$. The code covers $0\le y\le1$, $1/2\le p\le1$ by interval bisection using outward rational enclosures. Discard a box only if the necessary equality cannot hold. Otherwise, only when $H_9$ excludes zero, bound

$$
 Y_{10}=R_{10}(A+B/5)+\Delta H_{10}/H_9 .
$$

Here $H_9,H_{10}$ refer to the $k=9,10$ geometries just given. Nineteen boxes are excluded and 21 prove **more than 600 MHz** at maximum depth 13. This exceeds the broad reading by over 220 MHz. The bound is on the template under the stated window. It does not exclude arbitrary knotted states, host currents, additional exchange or transverse spin terms.

## An ordinary comparison and a deceptive width

Replace the first term by $J_9\exp[-(d-d_9)/\lambda]$. At $p=1$ the same three labels determine $D=39$ MHz, $J_9=953.85$ MHz and $\lambda=0.4096$ Å. The authors’ overlapping fit gives $0.97\pm0.03$ GHz and $0.40\pm0.02$ Å. The other plot checks are 328 versus roughly 330 MHz at $(10,1/5)$, 224 versus roughly 200 at $(10,4/5)$ and −48 versus roughly −50 at $(18,1)$ in $(k,\eta)$ coordinates. This is a retrospective comparison. The [record](../artifacts/systems/materials.json) also varies the field tilt.

Discarding the isotropic part on each shell makes a different trap. The angular contrast ratio of the held profile equals the dipole ratio if $t[(1+x)/(1+tx)]^4=t^{-3/2}$. At $t=10/13$ it gives $L=3.765$ Å. A dipole by itself can generate the very contrast used to assign this apparent width. The complete splitting comparison prevents interpreting it as a measured electron length.
