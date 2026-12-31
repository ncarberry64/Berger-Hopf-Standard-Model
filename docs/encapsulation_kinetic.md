# Can the surrounding state change the measured mass through kinetic normalization?

[Encapsulation study](BHSM_ENCAPSULATION_RESPONSE.md) · [Earlier mass work](parent_mass_reference.md) · [Calculation](../src/bhsm/systems/encapsulation_kinetic.py) · [Independent checks](../tests/test_systems_encapsulation_kinetic.py)

**The answer depends on which starting masses we use.** A single response shared by all internal modes fails the test below. Allowing both charged vertices to contribute coherently leaves the original tree ratios possible. Applying the historical correction first makes the remaining discrepancy harder to explain within this class.

The [projection audit](bhsm_eta_projection_no_overfit.md) downgraded the historical $8/9$ rule to a numerical coincidence. We retain it only to check a proposed combination of saved results. No response matrix, exponent, branch, spectral threshold or coupling is chosen from the comparison masses.

## From the two vertices to a rest pole

Use the [intrinsic and auxiliary vertices](../theory/ae31_c2_lepton_composite_mixing_structure.md). In a fixed channel basis their family dependence is $v_i=(1,t_i)^T$, with $t_i=Y_i/Y_\tau$. Rescaling a column absorbs the common absolute Yukawa unit. At the [Operation Muon inputs](../artifacts/systems/operation_muon_family_pauli_20261215.json),

$$
v_\mu=(1-w)v_e+w v_\tau,\qquad w=(t_\mu-t_e)/(1-t_e)=0.05979495637.
$$

For a conditional test, allow arbitrary complex interference through a common positive spectral response on each chirality $X=L,R$. Assume ordered stable poles at rest in the same stationary state, a common clock and no additional chirality-changing mass term. Write $p_i=M_i/M_\tau$, $z_i=p_i^2$. In these units assume

$$
K_X(z)=A_X+\int_{\lambda>1}\frac{dP_X(\lambda)}{\lambda-z},
\qquad A_X\succeq0,\quad dP_X\succeq0,\qquad
D_{Xi}=\frac{v_i^\dagger K_X(z_i)v_i}{v_\tau^\dagger K_X(1)v_\tau}.
$$

All contractions must be positive and finite. This includes eliminating stable higher squared-frequency modes with common fixed couplings. The two vertices alone do not imply this spectral representation. A state whose internal propagators vary between families, such as the [finite-time exchange](systems_charged.md), may violate it.

For an inverse rest propagator with diagonals $E k_{Li},E k_{Ri}$ and off-diagonal mass $m_0 s_i$, the determinant yields $E^2 k_{Li}k_{Ri}=m_0^2 s_i^2$. Dividing by its tau equation gives

$$
d_i=s_i/p_i=\sqrt{D_{Li}D_{Ri}}.
$$

These are kinetic factors evaluated at the pole. Its residue also involves the energy derivative. Use $s_i=t_i$ or separately $s_i=t_i\exp[-\eta N_i]$ with the [archived exponent](BHSM_COMPLETION_GAP_CLOSURE_V2.json) and $N_{e,\mu,\tau}=(18,5,0)$. Only now test $p_e=0.0002875853753250115$ and $p_\mu=0.05946353426831603$ from the held-out comparison.

**If the vertex is identical for every family**, $d^2$ is a product of two positive, nondecreasing convex functions of $z$. It has the same properties. The successive secant slopes for the tree ratios are $-13.57,-0.02073$. For the historical correction they are $2.18085,0.00020455$. The first pair decreases in mass response, and the second pair violates convexity.

## Keep the same returning modes in both contributions

First suppose $D_{Li}=D_{Ri}$ for all three families. Define

$$
a=(1-w)\sqrt{d_e},\quad b=w,\quad c=z_\mu-z_e,\quad h=1-z_\mu .
$$

