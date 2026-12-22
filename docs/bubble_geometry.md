# Recovering the surface shape and testing retention

[Bubble study](BHSM_BUBBLE.md) · [Polar pair](bubble_transport.md) · [Geometry code](../src/bhsm/systems/bubble_geometry.py) · [Joint response](../src/bhsm/systems/bubble_joint.py) · [Geometry checks](../tests/test_systems_bubble_geometry.py) · [Current checks](../tests/test_systems_bubble_joint.py)

**The two amplitudes formerly supplied to the twist calculation have to satisfy a relation if they come from a single normalized pair of this form.** The same spatial overlap governs charge passing through a sphere and current running around it. There are two tests of the response below. One begins with separated charges at rest and allows an axial metric comparison. The other admits a direct current on a fixed metric.

## Work backward from the compact profiles

Use the round $R,c=\cos\chi,u=\sin\chi,V=2\pi^2 R^3$ and spin orientation $s=\pm1$ of the [transport calculation](bubble_transport.md). Dress its two spinors $N,S$ by $\sqrt{f(c)}$ and $\sqrt{f(-c)}$, with real positive smooth $f$. Write

$$
 P_N=(1+c)f(c),\quad P_S=(1-c)f(-c),\quad
 W=(P_N+P_S)/2,\quad D=(P_N-P_S)/2 .
$$

$W$ is even with volume mean one, $D$ odd. Initially occupy $N$ and subtract $S$ in these envelopes. Then $\rho=2qD/V$, $T_{00}=2mW/V$ and the spatial electric current vanishes. The mass terms add because the lower component has opposite rest energy and opposite occupation change.

For the [symmetric stress](geometry_sources.md) the momentum of each spinor is $\operatorname{Im}\psi^\dagger\nabla_i\psi+(\nabla\times\psi^\dagger\boldsymbol\sigma\psi)_i/4-q A_i\psi^\dagger\psi$. Take the signed difference. Before dressing, both legs have the same canonical component $s u^2\sin^2\theta/V$ along $\partial_\phi$. For example the polar Cartesian spin connections are $\Gamma_\theta=i(1-c)\sigma_\phi/2$ and $\Gamma_\phi=-i(1-c)\sin\theta\,\sigma_\theta/2$. Differentiating each real weight adds its gradient crossed with the spin density. Thus

