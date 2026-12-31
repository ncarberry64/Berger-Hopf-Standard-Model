# How many seed geometries does BHSM need?

[Whole system](BHSM_SYSTEM.md) · [Previous pattern map](BHSM_SEED_PATTERNS.md) · [Family motion](seed_motion.md) · [Local response proof](seed_local.md) · [Checks](../artifacts/systems/seed_minimum.json)

**The saved results require two different responses along a matter line. They do not establish two different physical seed shapes.** An excitation carrying color can change which color it carries. None of the admitted single-fermion interactions removes that distinction altogether. A colorless lepton occupies the other group. The parent's action on the pure-energy geometry would have to explain why the same basic shape can enter both groups, or why it takes different shapes to do so.

Norman P. Carberry's premise is that only the spacetime present between the features travels with the excitation. The seed and the differential around it have different roles. The [return calculation](BHSM_CARRIED_SUPPORT.md) gives a way to track the carried part. It does not map a spatial gap to a color, weak direction or wave. This study therefore counts what the response has to do, keeping its distinct mathematical descriptions separate.

| What is minimized | Smallest result in the stated class | What the count means |
|---|---|---|
| Initial particle labels with gauge and Higgs interactions along a single fermion line | 2 | One color-carrying and one colorless representative per family before mixing |
| Extra distinction to select the archived modes on the four candidate lines | 1 binary distinction | Upper versus lower weak position already suffices |
| Common real wave acting inside all four retained triplets | 5 harmonic pairs | Every triplet must connect internally by repeated steps in the displayed basis |
| Local probability-preserving exchange with all entries nonzero in fixed modes | 19 complex components with separate maps, 30 with a single shared map | Width of the internal response at each point in a particular model |

These numbers count different things. They cannot be added to obtain a particle count. None counts physical holes, extra spacetime dimensions or new species. The number of bare seed shapes is undetermined because the map from a bare shape and its environment to these responses is still missing. Giving both matter sectors the same unseen seed label, or assigning distinct labels to them, changes none of the computed quantities.

![A common five-component wave connects each saved triplet](../artifacts/systems/seed_minimum.png)

**Follow-up.** The [flow study](BHSM_SEED_ROUTES.md) tests a common opening and shows how two motions can produce identical projected transport with different pressures.

## Work backward from the allowed particles

