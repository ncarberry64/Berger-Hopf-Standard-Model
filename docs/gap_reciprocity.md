# How many gap motions are visible to charge and magnetism?

[Gap flow](BHSM_GAP_FLOW.md) · [Earlier spacing test](BHSM_MATERIALS.md#a-common-calculation-in-both-directions) · [Calculation](../src/bhsm/systems/gap_reciprocity.py) · [Independent differentiation](../tests/test_systems_gap_reciprocity.py)

**Compare the same stack twice, once with its gaps held and once with them free to adjust.** One reversible mechanical coordinate makes an exact prediction for the change in capacitance, the change in magnetic susceptibility and the change in charge per unit field. Two independently responding coordinates can violate that one-coordinate equality. This is a test of the number of motions visible to the probes. It does not identify what microscopic field drives them.

## Measure what crosses a moving cut

Let $x$ consist of the changes in top and bottom separation from a reference configuration, with other mechanical coordinates included if free. Use a smooth equilibrium potential $F(x,V,B)$ per cell at fixed temperature, on a single prepared branch. Keep the carrier ensemble and all supports fixed except for the declared constraints. The controls are an electrostatic bias parameter $V$ entering as $-VQ$ and one applied field component $B$ in tesla. Define

$$
 Q=-F_V,\qquad m=-F_B,\qquad f=-\nabla_x F .
$$

Here $Q$ is the charge conjugate to the particular electrical control, $m$ the signed magnetic moment and $f$ the internal generalized force. A positive component of $f$ tends to open the corresponding gap. The external holding force has the opposite sign. For a uniform normal change $h$ use pressure $P=f_h/A$ with fixed reference area $A$. If the support contributes force, measure or model its contribution in the same potential.

For a closed stack take $V$ as a source coupled to the charge of the top region at fixed total charge. Charge can redistribute internally. A laboratory gate can instead couple to an electrode charge or a weighted polarization. One must calibrate that distinction before identifying $Q$ with top-layer charge. With no other charge route, continuity for a [moving enclosure](enclosure_balance.md#local-transfer-through-a-moving-enclosure) gives

$$
 I_{\rm in}=\dot Q=-\int_{\partial{\cal R}}
       (\mathbf j-\rho\mathbf v_{\partial{\cal R}})\cdot\mathbf n\,dS
   =(\partial_V f)^T\dot x - F_{VV}\dot V + (\partial_V m)\dot B .
$$

The normal points outward. The current through the interface alone requires subtracting any incoming lead or edge currents from $\dot Q$. The final expression follows by equality of mixed derivatives. On the same branch,

$$
 \partial_B f=\nabla_x m,\qquad
 \partial_V f=\nabla_x Q,\qquad
 \partial_B Q=\partial_V m,\qquad
 \partial_B\partial_V f=\nabla_x\partial_B Q=\nabla_x\partial_V m .
$$

Thus if only $h$ moves at fixed $V,B$, the measured charging coefficient $I_{\rm in}/\dot h$ equals $A\,\partial_V P$. Its field derivative equals $A\,\partial_B\partial_V P=\partial_h\partial_V m$. These signs assume internal opening pressure. The identities apply to a reversible quasistatic path. A stationary state has zero **net** transfer across a closed cut, and any cycle returning its charge has zero integrated net transfer. Opposing local currents can still circulate and produce a magnetic moment. Sustained conduction between terminals needs the contacts and a driven transport calculation.

Reversing a spin or orbital preparation along with the applied field gives $F_{-s}(x,V,-B)=F_s(x,V,B)$ if the branches are related by time reversal. The charge and force then agree while the moment changes sign. On a unique smooth time-reversal-invariant branch at zero field, $\partial_V m$ and $\nabla_xm$ vanish. A single trained branch need not obey that zero. Do not combine derivatives from different branches or across a domain switch.

## Release one or both gaps

Write $y=(V,B)^T$, $K=F_{xx}$ and $W=-F_{xy}=(\nabla_x Q,\nabla_x m)$. At the same equilibrium, choose a fixed basis $S$ of permitted displacements so $x=x_0+Sz$ locally. For a fixed outer separation the middle sheet moves along $S=(1,-1)^T$. For two independently adjustable separations $S$ is the identity. On the allowed motions require $S^Tf=0$ and $H=S^T K S>0$. Differentiation of stationarity gives

$$
 \frac{d x_*}{d y}=S H^{-1}S^T W,\qquad
 D=\chi_{\rm relaxed}-\chi_{\rm clamped}
   =W^T S H^{-1}S^T W,\qquad
 \chi=\frac{\partial(Q,m)}{\partial(V,B)}.
$$

The clamped derivative is at fixed $x$. Both experiments use the same reference state, including any prestress. A finite-rate probe that also freezes the electronic populations would change the comparison.

Since $D$ is the Gram matrix of the columns of $H^{-1/2}S^T W$,

$$
 D_{VV}\ge0,\quad D_{BB}\ge0,\qquad
 (\Delta\partial_B Q)^2\le(\Delta\partial_V Q)(\Delta\partial_B m).
$$

Only the **increments** obey this positivity test. A negative clamped magnetic slope is allowed. One motion forces equality, and a strict inequality requires two independent projected gradients. Equality also occurs with several mechanical modes when the two gradients are proportional or one vanishes. That degeneracy is automatic for the zero magnetic gradient of an unpolarized, time-reversal-invariant state at $B=0$. Probe a reversible field or one resolved branch to gain sensitivity. For exactly two free gaps $\det D=(\det W)^2/\det K$. Independently measured force slopes and stiffness then determine all three increments. Disagreement beyond correlated uncertainty would challenge these equilibrium assumptions, including the choice of charges and unresolved modes.

## Exact checks with known inputs

Use dimensionless displacements $X,Y$ and a dimensionless test potential

$$
 F_s=\frac{3X^2+2XY+2Y^2}{2}-(2X+Y)V-s(1+X-Y)B
      -\frac{5V^2+sVB-3B^2}{2}-s(X-Y)VB,\qquad s=\pm1 .
$$

The integer coefficients serve only to test derivatives and branch signs. In particular, $s$ labels a preparation supplied to this example. It does not derive spin. At the origin on $s=+1$,

$$
 K=\begin{pmatrix}3&1\\1&2\end{pmatrix},\quad
 W=\begin{pmatrix}2&1\\1&-1\end{pmatrix},\quad
 \chi_{\rm clamped}=\begin{pmatrix}5&1/2\\1/2&-3\end{pmatrix}.
$$

| Released motion | Increment $D$ | $\det D$ |
|---|---|---:|
| Middle sheet only | $\begin{pmatrix}1&2\\2&4\end{pmatrix}/3$ | 0 |
| Both gaps | $\begin{pmatrix}7&2\\2&7\end{pmatrix}/5$ | $9/5$ |
| Both gaps, replacing $W_B$ by $2W_V$ | $\begin{pmatrix}7&14\\14&28\end{pmatrix}/5$ | 0 |

The last row is a separate derivative control. The first two follow independently by minimizing the displayed potential and differentiating the resulting energy twice. For a prescribed motion take $(X,Y)=(1,-1)/4$, $(\dot X,\dot Y)=(1,-1)$ at held $(V,B)=(1/2,1/3)$. The two branches give $(\dot Q,\dot m)=(5/3,3)$ and $(1/3,-3)$ at that same field. In both cases $\partial_B\partial_V f=s(1,-1)^T$. These are exact algebraic checks with no measured carbon coefficients. They address the feedback a proposed BHSM mechanism would have to reproduce. They leave the microscopic current distribution and the physical state open.
