# Mean pressure and work to be supplied

[Checkpoint](BHSM_FINITE_SURFACE.md) · [Calculation](../src/bhsm/systems/finite_balance.py)

This inverse comparison uses the signed energy $E$ and angular pressure trace $\Pi$ of the [screened return](finite_state.md). Keep one proper clock, parent radius $\zeta R$, the [normalized projection](volume_source.md) with probability $P$ and angular weight $\beta$, and zero mean normal momentum. Include the intrinsic electromagnetic energy once.

The [normal balance equations](normal_balance.md) with zero pole traction give $P_x=\Pi I(x)$ where $I(x)=\int_x^{\pi/2}\beta(y)\tan y\,dy$. Since $\dot E=-\Pi\dot R/R$, the total energy per depth $(\beta+I)E$ satisfies the work equation up to an arbitrary time-independent addition taken as zero. The projected energy is $PE+(\beta-P)\Pi$. Subtracting it requires the parent to carry $IE+(\beta-P)(E-\Pi)$. Its required radial stress is $\Pi I$ minus the [material variation](material_reaction.md) of the projected state. These differences must cancel the singular pole coefficient together. The combined radial stress falls as the seventh power of pole distance per depth. The integrated radial work coefficient $\int I=\int x\beta\tan x$ is about 0.13547 per unit trace.

For the [electric offset](finite_transport.md), the change in signed scalar expectation is at most four times the spinor error. The initial conformal energy difference is at most $\delta^2/7200$ from Gauss energy. At fixed mass, $(RE)'=\mu'\Sigma$ and $R\Pi=RE-\mu\Sigma$ for signed scalar expectation $\Sigma$. The total variation of $\mu$ over 12 periods is at most $3\mu_0$. These give the recorded trace bounds. This is an angular average. It leaves pointwise stress, recoil and the origin of the material reaction unresolved.
