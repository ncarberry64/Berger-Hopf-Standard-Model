# When can a measured exchange length become a force?

[Materials overview](BHSM_MATERIALS.md) · [Signed spectrum test](titanium_spectrum.md) · [Calculation](../src/bhsm/systems/spin_spacing.py) · [Tests](../tests/test_systems_spin_spacing.py)

[Yang et al., mixed-site Ti dimers on MgO](https://pmc.ncbi.nlm.nih.gov/articles/PMC6226279/) fit 30 bridge–oxygen dimers with an exponential exchange frequency $J(d)=J_0\exp[-(d-d_0)/\lambda]$, $J_0=28.9\pm1.3$ GHz, $d_0=720$ pm and $\lambda=64.6\pm4.9$ pm. Oxygen–oxygen and bridge–bridge values are $40\pm2$ and $94\pm0.3$ pm respectively. See also the [earlier oxygen-site fit](https://arxiv.org/pdf/1712.04082#page=4). These lengths describe attenuation across sites.

## Unequal widths in the earlier calculation

The [held Hopf transform](knot_spacing.md) at width $L$ is $6\pi^2 L^2 k e^{-Lk}(P+i\sigma[\hat k]_\times)n$, with $k$ the wave number magnitude. In the product of transforms the exponent involves $L_1+L_2$. Thus the unequal-width integral is the equal-width one at $L=(L_1+L_2)/2$, multiplied by $(L_1L_2/L^2)^2$. The opposite-hand integrated cross term still vanishes.

If an effective decay length tracked that width linearly with a common factor, the mixed length would be 67 pm (65.85–68.15 using the printed endpoints). Giving the two sites equal halves of the log attenuation instead gives the harmonic mean, 56.12 pm (54.07–58.12). The measured mixed interval is 59.7–69.5 pm. The arithmetic value is compatible with these endpoints. This agreement alone can be misleading.

For a scalar proportional to the trace of the same-hand overlap tensor, its absolute profile is proportional to $|1-x|/(1+x)^4$ with $x=(d/2L)^2$. Its log slope is

$$
 g=-\frac{d\log|J|}{d\log d}=\frac{2x}{1-x}+\frac{8x}{1+x}.
$$

The fitted slope at 720 pm is 11.15. Matching that value forces a zero at 809 pm. The outer branch $x>1$ has slope below six. Maintaining one sign from 720 through 920 pm on the inner branch limits the initial slope to at most 6.200 by $x<(720/920)^2$. Even the slow endpoint requires 10.36. A smooth positive multiplicative response from the host would have to supply at least 4.16 more in negative log slope there if the profile is held fixed. This tests a continuous, one-sign interpretation of the reported fit, without asserting experimental knowledge at every intermediate distance.

## Conditional mechanics

There is an important derivative ambiguity. At distinct measured positions $d_i$ add $\epsilon\prod_i(d-d_i)$ to the fitted frequency in a neighbourhood of the data. The values at all the positions stay unchanged while the derivative at each changes. A change from one adsorption site to another need not equal an infinitesimal extension of a particular bond. The following converts the fitted derivative **only if** it also holds within a site.

Use SI $h=6.62607015\times10^{-34}$ J s ([NIST CODATA](https://physics.nist.gov/cuu/Constants/)), $J$ in cycles per second and dimensionless spin one half. For $hJ\,\mathbf S_1\cdot\mathbf S_2$ the outward exchange force is $(hJ/\lambda)\langle\mathbf S_1\cdot\mathbf S_2\rangle$. The triplet and singlet correlations are $1/4$ and $-3/4$. At the reference distance their force difference is **0.296 pN**, with printed endpoint range 0.263–0.335 pN. The singlet contributes negative curvature $-3hJ/(4\lambda^2)$, requiring host stiffness above 0.00344 N/m for local stability in this coordinate. Force balance is also required. No equilibrium length or measured force is supplied by this conversion.

For equal Zeeman couplings on a reversible branch let $\tau=hJ/(k_BT)$ and $b$ be the Zeeman energy of the fully aligned pair divided by $k_BT$. With $W=e^\tau+1+2\cosh b$, the singlet weight is $s=e^\tau/W$, the normalized moment is $m=2\sinh b/W$ and the spin correlation is $C=1/4-s$. Differentiating the free energy gives

$$
 K_{\rm spin}=\frac{hJ}{\lambda^2}[C-\tau s(1-s)],\qquad
 \partial_d m=\tau sm/\lambda.
$$

At $\tau=1$, $b=\operatorname{arcosh}[(3e-1)/2]\simeq1.948$, the magnetic force vanishes while the magnetic stiffness is −0.000860 N/m. A balanced force by itself does not establish stability. A local displacement experiment paired with a spin measurement and a calibrated restoring force can test both derivatives.
