# Four turns without enforcing local cancellation

[Overview](BHSM_DIFFERENTIAL.md) · [Stationary responses](differential_lag.md) · [Frame](differential_spin.md) · [Calculation](../src/bhsm/systems/differential_wave.py) · [Tests](../tests/test_systems_differential_wave.py)

## Evolve the same energy that generates the motion

Use the saved $\epsilon=0$ and the two $\epsilon=\pm0.01$ profiles from the [axial calculation](differential_lag.md). Hold each material and mean shape fixed. Let the projected canonical waves, signed occupation, scalar and spatially varying axial shift respond together. Use the same axial symmetry and handed angular sector throughout. This releases the earlier pointwise angular condition. The comparison omits radial metric evolution, the rotating planar reaction and local separation of charge.

For basis column $e$ and principal lengths $h_i$, define

$$
 M_i=\int p h_i^2 ee^T,\qquad
 K_i=\zeta^{-2}\int p\big(h_i^{-2} e'e'^T+4h_i^2 ee^T/s^2\big).
$$

Write $R_z a=\hat z\times a$. The coordinate frame rotates with the background $\Omega$. For each gauge direction the column equations, written schematically with separate spatial matrices on each axis, are

$$
 \dot y=M v+(X-\Omega I)R_z y,\qquad
 \dot v=-K y+g j+(X-\Omega I)R_z v .
$$

The [contact equations](return_contact.md) supply the two currents and scalar response. The spin connection scalar and gauge samples use the [mean metric](renewal_stress.md). Add $(\int P\chi-\Omega)S_z/2$ to the signed Hamiltonian. Use the same tail operator $D$ as the stationary solve. In quadrature $D^TD(L/p)$ is the weighted gradient of $H_\chi$. It supplies both $X$ and the doublet shift. Its mean is taken in the median frame. There is no separate damping or repeated kick.

## Diagnostics and reversals

Use the larger saved excess $0.00040389329$ in $rH$ and two initial velocity directions on the common field.

- The **amplitude** change is the projection of $s^{32} U_x/h_x^2$ on the first axis.
- The **angular** change starts with the projection of $s^{32} U_x$ on the second axis. Remove a multiple of the first position column to give zero net generator and scale with the full kinetic and shift matrix.

Run both signs, giving 12 histories. Independently rotate the field vectors by $\pi$ about the first axis and conjugate the doublet with $S_x$. The rotating equations with $-\Omega$ give the rotated derivatives, unchanged energy and opposite axial angular momentum density. This is a proper spatial rotation at the same handedness. It cannot reverse the electric charge. In the fixed common profile the commutator equation preserves $\operatorname{Tr}\Delta=0$ at all times.

The averaged electric and magnetic readings form the two rows of $D_f$ in the code. Use the inertial canonical momentum after the shift reduction. Compare $D_f D_f^T$ to its stationary value by Frobenius norm. Rigid rotation or phase cannot change this matrix. The plotted distortion divides that norm by the value just after launch. A small value is necessary for recovery of the contact. It says nothing about energy still outside it.

Adaptive DOP853 integration uses relative and absolute tolerances $2\,10^{-9}$ and $10^{-11}$, with 769 outputs over four turns. Check energy, integrated axial generator, occupation trace and $\Delta^3=\Delta$. The largest fractional excess stored as angular constraint energy uses the **full** shift cost including any steady background. For positive disturbances on both nonzero backgrounds, 40 instead of 24 radial modes, 28 instead of 16 strain modes, doubled output sampling and tenfold tighter tolerances change the cut readings by less than $6\,10^{-9}$ and relative shape errors by less than $4\,10^{-7}$ at the common times. These are numerical checks, not interval error bounds.

## Can an extra turn or loss of orientation hide between samples?

The following bound is for the finite projected equations and is conditional on the numerical samples. Let $W$ be the positive wave energy from $M,K$ and $S$ the positive shift cost. Let $a,b$ be the largest inverse-stiffness norms of the two projection rows over axes. For $\sqrt{2W}\le5$ and scalar modulus between zero and two, the signed Hamiltonian is bounded below by

$$
 -2(K_{\rm spin}+2\mu)-5(2a+3b/4) .
$$

The occupation has trace norm two, and the neutral matrices in a unit direction have norm at most $3/8$. With retained conserved energy below 5.1, put $C=5.1+2(K_{\rm spin}+2\mu)+5(2a+3b/4)$. Then $W+S\le C$, $\sqrt{2C}<5$ and the scalar potential at either end is greater than $C$. Continuity preserves the assumed region.

For a magnetic reading row $u$ and electric row $v$, the free rates are bounded by $\sqrt{2C}$ times $\|u\|_M$ and $\|v\|_K$. Add the rotation terms $|\Omega|\sqrt{2C}$ times $\|u\|_{K^{-1}}$ and $\|v\|_{M^{-1}}$ respectively, and $2\max|v^Tg|$ to the electric rate. Take maxima over axes for the vector bounds. For the shift, let $E$ have rows of sampled basis values. The transverse rotation term in the magnetic reading has bound

$$
 2\sqrt{WS}\,\|D\operatorname{diag}(E u)E K^{-1/2}\|_2
 \le C\,\|D\operatorname{diag}(E u)E K^{-1/2}\|_2.
$$

Replace $u,K$ by $v,M$ for the electric reading. The axial row is unchanged by that rotation. The combined Frobenius speed is below 37 in the tested primary spaces. Each sample controls half a spacing on either side. Adding that possible change to the largest sampled distance from the co-rotating reference still leaves more than 1.41 before loss of rank, prior to numerical node error.

In that ball a straight interpolation to the reference preserves rank. Each disturbed turn can be compared with the reference by closing its endpoints with those short interpolations. This **comparison loop** keeps the [same lifted sign](differential_spin.md). The physical history need not close after one turn. This certifies neither quantum sign selection nor lifetime. At four turns the distortion ranges from 0.958 to 1.031 of its launch value. In particular a temporary drop in distortion is not lasting recovery.
