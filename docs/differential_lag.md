# Steady rotation with different circulation and return profiles

[Overview](BHSM_DIFFERENTIAL.md) · [Earlier inverse](renewal_profile.md) · [Angular constraint](axial_shift.md) · [Calculation](../src/bhsm/systems/differential_lag.py) · [Tests](../tests/test_systems_differential_wave.py)

## Release local cancellation

At `9039c482` the chosen inverse imposed equality of the two axial densities. Keep the total generator zero and allow a spatially varying angular shift. Use the [same canonical contact and strain](renewal_stress.md) at fixed intrinsic length $r$, with time in units of $r$ and energy $rH$. Integrate the reflected pair with $dx$ on $0\le x\le b=\pi/2$. Write $s=\cos x$, $p=s\Lambda$, $h=(e^{-q},e^{-q},e^{2q})$, $\zeta=R/r$, $I_\tau=2\pi^2 r\zeta^2$. The signed return is $\sigma_z=\operatorname{Tr}(\Delta S_z)/2$. Set

$$
 L=P\sigma_z+p\sum_i (U_i\times V_i)_z,\qquad
 B(x)=\int_x^b L,\qquad m=\Lambda s^5 h_z^2,\qquad
 H_\chi=\frac4{I_\tau}\int B^2/m .
$$

Here $pV_i$ are canonical momenta. The rotation about the third axis is a Killing direction of each angular section. A depth-independent shift is a change of frame. Its radial derivative contributes a squared length proportional to $s^2 h_z^2$ and the volume contributes $\Lambda s^3$. This yields $m$ in the [weighted angular constraint](axial_tensor.md) under this axial restriction. No other generator or second kinetic term is assigned to the seed. This keeps the previous projected cancellation of gauge charge contributions. A local charged source would need the full momentum constraint.

The variation of this positive energy gives $\chi'=8B/(I_\tau m)$ in the frame with $\chi(0)=0$. In particular $\delta H_\chi=\int \chi\,\delta L$ at fixed shape. At fixed canonical data, varying $q$ adds $-4$ times the shift energy density to the strain equation. The total angular momentum inside the cut $x_c=\pi/8$ is $-B(x_c)$.

## Recompute the stationary state

Take the [saved label](renewal_profile.md) $F$ and use four trial preparations

$$
 F_\epsilon=F+\epsilon F(1-F^2),\qquad \epsilon=\pm0.005,\ \pm0.01 .
$$

These are small dimensionless probes, with neither magnitude set by an electron measurement. They preserve both endpoints, positivity, normalization and leading powers. Recompute $F'_\epsilon$, $\Lambda=1-F_\epsilon^2$, $P=(15/8)\Lambda^2 F_\epsilon'$, the Maxwell basis and $\zeta=\int P/s$. Changing the material is a new preparation. The difference of the retained energies is not the cost of forming that material.

Let $e$ be the column of $p$-orthonormal radial functions. In the transverse plane use the [canonical matrices](differential_wave.md) $M,K$. With $X=\int p\chi ee^T$ and $T=\Omega I-X$, the rotating solution has

$$
 v_y=M^{-1}T y_x,\qquad (K-TM^{-1}T)y_x=g_x j_x .
$$

Both gauge directions obey this relation with their respective current and projection. Use the static axial equation for the longitudinal columns. In the signed doublet solve, the additional rotating term is $(\int P\chi-\Omega)S_z/2$. Solve the extreme signed projectors, scalar acceleration, net axial generator and projected fields together. Recalculate the strain and shift until the full rotating derivative and mean strain residual are below $10^{-9}$. This enforces mean axial balance with material held. The [separate material equation](differential_material.md) is essential.

| $\epsilon$ | Angular frequency | Inner generator | Angular shift energy |
|---:|---:|---:|---:|
| −0.010 | 2.05897 | +0.003370 | $2.2154\,10^{-6}$ |
| −0.005 | 2.06002 | +0.001680 | $5.5122\,10^{-7}$ |
| +0.005 | 2.06207 | −0.001671 | $5.4595\,10^{-7}$ |
| +0.010 | 2.06308 | −0.003334 | $2.1733\,10^{-6}$ |

The material is held separately in each row. The outer probes also agree within $10^{-8}$ in frequency, inner generator, retained energy and radius ratio when refined from 24 wave and 16 strain modes to 40 and 28. The signed charge is zero in all four. Neither the sign nor magnitude of the residual fixes the charge.

## Why the shift stays finite but does not support the material

Near a pole put $\rho=b-x$ and $u=(\sqrt{33}-1)/8$. Then $\Lambda=O(\rho^{2u+1})$, $U,V=O(\rho^{2u})$ with the prescribed leading powers, and $P=O(\rho^{6u+2})$. Thus $B=O(\rho^{6u+3})$ and $\chi'=O(\rho^{4u-3})$. Since $u>1/2$, the shift has finite limit and changes by $O(\rho^{4u-2})$. A finite shift need not be smooth.

In the material variation at fixed canonical momentum there is a direct term $8F B^2/(I_\tau \Lambda^2 s^5 h_z^2)$ and a return term $-(15/8)\Lambda^2\sigma_z\chi'$ from varying $P$. Both are $O(\rho^{8u-1})$. The [remaining quartic gradient](differential_material.md) would require an $H_F$ term of order $\rho^{8u-5}$ once the global moment is canceled. To get that order from the squared shift term alone requires $B$ of order $\rho^{6u+1}$. That would give a divergent shift. Thus the finite residual here does not remove the stationary material obstruction.

## Compare a putative half-unit of classical axial momentum

These energy tests ask what a specific axial reading costs. The sign of a quantum state under rotation is a different observable.

- If the total signed interior generator is $1/2$ in magnitude for every cut from $\pi/8$ to $\pi/4$, the shift energy on that band alone is $\int dx/(I_\tau m)=0.077264$ on the earlier stationary pattern. This is 191 times the larger saved disturbance, if only that disturbance pays the cost.
- At fixed field positions, occupation, scalar, material and strain, let $d$ vary the two transverse second-component velocity columns. The launch is in the first and third axes. Only these velocities contribute to the axial change. Other velocities cost energy. Let $C$ map $d$ to $\delta L/p$, $D$ map $\delta L/p$ to the weighted tail with squared norm $2\delta H_\chi$ for the quadratic term. Put $W=\operatorname{diag}(M,M)+C^T D^T D C$. The cut and total readings are $a^T d,n^T d$. Stationarity makes the linear energy change $\Omega n^T d=0$. The maximizer for the cut is proportional to

$$
 w=W^{-1}a-W^{-1}n\,\frac{n^T W^{-1}a}{n^T W^{-1}n}.
$$

At excess $E$ the maximum is $\sqrt{2E\,a^T w}$, or 0.00909 in the 40-mode space. The cost of one half at a single cut is 1.223 in that finite velocity test. At 24 modes the maximum is 0.00902. Neither estimate is a bound on a change of the entire parent or on the intrinsic spin of an individual lepton.
