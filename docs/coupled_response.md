# A phase release with shear, charge, electromagnetic waves and flight history

[Overview](BHSM_COUPLED_RESPONSE.md) · [Saved arrays](../artifacts/systems/coupled_response.json) · [Solver](../src/bhsm/systems/coupled_response.py) · [Exchange](../src/bhsm/systems/coupled_exchange.py) · [Tests](../tests/test_systems_coupled_response.py)

The [nonlinear continuation](timing_feedback.md) distinguishes this linear release from [closed-parent preparations with balanced second-order budgets](timing_constraints.md).

**The charge marker first swings back and later has a growing contribution in both angular directions.** The growth is conditional on a particular smooth stationary population. We ask whether this state can restore a small disturbance without supplying the return signal. The [formation bound](formation_inventory.md) remains a separate obstacle to preparing it.

## What is held fixed

Use the smooth [opposed columns](circulation_moving.md) of degree five, the electromagnetic background, the previous scale and the [passing population](circulation_streams.md) inferred from the stationary stresses. The signed columns denote an addition and a vacancy relative to a reference. There is no independent material wall. The driver checks the four [input fingerprints](../scripts/bhsm_coupled_response.py) from checkpoint `32418950`. The five histories stay at trip 1432.

The new coordinates are the [two tensor families and transverse shifts](coupled_geometry.md). The force on the parent and its reaction on matter use the same variation of the action. Retain the following parts together.

- Vary the signed spinor columns, Gauss field and two Maxwell wave polarizations. Use the [stress derivatives](coupled_tensor.md), [momentum derivatives](coupled_shift.md) and [spin frame rotation](coupled_frame.md). The [first odd tensor](coupled_vertex.md) gives a separate check.
- Give the paths one common geometry signal $a=(h,q,\beta)$ consisting of lapse, shear and shift. Keep the [direct variation at fixed covector](coupled_rays.md) and the [delayed response of both shear families](coupled_sky.md). For each odd orbital frequency $k$, factor its real signed residue $B_k=L_k^T\Sigma_k L_k$, $\Sigma_k^2=I$. From zero path variation the response is
  $$
  r_k(t)=-i\int_0^t e^{-ik(t-s)}\Sigma_k L_k a(s)\,ds .
  $$
  Feed back $\sum L_k^T r_k$ to the three geometric equations. This transports the existing population. It introduces no incoming pulse or new occupation. The finite factorization discards eigenvalues of magnitude at most $10^{-9}$ in optical units. The largest reconstruction error times $\gamma$ is below $3\times10^{-14}$ on the finest grid.
- The canonical electromagnetic momentum and metric speeds use the optical time convention. All signs of the occupancy and time forms are kept. The conserved forms can be small by cancellation.

## Constraint and launch

Write the real symmetric system in positive Fourier coefficients as $\mathcal H w=i\mathcal G\dot w$. The dynamical part $x$ comprises the charged components, field potential and momentum, path variables, scale and shear with their conjugate speeds. The lapse $h$ and shift $\beta$ carry no time derivative. Eliminate $\beta=-H_{\beta\beta}^{-1}H_{\beta x}x$ and let $H$ denote the resulting dynamical Schur complement. With $G=\mathcal G_{xx}$, $C=\mathcal H_{hx}$, $A=G^{-1}H$ and $B=G^{-1}C^T$,

$$
 i\dot x=Ax+Bh,\qquad Cx=0,\qquad CB=0.
$$

