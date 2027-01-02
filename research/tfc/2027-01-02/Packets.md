# Equal-energy parent field test

## Scope

The archived November 13 central gauge action supplies a candidate independent parent channel. Here it is restricted to the regular N3 moving metric of Cap.md in a chart anchored at χ=π/4. This is a new conditional comparison across two archived reductions. The independent position and rate of the moving coordinate endpoint are held at their anchored values. The metric evolves. No independent endpoint force is inferred, and the November correction to the moving-coordinate Euler derivative must be retained if that endpoint is freed. No charged source, phase current, external reservoir or additional M4 wave is included. The field is a transverse, central Abelian mode of curl magnitude 2. The angular harmonic is normalized into its amplitude. Gauss is free of longitudinal sources in this mode. Compact initial support removes endpoint terms at the orders evaluated.

Use Z=L_F⁵(1−4σ²) with σ=−1/2+2χ/π−sin(4χ)/(2π) in this reference chart. Constant positive angular and action normalization is absorbed into p. This formula does not assume the separate (1+X³) gauge variant, a dynamically reconstructed σ or a demonstrated conversion of the ship's wall field to a parent mode. Normalizations are not interchangeable across sectors.

## Action, stress and response

With prime denoting ∂χ in this section, define α=N/(Z C R), G=Z N R/C and V=4 Z N C/R. The mode Lagrangian density is (ṗ−βp′)²/(2α)−(G p′²+V p²)/2. The Hamiltonian, energies and momentum are

    H=e+βP,   P=πp′,   e=e_E+e_r+e_a=(απ²+G p′²+V p²)/2.
    ṗ=απ+βp′,    π̇=(G p′+βπ)′−V p.

At fixed canonical data δL=−δH. The resulting field work is

    (e_E−e_r−e_a) δlog Z + (e_E+e_r−e_a) δlog C
    + (e_E−e_r+e_a) δlog R − e δlog N − P δβ.

In the coordinate columns of Cap.md put P₃=Σs_i cos(4iχ)/3. Then δlog L_F=δlog C=δlog R=(1−P₃)δc+P₃δw, and δlog Z is five times this. The field contribution on those columns is

    (A_EM,B_EM) = ∫(1−P₃,P₃)[7e_E−5(e_r+e_a)]dχ .

The response at other coordinates is evaluated too. A simultaneous uniform spatial change δc=δw gives a difference of 12∫e between pure electric and magnetic launches at the same local energy. This is signed work at fixed field variables, not a change of gravitational mass. The carrier contribution is the independently differentiated N3 action. Both are included only once. There is no added mechanical force. The action-based split is meaningful with the specified variations only.

For the carrier action L and Hamiltonian integral H, the initial data solve L_m=H_m and v·L_v−L+H=0. Solve the ten Euler rows with L_q−H_q and six differentiated multiplier rows. With y=(v,m) the full matrix is L_yy minus H_mm in the lower-right block. The right side is

    (L_q−H_q, H_mq v + (∂t H_m)_field) − L_yq v .

The field rate uses both Hamilton equations. Setting it to zero would hold stress fixed artificially. Total time derivative of the reduced energy vanishes since the field bracket of H with itself vanishes and L_m=H_m. The common initial radial momentum vanishes pointwise. This is a local conservation and constraint test, with no established translational recoil or external force. Locally vanishing momentum does not imply vanishing rate of momentum.

## Launch and short-time comparison

Let r be the offset from the center divided by 0.042 times the radial interval length. For the magnetic trial use p proportional to max(1−r²,0)^8 and π=0. Normalize ∫e to 0.001 or 0.01. For the electric trial use p=0 and π=√(2e/α) at every point. Both have the same local lapse source, normal energy and P=0. One common constraint preparation corrects the rates of the geometry. Each comparison has identical initial q,v,m. Differences of single packets are electric minus magnetic. There is no instant in which a field is reset. The scan varies initial location, and brentq then finds two sign changes of the wall acceleration difference in each preparation. These are selected matches, not attractors.

For the third derivative, define T=e_E+e_r−e_a and r_L=(log α)′e_E+(log G)′e_r+(log V)′e_a. At fixed geometry the field part of the constraint rate obeys

    ∂t e = (βe+αG P)′ + β′T − β r_L,
    ∂t P = (βP+T)′ + β′P + r_L .

These identities follow by differentiating the energies and using Hamilton's equations. Integrate their spatial divergences against the actual multiplier tests. At launch a direct derivative and this weak form agree to below 2×10⁻¹⁵ on the single-packet scan. Reinsert metric time derivatives for the full change in e. Differentiate the proper acceleration along these rates. zeros.py uses fourth-order centered differences on the tangent to the full solution. Off-tangent evaluations are directional samples, not independent physical trajectories.

## A test against a stronger cancellation

mixed.py uses disjoint centers (0.1,0.4,0.8). A leading null vector of the acceleration and jerk responses sets an initial trial, after which two log energy ratios are varied at fixed integrated 0.01. The two launches swap (magnetic, magnetic, electric) and (electric, electric, magnetic). This search adjusts initial conditions alone. The objective uses no depth signal. The fitted energy fractions are approximately (0.01708228,0.06161660,0.92130111). The log wall radius matches through the third derivative to numerical resolution in the original geometry. Other scales already change at second order. The same input fails in the alternative geometry.

fourth.py computes a second directional derivative of the acceleration including the time derivative of the vector field. If X is the carrier and wave state, evaluate on X+t Ẋ+t² Ẍ/2. Determine Ẍ from the differentiated carrier equations and Hamilton equations, including derivatives of α,G,V and β. Disjoint supports are split into eight panels in r at −1,−0.3,−0.04,−0.005,0 and the reflected points. Within each panel use a Legendre interpolation differentiation matrix at the Gauss nodes, including for π near the narrow minimum of its electric profile. At release the packet vanishes with sufficient derivatives at both outer edges. The approximation is for derivatives at a single regular instant.

    d⁴w/dτ⁴ = [∂t²(w″)−(∂t log N_b)∂t(w″)]/N_b²

Here w″ is already a proper acceleration and the t derivatives are total along the state. The 5-point formulas give a plateau around +13,395 for the fourth derivative difference. The two steps 0.000128 and 0.000064 at each of four quadrature settings give values near 13,394–13,396. Cancellation grows at very small steps. All recorded steps retain the positive mismatch. This empirical spread is not a continuum error bound. If lower derivatives matched exactly, the leading separation would be Δw⁽⁴⁾ τ⁴/24. Small nonzero numerical residuals prevent claiming an exact order-four zero. No lower-derivative agreement proves an interval of preservation.

## Limit of inference

The radial field is a prepared parent wave, not a demonstrated technological excitation. The three-harmonic metric responds globally, so no inferred instantaneous response at a remote point is evidence for superluminal propagation. Increasing quadrature does not increase the number of dynamical metric modes. A parent wave already present is an independent initial datum. A physical source-to-parent transfer, an invariant gravitational measurement and the full interior and exterior have not been solved.
