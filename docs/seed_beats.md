# Which circulation patterns can carry the family corrections?

[Study](BHSM_SEED_INDUCTION.md) · [Forward model](seed_renewal.md) · [Exact checks](../src/bhsm/systems/seed_beats.py) · [Coefficients](../artifacts/systems/seed_induction.json)

## What the angular structure must do

Keep the [aligned pressure test](seed_pressure.md) at $x=\text{stretch}^2-1$. Let $\delta$ contain the four normalized intensity differences $U_1-D_1,U_2-D_2,N_1-E_1,N_2-E_2$, followed by $P_3(2y-1)$. The fifth imposes zero coupling from the common constant to $D_1$ for a radial load. A radial mean pressure $p_0$ must satisfy
$$
 \int_0^1\delta\,p_0\,dy=h(x)=(-36x,-40-48x,20-8x,84+8x,0)^T.
$$
This separate inverse problem holds the earlier visible drift fixed. It asks what **additional** motion can be hidden by the $\psi$ average. It tests the two saved target shapes with the same round parent harmonics. The second target is a sensitivity check. We have not solved a deformed parent.

## From free waves to a pressure basis

Use the optical reference and $R$ of the [forward problem](seed_renewal.md). For signed integer azimuthal weights $m,p$ with $p\ne0$, define $a=|m|$, $b=|p|$, $n=a+b+2j$, $q=m-p$ and $c=-n-2$. With a unit normalization factor chosen so $\int |f|^2=1$, take
$$
 f=H(y)e^{i(m\phi+p\psi)},\qquad H\propto y^{a/2}(1-y)^{b/2}P_j^{(b,a)}(2y-1).
$$
Then $\Delta f=-n(n+2)f$ and $Rf=iqf$. A transverse electromagnetic mode with the same sense of curl as the carrier is
$$
 U=R\times\nabla f-c f R-\frac{iq}{c}\nabla f .
$$
Indeed $\operatorname{curl}(R\times\nabla f)=R\Delta f-iq\nabla f$ since $R$ is Killing. Using $\operatorname{curl}R=-2R$ gives $\operatorname{curl} U=cU$. Write $t=1-q^2/c^2$. Dotting with $R$ and integrating the squared norm gives
$$
 R\cdot U=-ct f,\qquad N=\|U\|^2=2c(c+1)t .
$$
The transverse projection of $R\times U$ is $-iqU/c$ by taking its curl. For $Z=D+iB=A e^{2i\tau}R+C e^{-ic\tau}U$ with real $A$, keep only the interference with the carrier in $D\times B$. The differential shift then has Hopf component
$$
 w_{\rm cross}=A g\,\operatorname{Re}(C f e^{in\tau}),\qquad
 g=\frac{2q t}{3(c^2-4)},\qquad
 \langle\eta w_{\rm cross}^2\rangle_\psi=\beta H^2,\quad
 \beta=\eta A^2 g^2|C|^2/2 .
$$
A $q=0$ component contributes no such pressure. Every $H^2$ below has a representative with nonzero $q$ by choosing opposite azimuthal signs. The field cost of this mode is $N|C|^2/(2\lambda)$. This is the cross term of a free field calculation. Strong waves cannot be justified by extrapolating this term alone.

## Minimum degree for a radial mean

Averaging the squared interference over $\phi,\psi$ and a common time interval of $2\pi$ removes distinct Fourier components. Equal labels combine into one complex amplitude. For radial mean pressure, each allowed mode therefore contributes a nonnegative weight times the column $d_{njab}=\int\delta H^2\,dy$. The columns are rational since the normalized squared radial factors are polynomials.

Through $n=6$, the row
$$
 l=(-18138,58071,6598,51294,100000)
$$
has maximum $l d_{njab}=-122079/2210$ over every column. But $lh(0)=2117816$ and $lh(x)>0$ also at the archived shape. Hence no nonnegative mixture in this class works below seven.