Use the [saved five-slot labels](seed_labels.md), an instance of the [exterior-algebra representation](https://arxiv.org/abs/0904.1556). For particles, complement the all-left singlet records to obtain the ordinary right partners. In each row the color part is one of three individual colors or the determinant of all three, which is colorless. The weak part is $+$ for upper left, $0$ for lower left, both for upper right, and empty for lower right. The colorless upper right corner is omitted in the minimal theory.

1. Exchange adjacent colors along $r\leftrightarrow g\leftrightarrow b$.
2. Exchange $+\leftrightarrow0$ on singly occupied weak slots only.
3. Toggle the neutral slot for the neutral Higgs pairing when the other endpoint exists. The charged scalar pairing follows by weak rotation of the doublet.

Closing those moves from one up-type left quark reaches twelve components. Closing from one charged left lepton reaches three. The optional neutral singlet makes four. Color representation is invariant under these moves, proving the two-start lower bound. The independent enumeration recovers the saved neutral Higgs edges. Omitting color, weak exchange or the scalar gives four, four or five components respectively in the minimal graph. Hypercharge also acts, though a diagonal action creates no edge. Conjugation supplies antiparticles as a representation operation. The graph does not make an electron turn into a positron. Pair creation, bound states and multi-particle collisions are outside this one-line count.

Three copies give the familiar 45 left-Weyl component labels in the minimal target. Reaching all copies from one starting pair additionally requires family communication. A full neutrino propagation model goes beyond the minimal massless assignment. There is no inference here of which neutral slot is which weak flavor.

### Where the bosons enter

In the restricted class of single matrix-unit exchanges with their adjoints, the two color links are the minimum connecting three slots. Their commutators generate the third link and two traceless diagonal directions, giving eight gluon directions. The weak link and its adjoint generate three weak directions. All these commutators have zero trace in each block. One independent relative diagonal, proportional to $(-2,-2,-2,3,3)$, supplies hypercharge. The [matrix closure](../src/bhsm/systems/seed_minimum.py) gives dimension 12. Adding a direct color-to-weak replacement generates dimension 24, including unwanted directions.

The charged weak pair gives W⁺ and W⁻. The lower Higgs direction leaves $T_3+Y$ fixed, distinguishing the photon from the broken neutral Z direction as in the [previous weak calculation](weak_matching.md). The radial scalar is the Higgs channel. These are representation constraints on any proposed electromagnetic, weak, strong and scalar responses. A gauge connection, its dynamics, spin, couplings and the vacuum still require physical input. No assumption that every boson is a separate enduring knot enters this count.

## Why a single size test fails

Keep the previous [four candidate lines](seed_labels.md), orientation $q=k-2j\ge0$, and the common origin. On the up line the second excited state is $(k,j)=(10,1)$. The same point is the **next unwanted state** on the down line. Every acceptance test depending only on $(k,j)$, its winding or its Berger cost must make the same decision twice. Even a color flag cannot help, since both are quarks.

One binary distinction suffices on these lines. Let $b=0$ on an upper weak partner and $b=1$ on a lower partner. Retain $k+b\le10$. The largest retained score is 10. The first excluded scores on down, charged-lepton and up lines are 11, 14 and 14. The neutral line ends on its own. Later charged-lepton and up candidates increase, and the final down candidate is also outside. This is a separating rule read backward from the saved list. The action has yet to select a band, the orientation, the four candidate lines or a direction of weak symmetry breaking. A cutoff on these few lines says nothing about all omitted states of the full operator.

## Go forward through one response

The [wave calculation](seed_motion.md) connects all four triplets with a single real profile projected into each triplet before time evolution. At any sufficiently small positive pulse its relative rotations allow all entries and a nonzero phase-sensitive quartet in each pair. This is a constructive possibility, with no observed mixing data or fitted times. The [local calculation](seed_local.md) shows exactly how wide a pointwise response must be if the saved individual modes themselves are the propagation states. It implements the wave's two unitary maps in that class. The earlier direct four- and twelve-harmonic counts concerned a different operator.

**Where the construction stops.** A positive scalar pressure cannot give different overlaps to the locally normalized columns. Even the best possible family exchange leaves a nonzero mismatch between the two sides of the saved kinetic operator. Solving backward for the [least additional response](seed_motion.md#can-the-parent-use-the-same-adjustment-everywhere) shows that, with the pulse phase fixed, the mean shift between upper and lower partners must depend on color. Even granting separate shifts leaves a family-dependent mismatch. The family pulse is supplied for this test. It has yet to be generated by the moving parent. Nothing here derives a spacetime pulse frequency, charge, spin, absolute mass, physical mixing matrix, collision probability, confinement or a value of the fine-structure constant.

**Next physical test.** On the same returning geometry compute the transport term that couples upper to lower modes. Check the [required operator difference](seed_motion.md#what-must-the-parent-supply) and the flux of the actual carried spacetime through one forward cycle. Require one common normalization, check the unused directions for leakage, and ask whether changing the surrounding flow at fixed bare shape changes its color response. This would discriminate common geometry from distinct seeds. Selecting a new wave independently for each particle would leave that question unresolved.

## Replay

The [builder](../scripts/bhsm_seed_minimum.py) reads the existing particle and weak results by digest. The old spectra, mass rules and prediction files remain unchanged.

```sh
python scripts/bhsm_seed_minimum.py --check
python scripts/plot_bhsm_seed_minimum.py --check
python -m pytest -q tests/test_systems_seed_minimum.py
```
