# Do small disturbances grow around the prepared returns?

[Encapsulation study](BHSM_EQUILIBRIUM.md) · [Saved candidates](motion_resonance.md) · [Original return checks](motion_return.md) · [Variational equations](../src/bhsm/systems/equilibrium_stability.py) · [Tests](../tests/test_systems_equilibrium_stability.py)

**All three saved candidates exhibit a growing linear perturbation in their respective finite optical models.** Each changes the charge contrast and excites a deeper negative free level. A nearly perfect return of the undisturbed state can coexist with this slow growth. None of these three examples provides a verified stable endpoint for the buildup.

The calculation uses the [stored Fourier coefficients](../artifacts/systems/moving_levels.json) directly. Each candidate has winding five and radial order ten with a reflected partner. The degree-seven candidate has 16 oscillations per trip. The two degree-nine examples have 20 and 22. The perturbation is unrestricted in phase within that same charged model. Both angular fields, the moving material, four strains, all Maxwell modes, pressure, and delayed returns vary with it.

| Base oscillations | Angular degree | Perturbation frequency near 2 | Growth rate per optical time | Amplitude factor per trip | Trips for factor $e$ | Dominant perturbation level |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 7 | 2.00367648 | 0.000345749 | 1.00217477 | 460.3 | −11.5 |
| 20 | 9 | 2.00116329 | 0.000619008 | 1.00389691 | 257.1 | −15.5 |
| 22 | 9 | 2.00147543 | 0.000584372 | 1.00367847 | 272.4 | −17.5 |

These are three selected perturbations. Faster directions may exist. The growth times describe infinitesimal disturbances in optical units. They do not predict a particle lifetime or a time of loss of localization.

## Allow the returning flow to change

Strip the common charged phase $e^{-i\nu t}$ of the saved solution. The real state $X$ consists of the real and imaginary columns and the transverse Maxwell variables, with the latter scaled to $\Omega p/\sqrt{2\lambda}$ and $v_{\rm em}/\sqrt{2\lambda}$. Write $\sigma$ for the difference of angular fields divided by the angular unit, and $d$ for the physical four-component strain. The original charged and Maxwell equations in this frame are $\dot X=f(X,\sigma,d)$. Differentiate at the saved motion,
$$
 \delta\dot X=A(t)\delta X+B(t)\binom{\delta\sigma}{\delta d},\qquad
 \binom{\delta J}{\delta P}=C(t)\delta X .
$$
Here $J$ is the full angular source and $P$ the raw applied pressures. The [Hamiltonian vertices](directional_flow_equations.md) supply $A=f_X$, $B=f_{(\sigma,d)}$ and $C=(J,P)_X$. The implementation differentiates the constraint and the magnetic and strain vertices before substituting the moving background. Extrapolated centered differences of the original equations check the three matrices together.

For an exponential $e^{zt}$ with $\Re z>0$, a previous trip gives the factor $E=e^{-zT}$, where $T=2\pi$. Use $R,k,Q,G$ for age rotation, symbol, face Gram and bulk Gram of one sector. Define
$$
 F=-(zI+R)^{-1}Rk,\qquad
 b=\frac{1-E}{1-(1-2\epsilon)E},\qquad r=2\epsilon/T .
$$
These expressions retain the complete flight delay. For angular fields $a_1,a_2$, relative material velocity $u$, material coupling $C_m$ and face embedding $U$, the angular mismatch is $g=b(Fa_1-Uu)$. Indeed the rolling memory is $-(1-E)Fa_1$, while the previous departure contributes $E(Uu+(1-2\epsilon)g)$. Subtract $Uu$ to get the mismatch. The rest of the elimination is
$$
 \begin{aligned}
 (z^2+\Lambda^2)u&=-\Lambda^2C_m a_1+zrU^TQg/I_{\rm layer},\\
 \ell_1&=GFa_1-r(zI+R)^{-1}Qg,\qquad \ell_2=GFa_2,\\
 D^{-1}a_1&=k^T\ell_1+\delta J/\sqrt{2Z}+I_{\rm layer} C_m^T u,\\
 D^{-1}a_2&=k^T\ell_2-\delta J/\sqrt{2Z},\qquad
 \delta\sigma=(a_1-a_2)/\sqrt{2Z}.
 \end{aligned}