At $n\le7$ use the five columns $(n,j,a,b)$
$$
 (5,2,0,1),\quad (6,2,1,1),\quad (7,0,0,7),\quad (7,1,4,1),\quad (7,3,0,1).
$$
For the archived target replace the second by $(6,1,3,1)$. The matrix $M$ of these columns gives strictly positive weights $M^{-1}h$. The dual vector $M^{-T}\mathbf 1$ has dot product at most one with every degree-through-seven column. This proves the exact minimum of the mean pressure in this averaged problem. For the two degree-seven terms with $|p|=1$ take opposite signs of $p$ so averaging over $\psi$ and time alone also suffices.

| Target | Minimum averaged cross pressure through degree seven | Constant-in-time example below |
|---|---:|---:|
| Round | 311.5090 | 6290.3874 |
| Archived | 315.0528 | 4338.0242 |

These are costs in the reduced moment problem. The bound and example use different restrictions. Neither claims a physically realizable power supply.

## From an average to every instant

Choose only $n=7$ with seven signed triples $(j,m,p)$
$$
 (1,-4,1),\ (1,3,2),\ (0,4,-3),\ (1,-1,4),\
 (0,2,-5),\ (0,-1,-6),\ (0,0,7).
$$
All $|p|$ are different. At each $\phi,\tau$, averaging over $\psi$ kills all interference between the different terms in $w_{\rm cross}^2$. The surviving radial pressure is constant in time. No phase adjustment is needed.

For a rigid rotation $K$, $\operatorname{curl}(K\times U)=-\mathcal L_K U$. Taking the complex inner product with $U$ shows that the integrated self momentum along $K$ is $\langle U,-i\mathcal L_K U\rangle/(2c)$. Thus append two rows $(m,p)N/(2cg^2)$ to the five columns, targeting zeros. No pair has $(|\Delta m|,|\Delta p|)=(1,1)$, so none of the other four rotations can connect them. The carrier cross terms have different curl from the carrier and cannot carry rigid momentum. The exact seven-by-seven solve has positive weights at both shapes. For example the round weights are approximately
$$
 (2076.782,\ 6.129,\ 2249.547,\ 1007.465,\ 551.724,\ 26.503,\ 372.237).
$$
They are determined by the desired answer. They establish what the interference pattern can encode and leave its excitation and persistence undecided.

## The current left behind

Now keep the self momentum of those same waves. Its axisymmetric part is enough to test visibility. Write $z=1-y$ here and use volume form $dy\wedge d\phi\wedge d\psi/2$. Suppress the angular phase in the contravariant components $U=(iL,M,B_s)$, where
$$
 L=2(py+mz)H-4(q/c)yz H',\quad
 M=-2z H'-cH+\frac{qmH}{cy},\quad
 B_s=-2y H'+cH+\frac{qpH}{cz}.
$$
The momentum covector components along the two angles are $J_\phi=LB_s/2$ and $J_\psi=-LM/2$. For unit amplitude their integrals are $(m,p)N/(2c)$, an independent normalization check.

Different signed weights cannot interfere in the torus mean. For each mode divide the current by $g^2$, then sum with weights $\beta$. The actual current has the additional common factor $2/(\eta A^2)$. Define $F_k=P_k^{(0,1)}(2y-1)$ and $G_k=F_k(1-y)$. The two individual angular shifts have squared norms $1/(k+1)$ and stiffness per normalized mode $2k(k+2)$. The [same differential constraint](directional_flow_equations.md) therefore yields the scaled signed drift
$$
 w_0=\sum_{k\ge1}\frac{k+1}{3k(k+2)}
 \left[y F_k\int J_\phi F_k\,dy-z G_k\int J_\psi G_k\,dy\right].
