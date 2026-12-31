# How much charge structure follows from a common response?

[Study](BHSM_SM_SURFACE.md) · [Earlier inverse test](seed_labels.md) · [Forward calculation](../src/bhsm/systems/sm_surface_labels.py) · [Checks](../tests/test_systems_sm_surface_labels.py)

**Three color slots and the charge ratios follow conditionally from the exterior-algebra candidate.** The calculation first generates all weights. Only then does it compare with the [saved pattern table](../artifacts/systems/seed_patterns.json). That table already informed the candidate, so this checks internal consistency rather than supplying independent empirical validation.

## What the seed and flow would have to realize

Assume a full even exterior block of subsets of $N$ interchangeable color slots and two weak slots. Take nontrivial elementary color exchanges generating the usual fundamental color action, with the exterior powers carrying its induced action. Only singlets, fundamentals and their duals may occur as matter. Take complement as charge reversal and require it to exchange the two parity blocks, avoiding a second copy of the conjugates inside one block. Count the empty singlet as a possible state.

1. A genuine color exchange requires $N\ge2$.
2. Complement changes parity precisely when $N+2$ is odd. Thus $N$ is odd.
3. Two occupied colors with neither weak slot already form the entire antisymmetric pair sector. It is irreducible under the assumed color action. The traceless diagonal generators distinguish its pair weights and elementary replacements connect every pair to every other. Its dimension $N(N-1)/2$ exceeds $N$ for every $N\ge4$. This violates the allowed matter types.

Consequently $N=3$ and the two-color sector is dual to one color by contraction with the alternating three-index tensor. The full three-color state is a singlet. With $N=2$ the conjugate stays in the even block. With $N=5$ the ten pair states are already too many. Removing the restriction on representations or projecting out parts of the exterior block would change the argument. The existence of this slot space and the restrictions on it have yet to follow from the moving spacetime differential.

## Generate the weights

Assume the generator acts additively on occupied slots, giving the empty subset zero. Give each color the same weight $a$. Choose one weak slot neutral and the exchange from it to its partner as the positive unit. Complement reverses all charges exactly when the total slot weight vanishes, so $Na+1=0$. The weak traceless diagonal has entries $+1/2,-1/2$ on the weak pair and zero elsewhere. Subtracting it from the electric generator leaves the block-constant relative diagonal. For three colors its primitive integer vector is

$$
 6Y=(-2,-2,-2,3,3),\qquad 2T_3=(0,0,0,1,-1).
$$

A subset with $k$ colors and weak occupations $p,n$ has $Y=(p+n)/2-k/3$, $T_3=(p-n)/2$, $Q=p-k/3$. A global change of orientation reverses all electric signs. This leaves the absolute coupling undetermined. Without the neutral empty subset, $Q=p-1/2$ would also reverse under complement and give the same unit weak exchange and zero increment from the neutral slot. The additive, zero-offset assumption matters.

| Occupied colors | Occupied weak slots | States | $Y$ | $Q$ | Name after comparison |
|---:|---:|---:|---:|---|---|
| 0 | 0 | 1 | 0 | 0 | optional $\nu^c$ |
| 0 | 2 | 1 | 1 | 1 | $e^c$ |
| 1 | 1 | 6 | 1/6 | 2/3, −1/3 | $Q_L$ |
| 2 | 0 | 3 | −2/3 | −2/3 | $u^c$ |
| 2 | 2 | 3 | 1/3 | 1/3 | $d^c$ |
| 3 | 1 | 2 | −1/2 | 0, −1 | $L_L$ |

All sixteen weights match. Single replacements give six neutral directed color exchanges and the opposite unit weak exchanges. Unrestricted cross-block replacements also produce twelve directed channels of magnitude $1/3$ or $4/3$. The calculation leaves open why the latter would be absent among light gauge fields. It selects no family number, mass or mixing angle.

## A difference that changes sign at fixed exchange

At a common radius and in a common field normalization, the pure electric monopole pressure is proportional to $Q^2$. This comparison ignores other stresses. Raising the weak slot always adds one unit of charge. The square changes by

$$
 (1-k/N)^2-(-k/N)^2=1-2k/N.
$$

At $N=3$ each single-color pair gains $1/3$ and the full-color singlet pair loses one. The four changes sum to zero with equal response coefficients. For different coefficients $A_i$ multiplying the squared charges the sum is $(A_1+A_2+A_3)/3-A_L$. A repeated electric pattern can therefore give opposite pressure changes in the same geometry. A zero sum across alternative states is an algebraic identity. It supplies no work or pressure balance for one particle.

The cancellation alone cannot count colors. With five slots the multiplicities for $k=1,3,5$ are $5,10,1$ and the changes $3/5,-1/5,-1$ also sum to zero with these weights. The excluded ten-state sector participates. A forward physical derivation still needs the seed and parent response to enforce the representation restrictions and to determine the actual response coefficients.
