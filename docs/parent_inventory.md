# What does the reference population cost?

[Parent study](BHSM_PARENT_RESPONSE.md) · [Calculation](../src/bhsm/systems/parent_inventory.py) · [Checks](../tests/test_systems_parent_inventory.py)

The [screened return](finite_state.md) specifies a difference between populations. The starting population must actually supply that difference. Use the instantaneous free negative-energy projector at launch as a benchmark in this finite block. No vacuum for the interacting system is selected.

## One energy sign at the lowest level

In units of $1/R$, $H_s=s k X+\mu Z$ with $k=3/2$, spatial sign $s=\pm1$ and $\mu=mR$. Both signs have the same absolute frequency $E_0=\sqrt{k^2+\mu^2}$. For one temporal energy sign each rest eigenvector has the form $(A,s B)$ up to phase, where $A,B$ are independent of $s$ and nonzero. The general rest columns are
$$
 A(U_+\xi+U_-\eta),\qquad B(U_+\xi-U_-\eta).
$$
The constant spinors $\xi,\eta$ can be arbitrary. When their norms differ, the same term dominates in both columns. Shrinking the smaller term continuously to zero gives equal degrees. At equality the relative spatial matrix covers $SU(2)$ and each column has a node somewhere. **The nonzero, globally defined relative degree is unavailable in this spectral subspace** for either energy sign and any finite mass. Mixing distinct frequencies is a separate question.

## Minimum free energy needed for the saved preparation

Use the [two opposite spins](parent_recoil.md) and the [occupation convention](paired_source.md). The occupation matrix satisfies $0\le P\le I$. For normalized orthogonal states $u,v$ to add and remove, $0\le P+uu^\dagger-vv^\dagger\le I$ forces $Pu=0$, $Pv=v$. The cross blocks with their complement vanish. On the complement the free energy is minimized by filling the negative spectrum of the **compressed** Hamiltonian. This allows mixed occupations.

In a given spin sector set $p=(1+d)/2$, $r=\sqrt p$, $s=\sqrt{1-p}$, $\beta=X\alpha^*$, $J=iY$, $\gamma=J\alpha^*$ and $\nu=e^{i\delta}J\beta^*$. Use $\delta=0$ on the unslipped sector. In order of spatial sign, take
$$
 u=(r\alpha,s\beta),\quad v=(r\gamma,s\nu),\quad
 u_\perp=(s\alpha,-r\beta),\quad v_\perp=(s\gamma,-r\nu).
$$
Let $h=\alpha^\dagger H_+\alpha$, $j=(1-p)\alpha^\dagger H_+\gamma+p\beta^\dagger H_-\nu$. The expectations on $u,v$ are $dh,-dh$. The complement has diagonal $(-dh,dh)$ and off-diagonal $j$. Its negative eigenvalue is $-\sqrt{d^2h^2+|j|^2}$. The filled free block has energy $-2E_0$ per spin in these units. Relative to that block the exact minimum preparation and post-swap costs are
$$
 R E_{\rm before,after}=2E_0-\sqrt{d^2h^2+|j|^2}\mp dh .
$$
The same common complement minimizes both. The Hamiltonian and compression split by spin, so allowing a general covariance between the two spins cannot lower the sum.

At launch the earlier periodic axis differs from the free negative axis by at most $\mu_0/(8\sin E_0)$. Each off-diagonal element between a spinor and its reversal has magnitude $\sqrt{E_0^2-h^2}\le E_0\mu_0/(8\sin E_0)<0.19\mu_0$. Also $|dh|\le\mu_0/2$. Thus for the two spins together the free preparation exceeds $6-2.08\mu_0>5.999$ in radius units. Its pressure trace exceeds $5.995$ since the mass trace correction is bounded by $8\mu_0$ in dimension eight. The positive free swap energy is at most $2\mu_0$, over 6,600 times smaller than the minimum reference cost.

The reference energy must not be added to a signed stress already defined by subtraction. This bound identifies an assumption about the starting population. The [two-level test](parent_excited.md) changes the spatial contents and starts from the free filled subspace.
