# What work do the two forces measure?

2 January 2027 · Exploratory TFC calculation for Norman P. Carberry

## Definition and an independent test

The regular metrics belong to one moving cosmic surface. Different spaces in the action describe different fields, dimensions or pullbacks. There is no second cosmic sphere. Use c for parent incidence, w for wall incidence and d=c−w locally. A load is the coefficient of a virtual displacement in the action at fixed independent data. The v14.68 symmetric incidence variation is (δc,δw,δw,δw) at (8,5+,5−,4). Its dual is

    δS_extra = ∫(A δc + B δw) dt,   A=F8,   B=F5+ + F5− + F4.
    F_w=A+B,   F_d=A.

Variations of dynamical terms require integration by parts, including moving boundaries. In particular a metric-dependent kinetic term with dependence on a rate contributes ∂L/∂x−d(∂L/∂ẋ)/dt. The momentum-flux endpoint term needs its own matching condition. Partial forces with time derivatives already accounted for in the Euler matrix are not extra forces. Canonical momenta of the Maxwell mode are kept fixed for partial Hamiltonian work. This avoids deriving either force from the target wall equation.

For orientation only, the v11.3–11.4 two-variable representative has mass matrix ((2,1),(1,2)) in (w,d) and energy

    H = w'²+w'd'+d'² + [h(w+d)²+k d²]/2,   H' = A c' + B w'.

Here primes denote model time. In differences from a reference with identical initial positions and rates, exact preservation of this wall requires

    A=2d''+(h+k)d,    B=−d''−k d.

This follows by substituting w=0 in both equations, after varying. It is a check, never the input for either calculation. For k>0 let G(t)=sin(√k t)/√k at t≥0. Then d=−G*B and

    A(t) = −2 B(t) + (k−h)∫₀ᵗ G(t−u) B(u) du .

Thus an initially dormant regular delayed response alone cannot start such motion. To be precise, suppose A=a(t)B+∫K(t,u)B(u)du on a finite interval with K bounded, |a+2|≥ε>0, and no independent initial or incoming response. Then |B(t)|≤C∫₀ᵗ|B(u)|du. Integrating this inequality with zero initial integral yields B=0 and hence d=0. It also works with a bounded Lipschitz memory satisfying the same inequality. This does not exclude algebraic constraint feedthrough near −2, derivative coupling, independently prepared hidden modes, or a different reduction. Even a=−2 alone gives d=0 for k≠h. A and B in the preceding equations exclude terms already in the two-mode mass and curvature. The carrier derivatives below include internal terms and must never be substituted here as extra loads.

## Why a single wall action cannot supply two independent forces

Write the physical horizontal metric of a regular block as I=U−V W⁻¹Vᵀ, and L the vertical stack of identity and −W⁻¹Vᵀ. Differentiating gives δI=LᵀδG L. For the matched log metric convention h₄=e^(−d_m) ι*I, the derivative includes the change of embedding. The wall work is one pairing

    δS_wall = ½∫√|h₄| T^{ab} δh₄_ab
    δh₄=e^(−d_m)[ι*δI + δι*I − (ι*I)δd_m].

On a direction preserving the interacting metric, the three contributions sum to zero. Counting the first and the last as unrelated channels would double-count. An independent field dependence such as a varying coupling coefficient or an independent source on the parent must be tracked separately. Regular bounded incidence cannot preserve a nondegenerate h₄ while e^(−d_m) tends to zero. A transition to a new domain would need its own dynamical proof.

A useful nonlinear conditional result follows directly. Suppose a locally well-posed gauge-fixed problem has action S_parent[Y,h]+S_EM[h,a], with h the complete interface data through which the sectors interact and Y including every hidden depth variable. Suppose the Y evolution with specified h, constraints and incoming data is unique. On any two histories with identical h and identical Y initial and incoming data, δS_EM/δY at fixed h is zero. Both Y histories solve the same problem, hence agree. The h equation may instead make maintaining identical h impossible. The argument does not cover changes in hidden initial data, an unprotected surrounding layer, independent charged matter or an explicit parent gauge sector. Nor does equality of the scalar radius alone imply equality of all h.

## Could the force split be unique?

N3 has ten metric coordinates. For a proposed pair of readings R and tangency rows C, a projected force from a work vector f is independent of the choice of variation only when f kills ker([R;C]). Indeed two right inverses differ by vectors from that kernel, and any kernel vector can be added to either column. A nonzero pairing is therefore a constructive obstruction.

audit.py checks this on the unexcited geometry at fixed velocities and multipliers. R=(∂w,∂d), C contains the six multiplier derivatives, and an additional energy row is vᵀL_vq−L_q. These nine rows have a one-dimensional joint kernel. In the original starting state, leading central-packet work normalized to 0.01 pairs with the same unit vector by +0.00373675 for the electric preparation and −0.00556094 for the magnetic one. Its sign depends on the convention for the vector. Both magnitudes are nonzero. The calculation concerns the linear tangent space before adding the packet.

For comparison the historical v17.93 lift uses D=[R;C] with the six multiplier rows only and Q=L_qq. It forms Q⁻¹ Dᵀ(D Q⁻¹ Dᵀ)⁻¹ [I₂;0] when both inverses exist. This is a specific prescription. Its depth column gives an energy derivative −522.868 and three log scale changes (7.208,−10.747,9.620) at this launch, holding v and m fixed. Its purpose is a projected boundary calculation. It cannot by itself enforce all other data. The extra energy lift in projections.csv illustrates the issue. No projected force ambiguity changes an observable calculated from the full equations in a specified truncation.

## What this establishes

The December TFC scalar boundary coefficients are prescribed in the original variation. Their dependence on an evolving Maxwell source and on independent parent data is not specified. The recovered dynamic branches allow action-based tests without supplying those derivatives by hand. Their normalizations and domains differ. A physical pair for the ship would require the source, its support, material and field stresses, physical test variations, constraint response and exterior data together. The equations here do not define a separate knob for gravitational participation, a conserved label for carried spacetime or a forced return event. In evaluating any future proposal the same stress must provide energy and momentum exchange, with no duplicate account for reaction or for the pullback.
