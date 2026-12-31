# What survives repeated partial reflection?

[Returning flow](BHSM_RETURNING_FLOW.md) · [Single encounter](boundary_stream.md) · [Closed return](boundary_echo.md) · [Calculation](../src/bhsm/systems/recirc_mean.py) · [Checks](../tests/test_systems_recirc_mean.py)

**A closed population can keep a signed current difference in its time average.** In this comparison each encounter transmits some of the same disturbance and reflects the rest. Rotation changes which paths can exchange momentum on the next encounter. One can calculate the long-time average without prescribing a replacement time or discarding energy. There is no conclusion here about the sign at every instant.

## What the face preserves

Keep the single two-sided meridian on the fixed unit optical sphere. Prescribe constant $0<|\Omega|<1$, irrational in units of the free angular frequency. At each crossing let a constant fraction $0<\epsilon<1$ of the occupation reflect elastically in the face frame and the rest transmit. These are intensities, without phase interference between branches. Assume regular conservative transport with the usual crossing traces, ignoring grazing and edge sets of zero flux. Use the saved sky, independent of the second azimuth $\psi$. This symmetry is preserved.

Both branches preserve $K=E-\Omega p_\phi>0$ and $p_\psi$. Introduce
$$
 x=p_\phi/K,\quad b=p_\psi/K,\quad A=1+\Omega x=E/K,\quad
 u=x/A,\quad v=b/A.
$$
The [free label measure](transfer_band.md) is $du\,dv/2$ on $|u|+|v|\le1$, with uniform radial phase and azimuths. In the rotating coordinates the invariant phase volume has radial momentum factor $E^2dE=K^2 A^3dK$ at fixed direction. Since $du\,dv=A^{-3}dx\,db$, the shell measure in the two labels becomes $dx\,db/2$. The allowed interval at each $|b|<1$ is
$$
 -\frac{1-|b|}{1+\Omega}\le x\le\frac{1-|b|}{1-\Omega}.
$$
A free leg preserves this volume. At the face the normal flux measure also matches on the two branches. At fixed position and tangential momenta the absolute relative angular velocity is $|\partial K/\partial p_\phi|$. It cancels the Jacobian of changing the normal momentum to $K$. The two roots thus carry equal crossing weights.

The saved intensity $I$ weights energy per direction. The corresponding initial **$K$ density** per shell measure, after integrating over $K$, is
$$
 h_0(x,b)=A^{-4}I(x/A,b/A).
$$
Three powers come from the volume and one from converting energy to $K$. The path and splitting laws do not depend on the magnitude of $K$, so this density evolves by the same rule as the occupation. Its moments against $(A,x,b)$ give $(E_{\rm total},J_\phi,J_\psi)$.

## Why the average only remembers the conserved labels

Work in the rotating frame. Write $S_t$ for the forward transport of this density on the finite shell measure. For incoming values $a,d$ paired across a face, the two outgoing values are $(1-\epsilon)a+\epsilon d$ and $(1-\epsilon)d+\epsilon a$. Their sum is unchanged. The reduction of their summed squares is
$$
 2\epsilon(1-\epsilon)(a-d)^2.
$$
Integration with the common crossing flux gives an $L^2$ contraction. This reduction measures variation between branches. It consumes no $K$. Any stationary state must have equal paired traces almost everywhere and hence continue unchanged through the face on **free** paths. It must also agree across reflection.

After a free flight of $2\pi$, the reference position and velocity recur, and the relative first azimuth advances by $-2\pi\Omega$. Invariance under this irrational rotation removes every nonconstant Fourier mode in that azimuth. Free flight now removes the radial phase as well. With $\psi$ symmetry the stationary density is therefore a function of $(x,b)$.

At a collision at latitude $y$, the [normal impulse](boundary_faces.md) sends
$$
 x\longmapsto x'=-x+\frac{2\Omega y}{1-\Omega^2y}.
$$
For each interior $x$ at fixed $b$, the regular radial span is
$$
 2y_\pm=1+u^2-v^2\ \pm\sqrt{(1-(u+v)^2)(1-(u-v)^2)} .
