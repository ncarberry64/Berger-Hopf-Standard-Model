# Can one stable environment return the three lepton masses?

[Knot response](BHSM_KNOT_RESPONSE.md) · [Earlier family comparison](knot_families.md) · [Retained slots](../artifacts/systems/electron.json) · [Operation Muon](../artifacts/systems/operation_muon_family_pauli_20261215.json) · [Calculation](../src/bhsm/systems/family_concavity.py) · [Tests](../tests/test_systems_family_concavity.py)

**If the only family dependence before relaxation is linear in the internal Yukawa weight, a common minimum gives too much energy to the muon.** Holding the electron and tau comparison masses fixed, its excess is at least 1.01207% of the archived muon mass. This result permits a free common intercept, arbitrary common slope, and mutual adjustment of all environmental variables.

## What is being tested

Write $y=Y/Y_\tau$ for the internal weight and normalize the target energy by the same positive tau mass for all families. The archived Operation Muon coordinates lie in the saved tree intervals. Its pole ratios enter only for comparison.

| Family | Tree coordinate $y$ | Comparison energy in tau units |
|---|---:|---:|
| Electron | $a=0.000297291064565$ | $e=0.000287585375325$ |
| Muon | $b=0.06007447093261$ | $m=0.05946353426832$ |
| Tau | $1$ | $1$ |

Test a single real energy of the form

$$
 F(y)=A+B y+\inf_{x\in\mathcal D}\big[U(x)+y V(x)\big].
$$

Here $x$ includes every allowed responding field and knot variable. The admissible set $\mathcal D$ and functions $U,V$ are common to all three families. This tests the sign appropriate to an energy **minimized** over the environment. Either sign of $V$ is allowed. A subtraction of the minimized energy from a separate observable would reverse its contribution and requires its own physical justification.

For each fixed $x$ the energy at an intermediate $y$ is the weighted average at the endpoints. Each endpoint energy is at least its own minimum. Taking the infimum therefore gives a concave $F$ even if the global minimizer switches. The same sign holds along a single smooth stable stationary branch on the entire interval. In fixed admissible coordinates, the positive Hessian $K$ on the responding directions gives

$$
 K x'=-V_x,\qquad F''=-V_x^{\mathsf T}K^{-1}V_x\le 0.
$$

Thus increasing the environmental response can only lower this curvature. This extends the [earlier affine comparison](systems_mass.md) to relaxed real energies. Complex mass amplitudes and their singular values require the separate test used there.

## A joint test, independent of common offsets

For any three ordered coordinates $\ell<v<h$, let $w=(v-\ell)/(h-\ell)$ and $s_-,s_+$ be the two successive secant slopes. Define

$$
 J=(1-w)F(\ell)+wF(h)-F(v),\qquad
 C=\frac{2(s_+-s_-)}{h-\ell}=\frac{2J}{(v-\ell)(h-v)}.
$$

Concavity requires $J\le0$. A common affine term drops out and positive changes of units preserve the sign. For a twice continuously differentiable match the divided difference theorem gives $F''(\xi)=C$ somewhere inside the interval.

On $(a,b,1)$ the two observed slopes increase from $0.9899421322$ to $1.0006499841$. The endpoint chord gives $F(b)\ge0.06006534559$, exceeding $m$ by $0.0006018113263$. Any smooth match needs **positive** curvature at least $0.02142207251$ somewhere in these normalized coordinates. This is a statement about the three values together. It uses no assumption about a zero-weight state.

## An additional bound if the energy stays nonnegative down to zero

If the same branch continues to $F(0)\ge0$, concavity and $F(1)=1$ imply $F(y)\ge y$, already violated at both lighter coordinates. The closer triple $(0,a,b)$ yields $F(a)\ge(a/b)m=0.0002942677169$. The excess is at least 2.32360% of $e$. A smooth match now needs $F''\ge0.7520407755$ somewhere **below the muon coordinate**. Using a positive value at zero strengthens the bound.

Even considered separately, the electron and muon require $F(0)\le(be-am)/(b-a)=-0.0000067155750$ for a concave continuation. The muon and tau require $F(0)\le(m-b)/(1-b)=-0.0006499841$. A negative intercept still leaves the original three-family contradiction intact. Existence of the continuation is an extra hypothesis.

## Including the saved photon correction once

Operation Muon records common-scale first-order shifts of $t=\log(Y_\mu/Y_e)$ and $u=\log(Y_\mu/Y_\tau)$ given by $(\delta t,\delta u)=-c(t,u)$ with $c=3\alpha/(2\pi)=0.003484229196$. Converting to ordinary ratio shifts at the frozen tree inputs gives

$$
 p_e=a(\delta u-\delta t),\qquad p_\mu=b\,\delta u,\qquad p_\tau=0.
$$

These are samples of $p(y)=-c\,y\log y$ with continuous limit $p(0)=0$. For an explicit additive term $\rho p$, test the energy still required of the environment by subtracting that term once from the comparison values. A common positive relative scaling $\rho$ is left free. With $w=(b-a)/(1-a)$, the deficits increase by

$$
 \Delta J_\mu=\rho[p_\mu-(1-w)p_e]=0.0005807156497\,\rho,
 \qquad
 \Delta J_e=\rho[p_e-(a/b)p_\mu]=0.000005498837839\,\rho .
$$

Both coefficients are positive because $p$ is strictly concave. Unit amplitude is a control at the saved normalization. The table gives the required curvature of the remaining energy and the minimum excess in the **total** middle mass with endpoints held fixed.

| Coordinates | Explicit photon amplitude | $J$ in tau units | Minimum relative excess | Required $C$ |
|---|---:|---:|---:|---:|
| $a,b,1$ | 0 | 0.0006018113 | 1.01207% | 0.0214221 |
| $a,b,1$ | 1 | 0.0011825270 | 1.98866% | 0.0420932 |
| $0,a,b$ with nonnegative continuation | 0 | 0.00000668234 | 2.32360% | 0.752041 |
| $0,a,b$ with nonnegative continuation | 1 | 0.00001218118 | 4.23567% | 1.370888 |

Alternatively, applying the same first-order formula **after** relaxation gives $H(r)=r-c\,r\log r$ on normalized positive ratios. On $0<r\le1$, $H'>0$ and $H''=-c/r<0$, so composition with a concave energy in this range preserves concavity. These orderings are alternatives. The formal zero-weight limit supplies a conditional inequality only. A first-order expansion need not approximate physical matching arbitrarily close to zero.

## What the next calculation must distinguish

For a more general stationary energy $\mathcal E(x,y)$ on a common domain, the smooth result becomes $F''=\mathcal E_{yy}-\mathcal E_{yx}K^{-1}\mathcal E_{xy}$. The direct curvature must cover the indicated positive requirement **and** the relaxation contribution at the relevant point. A pole, an excitation relative to a family-dependent vacuum, or solutions selected in distinct constrained sectors need separate derivations. The comparison does not select any such mechanism. The checks use rational arithmetic on saved decimals and round only for display. They compute no physical pole or anomaly and fit no family law.
