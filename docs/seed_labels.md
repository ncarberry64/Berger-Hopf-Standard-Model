# Which distinctions must the geometry support?

[Pattern map](BHSM_SEED_PATTERNS.md) · [Pressure and the pulse](seed_response.md) · [Exact enumeration](../artifacts/systems/seed_patterns.json) · [Methods](../src/bhsm/systems/seed_patterns.py)

## Infer internal relations from the targets

Start from the [saved all-left Weyl bundle](../artifacts/BHSM_aether_hybrid_standard_model_bundle_v15_53.json). Use the exterior-algebra description reviewed by [Baez and Huerta](https://arxiv.org/abs/0904.1556) as an inverse test. A subset of three color slots and two weak slots $(r,g,b,+,0)$ labels a basis vector. Slots have no assigned location on the seed. Even subsets encode the left Weyl fields, including the optional empty singlet. Odd complements give their conjugates. The color pair transforms as an antitriplet and the full color triple as a singlet by antisymmetry.

Assign weights $x$ per color and $y$ per weak slot. The known $u^c$ and $e^c$ hypercharges require $2x=-2/3$ and $2y=1$. The total vanishes. With $c$ occupied color slots and weak bits $p,n$,
$$
 Y=(p+n)/2-c/3,\qquad T_3=(p-n)/2,\qquad Q=p-c/3.
$$

| Field | Color slots | Weak slots | Electric charge | Count |
|---|---|---|---|---|
| $Q_L$ | one | + or 0 | $2/3,-1/3$ | 6 |
| $L_L$ | all | + or 0 | $0,-1$ | 2 |
| $u^c$ | two | neither | $-2/3$ | 3 |
| $d^c$ | two | both | $1/3$ | 3 |
| $e^c$ | none | both | $1$ | 1 |
| optional $\nu^c$ | none | neither | $0$ | 1 |

The minimal count is 15 per family. In a particle convention the charge of an upper or lower partner is unchanged on switching from left to right by toggling the neutral bit, where a right partner exists. Conjugation complements all five slots and reverses charge. This gives a precise target for Norman's opposite spacetime handedness around a common seed. It cannot identify weak chirality with the sign of electric charge.

## Bosons and permissible pairings

* **Gluons.** Replacing one color by another gives six directed exchanges with zero electric charge. Add the two independent traceless diagonal color directions.
* **W and the neutral vectors.** Replacing one weak slot by the other changes charge by one. The two diagonal generators $T_3,Y$ act on the lower Higgs component as $-1/2,1/2$. Their sum leaves it invariant. The [saved scalar Hessian](weak_matching.md) distinguishes a null electromagnetic direction and a broken neutral direction. Physical photon and Z normalization requires the kinetic form. The twelve directed color-to-weak and reverse replacements carry $|Q|=1/3$ or $4/3$. The Standard Model gauge algebra excludes them. Any seed construction that admits every possible slot exchange will overproduce vector channels.
* **Higgs.** A complex doublet contains the charged and neutral components used in this counting. The surviving radial excitation is a scalar. A Higgs component $h$ or its dual contributes one signed slot. For two even fermion subsets, neutrality under the diagonal generators requires that their summed occupancies with that signed slot be equal in all five positions. The total is odd and there are at most nine signed entries, so each slot occurs once after the correction. This gives the invariant color and weak contractions of the allowed pairs.

In detail, choose $h=+$ or $0$. From any even subset flip the other four bits. The original $h$ bit is held fixed, with an empty bit calling for the Higgs and an occupied one for its dual. These two pairing operations commute. They give four squares, each with alternating charged and neutral edges. In the quark squares the corners involve the same color and its complementary pair. There are six component pairs of each quark type and two of each lepton type per copy. Removing the optional neutral singlet leaves 14 of 16 edges. A weak exchange crosses the diagonal between the two singly occupied weak configurations. The other diagonal links two singlets and **has no direct W coupling**. The Higgs pairings count possible invariant terms before choosing the vacuum or coupling strengths. They supply no decay rates.

## The four rows of the saved scalar spectrum

For an ordinary particle let $C=1$ for a quark and 0 for a lepton, $\sigma=1$ for an upper and $-1$ for a lower partner. Then $Q=(\sigma-1)/2+2C/3$. Take $q=k-2j$ from the [saved mode ledger](../artifacts/BHSM_aether_hybrid_flavor_spectrum_v15_54.json). The earlier [boundary operator](../theory/sector_projector_sm_ledger_derivation.md) becomes
$$
 \Omega=(2C-1)q+[-2\sigma+C(1-\sigma)]j .
$$
All rows start at $(k,j)=(0,0)$. The two other entries in each row obey the same compact relation $\Omega/3=3C-\sigma$.

| Row | Second $(k,j)$ | Third $(k,j)$ | $\Omega$ on both | $(K,q^2)$ for both |
|---|---|---|---:|---|
| N | (3,0) | (3,1) | −3 | (15,9), (15,1) |
| E | (5,2) | (9,3) | 3 | (35,1), (99,9) |
| U | (6,0) | (10,1) | 6 | (48,36), (120,64) |
| D | (6,3) | (8,2) | 12 | (48,0), (80,16) |

A change from lower to upper gives $(\Delta Q,\Delta\Omega)=(1,-6)$ away from the origin. Changing from lepton to quark at fixed weak position gives $(2/3,9)$. The second change is a comparison, with no associated Standard Model gauge vertex. Both rules for $\Omega$ fail at the shared origin. These are coincidences of the selected slots. In particular the extra down-sector term needs an independent origin.

On the half-lattice $q\ge0$, solving the four lines gives N $(3,j)$ for $j=0,1$, E $(5+4n,2+n)$ and U $(6+4n,n)$ for integer $n\ge0$, and D $(6+2n,3-n)$ for $n=0,1,2,3$. Even here only the neutral line exhausts its excited candidates. On D the proxy is $48+28n+(16a^2-12)n^2$, so the first two are strictly cheaper than all later candidates exactly for $a^2>5/16$. This does not truncate the other sectors or prove a three-generation spectrum.

With $K=k(k+2)$ and $x=a^2-1>-1$ write $\lambda=K+xq^2$. The four reference slots coincide for every stretch. The exact search of all pairs finds 12 additional stretch values at which some slots coincide, including $x=0$ where N1 and N2 coincide and U1 and D1 coincide. Two identities hold for any one common stretch,
$$
 2(\lambda_{U1}-\lambda_{D1})=9(\lambda_{N1}-\lambda_{N2}),\qquad
 3(\lambda_{U2}-\lambda_{D2})-4(\lambda_{U1}-\lambda_{D1})=120 .
$$
Thus one family spectrum times a constant per sector cannot reproduce the bare relative responses of both quark rows. A single varying environment can still act on different modes.

## Work backward from daughters

Consider the 12 family slots and $W^+$, treating antiparticles as negative for an additive quantity and neutral self-conjugate vectors as zero. Charged vertices require $U_i-D_j=W^+$ and $N_i-E_j=W^+$. At paired indices there are seven free additive directions. Allow all pairs and subtract equations sharing an index. Each row must then be constant. Two remaining constraints leave just three independent directions, spanned by electric charge, baryon number and lepton number in this restricted counting. This assumes the indicated vertices and a lepton-number assignment. It gives no global conservation theorem for other interactions. For instance $t\to b+W^+$ and $\mu^-\to e^-+\bar\nu_e+\nu_\mu$ respect the charge sums. Family mode indices need not add. Kinematics and matrix elements decide which daughters occur.

## How complicated must one charged exchange be?

Use a single **scalar multiplication** profile for the W⁺ comparison on both pairs of rows. This tests the [Hopf overlap idea](BHSM_HOPF_PHASE_FLAVOR_CROSS_GRAM_V14_34.md) in the [orientation shown](seed_response.md). A term $(\ell,p)$ connecting lower $d$ to upper $u$ needs
$$
 p=q_u-q_d,\quad
 \max(|p|,|k_u-k_d|)\le\ell\le k_u+k_d,\qquad \ell\equiv p\pmod2 .
$$
At each signed $p$ sort the allowed intervals by increasing right endpoint. Choose that endpoint whenever the last choice misses the interval. Moving any first feasible point to the earliest right endpoint cannot uncover another interval it covered. Repeating gives the exact minimum for these necessary conditions. A nonzero determinant requires a complete matching. Enumerate all $6\times6$ matching pairs and minimize their joint cover. For every direct entry take the cover of all 18 intervals.

| Target | Minimum distinct $(\ell,p)$ | Determinant on UD | Determinant on NE |
|---|---:|---:|---:|
| Full rank in each pair of rows | 4 | $1/90$ | $-8/735$ |
| Every entry nonzero and full rank | 12 | $-23/9828$ | $-103/8820$ |

These bounds are attained. Take $(0,0),(6,0),(6,6),(4,4)$ and for the second case also $(8,-4),(10,8),(2,2),(6,-2),(3,3),(3,1),(9,-3),(5,-1)$. Use coefficient one for each unnormalized $D^{\ell/2}_{p/2,p/2}$. Product expansion gives the square of the Clebsch–Gordan coefficient coupling $(k_d/2,q_d/2)$ and $(\ell/2,p/2)$ to $(k_u/2,q_u/2)$. The builder sums these exact numbers. Rescaling the basis preserves the zero pattern and rank. The examples do not give unitary mixing matrices. The minima count harmonics in this one direct scalar comparison. A vector current, intermediate paths or a change of basis can alter them.
