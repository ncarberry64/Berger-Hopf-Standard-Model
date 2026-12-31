# How much would the internal Berger shape have to move?

[Shape response](BHSM_SHAPE_RESPONSE.md) · [Calculation](../src/bhsm/systems/shape_history.py) · [Checks](../tests/test_systems_shape_history.py) · [Results](../artifacts/systems/shape_response.json)

**A common, time-varying shape can evade the static ratio test only under specific averaging and scale assumptions.** The archived ratios place lower bounds on that motion. Neither the required motion nor the averaging prescription follows from these bounds.

## One input per family

Let $a=A/C$ be the internal transverse-to-axial length ratio, $a_0=1.157054135733433$ its historical value and $h=\log(a/a_0)$. Retain the [internal labels](../theory/ae3_c2_hopf_semigroup_transport.md), in tau, muon, electron order. The squared Hopf weights are $0,1,9$. All three particles have the same electric charge. For this comparison the tau cost remains zero and there is no additional dressing.

Use the [Operation Muon record](../artifacts/systems/operation_muon_family_pauli_20261215.json) only after forming the tree ratios. Divide the two archived comparison ratios to tau by their own tree ratios, obtaining the required multiplicative factors
$$
 m=0.989830344657\ldots,\qquad e=0.967352906304\ldots .
$$
The [earlier exposure bounds](encapsulation_exposure.md) use a different pair of exponents. Here we test specifically the change in Berger costs. All averages below have common positive weights of total one, with zero weights allowed. Coherent phases, noncommuting operators, state-dependent weights and kinetic effects require separate calculations.

## Fixed dimensionless width

Keep the coefficient $1/(4\pi)$ on the dimensionless scalar costs. The instantaneous muon and electron factors are $x$ and $x^9$, where
$$
 x(h)=\exp\left[-\frac{a_0^2}{4\pi}(\exp(2h)-1)\right].
$$
A common **logarithmic** average retains the power law. Matching the muon factor gives $m^9=0.912109276$, missing the electron factor by 5.711% relative to its target. This extends the [static invariant](../theory/ae31_charged_lepton_pole_dressing_invariant.md) to arbitrary common averages of logarithms.

For an **arithmetic** average of the instantaneous factors the requirements become $\mathbb E[x]=m$, $\mathbb E[x^9]=e$. Convexity of the exponential gives $\mathbb E[a^2]\ge a_0^2-4\pi\log m=1.46722419\ldots$, strictly above $a_0^2$. A history confined to $h\le0$ has $x\ge1$ and already fails the muon test.

For $|h|\le H$ write $l=x(H)$ and $u=x(-H)$. For $0\le h\le H$ take $u=1$ instead. The first moment must lie between $l$ and $u$. Strict convexity of the ninth power on this positive interval gives
$$
 m^9\le e\le\frac{(u-m)l^9+(m-l)u^9}{u-l}.
$$
The upper bound is the chord connecting the two endpoints. Expanding the interval strictly raises that chord at an interior mean. Thus the smallest feasible $H$ is determined by equality. Concentrating weight $(u-m)/(u-l)$ at $h=H$ and the rest at the other endpoint attains the bound.

| Allowed changes | Minimum peak absolute log change | Weight at positive endpoint for equality |
|---|---:|---:|
| Either sign | 0.18618252 | 0.54396420 |
| Nonnegative only | 0.73288028 | 0.03404356 |

These endpoint mixtures demonstrate sharpness. They supply no probability law or pulse timing.

## Separate test with fixed volume and a dimensional width

The spatial [axial deformation](BHSM_BERGER_HOPF.md#where-the-spatial-berger-deformation-sits) changes a length ratio at constant volume when considered alone. To test the corresponding internal kinematics, now keep $A^2C=A_0^2 C_0$ and hold a **dimensional** spectral width $A_0^2/(4\pi)$ fixed on the dimensional eigenvalue. This changes the normalization as $A$ varies. If the width instead tracks $A^2/(4\pi)$, the preceding dimensionless test applies. No equality of internal and spatial lengths is assumed.

Then $A/A_0=\exp(h/3)$, $C/C_0=\exp(-2h/3)$. Put $t=(A_0/A)^2=\exp(-2h/3)$, so $(C_0/C)^2=t^{-2}$. Take the same logarithmic average for both factors and put $z=\mathbb E[t]$, $w=\mathbb E[t^{-2}]$. The two target equations follow from the horizontal costs $34,90$ and squared weights $1,9$,
$$
 -4\pi\log m=34(z-1)+a_0^2(w-1),\qquad
 -4\pi\log e=90(z-1)+9a_0^2(w-1).
$$
Solving gives $z=1.00342105336$, $w=1.00906359086$. A single fixed-volume shape would require $z^2w=1$. The target gives $1.01597952$, corresponding to a static relative volume $1/(z\sqrt w)=0.99210474$ if volume were allowed to change. A history with just one sign of $h$ also fails because one inverse squared length must then stay at or below one.

A varying, volume-preserving shape can have both means above one. For $|h|\le H$ put $u=\exp(2H/3)$, $s=u+1/u$. The convex function $t^{-2}$ on $[1/u,u]$ lies below its chord $s^2-1-st$. Consequently $w\le s^2-1-sz$. The threshold is
$$
 s_*=\frac{z+\sqrt{z^2+4(1+w)}}2,\quad
 u_*=\frac{s_*+\sqrt{s_*^2-4}}2,\quad H_*=\tfrac32\log u_*=0.10916296\ldots .
$$
At equality the weight $(z-1/u_*)/(u_*-1/u_*)=0.50529768\ldots$ at $h=-H_*$ and the rest at $+H_*$ recover both means. This bound concerns logarithmic averages in the alternative normalization. It makes no statement about averaging instantaneous mass factors at fixed volume.

## Audit scope

The recorded `results.history` contains outward-rounded decimal intervals for the given archived inputs. They cover arithmetic only. The chord check uses rational bisection with bounded exponentials. The volume test uses interval square roots and the logarithm series with a geometric tail. Independent tests reconstruct both ratios directly from the endpoint lengths. All comparisons refer to the retained tree ratios. They do not select an internal history, identify it with a spatial deformation, or calculate a physical pole.
