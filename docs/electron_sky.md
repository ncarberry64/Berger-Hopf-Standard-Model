# Can rearranging the passing flow supply the smooth equilibrium?

[Stationary paths](circulation_streams.md) · [Elastic transport](formation_inventory.md) · [Unoccupied comparison](electron_profile.md) · [Calculation](../src/bhsm/systems/electron_sky.py) · [Tests](../tests/test_systems_electron_sky.py)

**The local pressure and momentum leave many choices of passing paths. Even the most favorable redistribution falls short for all three tested launches at equal optical energy.** This compares endpoints on the saved smooth parent with winding input five. The charged pair, electromagnetic field, metric and local ray stress stay fixed. The result does not select a distribution or establish that this equilibrium forms.

## What the stress determines

Assume stationary complete paths whose intensity depends on the two conserved angular ratios. At $y=\cos^2 x$, let $(v_r,v_1,v_2)$ be uniform on the unit sphere in the optical frame. Write
$$
 X=\sqrt y\,v_1,\qquad Y=\sqrt{1-y}\,v_2,\qquad p=X+Y,\qquad q=X-Y .
$$
The unit axes defining $p,q$ have dot product $2y-1$. The spherical harmonic addition formula gives the local mean
$$
 \langle P_i(p)P_j(q)\rangle_y
 =\delta_{ij}\frac{P_i(2y-1)}{2i+1}
$$
for Legendre polynomials $P_i(1)=1$. Integrating over uniform $y$ gives independent uniform $p,q$ on $[-1,1]$. Write $\langle\cdot\rangle$ for this full probability average.

Multiplying a spherical harmonic by one direction component shifts its degree by at most one. Thus terms with $|i-j|>2$ vanish in every local moment through second order, including shear. This argument holds for polynomials and extends by square-integrable approximation to almost every latitude.

Conversely let $F$ be the difference between two intensities giving equal local moments. Each of $H=F,pF,qF,p^2F,q^2F$ has zero local mean. Integrating the addition formula against $P_k(2y-1)$ gives
$$
 0=\langle H P_k(2y-1)\rangle=\langle H P_k(p)P_k(q)\rangle .
$$
The equality follows first on each Legendre product and then by approximation for integrable $H(p,q)$. Put $D_{ij}=\langle F P_i(p)P_j(q)\rangle$. The first test gives $D_{kk}=0$. Since
$$
 uP_k(u)=a_kP_{k+1}(u)+b_kP_{k-1}(u),\qquad
 a_k=\frac{k+1}{2k+1},\quad b_k=\frac{k}{2k+1},
$$
the $pF$ test gives $a_kD_{k+1,k}+b_kD_{k-1,k}=0$. The $qF$ test interchanges the indices. Starting at $k=0$ with $b_0=0$ clears both adjacent diagonals in turn. Applying the recurrence twice to the last two tests leaves $a_ka_{k+1}D_{k+2,k}+b_kb_{k-1}D_{k-2,k}=0$ and its transpose, omitting negative indices. The same induction clears both second diagonals.

Thus the stress fixes exactly the band $|i-j|\le2$. The saved exchange $(X,Y)\mapsto(-Y,-X)$ reverses $p$ and preserves $q$, so the constructed changes also retain only even $i$.

## Which passing population comes closest?

Normalize by the optical mean $E=\langle I\rangle\simeq1408.22356$ and put $f=I/E$. Setting every free coefficient to zero minimizes variance by orthogonality. To bound the [elastic inventory](formation_inventory.md), take any positive polynomial $g$ in the fixed band. The tangent at $g^{-4}$ gives
$$
 \langle f^{3/4}\rangle\le
 \tfrac34\langle gf_{\rm saved}\rangle+\tfrac14\langle g^{-3}\rangle .
$$
Every admissible population shares the first integral. Fit $g$ so the retained moments of $g^{-4}$ match those of the saved population. Use only the free coefficients of this trial through degree 34 in each variable to change the saved intensity. The fixed band stays intact even if the fit is imperfect.

| Population | Normalized inventory |
|---|---:|
| Saved | 0.9998254315 |
| Least variance | 0.9998539797 |
| Feasible trial near the maximum | 0.9998546998 |
| Upper estimate from the tangent | 0.9998546998 |

Absolute Legendre coefficient sums give $f>0.50$ for both trials and $|g-1|\le r<0.14$. For the upper estimate expand $g^{-3}$ through order 16 in $1-g$. The omitted absolute tail is bounded by $\binom{19}{2}r^{17}/(1-20r/18)$. For the feasible trial a Taylor bound on the tangent gap is
$$
 \frac{3}{32}\min(\inf f,(1+r)^{-4})^{-5/4}
 \frac{\langle(fg^4-1)^2\rangle}{(1-r)^8}.
$$
The polynomial integrals fit the 180-point Gauss rule per variable. Dual degrees 16 and 20 agree at the displayed precision. The formulas give bounds in exact arithmetic. The implementation uses double precision and leaves rounding and stationary projection errors uncertified.

## What formation would require

For complete elastic histories the unnormalized inventory $E^{3/4}\langle f^{3/4}\rangle$ is conserved under reversible transport and can increase under the stated reciprocal mixing. At equal initial and final mean energy the uniform launch starts at one. The rigid and matched controls have [lower bounds](formation_inventory.md) above 0.999985. All three exceed the upper estimate. With initial lower bound $L$ and endpoint ceiling $U$, retaining the normalized stress pattern would require $E_{\rm final}/E_{\rm initial}\ge(L/U)^{4/3}$, above 1.00017 in each case. Increasing the energy would itself change the target stress.

Starting instead from the [homogeneous unoccupied parent](electron_profile.md) at optical energy 1421.22303 leaves the endpoint capacity about 0.70% below the initial inventory. This fraction measures the three-quarter moment. It assigns no mechanism or particle yield to the difference. A different preparation, exchange with another sector or an evolving endpoint requires its own balance.
