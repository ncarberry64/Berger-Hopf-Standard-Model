# How the passing parent transfers a pattern

[Overview](BHSM_RADIAL_INDUCTION.md) · [Angular calculation](selection_joint.md) · [Forward equations](../src/bhsm/systems/radial_induction.py) · [Tests](../tests/test_systems_radial_induction.py)

## Start with the transfer we need

Let $c$ be the unit added column of the [reflected pair](selection_radial.md), $c_*$ the normalized stationary column on the unit optical chart and $a=c_*^\dagger c$. In the same Coulomb representative the projection $W=|a|^2$ is insensitive to either overall phase. Transport the target as well if changing spatial gauge. For $i\dot c=Hc$,

$$
 \dot W=2\,\mathrm{Im}\left[\bar a\,c_*^\dagger H(1-c_*c_*^\dagger)c\right].
$$

A common shift of all levels cancels. The sign depends on the relative phase of the amplitude entering the target. The same matrix element can undo transfer later. We integrate this rate once with the clock and scale terms of $H$, once with the remaining terms, along the **same** trajectory. This partitions the rate, without attributing all indirect effects to a single cause.

In the massless reference the free radial operator at fixed angular power $n=5$ preserves the isolated upper row of degree zero and each pair of upper degree $k$ and lower degree $k-1$. A spatially constant mass change mixes the mass legs without reaching another radial block. The [new overlapping preparation](loop_charge_cycle.md) has the following squared amplitudes before feedback, obtained by projecting its degree-three and degree-two polynomials.

| Frequency | −11.5 | −9.5 | −7.5 | 6.5 | 8.5 | 10.5 | 12.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Share | 0.00849 | 0.07955 | 0.06286 | 0.06548 | 0.43999 | 0.31818 | 0.02545 |

Including both columns, the excess over the free target on the positive excited rows is 4.61082. The deficit from the negative rows is 4.61135. This cancellation explains why matching the old energy was a weak indication of capture. Temporal frequency sign is distinct from occupation sign. The negative-frequency weight of 0.15090 is an additional warning about preparing the proposed physical state.

The metric multiplies the kinetic term by an anticommutator. For a spatial profile $q_j=\sqrt{2j+1}\,P_j(2y-1)$ the free matrix element between the target and a mode $k$ is $(E_*+E_k)\langle *|q_j|k\rangle/2$. Jacobi orthogonality and polynomial degree require $k\le j\le k+5$. Even $j$ survive the reflected energy sum. The lowest nonconstant choice $j=2$ can therefore reach the two dominant positive rows directly. A negative row has gap $2(k+6)$ to the target, above the maximum free ray frequency $2j$ for every allowed profile. This last selection rule concerns single on-shell free ray harmonics only. Transient, coupled and higher-order effects can differ.

## Vary the same energy in both directions

Use the scalar metric of the [angular feedback study](selection_joint.md), now with $F=1+h q$, $s=1+u q$, $q=q_2$, each coefficient real. The mean scale is fixed. Use the earlier $\lambda=1/(32\pi^2)$, $\gamma=\lambda/3$ and unit-scale quadratic gravity coefficients for $L=4j(j+1)=24$,

$$
 b=6/\gamma,\qquad D=2L/\gamma,\qquad K=6(L-2)/\gamma .
$$

The neutral distribution is the [saved stationary reconstruction](circulation_streams.md), regenerated once per resolution from its original inputs because the record contains summaries. Its conformal correction was below $10^{-12}$. We use the unit-scale charged target and gravity coefficients, ignoring this correction and the corresponding cosmological correction in the dynamics. This is an expansion of the optical comparison. It retains the full nonlinear charge and Maxwell evolution, quadratic metric and ray terms and the **linear** coupling of the geometry to changes of the sources. It drops higher metric powers in the matter interaction and does not impose the missing vector and tensor equations.

Write $X=(\mathrm{Re}\,c,\mathrm{Im}\,c,p,w)$, with transverse potential coefficients $p$ and canonical displacement coordinates $w$. The real symplectic blocks for the equations are the usual antisymmetric blocks multiplied by $1/4$ for the pair and $\lambda/2$ for the field. Denote their direct sum by $J$. In a changing clock $w$ need not equal $\dot p$.

For $g=1,q$ form the energy moment $H_g$ in the reference optical volume. Let $Q_g$ multiply spinors by $g$, $T_g=\{Q_g,H_{\rm free}\}/2$, and $P_{g,k}$ multiply by the negative velocity contraction with the $k$th vector harmonic times $g$. Let $V_i$ be multiplication by the odd scalar basis $v_i$, $\rho_i=2c^\dagger V_i c$, $\phi=\lambda G_1^{-1}\rho$. In $dy$ measure use $G_g$ as the Gram matrix of $2\sqrt{y(1-y)}v_i'$ with weight $g$, $W_g$ of the vector polynomials $p_k(y)$ with weight $yg$, and $B_g$ of $2(yp_k)'$ with weight $(1-y)g$. Then

$$
 H_g=2c^\dagger(T_g+\sum p_k P_{g,k})c+
 \frac{\phi^TG_g\phi}{2\lambda}+
 \frac{w^TW_g w+p^TB_g p}{\lambda}.
$$

Gauss fixes the longitudinal displacement before taking the energy moment. The interaction with the current is already counted. Products with $g$ are taken **before** truncating the vector multiplication. The direct grid test checks all terms.

