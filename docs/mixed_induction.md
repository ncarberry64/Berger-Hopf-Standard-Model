# Continuous electric response of a prepared rotating excitation

[Review](BHSM_MIXED_FLOW.md) · [Calculation](../src/bhsm/systems/mixed_induction.py) · [Tests](../tests/test_systems_mixed_induction.py) · [Results](../artifacts/systems/mixed_flow.json)

**Can a field with a given handedness and a responding current persist together?** Yes in a restricted electromagnetic comparison. The construction determines a field amplitude and frequency after choosing a spatial sector, a relative occupation and zero total momentum. It also gives two obstructions to interpreting the result as a recovered electron.

## Where the twist enters

Take a fixed regular comparison slice of radius $R$, volume $V=2\pi^2R^3$, and conformal time $\tau=t/R$. These describe the spacetime side only. Use the invariant coframe of one [Killing doublet](slice_current.md) with angular curl $2s$, $s=\pm1$. In that frame,
$$
 A=a_i\omega^i,\qquad p=a',\qquad E=-p,\qquad B=2s a .
$$
The last two expressions use conformal components. Any nonzero field $U$ with spatially constant coefficients here has $\operatorname{div}U=0$ and $U\cdot\operatorname{curl}U/|U|^2=2s$. Reversing all arrows keeps this twist. Reflection takes the other sector. This test of a given orientation is independent of $E\cdot B$ and distinct from [the occupied pair’s relative degree](BHSM_CLOSURE.md). Restricting to one sector excludes general deformations and mixing with the opposite handedness.

## Use the same current, work and pressure

Use $\mu=mR=0.000445936596847630147$ and $Z_g=16$ from the [static comparison](hopf_zero.md), $N=2\pi^2 Z_g$, $K=3/2$. With Pauli matrices $X,Y,Z$, define
$$
 M=X\otimes I,\quad T=Z\otimes I,\quad S_i=I\otimes\sigma_i,\quad Q_i=Z\otimes\sigma_i,\qquad
 H=\mu M+sKT+a\cdot Q .
$$
Retain both spin states of the lowest doublet and the [electric generator](slice_current.md). The relative occupation $\Delta$ is the difference of two orthogonal projectors. Its eigenvalues are $1,0,0,-1$. Charge density vanishes pointwise because both states have the same homogeneous density. Both evolve with the same Hamiltonian. The projected equations are
$$
 i\Delta'=[H,\Delta],\qquad J=-\mathrm{Tr}(\Delta Q),\qquad p'=-4a+J/N .
$$
The electric Gauss constraint holds. With $\langle C\rangle=\mathrm{Tr}(\Delta C)$, the following are conserved
$$
 {\cal H}=\langle H\rangle+H_f,\quad H_f=N(|p|^2+4|a|^2)/2,\qquad
 {\cal L}=\langle S\rangle/2+N a\times p .
$$
Indeed $H_f'=p\cdot J=-\langle H\rangle'$ and $\langle S\rangle'/2=-a\times J$. Use the inertial Hamiltonian in the [symmetric stress](slice_stress.md). The spatial mechanical derivative is $sS_i/2+a_iI$. Half its expectation plus $\langle\{Q_i,H\}\rangle/4$ gives $s\langle S_i\rangle$ for the matter momentum since $\mathrm{Tr}\Delta=0$. Adding the field and evaluating the spatial stress gives
$$
 VR\,T^{0i}=2s{\cal L}_i,\qquad
 P_{ij}=VR\,T^{ij}=\tfrac{s}{2}\langle T\rangle\delta_{ij}-a_{(i}J_{j)}
       +H_f\delta_{ij}-N(p_ip_j+4a_i a_j).
$$
Parentheses average both orders. The [interaction](round_stress.md) occurs once. The trace check is $\mathcal H-\mathrm{tr}P=\mu\langle M\rangle$.

## Find a rotating solution with zero momentum

Set $s=+1$, $a=r(\cos\Omega\tau,\sin\Omega\tau,0)$, $U=\exp(-i\Omega\tau S_3/2)$ and $\Delta=U\Delta_0 U^\dagger$. Choose the highest spectral projector of $H(r,0,0)-\Omega S_3/2$ minus the lowest as $\Delta_0$. This is a preparation assumption. It solves the matter equation because $\Delta_0$ commutes with the rotating generator. The generator anticommutes with $Y\otimes\sigma_1$. Squaring it gives the magnitude $L$ of the extreme eigenvalues
$$
 b=\Omega/2,\quad D=K^2+\mu^2,\quad F=\sqrt{K^2r^2+b^2D},\quad
 L=\sqrt{D+r^2+b^2+2F}.
$$
Differentiating the gap $2L$ yields $J_x=-2r(1+K^2/F)/L$ and $\langle S_z\rangle/2=-b(1+D/F)/L$. Other components vanish at launch by reality and the projector-exchange symmetry. Maxwell and zero momentum give
$$
 r^2=\frac{1+D/F}{2NL},\qquad \Omega^2=4+\frac{2(1+K^2/F)}{NL}.