$$
All interior latitudes occur at the meridian with positive crossing weight except isolated tangencies. For nonzero $\Omega$, varying $y$ over that span sweeps an open interval of $x'$ because the derivative is $2\Omega/(1-\Omega^2 y)^2$. Reflection invariance forces the density at almost every $x$ to equal its value at almost every point of that image interval. Neighboring intervals overlap in positive length by continuity of both endpoints. This argument also connects the two sides of $x=0$ by taking nearby regular $x$. Covering the connected interior by such neighborhoods gives a single value almost everywhere at fixed $b$. Conversely every function of $b$ is stationary.

Write $M_T=T^{-1}\int_0^T S_t\,dt$. This operator acts as the identity on fixed states. Cancellation of the overlapping time intervals gives $\|M_T(g-S_sg)\|\le 2s\|g\|/T$. The orthogonal complement of the span of all such differences consists of common fixed states of the adjoints. A contraction and its adjoint have the same fixed states by the equality case of Cauchy–Schwarz. Thus $\|M_T\|\le1$ extends the limit to the whole space. The result is the orthogonal projection
$$
 \bar h(b)=\frac1{x_+-x_-}\int_{x_-}^{x_+} h_0(x,b)\,dx.
$$
This proves convergence of **time averages** in $L^2$, including the averaged bulk moments below. It gives no rate. At rest reflection only changes the sign of $x$. With perfect transmission or perfect reflection the strict reduction of differences fails. Rational rotations can retain azimuthal harmonics in the free-flight step. The proof makes no assertion for these cases.

## Two distinct balances

Write $E_0,J_0$ for the initial energy and first angular momentum and $V_0$ for the sum of absolute second angular momenta. The center of each interval is $\Omega(1-|b|)/(1-\Omega^2)$. Integrating it against the conserved inventory at fixed $b$ gives
$$
 \overline{J_\phi}=\frac{\Omega(E_0-\Omega J_0-V_0)}{1-\Omega^2},\qquad
 \overline{E}-E_0=\Omega(\overline{J_\phi}-J_0).
$$
The support takes the opposite changes. In the projected stationary distribution the two incident branches at each point have equal occupation and opposite kicks, so their torques cancel locally. During the approach, every prescribed constant rate has vanishing long-time mean torque by boundedness of the total impulse. A separate condition is zero time average of the **accumulated** impulse. Its unique candidate rate is $\Omega_0=J_0/(E_0-V_0)$. The positive sky and $|u|+|v|\le1$ imply $|J_0|<E_0-V_0$.

The [fresh sky](boundary_drag.md) has $E_0=1408.223561$, $J_0=-5$, $J_{\psi,0}=5$ and $V_0=467.741420$. Evaluate the smooth integral formulas by continuity from irrational rates. The computed numbers do not certify that either exact rate is irrational.

| Prescribed rate in optical units | Mean ray impulse | Mean change of ray energy | Direct signed difference |
|---|---:|---:|---:|
| Zero initial torque, $-0.00534498578044$ | $-0.02686444$ | $+0.00014359$ | $-0.00067718407$ |
| Zero mean impulse, $-0.00531642205849$ | $0$ | $0$ | $-0.00067718035$ |

For the last column take the [existing angular symbols](boundary_stream.md) $k_j$ and average each over the radial phase. With $B_j=\int(\bar h-h_0)A\langle k_j\rangle\,dx\,db/2$ use
$$
 D_{\rm direct}=\sum_{j=1}^3 c_j\frac{\gamma B_j}{2j(j+2)},\qquad
 c=(-8\sqrt2/15,8\sqrt3/35,16/35).
$$
At zero mean impulse the three changes are $(5.56204,1.66565,1.07373)$. These weighted currents can change even as the integrated first momentum returns on average. The calculation checks the inventory at every sampled $b$, the work relation and the two angular momenta. Increasing Gauss orders from 32 to 48 on each half of the $b$ range and each $x$ interval changes the reported moments by less than $10^{-9}$.

The last column reads only the direct ray contribution on prescribed geometry. No metric response is fed back, and no support inertia or material law selects either rate. The comparison supplies neither a cost for sustaining the whole profile nor evidence that a released electron keeps its charge, spin or differential.
