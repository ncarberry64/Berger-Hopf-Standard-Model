# Museum content update log

## Four research findings and an audible collision opening — 15 December 2026

The findings index in Exhibit 13 links to the six archived bare ratios in
Matter, the tree-level scale translation in Forces, the neutral coordinate
and phase demonstration in Comparisons, and the conditional two-loop
coefficient from Operation Muon in Magnetism. Three illustrative input pairs
exercise both scale formulas. The phase angles are examples. The original
numerical screens and reference data remain unchanged.

Exhibit 7 starts with an audible edit of Scott Buckley’s “Race The Sun”.
The collision cues were measured again on this recording. The incoming
particles move from the start and meet on the first strong accent at 1.793 s.

## Atlas paths, a rotating hypersphere and Museum Cinema — 14 December 2026

Play All returns from the cosmic web through the proposed common core. The
white sphere resolves into the opening frame. One pass takes 2 minutes 19
seconds. Looping starts enabled unless the visitor prefers reduced motion.
Each slice links to two exhibits. The family, charge, black hole and energy
paths animate individually. White diamonds mark separate examples of energy
transfer. They do not imply a globally conserved energy for the universe.

The 3D view uses a projection of linked Hopf fibers with a separate control
for the nine illustrative layers. Exhibit 14, “What would prove BHSM wrong?”,
lets visitors change hypothetical outcomes for three limited claims.
Scott Buckley’s “Felicity” accompanies the exhibit. The scientific record,
Big Questions and Sources & links move to exhibits 15, 16 and 17.

Cinema plays one narrated pass through the atlas and highlights from every
other exhibit in about 9 minutes 52 seconds. Each chapter uses an excerpt
of its exhibit music from the beginning, with fades and reduced volume
during speech. The 48 synthetic Andrew narration clips are bundled in
public/learn/cinema. Their captions and cue times are in lib/cinema-script.json.
The music and narration controls work independently.

## Shared core, charge and virtual particles — 14 December 2026

In the atlas and poster, three black holes illustrate the BHSM proposal
that every black hole connects to one hypersphere core. A gold line
traces the connection. Both signs of electric charge now share a single
dotted path marked ±. Choose a path above the diagram to isolate it.
Slice 02 adds a virtual particle field illustration to the mode pattern,
close-up and tour. Slice 09 adds a shared-core comparison.

## Play All and hydrogen plasma — 13 December 2026

Exhibit 01 now offers a continuous nine-slice tour. The existing Catalyst
recording drives the animation, captions and timeline from the core to
the cosmic scale. The tour fades out at 2 minutes 19 seconds. Individual
slice controls still work independently. Slice 05 compares water vapor
with ionization in a separate sample of atomic hydrogen. The Plasma
button also opens this comparison directly.

## Animated atlas close-ups — 13 December 2026

Each of the nine close-ups plays a short, captioned sequence. Visitors can
pause, seek, replay, inspect a single stage or move to the next slice.
Reduced motion starts each sequence paused. The exhibit soundtrack continues
independently. Follow water from a bent molecule to a vapor, condensation
and two possible collision outcomes. The last slice moves from the cosmic
web into the proposed BHSM cycle and offers a return to the core.

## Nine interactive slices — 13 December 2026

Select a slice or its label to open a close-up. Explore heat and phase changes
in slice 06 and compare two collision outcomes in slice 07. The two views
share the molecular scale. The poster, visitor guide and classroom exercise
use the new numbering. The three-stop narration retains its overview of the
main scales, with a written note on the two molecular views.

## Scale Atlas and collision opening — 13 December 2026

Exhibit 1 opens on the BHSM Scale Atlas. Its three-stop narrated tour and
printable guide follow the atlas, particle chart and evidence desk. The
welcome water animation and its recording have been retired. The music
control still plays “Catalyst”. Exhibit text now states proposals directly
and retains source credits and scientific limits.

This edition started the approach during the quiet introduction to “Race
The Sun”. The 15 December edit supersedes its opening and cue timings.

## A halo of quiet black holes — 12 December 2026

Exhibit 8 opens with a 54-second animation of one possible galactic history.
Visitors can inspect inclined orbits from above or edge-on, follow stellar
material escaping or returning to the disk, and watch an older remnant merge
with two smaller companions. The illustrated encounters at 38.1 and 41.7
scene seconds follow the first swells of Scott Buckley’s “Solace”. The replay
control restarts the exhibit and its recording together. Selecting a chapter
pauses the scene for inspection while the music continues.