$$
Both positive square-root updates decrease in each argument and map $[.039,.041]\times[2,2.002]$ strictly inside itself by the two opposite corners. For uniqueness **within this preparation**, put $x=r^2,w=b^2$ and $h_c=(1+c/F)/L$ for $c=D,K^2$. The update is $(h_D/(2N),1+h_{K^2}/(2N))$. On $x\ge0,w\ge1$, $F\ge\sqrt D$, $L\ge1+\sqrt D$ and $h_c\le1$. For $d=K^2,D$ respectively the absolute partial derivative is
$$
 h_c\left[\frac{cd}{2F^2(F+c)}+\frac{1+d/F}{2L^2}\right]\le .5+.2 .
$$
The maximum row sum is at most $.7/N<1$. This gives one fixed point up to axes and direction of rotation. Reflection uses $s\mapsto-s$, $\Delta\mapsto M\Delta M$, $(a,p)\mapsto(-a,-p)$ and reverses the current with unchanged pressure.

| Conformal comparison | Computed value |
|---|---:|
| Amplitude $r$ | 0.03975735179 |
| Frequency $\Omega$ (free value 2) | 2.00158002282 |
| Current $J_x$ at launch | −0.07938931190 |
| Matter and field energies | 3.00315644 and 1.99842434 |
| Principal pressures in the $a,p,a\times p$ axes | 1.00473442, 0.99842180, 2.99842429 |

Here $J$ is antiparallel to $B$, $E\perp J$, and the net local electromagnetic force and power vanish. Feedback shifts the frequency by about 0.079% relative to free evolution. The field has been prepared with finite energy. The pressure excess $P_{zz}-(P_{xx}+P_{yy})/2=4Nr^2$ survives averaging. An isotropic additional stress cannot satisfy the [directional gravity balance](axis_gravity.md) on this fixed slice.

## Foresight from energy, hindsight from the disturbed trajectory

Disturb the launch by $a\mapsto k_0a,\ p\mapsto p/k_0$, $k_0=1+\epsilon$ with $\epsilon=\pm.01$, leaving $\Delta_0$ fixed. Momentum stays zero. After cancellation of the linear term the energy difference is exactly
$$
 \delta{\cal H}=\tfrac12 Nr^2\epsilon^2\left[4+\Omega^2(1+2k_0)/k_0^2\right]>0 .
$$
It is 0.00039589208 outward and 0.00040389329 inward. Conservation excludes return or convergence of the complete closed state to the original orbit at any phase. A local subsystem could still recover by transferring energy to other degrees of freedom.

Compare the live source with a control replaying the undisturbed current, while integrating matter as a spectator in the control. Initially both currents agree. Since $[Q_x,Q_y]=2i S_z$, the difference of their initial $y$ slopes is $2\epsilon r\langle S_z\rangle$. For field work $W'=p\cdot J$ this gives $W''_{\rm live}-W''_{\rm replay}=-4N\Omega^2 r^4\epsilon/k_0$. The sign reverses between disturbances. Thus the response changes energy transfer even at launch.

| Disturbance | Relative amplitude error after six turns, live | Replayed | Sampled live field work range |
|---|---:|---:|---:|
| +1% | +0.998254% | +0.999562% | 0 to 0.0000632641 |
| −1% | −0.998200% | −0.999553% | −0.0000632567 to 0.0000000106 |

The calculation uses rotating axes, DOP853, relative tolerance $10^{-11}$, absolute $10^{-13}$ and 769 samples. The tests refine the integration and compare with inertial evolution. Only the live comparison is closed. Amplitude here belongs to a spatial field. No particle radius has been calculated.

### Continuous bounds between samples

Let $l^2=4|\delta a|^2+|\delta p|^2$ and $d=\|\delta\Delta\|_1$ (trace norm) relative to the orbit. Since $\|v\cdot Q\|=|v|$, $|\delta J|\le d$ and $l'\le d/N$ in the upper derivative sense. Unitary variation of constants and $\|\Delta_*\|_1=2$ give $d\le4\int|\delta a|\le2\int l$. Thus for $\eta=\sqrt{2/N}$,
$$
 l\le l_0\cosh(\eta\tau),\qquad d\le(2l_0/\eta)\sinh(\eta\tau).
$$
Over six periods $\eta\tau<1.5$ and $l_0/r<.0285$. Each of $|\delta a|/r,|\delta p|/(\Omega r)$ is below .034 and $d/r<1.53$. Since $1.99<|J_*|/r<2$, $|J|>.46r$. All three fields keep their twist in this sector continuously.

The antiunitary $(Y\otimes\sigma_1)$ times complex conjugation reverses $H$ for planar $a$, reverses $S_z$ and leaves $Q_z$ invariant. It exchanges the launch projectors, so antisymmetry of $\Delta$ is preserved by evolution and $J_z=0$. The planar equations close. The same bounds keep $(a\times p)_z>0$. The pressure excess is now $(a\cdot J+N(|p|^2+4|a|^2))/2$. Its fraction of $4Nr^2$ exceeds $.966^2-1.034(3.53)/(8N)>.93$. The missing stress persists through both disturbances.

## Scope

This is a solution of the retained electromagnetic equations with fixed scalar, spatial support and occupation convention. It neither localizes the knot nor selects an electron mass, a measured spin, a magnetic moment or an attractor. It does not reach the [static spatial zero](hopf_zero.md) at $|a|=1.5$. The [separate neutral generators](slice_current.md) still give opposite nonzero charge components $\pm\langle T\rangle/4$ (about ±0.5 at launch). Their constraints, scalar response, parent motion and local contact must all enter a physical solution. No empirical comparison was used.
