# Why the moving surface can settle while the occupation changes

[Main study](BHSM_PARENT_ENERGY.md) · [Field equations](parent_energy_motion.md) · [Linear test](../src/bhsm/systems/parent_energy_stability.py) · [Checks](../tests/test_systems_parent_energy.py)

**Removing the instantaneous positive-state restriction changes stability.** The [earlier radial test](lepton_dilation.md) keeps the field and the occupied column at their stationary values as the size changes. That branch has positive stiffness and the assumed supply damps its radial motion. The same supply can remove energy while a perturbation of the signed matter state grows.

## Use the tangent of the moving equations

Evaluate the lowest screened solution at rest. Write $R$ for its equilibrium radius, $x=mR$, $k=3/2-dz$, $E=\sqrt{x^2+k^2}$, $s=x/E$, $z=k/E$, $C=R$, $A=4\pi\sigma R^3$ and $D=6A+16\pi P_0R^4$. Then $D>C$ since $2A+4\pi P_0R^4=C+L$ and $L>0$. Use time in units of $R$. Let $u=\delta R/R$, $y=\delta C/C$, and $b$ be the change in the connection. A unit matter vector near $(s,0,z)$ has tangent $w(z,0,-s)+q(0,1,0)$. The seven linear variables obey
$$
 \begin{aligned}
 A u''&=-D u+C y-2xz w,& y'&=\lambda(u-y),\\
 w'&=-2E q,& q'&=2E w-2xz u+2s b,\\
 b''&=-4(b-ds w).
 \end{aligned}
$$
The explicit connection terms in the first line cancel between matter and Maxwell pressure at $a=-dz$. The field still acts through $w$. Independent perturbations of each initial variable in the nonlinear equations reproduce this matrix.

## Count growing directions without relying on a very small eigenvalue

The second variation of the stored energy multiplied by the equilibrium radius, on the unit-vector constraint, is
$$
 \begin{aligned}
 \mathcal Q={}&A(u')^2+(D-C)u^2+C(y-u)^2
 +\frac{2b^2+(b')^2/2}{d}\\
 &-2E(w^2+q^2)+4xzuw-4sbw .
 \end{aligned}
$$
Inserting the rates gives $\mathcal Q'=-2C\lambda(y-u)^2$. The five-dimensional restriction $w=q=0$ is positive and the complementary two-dimensional restriction is negative. Hence the form has exactly five positive and two negative directions.

For $x,d,\lambda>0$ no nonzero motion can stay in $y=u$. This condition first fixes $y,u$ at constants, then $w$ is constant, $q=0$ and $b=dsw$. The remaining equations require $(E+ds^2)w=xzu$ and $(D-C)u+2xzw=0$, so all vanish. A constant or periodic eigenmotion on the imaginary axis would have to stay in this zero-loss set. Thus there is no imaginary-axis eigenvalue. On the forward decaying subspace $\mathcal Q$ must be strictly positive by integration to the future. On the backward decaying subspace it must be strictly negative by integration to the past. The dimensions must add to seven, proving **two growing and five decaying directions**.

For the complex eigenvector $v$ of the linear generator with eigenvalue $p$, use the Hermitian extension of the form to recover $\operatorname{Re}p=-C\lambda|y-u|^2/\mathcal Q(v)$. This avoids interpreting numerical noise as growth. The unit-rate values below use the stored equilibrium controls.

| Family | Largest real part with instantaneous adjustment | Growing real part, independent matter and field | Imaginary magnitude of growing pair |
|---|---:|---:|---:|
| Electron | −0.019397 | +2.514 × 10⁻⁹ | 2.99683 |
| Muon | −0.019397 | +0.00010388 | 2.99630 |
| Tau | −0.019557 | +0.14971 | 2.99157 |

These numbers use each equilibrium crossing time. They are not particle widths. The projection permits a classical signed occupation to rotate toward the negative level. The allowed variations of a physical occupation and its compensating reference have yet to be derived. In particular, neither deleting this direction by hand nor naming its growth a decay can establish electron stability or a muon lifetime. The first angular perturbation of the moving meridian and the separate weak sector are outside this radial test.