$$
$D$ denotes the diagonal angular response. Use tensor-sector matrices in the next equations. For scaled deformation $a_s$ the shear mismatch is $g_s=b\Pi_s(k+F)a_s$ with shear selector $\Pi_s$. Thus
$$
 \ell_s=GFa_s-r(zI+R)^{-1}Qg_s,\qquad
 (z^2+\Omega_s^2)a_s+k^T\ell_s=-\sqrt{\gamma}\,\delta P,\qquad
 \delta d=\sqrt{\gamma}\,a_s.
$$
Together these give a complex map $\mathcal R(z)$ from $(\delta J,\delta P)$ to $(\delta\sigma,\delta d)$. The positive real part avoids undetermined translating waves. It also excludes homogeneous undamped contributions of the transparent field. Its forced response is included.

## Find a perturbation that reproduces its own growth

With $n$ oscillations per trip, seek
$$
 \delta X=e^{st}\sum_j X_j e^{ijnt}.
$$
Real and imaginary parts give real perturbations. Insert the exact responses at $z_j=s+ijn$. With subscripts now denoting Fourier coefficients, the linearized equations become
$$
 z_j X_j=\sum_\ell A_{j-\ell}X_\ell+
 \sum_m B_{j-m}\mathcal R(z_m)\sum_\ell C_{m-\ell}X_\ell .
$$
The search starts with the eigenvalue of the matrix on the right, after moving $ijn$ to the right and initially evaluating the response at $s=10^{-5}+2i$. Of eigenvalues within 0.05 of that value, take the largest real part as the starting guess. Bordered Newton iteration varies $s$ and the vector together, fixing one pivot for normalization. The initial guess alone carries no stability information.

The base has Fourier order $K=4$ in the rotating frame. The derivatives $B,C$ have order at most $3K$ and $A$ at most $6K$. For trial order $L$ retain all driven responses through $L+3K$. The full residual therefore has order at most $L+6K$. A 65-point grid resolves that residual through $L=4$. We refine from $L=1$ to 2 and 4. Changes of the estimated real exponents between the last two orders were below $10^{-9}$. The sums of the absolute residual coefficients in each scaled equation were below $10^{-10}$, including the unused harmonics.

For a separate time-domain check, reconstruct both angular moments, the memory, material coordinates, strains, tensor moments and delayed trace from the perturbation. Integrate the full linearized [history equations](preparation_dynamics.md) over the base period $T/n$, supplying only the preceding outgoing history with its factor $e^{-sT}$. At the end compare the state with the starting value multiplied by $e^{sT/n}$. The state error was below $1.7\times10^{-10}$. The emitted trace agreed at 13 points to within $2\times10^{-11}$. The first-order norm and angular inventory changes were below $10^{-12}$. Thus the tested growth is distinct from a common phase change or a change of conserved angular data.

Normalize $\sum_j\|X_j\|^2=1$ in the scaled coordinates. For the 16-cycle case the −11.5 level carries about 97.55% of that squared amplitude. The root-mean-square first variation of charge contrast is 0.4044, while that of the +6.5 weight is only 0.000264. A nearly constant leading occupation can miss this perturbation. Perturbation amplitudes are arbitrary, so these ratios do not describe a finite drop in charge.

## Does growth require mixing?

On the 16-cycle candidate the two unperturbed mismatches vanish to the accuracy of the calculation. This permits a diagnostic change to complete transmission for the perturbations while retaining the same background. The response with $\epsilon=0$ still gives a growing mode near frequency 2.00401, with real exponent 0.000443319. If instead the parent fields and strain are held on their undisturbed functions, the eight eigenvalues within 0.015 of $2i$ at order two have real parts below $10^{-9}$ in magnitude. This limited comparison implicates the coherent feedback in the growing mode. It cannot establish the stability of a frozen parent.

These checks are numerical Floquet evidence around approximate periodic trajectories. They lack an interval enclosure for the orbits or exponents. The actual evolving release was never replaced with these examples. Its long-time behavior, possible nonlinear saturation, and possible stability of a different family of equilibria remain open.