Set $H_0=H_1$ in the sense of $g=1$, $e=H_q(X)-H_q(X_*)$, and $m=2\mu[c^\dagger Q_q M c-c_*^\dagger Q_q M c_*]$ with the original mass matrix $M$. The two subtractions retain the original static reaction. They are fixed before either launch. With the ray variables below the Hamiltonian is

$$
 \mathcal H=H_0+u m-\tfrac12(Ku^2+b\dot u^2)
 +\sum_k\frac{\dot r_k^2+k^2r_k^2}{2f_k}
 +h(e+\sum_k r_k-Du).
$$

Here the momentum of $u$ is $-b\dot u$, that of $r_k$ is $\dot r_k/f_k$. The negative scale term follows from the projected gravity action. Its sign cannot be treated as an available positive reservoir.

## Follow the original rays

Let $p_\pm=L_1\pm L_2$ denote the two uniformly distributed angular ratios of the [earlier parent](selection_rays.md). Along a complete path, after an orbit phase choice,

$$
 2y-1=p_+p_-+\sqrt{v}\cos(2\tau),\qquad v=(1-p_+^2)(1-p_-^2).
$$

The positive Fourier coefficients of $q$ are $a_2=3\sqrt5\,p_+p_-\sqrt v/2$ and $a_4=3\sqrt5\,v/8$. Write $I$ for the same parent intensity and $Z=4I+L_1 I_1+L_2 I_2$. The two angular derivatives of the radial profile vanish. Projecting the retarded source $-Z\,d q/d\tau$ over the orbit phase and combining both frequency signs gives

$$
 f_k=2 k^2\langle Z a_k^2\rangle,\qquad
 \ddot r_k+k^2r_k=-f_k h,\qquad
 \dot E_{\rm ray}=-h\sum_k\dot r_k .
$$

The factors are approximately 8,732.682 and 36,338.480. The mean harmonic supplies no drive. Zero initial $r,\dot r$ is the retarded response to the new launch. The [other preparations](radial_induction_energy.md) have an incoming free component. Once released, all four use the same equations and neither ray weight nor target is fitted again.

## Enforce the instantaneous clock constraint

Put $g=H_0+um$, $X_f=J\nabla_X f$ and $\{f,g\}=\nabla_X f\cdot X_g$. The canonical equations imply

$$
 \dot X=X_g+hX_e,\qquad b\ddot u=m-Ku-Dh,\qquad
 Du=e+\sum r_k,\qquad D\dot u=L_e+\sum\dot r_k,\qquad L_e=\{e,g\}.
$$

Differentiate the last relation. At fixed $u$, $\{L_e,f\}=e''[X_g,X_f]-g''[X_e,X_f]$. The rate of change of $u$ gives another term,

$$
 h=\frac{\sum k^2r_k-D(Ku-m)/b-\{L_e,g\}-\{e,m\}\dot u}
          {D^2/b-\sum f_k+\{L_e,e\}} .
$$

Thus the clock follows the evolving charge and parent. It is never a prescribed pulse. The denominator exceeds 300,000 at the sampled points. This elimination uses one lapse constraint. For several profiles the Poisson brackets of different energy moments may be nonzero. The [additional-profile estimate](radial_induction_energy.md) concerns the endpoints only.

All retained physical fields are independent of the two phase angles. Each ray conserves its conjugate angular momenta and the pair keeps its two canonical rotation numbers $(5,-5)$. The mechanical connection term cancels the field term by Gauss on this symmetry branch. The opposite parent inventory and the [second-angle charge reconstruction](loop_charge_orientation.md) therefore remain compatible. This says nothing about the missing local angular constraint.

## What the numerical checks cover

The [calculation](../src/bhsm/systems/radial_transfer.py) uses the original energy-matched release at spin order 12, transverse order 31, 144 spatial nodes and 40 nodes per ray ratio. It follows eight intervals of $2\pi$ with 512 reporting steps per interval. The solver uses adaptive DOP853 with relative tolerance $8\times10^{-11}$. With no incident disturbance the comparison at spin order 16, transverse order 39, 48 ray nodes and tolerance $3\times10^{-11}$ changes the recorded overlap amplitude, free overlap, charge, ray energy, clock, scale and direct transfer rate by less than $10^{-6}$ at the common samples.

The total energy variation and integrated work discrepancies are below $10^{-7}$ and the norm error below $10^{-8}$. The integrals check the parent work against the ray energy and the two overlap rates against the change in squared amplitude. The instantaneous scale and clock corrections each stay below 1% in magnitude in the samples. These are finite numerical checks. They do not bound the missing physical terms.

With the wave held fixed, set $v_k=\sqrt{f_k}$ and use coordinates $r_k/v_k$. The squared parent frequencies are the generalized eigenvalues of
$\operatorname{diag}(k^2)-Kvv^T/D^2$ against $I-bvv^T/D^2$. They give 1.86504 and 3.91721 for the frequencies. Releasing all the variables and linearizing at the stationary target in its co-rotating phase frame gives nearby frequencies 1.85947 and 3.91706. We removed the norm and overall phase directions and checked two difference steps and both radial orders. All resolved real growth rates have magnitude below $10^{-7}$. The reversible exchange is consistent with beats. This calculation does not show radial attraction or nonlinear stability. The [earlier growing fourfold disturbance](selection_joint.md) lies outside this symmetry.