$$
 P^m_\phi=\frac{s u^2\sin^2\theta}{V}G(c)-\frac{2qD}{V}A_\phi,
 \qquad G=f(c)-f(-c)+\frac{(1+c)f'(c)-(1-c)f'(-c)}4
 =\frac{W'}2+\frac{3(D-cW)}{2(1-c^2)} .
$$

Primes here differentiate each function with respect to its argument. The potential term is precisely the mechanical adjustment in [the axial constraint](compact_twist.md).

The former inputs $Q=Q_*u^3$ and $J_c=S_*u^5$ require $D=d c$ and $G=\gamma c$ by radial differentiation. Solve the displayed first-order equation for $W$. A homogeneous term proportional to $(1-c^2)^{-3/2}$ is singular. The regular solution is $W=d-2\gamma(1-c^2)/5$. Using $\langle c^2\rangle=1/4$, put $t=2\gamma/5$. Here **$t$ is shape contrast, never time**. Then

$$
 d=1+3t/4,\quad w=1-t/4,\quad
 W=w+t c^2,\quad f(c)=w+t c,\qquad -4/3<t<4/5 .
$$

The range follows from $w>|t|$. One can measure this contrast by $16\langle(c^2-1/4)W\rangle=t$, since $\langle c^4\rangle=1/8$. Integrate charge over the ball and the canonical density against $\partial_\phi$ with $\int\sin^2\theta\,d\Omega=8\pi/3$. This yields

$$
 Q_*=\frac{4qd}{3\pi},\qquad S_*=\frac{2s t}{3\pi},
 \qquad \boxed{\frac{\pi Q_*}{q}=\frac43+\frac{3\pi S_*}{2s}} .
$$

Total charge and angular content vanish at the second pole. The suprema of $|Q_*/q|$ and $|S_*|$ are $32/(15\pi)$ and $8/(9\pi)$. The former choice $Q_*=-1,S_*=1/2$ at $q=-1$ is impossible here. These are enclosed **differences**, distinct from the unit charge and half angular label of an individual leg.

The inverse uses both canonical flow and charge. Holding $D$ alone fixed allows, for example, adding a small multiple of $(1-c^2)(c^2-1/6)$ to $W$. This term vanishes at the poles, has zero volume mean and changes $G$. The lowest odd profiles restrict the allowed shapes beyond normalization.

## Use one preparation for around and through

On the shaped pair take the signed occupation $xX+yY+hZ_{\rm P}$ with $x^2+y^2+h^2=1$. The diagonal observables above acquire a factor $h$ for $Q,J_c$. The local overlap is $\sqrt{P_NP_S}=u l$ with $l=\sqrt{w^2-t^2 c^2}$. The full sphere flux $I_r$ and equatorial loop $\Gamma$ give

$$
 Q=h Q_* u^3,\quad J_c=h S_*u^5,\quad
 R I_r=-\frac{4q y u^3 l}{\pi},\quad
 R^2\Gamma=\frac{2q s x u^2 l}{\pi}.
$$

When $Q\ne0$ and $s$ is known, form $b=2q J_c/(s u^2 Q)=t/d$. Then $t=b/(1-3b/4)$. All of $h,y,x$ can now be read from the same sphere. Squaring the last three recovered amplitudes and summing gives one. Changing $s$ reverses the angular observables without changing $Q$ or $I_r$. Geometry determines the weights. The occupation and its phase determine which currents are present.

At $A=0$ the matter density from the same data is

$$
 R V T_{00}=2\mu h W+x(3l+t w u^2/l),\qquad \mu=mR .
$$

Indeed the off-diagonal term is $A B'-B A'+2AB/u$ for $A=\sqrt{P_N}$, $B=\sqrt{P_S}$, primes now in $\chi$. The rate of change of the enclosed charge in an evolving solution must equal $-I_r$ plus the moving boundary term. A shaped pair generally leaves its initial two-dimensional span.

## How far the geometry moves

Take $h=1$ and no magnetic field initially. Remove the homogeneous source in the linear Hamiltonian constraint about a time-symmetric round background. Work with $g_{ij}=e^{2\psi}\bar g_{ij}$ and keep the matter and electric densities at their unperturbed values. In the reflection-even sector

$$
 \delta {}^{(3)}\!{\cal R}=-4(\Delta+3/R^2)\psi=2\kappa\,\delta\rho_{\rm energy},
 \qquad \Delta Y=-8Y/R^2,\qquad Y=c^2-1/4 .
$$

The electric field is $E_{\hat r}=Q_*u/(4\pi ZR^2)$, with total energy $3Q_*^2/(64ZR)$. Its density $ZE^2/2$ peaks toward the equator. Therefore $\psi=\psi_2 Y$ with

$$
 \psi_2=\frac{\kappa R^2}{10}\left[\frac{2mt}{V}-\frac{Q_*^2}{32\pi^2 ZR^4}\right].
$$

The equatorial areal radius changes by fraction $-\psi_2/4$ and the proper meridian from pole to equator by $\psi_2/4$, since the path mean of $c^2$ is $1/2$. Thus $2L_{\rm meridian}/(\pi R_{\rm eq})$ changes by $\psi_2/2$. At $t=1/2$ the computed $\psi_2$ is $-3.62083\times10^{-5}$. This is the first geometric displacement on the slice. The homogeneous support, feedback on the profiles and work needed to displace the parent boundary remain undetermined.

## Can the separated charge remain enclosed?

For $h=1$, test the initial tendency toward transfer. Use proper radial distance $\ell$, areal radius $r(\ell)$, lapse $N_0$, no radial shift and a fixed spin frame on the initial slice. For the two rest components the spatial Pauli derivative is

$$
 D_{\rm P}(A\xi)=-i\sigma_r[A'+(r'-1)A/r]\xi,\qquad
 D_{\rm P}(i B\sigma_r\xi)=[B'+(r'+1)B/r]\xi .
$$

Primes now denote $\ell$ derivatives. Insert these in the instantaneous Dirac equation with symmetrized lapse, electric potential, mass and $A_\phi=a(\ell)\sin^2\theta$. At the neutral sphere $\Delta_0=P_N-P_S=0$, $P=P_N+P_S$, the result is