The preprint panel reproduces the four Table 4 brightness scatter values
from [Carberry (2026)](https://doi.org/10.5281/zenodo.25103068). The paper
evaluates lensing at fixed mean gravity and leaves the population history
open. The existing Einstein ring, lens tracker and app remain below.

The seeded emission map is generated by `python scripts/build-galaxy-disk.py`
from the museum directory with NumPy, SciPy and Pillow. The renderer projects
the map on the stellar plane, with separate 3D stars, orbits and ejecta.
The same inputs produced identical WebP bytes in two local builds.

## Top-menu and exhibit links restart together — 11 December 2026

Top-menu and in-exhibit links now restart the destination animation and matching
recording through the shared fresh-visit path. Aliases such as Science exhibits,
Comparisons and Home resolve to their owning exhibit. Explicit links to an
exhibit's opening replay it even when already selected; section links within
the current exhibit preserve playback and reading navigation. Initial deep
links remain silent, and modified, new-tab, external and download links retain
their browser behavior.

After a reset replaces the destination DOM, the requested target is looked up
again and revealed and focused after the active exhibit becomes interactive.
Mute stays set and paused/manual scene state resets with the matching music.

Validation: 166 museum tests, 13 repository museum tests, TypeScript, scoped lint
and the Pages build pass.
Production browser checks cover initial deep-link silence, the Science exhibits
alias, top-menu replay after chapter/music Pause, an onward link from Berger/Hopf
to Forces, Welcome-to-Collisions and Home links at 375 pixels, fresh destination
focus and preserved mute. The same-Welcome atlas link keeps its visit and music
position while revealing the atlas. Independent diff review found no defects.

## Numbered navigation joins the synchronized restart — 11 December 2026

The numbered exhibit links now restart the destination animation and matching
recording together, just like Previous/Next, the dropdown and completed swipes.
Selecting the current number also starts it again, including after a scene
selection or music pause. Mute remains set and keyboard focus stays on the
number. Modified clicks retain normal browser link behavior; content anchors
keep their existing navigation.

Validation: 166 museum tests, 13 repository museum tests, TypeScript, scoped lint
and the Pages production build pass. Browser checks cover a distant numbered jump, repeated
same-exhibit replay, reset after manual chapter selection and Pause, Enter-key
activation with retained focus, mute retention and synchronized opening clocks.
At 375 pixels wide the selected number stays visible with a 44-pixel touch target
and no document overflow. Independent diff review found no defects.

## Dropdown and swipe visits restart together — 11 December 2026

Choosing an exhibit from the dropdown and completing a horizontal swipe now
use the same fresh animation-and-music restart as Previous/Next. Native scrolling
commits only after the final snap, avoiding intermediate recordings and scene
resets during a gesture. A swipe that returns to its starting exhibit and layout
resizing leave playback alone. Programmatic alignment does not restart twice.
Mute remains set, and a revisit clears the destination's manual scene or pause.

Validation: 166 museum tests, 13 repository museum tests, TypeScript, scoped lint
and the Pages production build pass. Production browser checks cover dropdown revisits after scene/music
pause, forward/backward native swipes, snap-back without rewinding, one restart
per completed visit, mute retention and a 375-pixel mobile viewport. Resizing
does not reset playback; the reopened Berger/Hopf animation and audio advance
together from their opening state.

## Fresh animation and music on every Previous/Next visit — 11 December 2026

Previous, Next and the carousel's left/right keys now begin the destination
exhibit again. Its animation clocks, chapter selections, local pause states
and opening controls are recreated together, while the retained audio player
rewinds the correct recording and starts it inside the navigation gesture.
Mute stays set. Other exhibit navigation and within-scene playback controls
keep their existing behavior.

The reset scopes cover all animated exhibits, including welcome, the three
science collection slides, finite inspection holds and the research display.
Fresh independent scientific clocks wait for requested music to start, then
retain their own cadence. Layout observers reattach to recreated slides and
keyboard focus stays on Previous/Next for repeated navigation. Animation
content, scientific inputs, recordings and cue data are unchanged.

Validation: 166 museum tests and 13 repository museum tests pass, along with
TypeScript, lint of every changed TypeScript/JavaScript file and the Pages
build. Production browser checks cover all sixteen recordings in both
directions, paused/manual-state resets, mute retention, mobile controls,
repeated keyboard navigation and advancing media/animation time after replay.

## Natural crest pinch-off and explicit exhibit entry — 11 December 2026

The welcome's water crest gathers a rounded cap before its shoulders close
into a narrow neck. The residual wave drains inside the shrinking attachment,
so the cap meets the waterline continuously. A small final recoil pinches the
bubble free close to the surface. Collision and daughter pops now send stronger
leading and trailing fronts through the same water field that controls bubble
contact. The clear-water view, selected collision and 21-second pace remain.

Start launches the welcome scene and Catalyst together. Exhibits opens the
common-frame tour with Helios, including resuming a previously paused tour.
Welcome pause and scrubbing no longer disable every exhibit's motion.
Previous and Next retain their full labels on phones. Musical and cadence
scenes wait for their requested recording during loading or seeking; the
existing beat, chapter and collision cues, local inspection pauses and
independent scientific clocks remain. The welcome follows media elapsed time
at its authored pace without retiming its stages to musical beats.

Validation: 161 museum tests, 13 focused repository tests, TypeScript, scoped
lint and the Pages build pass. The existing common-frame markup retains five
pre-existing accessibility/link lint findings outside the added start listener.
Browser checks cover cap/neck continuity, collision ripples, Start, paused-tour
entry through Exhibits, Previous/Next, all sixteen recording handoffs, actual
media-backed scene timing and readable mobile controls without overflow.

## Clear-water lifecycle and exhibit music repair — 11 December 2026

The welcome animation uses a bright, low-angle waterline, translucent silver
envelopes and cyan water with changing refracted light. The reference image
informs this original rendering; it is not included as an image asset.
Surface depth is compressed for the view while birth, pinch-off, pilot waves,
the two-body collision and sequential rupture ripples retain their geometry
and 21-second presentation pace. The scientific scope remains unchanged.

Music controls are reachable in the sticky exhibit navigation throughout the
sixteen exhibits. Playback distinguishes temporary focus changes from actually
leaving the page, follows the selected exhibit and allows a failed load to be
retried with Play. Explicit pause, hidden-page and cross-tab ownership guards
remain. Existing song selections, recordings, cues and narration are retained.

Validation: 159 museum tests and 13 museum repository tests pass, along with
TypeScript, scoped lint and the Pages production build. All sixteen local
recordings match their metadata and cue hashes; every deployed MP3 returns
the correct audio length and supports byte-range streaming. Browser checks
confirm all sixteen exhibit-to-track selections, continued playback through
the mobile native picker, intentional Pause and Mute across navigation, and
reachable controls without horizontal overflow at 375 pixels. Clear-water
formation, pilot travel, rupture and return were inspected on desktop/mobile.

## Continuous flowing water and an adventure soundtrack — 28 November 2026

The welcome cycle now takes 21 seconds, about 14% faster than the previous
24-second presentation. The pinch-off, collision rupture, two re-forming muon
envelopes and sequential pops retain their order and shared surface contact.
Broad traveling water waves and drifting, tapered reflections keep the full
surface visibly active between events. Ambient ripple fronts follow the same
water profile throughout the cycle, including after formation.

Scott Buckley’s “Catalyst” replaces “Felicity” for a darker, driving adventure
sound closer to the museum’s other orchestral themes. It plays at its original
speed with the existing coordinated controls. The other exhibit tracks and
Andrew narration recordings remain unchanged. These water shapes and timings
are presentation choices; the existing scientific scope remains.

Validation: 156 museum tests and 13 museum repository tests pass; TypeScript,
scoped lint and the Pages production build pass. Desktop and 375-pixel mobile
previews confirm continuous water, the word-free stage, surface contact,
timeline scrubbing and coordinated Play/Pause with Catalyst at original speed.
Welcome's music cues were remeasured from the delivered recording; all other
cue records and existing audio files remain unchanged.

## Pinch-off, rupture and energy-return ripples — 28 November 2026

The welcome electron now forms above a narrowing neck, pinches free and
settles into its pilot-wave motion. At the electron–positron encounter,
the incoming envelopes compress and rupture before two muon envelopes
re-form. The outgoing envelopes wobble out of round and pop in turn, with
each rupture sending stronger ripples across the water from its location.
The 24-second pace and soundtrack remain.

The surface disturbances visualize the requested BHSM interpretation of
energy released back into the field. Their amplitudes are uncalibrated.
The selected conventional 10 GeV, 58-degree two-body event remains unchanged;
the drawing adds no radiative-energy ledger or physical muon-decay sequence.
The first Andrew narration, captions, printable guide and AI descriptions
now explain the same sequence. Narration clips 02–04 retain their recordings.

Validation: 155 museum Node checks, 13 focused Python checks, TypeScript,
focused animation lint and the GitHub Pages build pass. Geometry checks cover
neck retraction, brief separation and resettling, opaque membranes opening
before they disappear, two distinct re-forming products, sequential pops and
their effect on the shared water surface. Dense continuity and contact review
found no visible jumps or lower-edge contact error. Production browser review
covered neck separation, rupture, reformation, irregular daughters and both
surface returns, plus a 375px phone layout without horizontal overflow.
Music starts and pauses with the scene at its original playback rate. The
updated first narration and all four audio/caption asset checks pass.

## Electron birth, matched waves and a collision — 28 November 2026

The welcome now runs in 24 seconds. Shared surface waveforms feed the rogue
crest and its narrowing electron envelope; the pilot-wave section remains.
The newborn electron enters the existing electron–positron collision
demonstration, producing a negative and a positive muon. The chosen 10 GeV
center-of-mass energy and 58-degree angle reuse the conventional two-body
kinematic calculation and reference masses. The output follows that ledger,
with no third generic daughter or physical muon-decay claim.

The birth, pilot waves and water projection remain conceptual BHSM imagery.
The closing ripples are a visual reset, not a calculated inertia transfer.
The scene stays word-free; supporting guides and the first recorded Andrew
tour stop identify the selected collision and its scope. Narration clips
02–04 and the soundtrack retain their recordings.

Validation: all 155 museum Node checks and 13 focused Python checks passed,
along with TypeScript, focused animation lint and the GitHub Pages build.
The geometry checks cover shared crest/water sampling, continuous pinch-off,
surface contact and the two outgoing paths. Collision checks cover charge,
mass shells, four-momentum and reuse of the selected event. Production browser
review covered crest formation, pinch-off, collision, products and reset on
desktop and a 375px phone layout, without horizontal overflow. Music starts
and pauses with the scene at its original playback rate; the collision link
opens the matching exhibit. All four narration assets and captions validate.

## A simple pinch-off on one water surface — previous revision, 28 November 2026

The welcome cycle now takes 36 seconds. A rogue wave gathers thickness at
its upright peak, rounds into a bulb and narrows at the neck until the bubble
pinches off. The previous curling and twisting silhouette is removed.
Every bubble remains supported by the same visible water plane, with a
contact dimple and spreading surface ripples as it moves, collides or pops.
The water uses calm, rounded ripple fronts inspired by the supplied droplet
reference. The stage stays free of drawn labels and pointer lines.

The soundtrack retains its original playback speed. Existing narration
already describes crest pinch-off and surface contact, so its recordings and
transcript remain unchanged. The guide, AI retrieval descriptions and
animation-evidence record now describe the simpler formation and 36-second
viewing pace. These shapes and timings remain conceptual presentation
choices, without a calculated fluid law, inertia transfer or decay rate.

Validation: all 150 museum Node checks and 13 focused Python checks passed,
along with TypeScript, focused animation lint and the GitHub Pages build.
Geometry checks cover the upright gathering contour, continuous neck closure,
surface contact, incoming entry from outside the view and the parent-to-daughter
handoff. Production browser review covered formation, collision, daughters,
popping and coordinated music playback on desktop and a 375px phone layout.
The production preview had no horizontal overflow or new console errors.

## Flowing water and a faster, responsive presentation — previous revision, 28 November 2026

The welcome surface now reads as flowing water. Its rogue crest curls before
narrowing and closing into a bubble that continues to ride the surface.
Collision and daughter pops send more prominent ripple fronts across the
water. The seven-stage cycle takes 64 seconds, 1.5 times the previous
presentation speed; it remains independent of the soundtrack. Visitors can
pause or scrub to inspect formation, contact and the return to ripples.

The museum now uses one vertical document scroll. The active exhibit sets
the page height, the header and exhibit navigation stay together, and music
controls follow the content without covering it. Header links wrap at narrow
widths and internal links reveal their exhibit below the sticky navigation.
The visual theatre retains its simple playback controls and
accessible descriptions. Scott Buckley's “Felicity” continues at its original
playback speed. The first narration and transcript remove the earlier
description of a "slower" cycle; the other three recordings retain their
existing audio. The teacher guide, AI retrieval descriptions and animation-evidence
record now describe the water, curl, ripple fronts and 64-second viewing pace.

The fluid appearance and stronger ripple fronts remain illustrative choices.
They supply no fluid-dynamics solution, physical energy transfer, measured
lifetime or decay-rate prediction.

Validation: 149 museum Node checks, 13 focused Python checks, TypeScript,
focused animation/layout lint and the GitHub Pages build passed. Production
browser checks covered all 16 exhibits at 375, 768 and 1366 pixels wide
(48 layout checks), with no horizontal page overflow or nested vertical
scroll. Deep links, expanded tour content, crest formation, collision,
water-clipped pop ripples and coordinated music playback were also checked.
The production preview reported no browser errors or warnings. Earlier
entries below record the behavior and checks of their own revisions.

## Fluid crest formation and a clear theatre — previous revision, 28 November 2026

The welcome parent bubble now takes shape from the visible rogue-wave
surface itself: one connected fluid boundary rises into a cap, narrows and
closes into the membrane. The formation is shown as a changing interface,
with the resulting bubble remaining in contact with the rippled surface.
This visual construction remains a BHSM analogy, not a solved fluid or
particle-formation law.

The theatre removes its drawn words, pointer lines, headings, phase buttons
and changing phase explanation. Play/Pause, Restart and a visually unlabeled
timeline remain. The timeline and SVG retain accessible names; the tour,
printable guide and source record provide the explanation and claim scope.
The seven-stage, 96-second cycle remains independently timed.

The welcome soundtrack changes to Scott Buckley's “Felicity,” a moderately
livelier recording used at its original playback speed under CC BY 4.0.
The other exhibit tracks retain their selections. The music change does not
alter the lifecycle clock. [Recording and license](https://www.scottbuckley.com.au/library/felicity/).

Validation: 147 museum Node checks, 13 focused Python checks, TypeScript,
focused lint and GitHub Pages static export passed. Geometry checks cover the
surface-origin contour, attached endpoints, narrowing neck, continuous
membrane handoff and non-crossing branches. Desktop and 390px phone browser
review covered crest formation, collision, popping, accessible controls and
coordinated music playback. The production preview used the repository
subpath, had no horizontal page overflow on the phone and reported no browser
errors or warnings.

## Surface contact and the slower bubble cycle — previous revision, 28 November 2026

The welcome lifecycle now follows the requested surface-and-bubble picture:
overlapping ripples reinforce into a rogue wave, a crest pinches off into a
bubble whose base stays in contact with the rippled surface. Pilot-wave
patterns pass through and around it as it rides the surface. A second bubble
arrives; the pair compress, deform and rebound at their collision. Unstable
daughter bubbles wobble, flatten and pop directly into surface ripples.
Shading, translucency and deformation give the fluid scene depth while the
contact remains visible. Seven selectable stages are Ripples, Rogue wave,
Separation, Pilot waves, Collision, Daughters and Return. They form one slower
96-second illustrative loop, with more time to read separation, collision
and popping; that duration is presentation timing, not a physical clock.
The welcome starts paused. Its Play control starts the animation and the
exhibit's music together. While narration plays, an existing soundtrack is
reduced to 18% of the visitor's selected volume; ending or pausing narration
restores that volume. The narration controls use Play and Pause.

The spreading return pattern represents the author's proposed return of
residual inertia to the surface. No inertia or energy transfer is computed,
and no particular particle, interaction channel, conservation ledger or
pilot-wave dynamics is established by the drawing. The sequence supplies no
decay rate, lifetime, branching probability or quantitative prediction.

The first tour stop and its recorded narration, captions and printable
transcript follow the new cycle. The AI guide, exhibit review, classroom
claim card and animation-evidence record use the same conceptual scope.
The seven-slice atlas, family paths, molecular-handedness distinction and
electric-charge threads retain their existing content.

Validation of this surface-contact refinement: 144 museum Node checks,
13 focused Python checks, TypeScript and
the GitHub Pages static export passed. Browser review covered distinct cycle
stages, desktop and 390px phone layouts, combined music playback, narration
pause/resume, and returning to the welcome exhibit. The production preview
used the repository subpath and reported no browser errors or warnings.

## Public visitor tools — 28 November 2026

The welcome now offers an optional four-stop, roughly three-minute tour and
separate paths into the scale atlas and the evidence. Its transcript remains
available without audio; male narration is visitor initiated and stops
when the tour closes or the visitor leaves. During narration, existing music
continues at 18% of the selected volume, which is restored afterward. The
welcome still contains only one animated scene.
Four locally served Microsoft Andrew natural male narration clips provide a
consistent voice across browsers, with synchronized visible captions and MP3/VTT
downloads. Recording provenance, text and hashes are retained alongside them.
An explicitly selected male device voice remains an optional fallback.

The atlas has a standalone printable SVG poster and a share link with a manual
copy fallback. A self-contained classroom guide supplies the narration, a
20-minute activity, evidence worksheet and teacher notes. The new evidence
guide explains established reference science, scoped calculations, historical
screens and proposals, then links to reproducible comparisons, source records
and the dated open research register. Its visitor-edition date does not advance
the dates or status of the linked scientific results. Nested tour and atlas
links open the correct exhibit and retain their shareable fragment.

The atlas also traces three conceptual family paths into the Standard Model
slice. Ordinary atomic matter follows the up/down/electron route; the heavier
charged family members end before that slice, while neutrinos retain their
separate status. At molecules a distinct fork depicts mirror-image handedness,
without equating chirality with generation or electric charge. Positive and
negative charge threads connect charged particle/constituent sites and bypass
neutral particles; their continuation through higher slices denotes charged
constituents rather than net charge of whole objects. View controls separate
family paths and charge threads when needed.

## Welcome lifecycle and scale atlas — 28 November 2026

The first 28 November welcome revision replaced its linked-fiber and Children of BHSM animation
cluster with one particle lifecycle: excitation, organization, propagation,
and an illustrative decay event with outgoing daughter excitations. That
four-stage presentation is superseded by the bubble cycle above. Playback,
phase selection, restart and a scrubber share the museum's motion preference;
the scene clock stops while offscreen. The sequence is conceptual and supplies
no identified decay channel, lifetime, rate or branching ratio.

A static seven-slice atlas sits below it, ordered upward from hypersphere
core, excitations/moiré modes, Standard Model, periodic table, molecules,
planets and stars, to cosmic structure. Selectable descriptions explain each
level; the Standard Model chart groups quarks, leptons, gauge bosons and Higgs.
The established particle framework and the proposed BHSM connections retain
their distinct status. The existing 16-exhibit sequence and soundtrack remain.

Validation: 129 museum Node checks, TypeScript, the focused Python cosmic
exhibit check, and production static export. Browser review covers desktop
and 390px phone layout, phase selection, pause, the scale selector and white
sphere. A split SVG title initially caused a hydration mismatch; rendering it
as one text value resolves it. Static export guards retain the new welcome
content and reject the retired welcome animation containers.

## White-hole sphere refinement — 28 November 2026

The original cosmic cycle now shows its white-hole event as a solid, luminous
white sphere against a dark surround. This replaces the full-frame white
rectangle, preserving the sphere's scale and the simultaneous transition at
the existing stage boundary. The small cosmic-cycle diagram in the questions
exhibit follows the same convention. Gentle shading describes shape only;
neither a temperature gradient nor an exterior to the cosmos is implied.
Stage timing, pause controls and the proposed status of the cycle are unchanged.

## Envelope interpretation correction - 11 November 2026

The lifecycle now follows Norman's 10 November clarification: a propagating
excitation is the lowest envelope regime; an ordinary envelope is not full
encapsulation. All three can exhibit mass in a given environment in this
interpretation. The display supplies neither a mass value nor a spectral gap.
The dated clarification records the superseded sentence and links its source;
the October amendment and download remain unchanged. Adjacent scene labels,
review text and AI navigation follow the same distinction. Tour timing,
scientific outputs and the physical-prediction registry are unchanged.

## Music and cosmology presentation — 23 October 2026

Collision contacts follow measured attacks in `Race The Sun`, keeping their
approach and outgoing reveal while the reading hold absorbs the score's
variable spacing. Blackhole Tracker now uses `Solace`; its lensing view and
illustrative epoch playback follow the measured soundtrack, while positions
at each observer year remain calculated from the same forward model.
Comparisons run twice as fast, using eight measured beats per entry.

The original cosmic cycle shows one white shared core among dark black-hole
entrances. At that revision, heat death turned the whole scene uniformly white
in one frame (superseded by the 28 November sphere refinement);
the separate heat-death stage is removed. R1 globes now deform with the same
normalized signed field used for their colors: cyan outward, gold inward,
zero round. This displacement is illustrative, not a computed physical metric.
Music paces the exact saved epochs without changing matrices or scientific
readouts. Exhibit 3's piano-note chapter cues remain unchanged.

## Blackhole Tracker · researcher access — 22 October 2026

Added an independent Blackhole Tracker exhibit after Collisions, with the same
instrument panels, shared motion/visibility controls, review statement, source
links and open-review question as the existing collection. The 15-slide deck,
numbered destinations and static AI index follow the same visitor order.

The browser computes noise-free point-lens image pairs, their magnification
ratio and delay for three declared synthetic sources and a 2015–2025 moving
center. A time scrubber, exact observer-year buttons, mass-input control,
pause/play and enlarged center track explain what changes in the optical
response. Reduced-motion visitors can inspect every state manually. The mass
control is a supplied forward-model input, not an estimate; the Einstein circle
is an angular lens scale. BHSM same-potential interpretation, conditional R1
status and the boundary/core/horizon distinctions are visible in the exhibit.

Visitors can download the exact reviewed product source ZIP or wheel directly
from the Museum, read the installation guide and pinned manuscript, and follow
the complete load/validate/fit/export/replay path on their own computer. Both
license notices and the distribution hashes accompany the downloads. The
Museum does not host an inference service or upload measurements.

The new calculation checks preserve the exact nearby-motion inputs and verify
all nine source/epoch rows against the pinned product forward engine. They also
check the lens equation, allowed input range and the exact reviewed download
hashes. No product source, frozen result or calibration campaign was changed.

Two existing cosmology lint findings were corrected without changing its
scientific inputs: the computed canvas has an explicit accessibility rationale,
and the terminal playback freeze is scheduled on the next animation frame with
cleanup. Its terminal observer epoch and explicit replay behavior are retained.

## Phone-first balance, sharing cache and mobile playlist — 30 September 2026

Added a final phone/tablet stylesheet: shorter persistent navigation, a welcome
geometry and entrance button visible without scrolling at 320/390px, legible
body copy, larger touch targets, stacked instruments, and two-column phase
buttons. The numbered strip follows the active exhibit when it moves outside
the phone viewport. Desktop content bounds and side-by-side instruments remain.

The soundtrack now reuses one gesture-activated inline audio element across
both tracks, with metadata-only preloading and retry on a later gesture when
playback is rejected. Existing visibility/focus, cross-tab ownership and manual
pause guards remain. No floating console was introduced. Actual first-click
playback, time progression, automatic transition to the second track and manual
pause were checked in the available browser; hardware
iPhone/Safari and Facebook's in-app browser are not available for direct tests.

The public homepage already served the geometry Open Graph card; Meta's debugger
requires login in this session. Added a versioned copy of the correct image and
a fresh full-museum sharing page at `visit/2026-09-30/`, with its own canonical
and Open Graph URL. It serves the full museum rather than redirecting to the
previously cached homepage. Old Facebook post attachments are outside this
site deployment's control. The exporter verifies both metadata and image size.

Validation: 39 Node checks, 13 museum Python checks, TypeScript, focused lint,
production export, five publication audits, and byte-identical AI regeneration.
Responsive browser checks cover 320, 390, 768 and 1440px with no document-width
overflow. The original correct social image remains available at its old URL.

## Desktop navigation and restored matter motion — 30 September 2026

Restored the rotating mathematical Hopf study beside the family selector in
Exhibit 4, keeping the relative-energy mass explanation and avoiding a claimed
particle-family-to-fiber identification. Added thirteen numbered direct exhibit
links with the active destination marked. Direct links jump immediately so rapid
selections cannot race an unfinished animated journey through other exhibits.

Exhibit 7 now leads with a compact two-column scene and controls on desktop;
the original proposal illustration remains available in an expandable source
panel. The guided historical storyboard advances every six seconds, stops when
offscreen/hidden, respects reduced motion and the museum pause setting, and
pauses on manual selection. This is presentation cadence, not calculated cosmic
evolution. A deterministic one-in-eight sample reduces decorative particles
from 5,200 to 650, invisible filament groups are omitted, and repeated SVG blur
filters are removed. Desktop content is bounded at roughly 1,400 pixels and
the cosmic drawing is capped at 440 pixels high. Phone layouts remain stacked.

Validation: TypeScript, focused lint, 37 Node checks, thirteen museum Python checks,
production build/static export, and all five publication audits pass. Two AI
artifact regenerations are byte-identical; the successful AI handoff is intact.
Browser checks verify restored geometry changes, all thirteen direct destinations
(including rapid selection), guided playback and manual selection, no page-width
overflow at 390 pixels, and bounded media at 1440/1920 desktop widths.

## Claims, calculations and open scientific review — 30 September 2026

Applied the accepted editorial approach throughout the twelve science/record
exhibits: attributed BHSM statements lead, animations and existing numerical
results remain central, and expandable review sections collect source links,
scoped limitations and a concrete reproduction or critique question. The R1
statement surfaces its retained rank-two result at all eight audited post-anchor
epochs; the local-certificate heading names the eight interval-13 cells.
Historical comparisons remain historical screens, with their numerical values
and reference editions unchanged. No numerical match is promoted to an
independently selected physical prediction.

The welcome slide invites visitors to explore claims, inspect calculations and
help test what follows. Sources & links introduces the museum as a living, open
scientific review forum and distinguishes public scrutiny from journal review.
Each review section opens a prefilled GitHub issue draft for the visitor to review
and submit; nothing is submitted automatically. The AI-readable catalog and guide
carry the same statements and review questions.

Validation: 35 Node tests, 13 museum Python tests, TypeScript, focused lint,
production export and all five publication audits passed.
Browser checks confirmed all twelve review sections, correctly scoped issue-draft
links, source links and 390px readability. Existing scientific classifications,
frozen predictions and numerical source files are preserved. Two presentation
tests were updated to verify relocated scope statements in the review sections
instead of requiring the former headline wording.

## Scrollable panels, matter explanation and AI search fallback — 30 September 2026

All three Children of BHSM panels now have matching viewport-relative heights,
independent vertical scrolling, visible scrollbars, sticky headings and keyboard
focus. Structure cards use natural-height columns, removing the molecule card's
stretch to the much taller atom card. The phone layout keeps one structure column.

Exhibit 4 identifies the repeating charged-lepton/neutrino/up-quark/down-quark
family pattern and explains the projected Hopf-fiber animation and family selector.

The AI handoff now supplies ordinary GitHub file pages alongside raw URLs and a
capability-aware BHSM search plan. It directs assistants to use available search,
browsing, connectors or local sources before asking for excerpts, without claiming
access to unread material or changing completion obligations. Clipboard failure
reveals a selectable JSON field and download link immediately beside the button.

Validation: TypeScript, focused lint, 34 Node tests, 13 museum Python tests and
production export and all five publication audits passed. Repeated guide generation
was byte-identical. Desktop
and 390px browser checks covered independent keyboard scrolling, natural molecule
height, example selection and the Exhibit 4 text. Successful-copy feedback was
verified; a controlled denial fixture verified valid, fully selectable fallback
JSON. The automation's virtual clipboard did not expose the browser's successful
clipboard write, so end-to-end paste was not asserted in this run.

## AI handoff and animated particle families — 28 September 2026

Added a “Copy BHSM for AI” button to the welcome slide and Sources & links.
It copies a provider-neutral JSON packet pointing to the public GitHub repository,
current status, claim boundaries, existing definition of done and gate ledger.
The packet asks assistants to read and cite sources, preserve their scope and
report inaccessible material. It creates no new scientific completion criteria.
A manual-copy field and JSON download provide alternatives to clipboard access.
The museum does not host a language model or transmit visitors’ questions.

Added deterministic, public `llms.txt`, `ai/index.json` and `ai/handoff.json`
assets, with all 13 exhibits mapped to scoped summaries and source links.
Generation runs with asset synchronization and static export validates the map.
The guide distinguishes mutable repository sources from dated museum snapshots.

Removed Helium from the atom selector while retaining the Helium-4 nucleus.
Hydrogen and Carbon use explicit identities so their seven- and three-orbital
sets remain correct. Animated family halos now surround all 18 Standard Model
labels; the labels stay fixed and the existing motion/visibility controls govern
the animation. Halos and labels scale to narrow phone cards.

Validation: 34 Node tests, 13 museum Python tests, TypeScript, focused lint,
production build/static export, byte-identical repeated guide generation and all
five publication audits passed. Browser checks verified actual copy/paste of
valid JSON, the manual-copy panel, Hydrogen/Carbon choices, motion/pause and
390px/desktop layouts without page overflow or console errors.

## Orbital densities, matter cycle and large-scale structures — 28 September 2026

Replaced the atom waveform sketches with code-rendered, glowing hydrogenic
probability-density sections inspired by the supplied reference. Hydrogen has
seven selectable orbital views (1s, 2s, 2p, 3s, 3p, 3d and 4f); helium and carbon
offer illustrative occupied-orbital shapes. The view rotates, while the underlying
density stays fixed. Each image has its own brightness and spatial scaling;
many-electron examples are explicitly illustrations rather than full solutions.
The center marker and the two nucleus illustrations have circular outlines.

Matter now cycles solid, liquid, gas and plasma every six seconds on the existing
visibility-aware museum clock. Manual selection holds a state; a cycle control
resumes the sequence. Automatic cycling suppresses live-region announcements.

Removed Earth and Sun from astronomical structures. Added BAO, Laniakea,
the Great Attractor and Shapley alongside the Milky Way and cosmic web.
The BAO scene represents a statistical separation preference, and the attraction
scenes are qualitative rather than survey reconstructions. Source links point to
ESA, ESO and the original Laniakea research paper.

Validation includes exact radial/angular-node checks, symmetric finite density
sections, byte-identical repeated raster generation, and cycle order/hold tests.
TypeScript, focused lint, static export, 31 Node tests, 13 museum Python tests
and all five publication audits passed. Browser checks covered all seven
hydrogen orbitals, the carbon orbital subset, all six cosmic choices, visible
nucleus outlines, automatic cycling/manual hold, global pause, and desktop,
tablet and phone layouts. The rotating image uses a soft aperture to avoid
exposing the square raster edges.

## Selectable structures and quantum illustrations — 28 September 2026

All six structures-across-scales cards now offer independent selections: 18
examples spanning hadrons, nuclei, atoms, molecules, matter and cosmic structures.
Selecting an example changes its SVG, accessible description, explanation and
pressed state. Keyboard activation uses native buttons and selections survive
exhibit navigation.

Proton and neutron views show their distinct valence-quark content with animated,
labeled gluon exchanges. Hydrogen, helium and carbon show waveform packets
inside stationary probability envelopes, including directional p lobes for
carbon. Captions distinguish illustrative phase motion from stationary density
and from classical trajectories. DOE and OpenStax references are linked locally
to those cards. The molecular choices show bent H2O, linear double-bonded CO2,
and a DNA double helix. Each remaining choice also has a distinct scene.

Validation: TypeScript, focused lint, static production export, 28 Node tests,
13 museum Python tests, and all five publication audits passed. The initial
Python invocation from the museum subdirectory failed to import the root tools
package; rerunning from the repository root passed. Browser checks exercised
all 18 selections, unique scenes, matching accessible descriptions, keyboard
activation, pause/resume, and desktop/tablet/phone layouts without page overflow.

## Children of BHSM example showcase — 28 September 2026

Expanded all three welcome-map panels with named examples and explanations.
The foundation cards show a rotating projection of S³ in R⁴, three standing-wave
harmonics, and overlapping hexagonal patterns that produce a changing moiré
pattern. The supplied hypersphere-only statement is explicitly a BHSM proposition.
The six structures cards show a proton, helium-4 nucleus, hydrogen cloud,
vibrating water molecule, four states of matter, and spiral galaxy, with further
examples listed in each card. Standard Model families also have short explanations.

All nine scenes share the existing visibility-aware scene clock and global motion
preference. Animations remain schematic rather than new numerical predictions.
Responsive cards retain the museum palette, slide navigation and soundtrack.

Validation: TypeScript, focused lint, production build/static export, 28 existing
Node tests, 13 museum Python tests, and all five repository publication audits
passed. Browser checks covered 1440px desktop, 768px tablet and 390px phone
layouts, absence of horizontal overflow, pause/resume, and no console errors.

The existing museum now presents the September cosmology results in context,
the ready interval-13 BHSM numerical certificates in the numerical-research
exhibit, and the previously verified museum authenticity corrections.
Exhibit order, styling, motion controls, soundtrack, CMS data and historical
screen values are retained. No new physical particle observable was promoted.

Source inventory, exact snapshots, hashes and exhibit-by-exhibit disposition:
`public/research/museum-update-record.json`.

The R1 environment-to-topography transfer has numerical rank two at eight
audited post-anchor epochs. Spatial-profile selection and microscopic
normalization remain open. The manuscript integration is explicitly labeled
pending full-suite validation at the retained snapshot. Eleven focused
upstream checks passed; this museum update does not claim a completed upstream
full suite.

The Pantheon and DES held-out comparisons are conditional results, not an
established coherent residual. Prospective Gate A/B tests remain separate.
The January animation stays labeled as a historical schematic.

BHSM interval 13 has an eight-cell physical-tube certificate. The subsequent
signed-remainder upper bounds do not certify the sufficient targets; they are
not global kappas or evidence of physical instability. Gate 7 remains open.

## Validation

- TypeScript check and production build passed.
- Six existing interaction/numerical demonstration tests passed.
- Seven unchanged museum regression checks passed against this checkout.
  The old January-only label assertion was superseded by checks for the new
  September/historical-animation labels; its motion, fallback and asset
  requirements were retained and checked.
- All 15 research snapshot hashes verified. The eight saved environmental
  matrices independently reproduce rank two and nonzero matter-only minors.
- All 34 historical ledger entries are retained. CMS, scalar-monitor and
  sandbox JSON values equal the previous Site source. Conventional reference
  values and uncertainties are unchanged; four quantity labels were corrected.
- Local HTTP preview returned 200 with the new content. Browser inspection
  confirmed the cosmology layout and preserved museum navigation.
- BHSM source status, forbidden-claim, frozen-integrity and precision audits
  passed. Its public-readiness audit passed all categories except hygiene:
  five existing oversized research files lack approved size exceptions.
  Those files are not included in this Site or its deployment archive.

The standalone science collection was built twice identically with the
canonical exporter. Frozen scientific code and manuscripts were not modified.

## Animation replacement

The current cosmology exhibit now leads with an interactive four-map R1
realization: specified matter-density and velocity-potential patterns drive
the two topographic components through the retained physical-basis matrices.
Nine discrete frames cover the anchor and eight audited later epochs. Playback
stops at the present reference epoch and can be replayed or stepped manually.
Aligned, independent and zero environmental presets change both the visible
fields and the nine-coefficient output rows. Radiation and initial topography
are zero; all environmental coefficients are chosen illustrative inputs.

Globe colors are normalized per panel to reveal shape. Euclidean coefficient
norms and signed coefficients retain amplitude information. View rotation does
not rotate the physical axis. The fixed S3 slice and explicit quadratic basis
are documented in the exhibit. No observed sky, continuous-interval rank
theorem, physical axis selection or early-Universe realization is claimed.

Four new numerical tests cover source equality, temporal/spatial rank, linear
transfer and the illustrative harmonic basis. Browser controls produce ranks
2, 1 and 0 for independent, aligned and zero inputs; the anchor is rank zero.
The 390px viewport has no page-width overflow. Historical visualizations and
the detailed science text are now disclosures below the new animation.

## Original cosmology exhibit restored — 26 September 2026

Restored the January proposal and full cosmic-cycle animation as a separate, visible cosmology exhibit alongside the R1 realization. Both exhibits have direct links to each other. Original animation controls and scientific context are preserved.

## Force exhibit animation — 26 September 2026

Replaced the force-tree visualization with five coordinated parametric mesh animations inspired by the supplied reference. Selectable strong, electromagnetic, weak, gravitational and common-origin studies retain the museum console and explanatory references. Playback, restart and timeline controls honor reduced motion and offscreen visibility. The animations are explicitly conceptual; the reference image’s electromagnetic-frequency claim for gravity is not promoted as physics. Both cosmology exhibits remain intact.

## GitHub Pages publication — 26 September 2026

Synchronized the public GitHub Pages museum with the reviewed Sites exhibits, including both cosmology sections and the animated Force studies. Updated the static exporter to verify the current exhibit labels and the original cosmology section. Corrected conventional reference labels at their canonical museum data source so the asset synchronization retains them.

Validation: production static export, TypeScript, 10 numerical/interaction tests, subdirectory asset checks, static-browser hydration and Force selection, immutable source hashes, repeated byte-identical asset synchronization, and all five required repository publication audits passed.

## Horizontal exhibits and particle studies — 26 September 2026

The museum now presents twelve full-width slides with native horizontal swiping,
previous/next controls, a labeled exhibit picker, arrow-key navigation and direct
exhibit links. Long exhibit content scrolls inside its own slide. Inactive slides
are inert, reduced motion is respected, and resizing preserves the current slide.
Both cosmology exhibits remain visible in the picker.

The electromagnetic study has a dense yellow cloud confined to its left cone.
Weak-force particles spiral into collisions within the right cone and scatter
as smaller red particles. The common-origin sphere contains a yellow cloud and
surface collisions that produce smaller red dots. These are deterministic visual
analogies without physical rates or scales. The earlier interactive force-line
diagram is restored below the five studies with its qualitative scope intact.

Validation: 13 Node tests, 13 museum Python tests, TypeScript, focused lint,
production build/static export, repeated byte-identical asset synchronization,
and all five publication audits passed. Browser checks covered deep links,
picker/buttons, keyboard and horizontal gestures, desktop/390px layouts,
resize preservation, and the restored force-line controls.

## Children of BHSM and interpretive descriptions — 26 September 2026

Added a responsive, code-drawn Children of BHSM map below the welcome panel:
proposed core/topology, modes and geometry; the Standard Model particle families;
and structures from hadrons to galaxies. Its caption distinguishes proposed
relationships from established categories. The diagram retains the museum palette
and typography and reflows vertically on phones.

Removed particle-color language from the Forces captions and accessible labels.
Electromagnetism now describes limited surface availability associated with the
FSC in the supplied BHSM interpretation; weak motion describes decay. The Aether
node and its selected readout explicitly describe the lack of spacetime support.
The conceptual scope and absence of quantitative calibration remain explicit.

Validation: production export, TypeScript, focused lint, 13 Node tests, 13 museum
Python tests, and all five publication audits passed. Browser checks confirmed
the desktop diagram, no horizontal page overflow at 390px, the Aether readout,
and absence of particle-color wording in the Forces exhibit.

## Soundtrack controls at the exit — 26 September 2026

Moved the soundtrack panel into the final Sources & links slide and removed
its fixed overlay positioning. Audio remains mounted throughout the museum,
with the existing playlist and interaction-triggered playback. Desktop and
390px browser checks confirmed continuous playback across slides and working
play/pause controls. TypeScript, static export, 13 museum Python tests, and
all five required publication audits passed.

## Music starts with the visit — 26 September 2026

The soundtrack now starts from the first accepted click, completed pointer/touch
gesture, or keypress. Playback is requested synchronously inside the gesture;
denied attempts retain the listeners for another interaction. Successful or
manual playback removes the fallback so subsequent navigation respects Pause.
Controls remain on the final slide with no floating panel. Removed the ungated
autoplay attempt so entry and sound begin together on visitor interaction.

Four startup regression tests cover gesture activation, rejected-play retry,
manual-player exclusion, and cleanup. Browser checks confirmed Enter the science,
keyboard activation, continued playback, and deliberate pause persistence.
TypeScript, focused lint, static export, 13 museum Python tests, and all five
required publication audits passed.
# 30 September 2026 — evidence-based motion and visitor responses

- Added a first-page BHSM abstract. Replaced decorative Standard Model rotations
  with selectable charge/spin properties. The Hopf chapter isolates its selected
  fiber and explains S³ in R⁴ versus S⁴; Berger changes the S³ metric.
- Added a source-linked, animated explanation of BHSM's matched-parent
  relative-energy mass definition. Removed the arbitrary family/fiber animation
  association. The muon card has a 3px border and an explanation of the achieved
  local electromagnetic identity and tree Pauli result.
- At the user's request, worked through the muon derivation beyond the status
  flag. `theory/muon_minimum_pauli_readout_20260930.md` derives a minimal Pauli
  linear functional, its required remainder check and the controlled q→0 limit,
  reduced further to one projected soft-transfer scalar derivative.
  Tests agree with the existing form-factor solver and re-evaluate the local
  Ward identity. No quantum-corrected physical muon anomaly was derived: the
  projected renormalized vertex on physical states is not supplied by the
  inspected work. This is an open calculation, not a failed prediction. No
  action, frozen prediction, completion rule or gate is changed.
- Replaced invented force-surface dynamics with QCD/decay explanations,
  inverse-square reference laws and a mathematical S³ projection. Retained the
  historical cosmic cycle as selectable static panels; retained source-driven
  R1, CMS and certificate animations. Added a per-display evidence register at
  `public/research/animation-evidence.md`. Water now bends about the reference
  104.5° angle; decorative nuclear jitter and star twinkling are removed.
- Exhibit 10 replays the exact recorded CMS benchmark medians and highlights
  3.225× versus the vectorized control, with workload and precision limits.
- Review questions in exhibits 1–10 now have answer/evidence fields, a GitHub
  submission draft, existing-response links and a text-file export. Nothing is
  submitted automatically. Removed review panels/questions from 11 and 12.
  Applied “What makes it predictive?” and “Back to the future”.
- The AI clipboard/download packet now embeds eight verbatim source excerpts
  (about 36 kB total packet), with per-file revisions, line ranges and normalized
  SHA-256 hashes. It explicitly answers from these when no browsing is available.
  The static export checks v2 and embedded sources. It cannot enable AI tools.

Validation: 24 Python tests (museum plus Pauli derivation/precision readout),
37 Node tests, TypeScript, focused lint, production static export, deterministic
guide regeneration, and all five publication audits. Browser checks covered
the reviewer draft contents without submitting, ten review panels, reference
properties, single Hopf focus, mass steps at phone width without overflow,
3px muon border, benchmark medians, offline packet contents and copy success,
renamed link, and no console errors. Browser clipboard inspection is virtual;
the success message and packet contents were checked, not a third-party AI's
response. Existing broad lint findings in untouched `cosmology-realization.tsx`
are outside these focused checks.
