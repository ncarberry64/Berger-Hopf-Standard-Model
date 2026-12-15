# Operation Muon | Mass ratios and the moving lepton's Pauli response

15 December 2026

**The local BHSM charged-lepton action fixes a conditional two-loop coefficient of 0.758461579404.** The muon spin and orbit can be compared at the same nonzero speed without selecting either 84-component trial density. This works in the projected local lepton theory. Matching that theory to a physical, finite-lived BHSM envelope is open.

**A second test rules out one proposed shortcut within this projection.** At the frozen shape, any real aligned combination of the two existing scalar mass directions gives the same mass-spacing ratio. Its value is 1.08166% above the frozen comparison. The one-photon mass correction increases it for every positive ordered spectrum in this class.

[Numbers](RESULT.json) · [Verifier](verify_family.py) · [Input ledger](SOURCE_LEDGER.json) · [Checks](REPLAY_RECEIPT.json)

## What is being calculated

Take a moving negative lepton in a calibrated, uniform, weak magnetic field transverse to its momentum, with no electric field. Assume an isolated relativistic mode with the local Dirac current, one canonically normalized photon and the ordinary perturbative lepton vacuum. Use the real dispersive vertex on this branch. The local current fixes the charge matrix. The step to a physical photon with that residue is conditional. The [neutral Hessian](../../src/bhsm/interface/ae31_c2_neutral_connection_hessian.py) leaves it open.

For the positive frequency convention in the [moving calculation](../operation_muon_inclusive_motion_20261214/README.md), write \(F_1(0)=1\) after taking the charge out, \(a=F_2(0)\) and \(g=2(1+a)\). The corresponding transverse spin generator per unit time relative to the orbit is \(eBa\sigma_\perp/(2m_\mu)\) in natural units, with \(e>0\). The minimal spin term and moving-frame term sum to the orbital term. The transverse Pauli matrix element is independent of speed. Hence

\[
 a=\frac{\partial_B(f_s-f_c)}{\gamma\,\partial_B f_c},
 \qquad \partial_B f_c=\frac{e}{2\pi\gamma m_\mu}.
\]

Nine nonzero speeds reproduce the local extraction to \(3.91\times10^{-16}\) using the saved kinetic and frame terms. For a surviving coherent branch on a finite observation interval, the spin coherence acquires the relative phase \(2\pi(f_s-f_c)T\) up to the choice of orientation. A common time-dependent survival factor cancels in the normalized phase. No lifetime is assigned or converted to a spin splitting. This result does not eliminate spin-dependent attenuation, mode conversion or the mixed spin–momentum correlation seen in the unprojected trial. Their effect requires the actual current and propagator on the same formed state.

## BHSM inputs and the scale-free result

Read the [intrinsic Yukawa operator](../../src/bhsm/interface/ae31_c2_intrinsic_m4_lepton_action.py), the semigroup width, the [mode assignments](../../src/bhsm/interface/ae3_family_harmonic_energy_pullback.py) and the [local charge](../../src/bhsm/interface/ae31_c2_local_em_ward_identity.py). In heavy, middle, light order, \((k,j)=(0,0),(5,2),(9,3)\). The conditional local masses have one common multiplier times

\[
 y_{k,j}=\frac{16\sqrt{2\pi}}{3969}
 \exp\left[-\frac{k(k+2)+(s^2-1)(k-2j)^2}{4\pi}\right].
\]

Keep the existing shape \(s=1.157054135733433\) frozen. Its historical low-energy charge anchor and the slot selection are inherited assumptions. No absolute Higgs scale, measured lepton masses, electron or muon anomaly, trial spin correlation or magnetic subtotal enters the projection. The comparison at the end is isolated. Define \(t=\ln(m_\mu/m_e)\), \(u=\ln(m_\mu/m_\tau)\). Then

\[
 t=(56+8s^2)/(4\pi),\quad u=-(34+s^2)/(4\pi),\quad
 t+8u=-54/\pi.
\]

The two ratios are \(202.0729113420\) and \(0.060074470933\). Direct evaluation avoids extrapolating a Taylor expansion from the historical pole ratios.

