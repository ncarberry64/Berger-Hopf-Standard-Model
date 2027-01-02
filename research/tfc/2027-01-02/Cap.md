# The regular carrier and the four-dimensional wall

The test uses the regular local v17.60 action with three retained radial harmonics, called N3. The seam is at χ=π/4. It is the same moving hypersphere throughout the test. The original seam field background in v17.97 is zero. A nonzero free Maxwell mode here is a conditional projection of the classical minimal term, without treating the historical zero state as excited. No exterior contact law or switch is added. This tests only the regular equations on their own side of the boundary.

## Variables and units

All quantities are in archive model units. The ten coordinates q are (g,u₁,u₂,u₃,z₀,z₁,z₂,b₀,b₁,b₂). Put U=g+Σu_i cos(4iχ), D_j=sin²(2χ)cos(4jχ), z=ΣD_j z_j, b=ΣD_j b_j. Write

    a=R₀ exp(U+b) cosχ,   a₂=R₀ exp(U−b) sinχ,   C=R₀ exp(U+z)
    L_F=√(a²+a₂²),   R=a a₂/L_F,   R₀=(343/5)^(1/6).

The six multipliers m expand log N in the three u harmonics and β in sin(4χ)cos(4jχ). The shift vanishes at the seam. With s=(−1,1,−1), N_b=exp(s·m_lapse) and dτ=N_b dt,

    c=g,   w=g+s·u−½log cosh(2s·b_coeff),   d=c−w,   R_b=R₀ exp(w)/2.

w uses a constant normalization that cancels from log differences. The v17.89 relative log radius is a diagnostic. It need not measure travel distance, gravitational charge or the v11.3 log metric attenuation. A uniform metric rescales as radius squared. Induced round boundary preservation requires agreement of w(τ) at every proper time, modulo physical identification. It is a necessary test for a protected region including that boundary. It says less about a smaller interior with an intervening dynamical layer. The optional att1, att2, att3 are accelerations of log C, log a, log a₂ at the seam. They monitor separate parent scales in the fixed chart. They are not three independent cabin observables.

## Autonomous action

cap.py implements the complete retained local action, including the integrated radial derivative terms. In components() the five rows are geometry, localized matter, fixed rotation momentum, vacuum and optional classical wall field. The kinetic curvature contraction is Σ n_j k_j²−(Σ n_j k_j)² with multiplicities (1,3,3), where k are advected log scale rates divided by N and the radial entry also includes −β_χ/N. The volume element is N C (a a₂)³. The localized term uses X=C⁻²+3(cosχ/a)²+3(sinχ/a₂)²−(β/N)² with action density −(1−4σ²)(X/2+X⁴/8). The vacuum term −(59/30)N_b/R_b is retained exactly once. check_source.py compares total value, gradient and Hessian at zero added energy to the original action independently of this transcription.

On the round induced metric ds²=−N_b²dt²+R_b²dΩ₃², a transverse free Maxwell harmonic of unit-sphere frequency n has L=(R_b/N_b) q̇_n²/2−(N_b/R_b)n²q_n²/2. The canonical energy is H=(N_b/R_b)ℰ with ℰ=Σ(p_n²+n²q_n²)/2 conserved. Evolution is rotation in ∫dτ/R_b. At fixed canonical actions or after eliminating the cyclic phases, add −H. The action derivative is

    δL_wall,EM = (N_b ℰ/R_b)(δw−δlog N_b).

Thus at fixed lapse the direct A_EM=0 and B_EM=N_b ℰ/R_b. Scalar feedback into the oscillator clock is included. A common spacetime dilation cancels. Equal ℰ and identical other data give identical scalar evolution for arbitrary phases in this projection. Free field energy for the boundary observer is ℰ/R_b, so it changes with the geometry. A single harmonic can have anisotropic stress. Resolving such modes, currents or a material boundary requires a larger system. The sample phase2 and phase5 columns are representative frequencies.

With p=s/3 use columns L_c=(1,−p,0,0) and L_w=(0,p,0,0) in the (g,u,z,b_coeff) groups. They implement pure c and w changes at fixed b,z and transverse u. These are constant coordinate columns, so the canonical work components and conjugate momenta obey

    (A,B)=Lᵀ ∂_q Lagrangian,  (P_c,P_w)=Lᵀ ∂_v Lagrangian,  dP/dt=(A,B).

Changing to p=(−1,0,0) is an alternative coordinate convention with the same readings and different hidden variations. These derivatives are taken before imposing multiplier rows. They are not the external pair of the earlier 2-mode comparison after its internal stiffness and mass have already been accounted for.

## Evolution and identifiability

With v=dq/dt and y=(v,m), differentiate the multiplier constraints and use the ten Euler equations together,

    L_yy ẏ = (L_q,0) − L_yq v,    L_m=0,    v·L_v−L=0.

Prepare seven rows at fixed q,m,c′,w′ by varying the remaining eight rates. The residual freedom z_free is the component along the normalized null vector of their seven-by-eight derivative at the reference point, oriented by its largest component in the numerical basis. z_free=0 minimizes the correction to first order. The other comparison chooses z_free to match the initial wall acceleration only. There is no subsequent control. Both initial geometries originate in the two retained regular preparations of the January 2 reaction analysis. They share the initial scalar readings and rates. The second includes a previous single-instant adjustment of hidden data. Neither run continues an assumed event trajectory.

The local response matrix is ∂(w″,w‴)/∂(ℰ,z_free). The derivatives of the observables along the full vector field use forward automatic differentiation. Centered coefficient and preparation steps of 0.001, 0.0005 and 0.00025 include a formal negative continuation of ℰ only for differentiation at zero. No physical negative energy is evolved. The 64-node original matrix is approximately ((0.173985,−0.252582),(21.8263,219.345)). Its determinant is 43.6757. The second determinant is 43.8303. Nonzero rank, if exact, gives local uniqueness for matching both outputs via the inverse function theorem. This inference is local to these preparations. The determinant size depends on normalization. No claim of global uniqueness or structural stability follows.

DOP853 integrates the positive-energy trials and references for proper duration 0.00015 at 8 and 16 maximum step subdivisions and 48, 64, 80 point Gauss–Legendre quadrature. The action is reevaluated at every internal solve. The momentum test compares P(t)−P(0) with ∫LᵀL_q dτ/N_b. The balance does not assume a positive gravitational Hamiltonian. Initial acceleration and jerk are proper derivatives. At equal w and w′ the difference of w″ equals the difference of R_b″/R_b. Numerical constraints and conservation do not control neglected harmonics or an omitted exterior.