$$
Here $J_\phi,J_\psi$ denote the scaled sum. The series terminates since $J_\phi/y$ and $J_\psi/z$ are polynomials. Rigid moments are checked separately. For any normalized family state $f_i$ with Hopf weight $q_i$, the scaled diagonal drift is $q_i\int w_0|f_i|^2dy$. In the round example these values in order $D_2,E_1,E_2,N_1,N_2,U_1,U_2$ are approximately
$$
 10^6(1.1522,\ 0.9371,\ 1.6667,\ 0.4389,\ 0.7154,\ 4.9122,\ 2.0974).
$$
The common factor has been removed to isolate the cancellation test. Their nonzero values already preclude a purely hidden addition. A self shift also changes the pressure when squared with the interference term.

## Why changing the seven directions cannot fix it

Consider **one traveling mode per absolute hidden order**, all of degree seven. Retain the two integrated angular momenta and just the first five displayed family drifts. These are seven homogeneous constraints on the seven self intensities. Each column is rational. Conjugating a wave reverses its column, so for rank purposes take $p>0$. At $p=1,\ldots,7$ the possibilities for $m$ run from $p-7$ to $7-p$ in steps of two. This gives $7!=5040$ matrices.

The [finite check](../src/bhsm/systems/seed_beats.py) reduces each matrix modulo 10007. All denominators are invertible there. Elimination finds seven nonzero pivots for every choice, proving full rank over the rationals and hence over the reals. A missing order can be filled with a zero intensity. Thus the only simultaneous cancellation is the zero field in this class. This argument uses neither pressure targets nor a numerical rank tolerance.

A real standing combination can eliminate self momentum by putting all modes in one phase, but then its cross pressure vanishes twice per beat. Other possibilities include repeated hidden orders, additional frequencies, compensation by the parent matter or a joint change of the visible transport and pressure. A genuine solution must evolve those sources and test the whole particle state. The result above concerns a hidden addition to a fixed transport law.

## Can the earlier paired current compensate it?

Allow any strength in every [saved paired shift](directional_flow_equations.md), even beyond the orders previously evolved. Its Hopf component is proportional to
$$
 yF_k(y)+(1-y)F_k(1-y).
$$
This is even under exchange of the two angular planes $y\leftrightarrow 1-y$. The symmetry is a property of the angular ansatz. It places no symmetry requirement on the seed. Denote a diagonal drift by $d_{s,i}$. The neutral lepton patterns isolate a quantity that every such compensator leaves unchanged,
$$
 d_{N,2}-d_{N,1}/3
 =\int_0^1 w_0(y)\,[4y(3y-2)^2-4y^3]\,dy
 =16\int_0^1 w_0(y)y(1-y)(1-2y)\,dy .
$$
For the balanced example this scaled difference is $569157.873$ at the round target and $455469.728$ at the archived target. An additional source would need the opposite odd moment, with the same factor $2/(\eta A^2)$ restored.

Check **all** choices again, now requesting only the five pressure moments, the two rigid balances and this one odd moment. A single conjugation reverses a current column while preserving its pressure. Simultaneous conjugation of all seven leaves the homogeneous current tests unchanged. Fix the last sign and retain $2^6$ choices for the rest. Each of the $322560$ systems per target has eight rows. Append the target $(h,0,0,0)$ as an eighth column. A nonzero determinant excludes any solution, even with signed intensities.

| Target | Zero determinant modulo 10007 | Still zero modulo 10009 | Excluded by common sign |
|---|---:|---:|---:|
| Round | 33 | 1 | 1 |
| Archived | 32 | 1 | 1 |

The sole remaining choice has $j=0$, $m=p-7$ for positive $p=1,\dots,7$. Every $\psi$ momentum has the same strict sign, so no nonzero nonnegative combination balances. This proves that the saved reflection-even drift cannot rescue the distinct-order pressure construction, even with freely chosen strengths. The proof keeps zero total rigid momentum for the wave sector and the original pressure assignment. A separate angular momentum reservoir or a change of the pressure law would change those constraints.

The next measurable quantity in the parent equations is therefore the odd moment above. A proposed compensator can be screened against it before any time evolution of the family exchange.