The lapse contains the degree-one profile. Differentiating twice yields $CAx=0$ and $h=-(CAB)^{-1}CA^2x$. Resolve the evolution on the joint null space of $C,CA$. Reconstruct both constrained variables and check the original equations on every column, including the [fixed scale dipole equation](coupled_geometry.md#momentum-and-the-missing-dipole-row) separately. The finest maximum residuals are $3.20\times10^{-12}$ and $2.68\times10^{-12}$ respectively. The numerical brackets with lapse and shift rows are below $3.2\times10^{-11}$.

Use the [same infinitesimal phase family](formation_phase.md) with the [corrected normal momentum](coupled_shift.md#correct-the-phase-launch). For positive density magnitudes $f_1=f(y),f_2=f(1-y)$ put

$$
 H_1=(f_2/S^3)'g,\quad H_2=(f_1/S^3)'g,\qquad
 i\dot u=\gamma(f_1H_1-f_2H_2)/(2S).
$$

The real phase has positive term $-iH_a e^{i\phi}$. Choose $g=\sqrt y\,p_2(y)$ with polynomial degree at most two. Eliminating the scale and its speed leaves two dipole compatibility equations. Normalize the four charged harmonic groups jointly before solving for any frequencies. The resulting three weights $(1.74175716,0.98531553,1.96095823)$ differ from the archived scalar preparation by less than $7\times10^{-13}$ on the finest grid. The correction follows from converting the spatial frame index to a one-form and is required even though $S$ is close to one here.

The initial signed charge and current variations vanish to $6\times10^{-15}$. Canonical wave data, shear, shear speed and path perturbations start at zero. Pressure and momentum change, forcing both shear families. The shift initially vanishes to numerical accuracy. No amplitude was selected using the growth rates.

## Both angular directions

There are two independent positive harmonics $e^{i\phi}$ and $e^{i\psi}$, each with its real conjugate. A stationary background invariant under both circle translations has no linear term mixing these sectors. Each has **both** shear polarizations and **both** electromagnetic polarizations.

The saved opposed pair also admits exchange $y\mapsto1-y$, $\phi\leftrightarrow\psi$ with interchange of occupied and missing columns and reversal of passage. The Jacobi reflection gives $(-1)^n$ per row with an extra minus sign on the lower spin row. Exchange the mass legs by $(v_1,v_2)\mapsto(-v_2,v_1)$. The resulting map $U$ satisfies $H_{s,r}U=-UH_{r,s}$ on the corresponding shifted spinor rows. Rebuilding those operators, density and current in the other sector gives the transformed signed density $-R$ and current $B_{\rm current}$ with maximum error $4.62\times10^{-13}$. The [orbital residues](coupled_rays.md#checks-on-the-signs-and-the-two-axes) reverse frequency and sign with the shift parity.

In these exchanged bases $D$ is negative on transverse electric momenta, metric speeds and shifts, positive elsewhere. The two pencils are related by

$$
 \mathcal H_\psi=D\mathcal H_\phi D,\qquad
 \mathcal G_\psi=-D\mathcal G_\phi D,\qquad
 \omega_\psi=-\bar\omega_\phi .
$$

Use $(w,iD\bar w)/\sqrt2$ for equal initial norms with a quarter turn of relative longitude. Both evolve forward in the same time. The sampled second equation has residual below $3\times10^{-14}$. A separate matrix exponential checks a different longitude. The equality of growth rates uses this symmetry. Arbitrary relative phase cannot cancel the two orthogonal distortions in a spatial norm. Interactions of the two angles through higher powers of the perturbation lie outside this test.

## A return of one length

Use the signed charge zero at $y=1/2$. Its displacement is $-\delta\rho/\rho_0'$. The unperturbed $\psi$ circumference is proportional to $S\sqrt{1-y}$ with $S'(1/2)=0$. In the chosen slicing the fractional first harmonic of that length on the displaced zero is

$$
 d_\phi=\frac{\delta\rho(1/2)}{\rho_0'(1/2)}
 +\frac{u(1/2)}{S(1/2)}
 +\frac12\sum_j q_j T_{j,\psi\psi}(1/2).
$$

Use the [saved derivative](equilibrium_marker.md) $3.75196733$. Integrating along the circle removes the other first harmonic. Exchange axes for $d_\psi$ and report $(|d_\phi|^2+|d_\psi|^2)^{1/2}$. Total charge has zero first variation by the angular integrals. This measures a length at a sign change, without assigning that circle the status of a physical electron surface.

The table uses 129 samples, including both endpoints of $0\le t\le 2\pi$. The norms are for the unit release. Percentages compare each amplitude to its own sampled maximum.

| Quantity | Sampled maximum | At one circuit | Percent remaining |
|---|---:|---:|---:|
| Fractional circumference | 0.115186 | 0.000134586 | 0.1168% |
| Signed density variation | 1.87429 | 0.00105742 | 0.0564% |
| Gauss field | 0.00045595 | 0.0000005001 | 0.1097% |
| Magnetic flux, toroidal | 0.00063987 | 0.0000018665 | 0.2917% |
| Magnetic flux, poloidal | 0.00062718 | 0.0000019043 | 0.3036% |
| Transverse electric, toroidal | 0.00042233 | 0.0000017642 | 0.4177% |
| Transverse electric, poloidal | 0.00042998 | 0.0000021135 | 0.4915% |
| Odd shear | 0.00011249 | 0.0000015942 | 1.4172% |
| Even shear | 0.00016246 | 0.0000020950 | 1.2896% |
| Optical path density variation | 1.83984 | 1.40816 | 76.5371% |

The electric entries use the canonical displacement and the Gauss contribution separately. The last row projects $\sum_k L_k^T r_k$ onto the lapse profiles, measuring the perturbed optical population in fixed canonical variables. Local proper brightness would include the change in geometry as well. These are amplitude ratios. They do not measure fractions of total energy.

For the equal release the changes in the signed angular form around $\phi$ in the charged, Maxwell, path and metric parts are respectively $(1.86045161\times10^{-4},1.62402024\times10^{-10},-1.85886286\times10^{-4},-1.59037010\times10^{-7})$. The $\psi$ changes are opposite. With the unit single-axis normalization, the total quadratic energy and signed angular form drift by less than $4\times10^{-14}$ over the samples. They are perturbation invariants.

## Does the release actually excite the growing motion?

Use $e^{-i\omega t}$. The leading frequency in the finest $\phi$ calculation is

$$
 \omega_*=-1.000276683971+0.001127600351595 i .
$$

The coefficient in the circumference for unit single-axis release, also giving the combined magnitude after equal division, is
$$
 b_*=d(v_*)\frac{v_*^T\mathcal G w_0}{v_*^T\mathcal G v_*}
       =(2.04001009+4.13566155i)\,10^{-7}.
$$
Use a transpose to pair the same complex frequency in the symmetric equations. The full expansion agrees within $4\times10^{-17}$. To check independently, solve the original constrained equations in frequency space. Eliminate the charged and field block and the diagonal flight variables at each sample. For $z_j=\omega_*+10^{-4}\exp(2\pi i j/12)$ average

$$
 (z_j-\omega_*)\,d\!\left[(z_j\mathcal G-\mathcal H)^{-1}\mathcal G w_0\right].
$$

This samples the isolated residue without using the modal weights. It agrees to $1.45\times10^{-17}$ in this computation. A smaller test uses a different radius and sample count.

The initially tiny term has magnitude $4.61144\times10^{-7}$ and doubles in $614.71$ optical time units or $97.83$ reference circuits. In the resolved single-axis expansion every other term has growth rate at most $0.00024984$. The triangle bound on their sum is $0.35611\exp(0.00024984\,t)$. The leading term must eventually exceed this envelope in the computed linear system. A cancellation at one circuit cannot persist. This is a numerical spectral argument. Extending the exponential into large displacements would exceed the linear approximation.

## How the angular transfer balances

Over 99.999% of the leading mode's squared charged coefficient norm is in one transition with uncoupled frequency $-1.00001206$. The path harmonic at $k=-1$ carries nearly the opposite angular form. Normalize to unit squared charged norm for this mode alone. The signed contributions in charged, Maxwell, path and metric order are

$$
 (-0.99999807,\ -0.00002667,\ 1.00006597,\ -0.00004123).
$$

A growing eigenvector of a conservative symmetric pencil has zero total signed form and zero quadratic energy, since $v^\dagger H v=\omega v^\dagger G v$ has a real left side and $v^\dagger G v$ is real. The unrescaled numerical column gives absolute values below $6\times10^{-12}$ for both. Opposite contributions can increase in magnitude together.

To locate the transfer, partition the original equations into the four groups above. Include the lapse and shifts with geometry. For $J_a=v_a^\dagger G_{aa}v_a$, the half rate from group $b$ into $a$ at unit amplitude is

$$
 F_{ab}=\operatorname{Im}(v_a^\dagger H_{ab}v_b),\qquad
 F_{ab}=-F_{ba},\qquad
 \tfrac12\dot J_a=\sum_b F_{ab}=(\operatorname{Im}\omega_*)J_a .
$$

The row sums agree within $7\times10^{-14}$. The tests also differentiate the angular forms using the generator. The charged row receives $-0.0011278791$ via geometry and $+0.0000002809$ directly from the transverse Maxwell variables. The paths receive $+0.0011276747$ via geometry. There is no direct charged to path entry. Resolving the geometric columns gives these half rates in the chosen frame.

| Source in the original equations | Into charged motion | Into paths |
|---|---:|---:|
| Odd shear | +0.000032287 | −0.000032278 |
| Even shear | −0.000289638 | +0.000289669 |
| Lapse | −0.000301992 | +0.000301933 |
| Toroidal shift | +0.000021769 | −0.000021764 |
| Poloidal shift | −0.000590304 | +0.000590115 |

The scale and metric speed entries have magnitudes below $5\times10^{-13}$. The split uses the chosen coordinates and canonical fields. The lapse and shifts impose constraints and carry no independent angular form. The longitudinal electric response is already included in the charged and geometric couplings. This comparison cannot establish what would happen with electromagnetism removed or with only the two nearly matched frequencies present.

## Resume from the saved geometry

The last row of `results.scan` contains the complex Fourier amplitudes as real and imaginary pairs. Only the scale, tensor, lapse and shift arrays are needed to recover the full growing contribution. Let $z$ be the saved complex frequency and $g$ those four arrays in solver coordinates. The charged and Maxwell components follow by solving $(zG_{cc}-H_{cc})v_c=H_{cg}g$. Recover each path component from $r_k=\Sigma_k L_k a/(z-k)$ and the metric speeds from their own rows. This uses the current path factorization, avoiding dependence on signs of basis vectors. The saved charge, wave and path density arrays serve as independent readouts. Their relative differences from the reconstruction are below $4\times10^{-10}$ in the check here. The finite precision of the stored frequency is relevant near the resonance.

From the repository root with `src` on the Python path, run the following in a Python session.

```python
from bhsm.systems import coupled_response as cp
from scripts.bhsm_coupled_response import inputs, ROOT, OUTPUT
import json

previous = inputs()
row = json.loads((ROOT / OUTPUT).read_bytes())["results"]["scan"][-1]
a, state = cp.fp.ec.build(previous["electron"], previous["circulation"])
response = cp.Response(a, state, row["orders"])
frequency, column = cp.restore_leading(response, row)
physical_basis = response.d.scale * column
```

The column already includes the single-axis launch coefficient. Reapply the equal division and axis exchange only when constructing the joint release. This recovers the leading linear motion, without the rest of the transients or a new spectral solve.

## Resolution and scope

The six cutoffs are scale profiles above the dipole, spin order, Maxwell profiles per polarization, shift profiles per family, orbital quadrature order and shear profiles per family.

| Cutoffs | Frequencies per axis | Fastest growth | Magnitude in circumference | Rates above $10^{-8}$ |
|---|---:|---:|---:|---:|
| 12, 19, 45, 12, 44, 10 | 1246 | 0.001127544203 | 4.612432e−7 | 4 |
| 14, 22, 50, 14, 50, 14 | 1696 | 0.001127600366 | 4.611435e−7 | 5 |
| 16, 24, 54, 16, 54, 16 | 2066 | 0.001127600352 | 4.611436e−7 | 6 |

The last refinement changes the leading rate by $1.50\times10^{-11}$ or less, its complex coefficient by less than $9\times10^{-14}$ and the one-circuit circumference and optical path norm by less than $10^{-12}$ each. The weaker spectrum remains unresolved. The saved profile includes the leading contribution to charge, potential, field momentum, optical density, scale, shear, lapse and shifts in the launch phase.

The result rejects bounded recovery of this release in these finite linear comparisons. It does not select a formation population, solve the unprojected gravity equations, test nonlinear saturation or give a physical lifetime.
