# A charged field can take energy before the first three-body resonance

[Whole result](BHSM_TRANSITIONS.md) · [Parent boundary calculation](transition_kernel.md) · [Saved thresholds](weak_levels.md) · [Ordering test](../src/bhsm/systems/transition_crossing.py)

**The contact calculation skips an earlier energy match in the frozen parent model.** A lowest charged excitation with positive spatial sign can couple to a lowest neutral spinor and a longitudinal charged field mode. The time-reversed matrix element is present too. This identifies a state that must be tracked before inferring either the formation history or a lifetime.

This test uses an intrinsic doublet, one common gauge trace and two identical weighted round caps. The concentrated trace changes the [junction condition](retarded_caps.md#what-is-being-solved) relative to a smooth unsourced join. Its compatibility with the material and metric equations remains open. Use free external energies, linear bulk response and a family of stationary geometries. The following ordering concerns resonances of this restricted problem. We do not assume the system follows them adiabatically.

## Start from the heavy current

Write $A=vR$, $X=(M_hR)^2=Y_h^2 A^2/2$. The heavy to neutral matrix element has frequency in radius units
$$
 \Omega=\sqrt{X+9/4}-3/2,\qquad y=\Omega^2,\qquad X=y+3\sqrt y .
$$
The sign $+$ gives a nonzero scalar density and its associated gradient. The [charged boundary calculation](transition_kernel.md) gives a simple longitudinal pole. Set $m=A^2/4$ and let $\alpha=4RK_{F5}>0$ in those conventions. The boundary ratio $f(y)$ decreases strictly, with a zero $y_D$ between 8.6 and 8.8. The inverse charged response vanishes at
$$
 3m f(y)+\alpha(3-y)=0,\qquad 3<y<y_D.
$$
The residue of the heavy current is positive. In particular this zero survives projection onto the incident spinor. It is distinct from the pole of the bulk Dirichlet quotient. At fixed geometry the equation locates a field frequency. An energy match with the external particles is an additional test.

## Work backward to the geometry

Eliminating $A$ gives the positive strength required for the match,
$$
 \alpha_{\rm req}(y)
 =\frac{3 f(y)}{2Y_h^2}\,\frac{y+3\sqrt y}{y-3}.
$$
The two factors depending on $y$ decrease strictly on $(3,y_D)$. The product runs from infinity to zero. A finite positive continuous normalization bounded away from zero at the upper end therefore crosses it at least once. It crosses exactly once when nondecreasing. This includes both of the following comparisons.

1. Vary $v$ at fixed radius and fixed cap normalization. Then $\alpha$ is constant.
2. Vary $R$ at fixed $v$ under the [earlier fiber scaling test](retarded_caps.md). If $K_{F5}\propto R^5$ with fixed geometric proportions, $\alpha\propto R^6\propto(y+3\sqrt y)^3$.

Neither path follows from a solved moving geometry. Both give $3+3\sqrt3<X<8.8+3\sqrt{8.8}<18$. Every [saved first three-body equality](weak_levels.md) has $X>18$. The ordering does not need the absolute field normalization.

| Heavy state | Reference $vR$ | Charged field match, open interval in $vR$ | First free three-body equality in $vR$ |
|---|---:|---:|---:|
| Tau | about 210 | $(400,589)$ | 593.776 to electron, 597.001 to muon |
| Muon | about 210 | $(6660,9810)$ | 9884.357 to electron |

The intervals are outward bounds, using the printed action weights. Even the lower edges of the [prescribed contact passages](transition_motion.md) are above these charged bands. The charged field can store and return energy. Encountering a mode proves neither its occupation nor irreversible loss. Treating this mode as both an independently emitted field and an already integrated-out contact would count its contribution twice.

## Which environmental change occurred?

At the first **free three-body** equality consider the signed $+,-$ transition amplitude relative to contact, $F$. Write $c,d$ for $c_*,d_*$ of the [boundary result](transition_kernel.md), with $0<c<d$. Since $-8<L<-4.7$ at these frequencies,
$$
 F=\frac{1+c\alpha |L|}{1+d\alpha |L|},\qquad
 B=\frac{1-F}{F-c/d}=d\alpha|L|.
$$
This rescaling removes the kinematic lower endpoint of each amplitude. It is necessary because the lower endpoints differ by family. A single value constrains only a product. Comparing two environments with the **same** normalization rule cancels the unknown overall coefficient.

Use muon to electron over tau to electron, each at its own first free equality. At fixed $R$ the ratio $B_{\mu e}/B_{\tau e}$ lies between **0.0021 and 0.0062**. At fixed $v$ with the stated fiber scaling it lies between **45,000 and 131,000**. The second interval includes the additional factor $(A_{\mu e}/A_{\tau e})^6$. The [exact calculation](../src/bhsm/systems/transition_crossing.py) uses the squared thresholds and the uniform cap bounds. No measured transition or coupling was inserted.

These are ratios of transformed amplitudes in the restricted stationary model. They are neither rate ratios nor physical predictions. They require the same projection and angular normalization, absence of another singular channel, and the specified common dependence of the cap coefficient. A remaining experimental ambiguity is that $F$ may be very close to one or to its floor. The ratio then needs high relative precision in the corresponding small difference. A moving history also needs the phase and energy carried over from the earlier field match.
