# Which failure comes from tying clocks to lengths?

[Binding study](BHSM_BINDING.md) · [Equal factors](binding_contact.md) · [Calculation](../src/bhsm/systems/binding_clock.py) · [Checks](../tests/test_systems_binding_clock.py)

**Freeing the clock rate removes the negative central density in a second example. It exposes a large tension in the return tubes.** The circulating current requirement survives exactly. This independent test uses the same magnetic contact and rest condition. The earlier wave estimate and charge ceilings apply only when the factors are tied.

## What a locked state allows us to change

Set $ds^2=R^2s^2(-F^2d\tau^2+d\Omega^2)$ with positive spatial factor $s$, lapse $N=sF$ and no shift. Let $D_A$ denote the spatial term of the previous Hamiltonian. After absorbing $s^{3/2}$ in the spinor, the spatial term becomes $F^{1/2}D_A F^{1/2}$. The lapse connection adds half the derivative of $F$ to $FD_A$, as also required by symmetry in Haar measure. Thus the zero ray is $F^{-1/2}\chi$ up to normalization. On the rest leg this has zero current. Local charge continuity forces its normalized optical density $\rho$ to stay fixed. Equivalently $F(\tau,x)=F_0(\tau)/\rho(x)$ with $\int\rho=1$. Choose forward time units to set $F_0=1$.

In this sector the particle can stay in its ray with $V=\epsilon-\mu N$. Proper density in the same volume units is $\rho/s^3$. In Maxwell's equation the electric displacement and magnetic intensity in reference coordinates are $\mathcal D=\mu\nabla N/F$ and $F B_*$. Gauss and Ampere therefore demand

$$
 g=\rho-\beta\operatorname{div}(\nabla s-s\nabla\log\rho),\qquad
 \lambda J_{\rm ext}=\operatorname{curl}(F B_*)-\partial_\tau\mathcal D .
$$

For profiles constant along the Hopf paths $K_3$, projection of the curl gives $-6F$, and $\mathcal D$ has no component in that direction. Dividing the required current by the local coordinate speed limit $F$ leaves $6/\lambda$ at each point. Thus integrated absolute carrier charge must be at least 1,894.96 units if ordinary causal charge transport alone supplies this source. The signed total can still vanish. Representing this source by one compensator is impossible even with independent clocks.

## Determine the spatial density from the return paths

Use $a=1/32$, $b=3a/4$ and the same quintic step $W(y)=S((y-b)/(a-b))$ as at [the original launch](binding_contact.md). On the left half take $s=1$ at launch. Set $u=\log\rho$, $m(y)=\int_y^{1/2}\rho(z)\,dz$ and require $Q=-Wm$. This choice turns off flux smoothly inside each return tube. Gauss gives

$$
 m'=-e^u,\qquad u'=\frac{Wm}{\beta K},\qquad
 g=(1-W)\rho+W'm .
$$

Integrate from $m(1/2)=0$ and solve $m(b)+b\exp(u(b))=1/2$ for the central log density. The density is constant $\rho_b$ below $b$. Reflection completes the configuration. The normalized solution in the stated bracket gives $\rho(1/2)=1.598206$, $\rho_b=0.142830$ and $2m(a)=0.990989$ inside a region taking **93.75%** of the initial spatial volume. These values are a numerical construction, without a uniqueness claim. Large net charge here is largely a consequence of excluding compensation from a large region.

## Redistribute pressure without changing occupancy

Keep $F=1/\rho$. Deform only $0\le y\le b$ and its reflection by

$$
 s=1+A\frac{1-\cos\tau}{2}(1-y/b)^4,\qquad A=\rho_b b/(64\beta).
$$

The small amplitude gives a transparent positivity margin. The surrounding stress is always present. It varies from 1,421.22 to 1,419.11 and back at the end of the tube, where the electric displacement vanishes and the normal magnetic stress is $9/(2\lambda s^4)$. The charged ray stays exact. In the moving part $g=\rho_b-\beta\Delta s$ and the compensating occupation flux across a cut is $\beta K\partial_y\dot s$. Its integral over each tube boundary is zero. This is internal redistribution.

With $z=y/b$, $|\Delta(1-z)^4|\le(16/b)(1+4/9)$ from $3z(1-z)^2\le4/9$. Thus $|\beta\Delta s|\le p\rho_b$ where $p=(1+4/9)/4$. The speed relative to local light is bounded by $A\beta/(\sqrt b(1-p))<0.000535$ using $\max\sqrt z(1-z)^3=(6/7)^3/\sqrt7<1/4$. The Hamiltonian constraint now gives everywhere

$$
 R^2s^2G_{\hat0\hat0}=3-2\Delta s/s+|\nabla s|^2/s^2+3(\dot s/N)^2
 \ge 3-2p\rho_b/\beta>2.26 .
$$

This removes the earlier sign failure. Meeting one component of the constraint leaves the magnitudes and the rest of the stress tensor to explain.

## The return pressure fails an independent test

In the static collar $b<y<a$, $s=1$. For a unit spatial direction $e_i$, take null vectors $\hat0\pm e_i$. The lapse contributes $\Delta N/N$ to the time component of the Ricci tensor and $-\operatorname{Hess} N/N$ to the spatial tensor whose reference value is $2I$. Averaging the two signs and three directions gives

$$
 R^2\overline{G(k,k)}
 =2+\tfrac23\,\Delta N/N
 =2+\tfrac23[(\rho-g)/\beta+K(u')^2] .
$$

At $(a+b)/2$ this is about **−541.80**. At least one direction violates the null energy condition in ordinary four-dimensional Einstein gravity with positive gravitational coupling. A cosmological term cancels on null vectors. There is no assumed negative source to meet this requirement.

The difficulty extends to arbitrary smooth symmetric return profiles for **static unit spatial scale throughout the two tubes**. If all null contractions were nonnegative, $(KN')'\ge-3N$. Compare with $v=1-2y$ satisfying $(Kv')'=-8v$. On $0<y\le a$,

$$
 [K(N'v-Nv')]' \ge 5Nv>0 .
$$

Regularity at the collapsed circle gives zero initial bracket. Hence $N'/N\ge-2/(1-2a)$ at $a$. Since $Q=\beta K N'/N$, reflection bounds the charge between the tubes by $-2Q(a)\le4\beta K(a)/(1-2a)=0.07277$. The comparison also applies at launch in the example. There $s=1$, $\dot s=0$ everywhere and $\ddot s\ge0$, adding $-2\ddot s/N^2$ to the averaged null expression. Nonnegativity would still require the static inequality. The explicit negative collar result needs no assumption about the moving outer part.

These statements depend on the stationary rest ray, Hopf-invariant lapse and restricted metric. They give tests for a future stress law, without establishing an energy condition for BHSM by assumption. A different current, moving charged state or more general geometry must be checked with its own conservation equations.