Use the standard on-shell lepton loop kernels in [Aoyama et al., section 6](https://arxiv.org/html/2006.04822v2#S6), with \(x=\alpha(0)/\pi\). The Thomson-subtracted single bubble and its Pauli projection are

\[
 P(k)=2\int_0^1 dv\,v(1-v)\ln[1+kv(1-v)],\qquad
 I(l)=\int_0^1 dz\,(1-z)P(e^{2l}z^2/(1-z)).
\]

The equal-flavour contribution is already in \(U_2=197/144+\pi^2/12+3\zeta(3)/4-\pi^2\ln(2)/2\). Thus \(C_{2\mu}=U_2+I(t)+I(u)\) and \(C_{2e}=U_2+I(-t)+I(u-t)\). A charge-eliminated test of the **local lepton sector** follows directly by series division,

\[
 \frac{a_\mu-a_e}{4a_e^2}=C_{2\mu}-C_{2e}+O(x)=1.08693999884836+O(x).
\]

The electron anomaly here is a series in the same sector. No measured anomaly was used to set the coupling.

## Conditional numerical values

For this table alone and the charge-dependent diagnostics, take the [separate rubidium recoil charge calibration](../operation_muon_weak_field_20261214/SOURCE_LEDGER.json), \(1/\alpha=137.035999206(11)\), holding the shape fixed.

| Local lepton expansion | \(a_\mu\) | \(g_\mu\) |
|---|---:|---:|
| \(x/2+C_{2\mu}x^2\) | 0.001165502004 | 2.002331004008 |
| Through approximate \(x^3\), common-scale mass hypothesis | 0.001165769146 | 2.002331538292 |

At order three, the direct on-shell graphs at the tree ratios give \(C_3=23.8783089206\) before mass conversion. Keep the universal term, the electron expansion through \((m_e/m_\mu)^2\), the tau expansion through \((m_\mu/m_\tau)^4\) from Eqs. 6.15–6.16, and the full mixed contribution \(2\int(1-z)P_e P_\tau\,dz\). The last retained electron and tau terms contribute \(-5.73\times10^{-11}\) and \(-4.78\times10^{-13}\) to the anomaly. They provide no upper bound on the subsequent terms.

To test a concrete matching convention, interpret all tree masses as mass-independent running parameters at one scale. On shell, the [one-loop self-energy](https://www.southampton.ac.uk/~doug/qft/aqft3.pdf#page=2) after modified minimal subtraction gives

\[
 \frac{M}{m}-1=\frac{x}{4}\int_0^1 [2(1+y)\ln(\mu_R^2/(y^2m^2))-2y]dy
 =x[1+\tfrac34\ln(\mu_R^2/m^2)]+O(x^2).
\]

Common constants and scale cancel in the two ratios. Consequently \((\delta t,\delta u)=-3x(t,u)/2\). Expanding the two-loop answer adds \(-3[tI'(t)+uI'(u)]/2=-2.5627804923\) to \(C_3\), or \(-3.21187\times10^{-8}\) to \(a_\mu\), once. Renormalizing masses a second time in the direct graphs would spoil the order count. The model has yet to supply its physical finite matching. The order-two coefficient is insensitive to such order-\(x\) mass conversions.

At fixed shape the charge uncertainty alone propagates to \(9.39\times10^{-14}\) in the latter \(a_\mu\) and twice that in \(g_\mu\). No total theory error has been established. Keep this calculation separate from the prior calibrated electromagnetic subtotal, including vacuum polarization. No additional scalar graph or contact has been counted.

## Which BHSM mass terms can change the answer?

The [pole-dressing invariant](../../theory/ae31_charged_lepton_pole_dressing_invariant.md) is \(R=-t-8u-54/\pi\). The tree value vanishes and the common-scale electromagnetic contribution is \(-81x/\pi=-0.0598894883\). The [frozen reference](../../theory/bhsm_prediction_ledger.json) gives \(+0.0588035757\). A common multiplicative mass change cannot resolve this sign difference.

The [charged-lepton mixing block](../../src/bhsm/interface/ae31_c2_lepton_composite_mixing_structure.py) also contains an independent auxiliary scalar vertex with family matrix \(I\), alongside the intrinsic \(Y_\ell\). Consider just the real aligned mass span \(A Y_\ell+B I\), with positive eigenvalues \(h>m>l\) in tau, muon, electron order. This tests both vertices without setting a condensate or including their loops. It does not cover phases, family-dependent finite self-energies or level crossings.

The ratio \(D=(m-l)/(h-m)\) cancels both \(A\) and \(B\). The left row \((-D,1+D,-1)\) kills both mass directions. The frozen slots give \(D=0.0635977830364\). The comparison uses only the middle and light charged-lepton reference rows after the prediction, giving \(D_{\rm ref}=0.0629172297397\). This is a relative excess of 1.08166% before the electromagnetic shift.

For \(F(v)=v\ln(v/v_0)\), write \(F[a,b]=(F(a)-F(b))/(a-b)\). The mass correction above gives

\[
 \delta D=\frac32 xD\big(F[h,m]-F[m,l]\big)>0 .
\]

The arbitrary scale \(v_0\) cancels. Strict convexity, \(F''(v)=1/v\), proves the sign throughout the positive ordered chamber. At the original tree point the increment is \(0.00065712427045\), increasing the relative excess to 2.12609%. This excludes a repair by this entire affine span plus the first-order common-scale correction **within perturbative validity**. It is a consistency test of these terms at the frozen shape. No wider failure of BHSM follows.

Even a correction that gets the spectrum's spacing right must be checked in the spin observable. For additional small log-ratio changes the leading mass contribution is

\[
 \delta a_\mu^{[2]} =
 1.736928785\,10^{-6}\,\delta t+
 8.552097769\,10^{-10}\,\delta u .
\]

The direction \((8,-1)\) preserves \(R\) and changes this projection by \(1.38946\times10^{-5}\) per unit displacement. Likewise the auxiliary identity direction preserves \(D\) and changes \(a_\mu^{[2]}\) by \(-3.49249\times10^{-4}\) per unit additive mass divided by the original muon mass. This derivative is local, requiring shifts small compared with the lightest mass. Neither invariant alone determines the spin response.

**Next physical calculation.** Evaluate the same-state finite lepton two-point operator at the three charged poles. For small diagonal shifts \(\epsilon_i=\delta m_i/m_i\), first contract with the row above on the *mass* shifts to test the required non-affine correction. For the moment the needed mass contribution is the displayed weighted sum on \((\epsilon_\mu-\epsilon_e,\epsilon_\mu-\epsilon_\tau)\) after subtracting the common-scale part if used. A mixing operator requires pole diagonalization first. The finite mixed scalar susceptibilities, normalized transverse photon and muon residues, additional transverse vertex and relative contacts remain separate. The two-point test alone cannot fix those. No reconstruction of the production event is required here.

## Reproduction and precision

From the repository root, using isolated standard-library Python 3.14.3, run

~~~text
python -I -S artifacts/operation_muon_family_pauli_20261215/verify_family.py REPLAY.json
~~~

Compare the file SHA-256 with [the receipt](REPLAY_RECEIPT.json). The two materializations are byte-identical. The verifier reads nine hash-pinned branch files, normalizing CRLF to LF. No archived program is executed. The initial independent analytic check caught a transcribed logarithm sign in the dilogarithm expression. After restoring the minus in Eq. 6.10, the four unequal-mass evaluations agree within \(1.22\times10^{-21}\). The equal-mass check uses \(119/36-\pi^2/3\). The analytic log derivatives are checked against independent symmetric differences.

The quadrature uses 65 decimal digits and paired dyadic panels down to \(\delta=2^{-36}\) at both ends. Write \(r^2\) for the largest squared ratio. On the lower omitted interval \(P(k)\le k/15\) and \(\partial_{\ln r}P\le2k/15\). At the upper end \(v=1-z\), use \(P\le[b+\ln(\delta/v)]/3\) with \(b=\ln(1+r^2/(4\delta))\). The verifier integrates both majorants including the mixed product.

For each central panel let \(c\) be the distance from its center to the nearer endpoint of the unit interval. Its halfwidth is at most \(c/5\). On a disk of radius \(c/2\), the argument of \(z^2/(1-z)\) is bounded by \(3\arcsin(1/2)\). The bubble logarithm stays analytic and its integrated magnitude is bounded by \(P_*=[\ln(1+9r^2/(8\delta))+\pi/2]/3\). The log-ratio derivative has magnitude at most \(2/3\) there. With \(M=\max(2,3P_*^2)\), Taylor remainder and positivity of Gauss weights give total central error at most \(2M(2/5)^{2n}/(1-2/5)\). Orders 20 and 28 with respective collar powers 28 and 36 differ by at most \(5.62\times10^{-16}\) per integral. The analytic fine quadrature error bound including both endpoints is \(1.09\times10^{-19}\) per integral in exact arithmetic. This excludes rounding, perturbative truncation, state and calibration errors.

The protected temporal checkpoint \(t_{\rm stage}=2^{-9}\) and physical \(2\times10^{-10}\) criterion are unchanged. The local calculation does not test physical admission.