$$
 \partial_{\rm time} j_{\hat r}=
 \frac{q N_0}{V}\left[-\Delta_0'+\frac{2P}{r}(1-s q a\sin^2\theta)\right].
$$

In the difference the lapse-gradient and $r'$ terms multiply $\Delta_0$. Mass, scalar potential and spin rotations acting within each rest component give no initial radial derivative in this preparation. This test holds the instantaneous background as specified. The spatial currents vanish at launch.

By continuity, a cut moving with initial coordinate velocity $\dot\ell_*$ contributes an additional $4\pi r^2 q\dot\ell_*^2\Delta_0'/V$ to the second derivative of charge. The acceleration of the cut drops out because the density vanishes there. At a maximum of $Q/q$, $\Delta_0'<0$, so this term increases the loss. On the round unit-lapse slice at $\chi=\pi/2$ take speed $v$ and use $\langle\sin^2\theta\rangle=2/3$. The dimensionless initial loss is

$$
 -\frac{R^2\ddot Q}{Q_*}=
 \frac{4w}{d}\left[\frac32\left(1+\frac{(1+v^2)d}{2w}\right)-s q a\right] .
$$

Compare with the **stationary** axial field that these instantaneous sources would sustain if held fixed. This is a separate test from starting with zero magnetic field. In the [saved linear orientation equation](compact_twist.md),

$$
 (-\partial_\chi^2+2/u^2+\lambda u^2)a=f_0u^4,\quad
 \lambda=\frac{\kappa Q_*^2}{8\pi^2 ZR^2},\quad
 f_0=\frac{3\kappa Q_* S_*}{16\pi^2 ZR^2}.
$$

For positive $\lambda$ compare $|a|$ with the constant $|f_0|/\lambda$. The positive operator and regular zero endpoints give $|sqa|\le3|t|/(4d)$ with the sign of $t$. At zero coupling the response vanishes. For $t>0$ the bound is at most $3/8$. For $t\le0$ the field cannot help. The required $sqa$ exceeds $3/2$ for every admissible shape. This rules out retention in this reduced comparison without extrapolating a linear metric response into a physical strong-field regime.

At $t=1/2$ the required $sqa$ at rest is $2.67857$, while the calculated value is $0.000129917$. The loss coefficient changes from $6.81818$ to $6.81785$ and rises to $7.56785$ for a moving cut at half the unit speed. This is a second derivative at launch. It decides neither permanent escape nor whether the charge can return.

## Can a steady circulating state do better?

Now allow $x\ne0$ on the fixed round metric with zero shift. Stationarity requires $y=0$ by the flux at every cut. Before doing an angular average the same Dirac derivative gives

$$
 \frac{RV}{2q}\partial_{\rm time}j_{\hat r}
 =u[h(d+2w)-2\mu x l]-2h s q a\,W\sin^2\theta/u .
$$

The radial terms use $-D_{,\chi}-2cD/u+2W/u=(d+2w)u$. The mass commutator supplies the $x$ term. The electrostatic potential commutes with the current matrix. For a steady direct field with no applied flux,

$$
 (-\partial_\chi^2+2/u^2)(sqa)=
 \frac{q^2 x}{\pi^2 Z}u^2 l .
$$

Since $0<l\le w$ and the operator sends $u^2$ to $4u^2$, $sqa$ has the sign of $x$ and $|sqa|\le q^2|x|wu^2/(4\pi^2Z)$ in the interior. Even requiring only zero **averaged** acceleration at the middle sphere implies

$$
 \frac{|h|}{|x|}\le\frac{2\mu w}{d+2w-q^2w^2/(3\pi^2 Z)},\qquad
 \left|\frac{Q(\pi/2)}q\right|
 \le \frac{4}{3\pi}\frac{8}{5}\frac{\mu}{1-2q^2/(9\pi^2 Z)} .
$$

The second bound uses $d<8/5,w<4/3$ and $|x|\le1$. At the saved scales it is $0.000303245$. Both denominators are positive there.

For $hx\ne0$, the $\sin^2\theta$ term contains a nonzero $P_2(\cos\theta)$ component. The remaining terms are angle independent. Thus **no unchanged radial pair of this class supports a stationary local current**. When $x=0$ the separation drives transfer. When $h=0$ the nonzero mass drives it. This argument assumes the unshifted round metric and a constant positive mass. The [first angular correction](bubble_correction.md) shows how an actual change of spinor shape removes this obstruction to first order.
