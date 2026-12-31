# Where Berger and Hopf mathematics still enter BHSM

[System](BHSM_SYSTEM.md) · [Geometry question](BHSM_RESEARCH.md#geometry) · [Deformation study](BHSM_DEFORMATION.md) · [Results](../artifacts/systems/berger_hopf.json) · [Calculation](../src/bhsm/systems/berger_hopf.py) · [Tests](../tests/test_systems_berger_hopf.py)

**Keep both.** The Hopf circles organize the spatial current and magnetic field. Berger geometry sets the historical internal mode costs and describes identifiable parts of the spatial response. The recent stability calculation needs additional local bends. It does not establish a common numerical shape for the internal and spatial geometries.

At checkpoint `fd6128b9` three different questions could all be phrased as “does the shape matter?” They have different answers.

| Question | Test | Result on this smooth branch |
|---|---|---|
| Does the old family calculation still reach the excitation? | Trace the dimensionless mass back through the stored couplings and change the internal length ratio to one. | The mass input increases 27.46%. Linear growth remains positive and nearly unchanged. |
| Does the Hopf direction describe the actual fields? | Project the stationary current and magnetic field on the two unit Hopf vector fields. | The common-phase direction carries 60.88% of the squared current norm and 90.38% of the squared magnetic field norm. |
| Is one uniform Berger deformation enough? | Project the saved second-order shear and then hold its two axial means fixed in a separate test. | Even the combined homogeneous shear spaces leave 78.56% of the squared shear outside. Suppressing the axial means requires extra forces and barely changes the growth of the boundary. |

All percentages concern this conditional comparison. Field norms measure alignment. They do not measure a fraction of the binding force or establish topological protection of a physical particle.

## Internal geometry sets one input

For two equal transverse lengths $A$ and an axial length $C$, set $a_B=A/C$. For scalar degree $k$ and weight $q_H=k-2j$ the dimensionless eigenvalue is
$$
 A^2\lambda=k(k+2)+(a_B^2-1)q_H^2.
$$
This agrees with [Lauret, equation 3.8 and Proposition 3.9](https://arxiv.org/pdf/1801.04259#page=11) at inverse lengths $1/C,1/A$. All nine stored slots also agree with the repository's [associated-bundle formula](../src/bhsm/interface/twistor_berger_associated_bundle.py) at $J=k/2$, $m=q_H/2$, $L_2=A/2$, $L_1=C/2$. The factors of two account for the coframe convention.

The [attached internal operator](../theory/ae3_c2_hopf_semigroup_transport.md) uses the historical $a_B=1.157054135733433$ and $T=\exp[-A^2\lambda/(4\pi)]$. The three charged-lepton slots have $(k,j)=(0,0),(5,2),(9,3)$ and $q_H=0,1,3$. All three have the same electric charge. The eigenvalue formula checks the costs for given labels. It does not select them. The [mass response comparison](encapsulation_channels.md) explains why charged-lepton ratios alone also leave the underlying interaction ambiguous.

The [family calculation](../src/bhsm/systems/integration.py) supplies the [stored couplings](../artifacts/systems/baseline.json). The [comparison normalization](../src/bhsm/systems/coupled.py) fixes $m_\tau R=3/2$. The [electron record](../src/bhsm/systems/hopf_zero.py) therefore passes
$$
 \mu=m_e R=\tfrac32 Y_e/Y_\tau
 \simeq \tfrac32\exp[-(99+9(a_B^2-1))/(4\pi)]
 =0.00044593659685
$$
through the [contact constants](../src/bhsm/systems/binding_contact.py) into the [moving charged state](../src/bhsm/systems/circulation_moving.py). The small difference from evaluating the exponential directly is below $10^{-15}$ and comes from the saved coupling precision. This is an inherited input to the stability calculation.

### Change only the internal shape

Set $a_B=1$ for a control. Keep the same three labels, the comparison normalization, spatial degree $n=5$, gauge stiffness and gravitational coupling. The new $\mu=0.00056838896564$ requires a fresh stationary charge, Maxwell, scale and passing-flow response. The adjusted stationary paths satisfy the existing positivity test. No prior data files are altered.

To follow the same linear disturbance, use the saved frequency $z_0$ and the dominant charged index $i$. Sample the constrained resolvent $u(z)=(z\mathcal G-\mathcal H)^{-1}e_i$ on a circle centered at $z_0$. For uniform angular samples put $v_j=\langle(z-z_0)^{j+1}u(z)\rangle$. At a single visible simple pole the contour moments give $z_*=z_0+v_{1,i}/v_{0,i}$ and the column $v_0/v_{0,i}$. Check the full pencil, the unused spatial equation and the original density profile. Radii $10^{-4}$ and $5\times10^{-5}$ with 12 and 16 samples give frequencies within $1.2\times10^{-15}$ of one another.

| Internal comparison | Linear growth in optical time | Positive-side charge |
|---|---:|---:|
| Stored shape | 0.001127600351595 | 0.9687219920795 |
| Equal lengths | 0.001127600335460 | 0.9687219920794 |

The growth difference of $-1.61\times10^{-11}$ is comparable to the previous change of $-1.49\times10^{-11}$ under spatial refinement. Only the persistence and near equality of the positive rates are meaningful here. This test follows one branch. It does not recompute all nonlinear coefficients at a different mass or solve the family-selection problem.

## Spatial Hopf geometry is visible in the fields

In the increasing-$y$ orthonormal frame on the unit reference three-sphere, $y=|z_1|^2$, take
$$
 H_\pm=(0,\sqrt y,\pm\sqrt{1-y}),\qquad
 \operatorname{curl} H_\pm=\pm2H_\pm.
$$
Their coordinate flows change the two angles together or oppositely. The [older radiation chart](hopf_radiation.md) uses the opposite radial orientation. Compare explicit angular flows across charts. With the normalized reference measure $dy$ and angular averages, the two fields are orthonormal after integration. The stationary metric scale differs from one by less than $10^{-12}$ in the [original comparison](circulation_streams.md).

For an axisymmetric field $X$, compute $\langle H_\pm,X\rangle=\int_0^1 H_\pm\cdot X\,dy$ and divide the squared projection by $\langle X,X\rangle$. The common-phase amplitudes for current, vector potential and magnetic field are $1.999999986$, $0.00158314348$ and $0.00316628697$. The opposite projections are below $10^{-15}$ in magnitude. The independent projected Maxwell checks are $4A_\pm=\lambda_{\rm em}J_\pm$ and $B_\pm=\pm2A_\pm$. This tests the actual solution beyond identifying a convenient coordinate system.

A spatial Fourier field $(m,n)$ has weights $m+n$ and $m-n$ under these flows. Products add the two weights. The first waves $(1,0)$ and $(0,1)$ generate the mean, doubles, sum and difference in the [saved calculation](deformation_solve.md). A spinor has the [extra half-turn in each angle](circulation_moving.md). The two selected columns carry angular pairs $(5.5,0.5)$ and $(0.5,5.5)$. Their signed difference is $(5,-5)$, giving zero common angular momentum even though their common current adds. The spatial degree five was chosen by the charge-localization comparison. It is separate from the internal muon label $(5,2)$, the electric sign and the observed electron spin.

## Where the spatial Berger deformation sits

Write the spatial metric as $R^2 s^2\exp Q$ in the reference frame. The scale $s$ and the trace-free log strain $Q$ measure different changes. In the [angular basis](deformation_basis.md) the two mean tensors with signed curl $\pm3$ are exactly
$$
 T_\pm=(3 H_\pm H_\pm^T-I)/\sqrt6 .
$$
For a single tensor $Q=cT_\pm$ the two transverse length factors are $\exp[-c/(2\sqrt6)]$ and the fiber length factor is $\exp[c/\sqrt6]$. Consequently $\log(C/A)=\sqrt{3/8}\,c$. This gives the [spatial Berger metric](axis_gravity.md) at fixed volume for a uniform scale. In the full solution it identifies two directions of deformation. The two ratios cannot be combined into one family parameter.

The first angular waves have no homogeneous shear component. At second order the mean coefficients along $T_+,T_-$ are $0.01155579,0.01222094$ per squared amplitude. Together they account for 22.28% of the squared **mean** shear. To allow arbitrary axes inside each invariant frame, include every trace-free constant tensor in that frame. Products of its three Killing vectors, with traces removed, span the five signed-curl $+3$ or $-3$ harmonics. A rotated axial Berger tensor lies inside the corresponding span. This also includes more general homogeneous shapes.

In the real field, weight the mean once and each stored nonzero Fourier sector twice for its conjugate. The total squared coefficient of second-order log strain is $0.00131935701$. Projecting onto the two full homogeneous spaces gives 10.1218% and 11.3200% respectively. The remainder is 78.5582%. This is a reference-frame calculation on the specified slice. It concerns the coefficient $Q_2$, excluding the trace, the linear wave and the metric product $Q_1^2/2$.

## Hold the mean shapes fixed

Use the original mass for this separate sensitivity check. Starting from the [solved deformation](deformation_solve.md), hold one or both mean Berger components at zero. Allow all other mean fields, the charged columns and the passing population to adjust. The driving loads are identical and cancel on subtraction. For the reduced mean operator $K=M-C^\dagger\Delta^{-1}C$, held indices $h$ and free indices $f$,
$$
 \delta x_h=-x_h,\qquad
 K_{ff}\delta x_f=-K_{fh}\delta x_h,\qquad
 \delta p=-\Delta^{-1}C\,\delta x.
$$
Report the residual $(K\delta x)_h$ in the held equations. Gauge rows stay fixed and are checked separately. Only the product of this incremental mean with the first wave changes the cubic fundamental. Propagate it through the [same paths and field equations](deformation_return.md), including the change of the displaced loop. No third-order support for the artificial constraint is added.

| Mean tensors held at zero | Residual in held rows | Unused cubic gravity row, magnitude | Boundary growth relative to initial rate at amplitude 0.010 |
|---|---:|---:|---:|
| None | — | 1.75e−10 | 88.8493% |
| Common-phase | −24.09 | 1.89e−7 | 88.8345% |
| Opposite-phase | −25.47 | 1.14e−6 | 88.8361% |
| Both | −24.09, −25.47 | 1.32e−6 | 88.8213% |

The imposed restrictions require extra forces in the normalization of the mean rows. They are diagnostics and cannot replace the freely responding solution. Holding both changes the growth fraction by just 0.028 percentage points and shifts the real boundary frequency coefficient by +0.03364 per squared amplitude. Refining the incremental flight calculation from $(50,64)$ to $(56,72)$ changes the rate coefficients by less than $10^{-12}$ with the base solution fixed. The cubic approximation still has the [previous finite-amplitude limit](deformation_return.md#is-there-a-common-stopping-amplitude).

The [follow-up calculation](BHSM_SHAPE_RESPONSE.md) identifies the force conjugate to the internal ratio, bounds changes in every spatial direction and tests a local return through the radial Higgs field.

## Decision for continuation

Keep the Hopf-weighted harmonics, both homogeneous shear families and the additional local shapes. Continue the stability calculation with the freely moving parent. Track the Hopf current, magnetic projection and axial strains beside charge separation and the independent gravitational checks. A proposed feedback from the spatial strain into internal family costs would need an interaction in the action and a test that distinguishes it from the fixed-input case. No such feedback was assumed here.

[Run the verification and resume](BHSM_CONTINUE.md#continue-with-berger-and-hopf-geometry). The five earlier histories remain at trip 1432. No physical prediction, empirical fit or completion status changes.