Factor the positive measure into squared amplitudes in a common Hilbert space. At a discrete level these are $P_\lambda^{1/2}v_i/\sqrt{\lambda-z_i}$ divided by the tau norm. For a continuous spectrum use the matrix density against its trace measure. The constant part is a separate block. Let $x_e,x_\tau$ be the unit vectors along the respective endpoint amplitudes. In each spectral block put $u=1/(\lambda-z_\mu)$, taking $u=0$ for the constant block. The normalized muon amplitude is

$$
a\sqrt{1+c u}\,x_e+b\sqrt{1-h u}\,x_\tau .
$$

Project onto a unit test vector $q$ and apply Cauchy to the two terms separately, transferring the square roots to $q$. Both terms contain the **same** mean $U=\langle q,u q\rangle$. Taking the supremum proves

$$
\sqrt{d_\mu}\le\max_{0\le U\le1/h}
[a\sqrt{1+cU}+b\sqrt{1-hU}]
=\begin{cases}
a+b & ac\le bh,\\
\sqrt{(c+h)(a^2/h+b^2/c)} & ac>bh .
\end{cases}
$$

Concavity gives the first maximum from the derivative at zero. For the second, use $h(1+cU)+c(1-hU)=c+h$ and Cauchy, with equality at the stationary point. A constant positive Gram form alone spans $[(a-b)^2,(a+b)^2]$ in $d_\mu$ by varying the angle between images of the two independent endpoint vectors. This is an existence test. The action has yet to select the matrix.

| Starting ratios | Required $d_e$ | Required $d_\mu$ | Upper bound on $d_\mu$ | Static Gram form possible |
|---|---:|---:|---:|---|
| Tree | 1.033748897 | 1.010274140 | 1.031715139 | Yes |
| Historical diagnostic | 0.996034672 | 0.999898083 | 0.996271557 | No |

Holding the electron ratio fixed and allowing the muon ratio to vary, the first maximum applies up to $p_*=\sqrt{(b+a z_e)/(a+b)}$. Hence $p_\mu\ge\min(p_*,s_\mu/(a+b)^2)$. In the historical case this gives **0.05967998734**, at least **0.3640% high**. Replacing $t$ by $s$ also in the vertices gives a 0.36425% floor. This alternative has no separate action justification.

## What would have to change?

**Different left and right responses.** Write $D_{Le}=d_e\exp(2r)$ and $D_{Re}=d_e\exp(-2r)$. Apply the preceding bound with $a\exp(\pm r)$ separately. When $ac<bh$, either $|r|\ge\log(bh/(ac))$ or both maxima are at zero and

$$
d_\mu\le a^2+b^2+2ab\cosh r.
$$

The historical comparison requires the larger of $D_{Le}/D_{Re}$ and its reciprocal to be at least **2.7572**. Each chirality has already been divided by its own tau value. A common disparity shared by all families drops out. The tree comparison requires no such contrast in this test.

**A lower spectral threshold.** For equal chiral responses consider a weaker test. Let the support be above $\Lambda>z_\mu$. Retain the additional directional inequality $v_\tau^\dagger K(z_\mu)v_\tau\le v_\tau^\dagger K(1)v_\tau$. It holds automatically above the tau gap. Then the electron contraction can grow by at most $(\Lambda-z_e)/(\Lambda-z_\mu)$ from $z_e$ to $z_\mu$. The triangle inequality requires growth at least

$$
G=\left(\frac{\max(0,\sqrt{d_\mu}-b)}a\right)^2 .
$$

When $G>1$, this entails $\Lambda\le z_\mu+c/(G-1)$. The historical case needs $G\ge1.00387228$ against a ceiling of 1.00354838 at the tau gap. Its threshold would have to be at most **0.916648** in squared tau units **if the directional inequality survives**. A pole below tau can invalidate that inequality. This bound supplies no evidence for an extra state.

The [test using the actual scalar channel shapes](encapsulation_channels.md) further restricts the tree case. The unrestricted question still requires the same occupied and empty parent, the pole domain and its physically selected kinetic and mass terms. A finite-time disturbance, an open decay channel or a change of the state with the excitation requires a separate calculation.
