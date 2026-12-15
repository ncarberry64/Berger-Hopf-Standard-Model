'use client';
/* oxlint-disable next/no-html-link-for-pages -- Research links open static Markdown files. */

import {
  useId,
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  type CSSProperties,
} from 'react';
import { AtlasTour } from './atlas-tour';
import { AtlasHypersphere } from './atlas-hypersphere';
import { slides } from '../lib/museum-slides.mjs';
import { deeper, pathNotes } from '../lib/atlas-links';
import { cinemaEvent } from '../lib/cinema';
import { startAtlasTour, type AtlasTourSession } from '../lib/atlas-tour';
import {
  ChargeConnections,
  CoreConnection,
  EnergyConnections,
  Pulse,
  SharedCoreCloseup,
} from './atlas-connections';
import { VirtualFieldBand, VirtualFieldCloseup } from './atlas-virtual';
import { PlasmaCloseup } from './atlas-plasma';
import { AtlasFilm, AtlasNotes } from './atlas-film';
import { atlasFilms } from '../lib/atlas-motion';
import { ZoomIn, X, Play, Pause, Orbit, Clapperboard } from 'lucide-react';
import {
  ClusterCollision,
  MolecularProcesses,
  ThermalWater,
} from './atlas-molecules';

const layers = [
  {
    name: 'Hypersphere core',
    short: 'Core → fields',
    color: '#ffbc77',
    views: [
      [
        'Core',
        'BHSM places the common core beneath the field description. The rings are a schematic of that idea.',
      ],
      [
        'Field',
        'The highlighted wave represents an excitation on the spacetime side of the proposed connection.',
      ],
    ],
    category: 'BHSM proposal',
    description:
      'The proposed common core underlies the possibility of excitations on spacetime fields. It is the foundation of this conceptual map, not a tiny object assigned a physical diameter.',
    detail:
      'BHSM does not assign ordinary distance, elapsed time or a particle trajectory inside the core. The field excitations belong to the spacetime side of the proposed correspondence.',
  },
  {
    name: 'Excitations & modes',
    short: 'Moiré organization & virtual particles',
    color: '#ff968a',
    views: [
      [
        'Aligned',
        'Two identical sets of rings overlap. Their crests coincide.',
      ],
      [
        'Offset',
        'Separate the centers and watch the spacing between overlapping rings change.',
      ],
      [
        'Wider offset',
        'The crossing pattern changes again. The moiré pattern illustrates how a larger structure can emerge from repetition.',
      ],
      [
        'Virtual particles',
        'The gold flecks represent the virtual particle field in the BHSM picture. They illustrate a proposed vacuum response.',
      ],
    ],
    category: 'Proposed BHSM modes',
    description:
      'Overlapping excitations form a moiré pattern. BHSM uses the pattern to illustrate modes and the gold flecks to picture a virtual particle field.',
    detail:
      'In quantum field theory, virtual particles appear as internal lines in diagrams used to calculate interactions. They cannot be detected individually. The BHSM illustration does not derive the three particle families.',
  },
  {
    name: 'Standard Model',
    short: 'Fundamental particles',
    color: '#71e5eb',
    views: [
      [
        'Family I',
        'Up and down quarks and the electron supply ordinary atoms. The electron neutrino carries no electric charge.',
      ],
      [
        'Family II',
        'The charm and strange quarks share this generation with the muon and its neutrino.',
      ],
      [
        'Family III',
        'The top and bottom quarks share this generation with the tau and its neutrino.',
      ],
    ],
    category: 'Established particle framework · BHSM connection conditional',
    description:
      'Quarks, leptons, interaction bosons and the Higgs occupy one slice of the larger BHSM picture. The chart beneath the atlas also shows the shared bosons.',
    detail:
      'BHSM conditionally reproduces the Standard Model matter and gauge ledger under stated assumptions. This scale map is not a first-principles derivation of the Standard Model.',
  },
  {
    name: 'Periodic table',
    short: 'Atoms & elements',
    color: '#bda7f5',
    views: [
      [
        'Hydrogen',
        'One proton identifies hydrogen. A neutral hydrogen atom has one electron.',
      ],
      [
        'Carbon',
        'Six protons identify carbon. Its bonding arrangements form the backbone of many complex molecules.',
      ],
      [
        'Oxygen',
        'Eight protons identify oxygen. Two hydrogen atoms can bond with one oxygen atom to form water.',
      ],
    ],
    category: 'Established organization of matter',
    description:
      'Quarks bind into nucleons; nuclei and electrons form atoms. Elements are organized by atomic number in the periodic table.',
    detail:
      'The first-generation constituent route continues here: electrons and up/down quarks build ordinary atoms. The heavier-family routes stop before this slice; muonic and other exotic atoms are outside this ordinary-matter view.',
  },
  {
    name: 'Molecules',
    short: 'Bonds, handedness & plasma',
    color: '#96dfb1',
    views: [
      [
        'Mirror pair',
        'Four different groups surround the center. Compare the two arrangements across the vertical mirror.',
      ],
      [
        'Left',
        'On the left, the cyan group points outward to the left. The filled wedge comes toward you.',
      ],
      [
        'Right',
        'The cyan group now points right. The dashed bond still points away. Rotation alone cannot superimpose this pair.',
      ],
      [
        'Plasma',
        'Energy frees electrons from hydrogen atoms. The gold ions carry positive charge. The blue electrons carry negative charge.',
      ],
    ],
    category: 'Molecules and ionized gases',
    description:
      'Water vapor contains neutral H₂O molecules. For comparison, the plasma view shows a separate sample of hydrogen gas with free electrons and positive ions.',
    detail:
      'The white fork on the atlas shows how some molecules can have two mirror-image forms. This property is called molecular handedness. Water itself has no handedness.',
  },
  {
    name: 'Thermodynamics',
    short: 'Heat & changes of state',
    color: '#ffb582',
    views: [
      [
        'Liquid',
        'Molecules stay close and continually exchange neighbors. Dotted lines suggest attractions between molecules.',
      ],
      [
        'Evaporation',
        'Some molecules leave the liquid. Adding heat helps more molecules escape.',
      ],
      [
        'Vapor',
        'The same nine H₂O molecules are now far apart. Remove heat to help them condense back into liquid.',
      ],
    ],
    category: 'Molecular matter · heat and phase',
    description:
      'Follow nine water molecules as vapor condenses. Each red oxygen stays bonded to two white hydrogens. Choose Liquid, Evaporation or Vapor to explore the reverse change.',
    detail:
      'Heating can raise the temperature or supply energy for molecules to separate. During condensation, attractions draw them together and they release energy to their surroundings.',
  },
  {
    name: 'Inertia',
    short: 'Collisions & clustering',
    color: '#a9a0ff',
    views: [
      [
        'Approach',
        'The single molecule travels at 5v. The four-molecule cluster starts at rest. The arrows show velocity.',
      ],
      [
        'Rebound',
        'In an elastic collision, the molecule rebounds at 3v and the cluster moves forward at 2v. Total momentum stays at 5mv.',
      ],
      [
        'Combine',
        'If they stick, all five move together at v. Some energy of relative motion goes into internal motion or the surroundings. The H₂O molecules remain intact.',
      ],
    ],
    category: 'Molecular matter · motion and momentum',
    description:
      'A water molecule meets a cluster four times its mass. Each gives the other an equal and opposite impulse. The lighter molecule changes velocity four times as much.',
    detail:
      'Inertia sets the response to an impulse. Attraction and energy transfer can let the molecules stay together. The example uses an ideal head-on collision, with m for one molecule’s mass and v for a speed unit.',
  },
  {
    name: 'Planets & stars',
    short: 'Worlds & stellar systems',
    color: '#f4ce77',
    views: [
      [
        'Orbits',
        'Both worlds orbit the same star. The paths show how a system fits together.',
      ],
      [
        'Inner world',
        'The smaller world follows the inner orbit. At a smaller orbital radius, a circular orbit around the same star takes less time.',
      ],
      [
        'Outer world',
        'The ringed world follows the wider orbit and takes longer to circle the star.',
      ],
    ],
    category: 'Observed astrophysical systems',
    description:
      'Matter gathers into worlds and stars. Gravity, pressure, radiation and environment shape their histories.',
    detail:
      'These are larger-scale systems with their own physical mechanisms. Their place in the BHSM map does not replace the need to test stellar and planetary predictions.',
  },
  {
    name: 'Cosmic scale',
    short: 'Black holes → one shared core',
    color: '#a7baff',
    views: [
      [
        'Cosmic web',
        'The brightest nodes represent concentrations of galaxies linked by filaments.',
      ],
      [
        'Cluster',
        'Look inside one node. Many galaxies occupy this region, bound together by gravity.',
      ],
      [
        'Galaxy',
        'One of those galaxies can contain billions of stars. The luminous arms here illustrate a spiral galaxy.',
      ],
      [
        'Black holes',
        'BHSM proposes that every black hole connects to the same hypersphere core. The three black holes here illustrate that shared connection.',
      ],
    ],
    category: 'Observed structures · BHSM cosmology proposed',
    description:
      'Galaxies form clusters and filaments in the cosmic web. The atlas places three black holes in that web and traces their connections in gold.',
    detail:
      'The shared core is a BHSM proposal. The gold line shows the proposed relationship across scales. Its length has no physical meaning.',
  },
];

const quarks = [
  ['u', 'up'],
  ['c', 'charm'],
  ['t', 'top'],
  ['d', 'down'],
  ['s', 'strange'],
  ['b', 'bottom'],
];
const leptons = [
  ['e', 'electron'],
  ['μ', 'muon'],
  ['τ', 'tau'],
  ['νe', 'electron neutrino'],
  ['νμ', 'muon neutrino'],
  ['ντ', 'tau neutrino'],
];
const bosons = [
  ['γ', 'photon', 'Electromagnetic'],
  ['g', 'gluon', 'Strong'],
  ['W±', 'W bosons', 'Weak'],
  ['Z', 'Z boson', 'Weak'],
];

function SliceContents({ level, y }: { level: number; y: number }) {
  if (level === 0) {
    return (
      <g fill="none" stroke="currentColor" strokeWidth="1.1">
        {[0, 1, 2, 3, 4].map((i) => (
          <ellipse key={i} cx="240" cy={y} rx={27 + i * 17} ry={10 + i * 5} />
        ))}
        <ellipse cx="240" cy={y} rx="23" ry="31" />
        <path d={`M145 ${y} H335 M240 ${y - 31} V${y + 31}`} />
        <circle cx="240" cy={y} r="6" fill="currentColor" stroke="none" />
      </g>
    );
  }
  if (level === 1) {
    return (
      <g fill="none" stroke="currentColor" strokeWidth="1" opacity=".8">
        {Array.from({ length: 13 }, (_, i) => (
          <g key={i}>
            <ellipse cx="216" cy={y} rx={12 + i * 10} ry={4 + i * 2.7} />
            <ellipse cx="264" cy={y} rx={12 + i * 10} ry={4 + i * 2.7} />
          </g>
        ))}
      </g>
    );
  }
  if (level === 2) {
    return null; // Family ports are drawn above the connecting paths.
  }
  if (level === 3) {
    return (
      <g fill="currentColor">
        {Array.from({ length: 18 * 5 }, (_, i) => {
          const col = i % 18;
          const row = Math.floor(i / 18);
          if (row === 0 && col > 0 && col < 17) return null;
          if ((row === 1 || row === 2) && col > 1 && col < 12) return null;
          return (
            <rect
              key={i}
              x={115 + col * 14}
              y={y - 25 + row * 11}
              width="10"
              height="8"
              rx="1"
              opacity={0.35 + (col % 3) * 0.2}
            />
          );
        })}
      </g>
    );
  }
  if (level === 4) {
    return null; // The molecular slice carries the mirror pair.
  }
  if (level === 5 || level === 6)
    return <MolecularProcesses heat={level === 5} y={y} />;
  if (level === 7) {
    return (
      <g stroke="currentColor" fill="none">
        <ellipse cx="240" cy={y} rx="115" ry="27" opacity=".4" />
        <ellipse cx="240" cy={y} rx="73" ry="18" opacity=".6" />
        <circle cx="240" cy={y} r="16" fill="currentColor" stroke="none" />
        <circle cx="176" cy={y + 8} r="6" fill="#96dfb1" stroke="none" />
        <circle cx="338" cy={y - 14} r="9" fill="#a7baff" stroke="none" />
        <ellipse cx="338" cy={y - 14} rx="16" ry="4" />
      </g>
    );
  }
  return (
    <g stroke="currentColor" fill="currentColor">
      <path
        d={`M155 ${y + 3} L194 ${y - 16} L239 ${y + 10} L280 ${y - 19} L321 ${y + 4} M194 ${y - 16} L222 ${y - 28} L280 ${y - 19} M239 ${y + 10} L281 ${y + 23} L321 ${y + 4} M155 ${y + 3} L199 ${y + 25} L239 ${y + 10}`}
        fill="none"
        strokeOpacity=".7"
      />
      {[
        [155, 3],
        [194, -16],
        [239, 10],
        [280, -19],
        [321, 4],
        [222, -28],
        [281, 23],
        [199, 25],
      ].map(([x, dy], i) => (
        <circle key={i} cx={x} cy={y + dy} r={i % 3 === 0 ? 4 : 2.5} />
      ))}
    </g>
  );
}

const familyLanes = [
  { roman: 'I', x: 150, color: '#71e5eb', quarks: 'u · d', leptons: 'e · νe' },
  { roman: 'II', x: 240, color: '#ffbc77', quarks: 'c · s', leptons: 'μ · νμ' },
  {
    roman: 'III',
    x: 330,
    color: '#d1b8ff',
    quarks: 't · b',
    leptons: 'τ · ντ',
  },
];

function MolecularMirrorPair({ sideShown = 0 }: { sideShown?: number }) {
  return (
    <g className="scale-mirror-pair">
      <path
        d="M240 231 V296"
        stroke="#aac1cf"
        strokeDasharray="2 4"
        opacity=".6"
      />
      {[
        { x: 165, side: 1, label: 'left' },
        { x: 315, side: -1, label: 'right' },
      ].map(({ x, side, label }) => (
        <g key={label} opacity={!sideShown || sideShown === side ? 1 : 0.12}>
          <g transform={`translate(${x} 264) scale(${side} 1)`}>
            <path
              d="M0 0 V-27 M0 0 L-34 7"
              fill="none"
              stroke="#d8efe2"
              strokeWidth="1.8"
            />
            <path d="M0 0 L18 10 L26 20 Z" fill="#96dfb1" />
            {[1, 2, 3, 4].map((i) => (
              <path
                key={i}
                d={`M${i * 5 - i * 0.6} ${-i * 4 - i * 0.7} l${i * 1.2} ${i * 1.4}`}
                stroke="#bda7f5"
                strokeWidth="1.6"
              />
            ))}
            <circle r="5" fill="#eef8f2" />
            <circle cy="-27" r="6" fill="#f4ce77" />
            <circle cx="-34" cy="7" r="6" fill="#71e5eb" />
            <circle cx="22" cy="15" r="6" fill="#ff968a" />
            <circle cx="23" cy="-19" r="6" fill="#bda7f5" />
          </g>
          <text
            x={x}
            y="305"
            textAnchor="middle"
            className="scale-mirror-label"
          >
            {label}
          </text>
        </g>
      ))}
    </g>
  );
}

function FamilyConnections({
  showLines,
  animate,
}: {
  showLines: boolean;
  animate: boolean;
}) {
  return (
    <g className="scale-family-connections">
      <g opacity={showLines ? 1 : 0}>
        {familyLanes.map((family) => {
          const path = `M240 604 C240 568 ${family.x} 565 ${family.x} 519 V461`;
          return (
            <g key={family.roman}>
              <path d={path} fill="none" stroke="#0b1720" strokeWidth="6" />
              <path
                d={path}
                fill="none"
                stroke={family.color}
                strokeWidth="2.5"
                strokeDasharray="5 4"
              />
              {animate && <Pulse path={path} color={family.color} to={0.45} />}
              <circle
                cx={family.x}
                cy="519"
                r="10"
                fill="#10212c"
                stroke={family.color}
                strokeWidth="1.3"
              />
              <text
                x={family.x}
                y="523"
                textAnchor="middle"
                fill={family.color}
                className="scale-family-number"
              >
                {family.roman}
              </text>
            </g>
          );
        })}
        <path
          d="M150 405 C150 376 240 385 240 349"
          className="scale-matter-route-back"
        />
        <path
          d="M150 405 C150 376 240 385 240 349"
          className="scale-matter-route"
        />
        <g strokeWidth="2" fill="none">
          <path d="M240 405 V393 M234 393 H246" stroke="#ffbc77" opacity=".6" />
          <path
            d="M330 405 L346 393 M341 389 L351 397"
            stroke="#d1b8ff"
            opacity=".6"
          />
        </g>
        <path
          d="M240 335 C240 310 165 315 165 286 M240 335 C240 310 315 315 315 286"
          fill="none"
          stroke="#0b1720"
          strokeWidth="6"
        />
        <path
          d="M240 335 C240 310 165 315 165 286 M240 335 C240 310 315 315 315 286"
          fill="none"
          stroke="#d9e6e8"
          strokeWidth="2"
        />
        <circle
          cx="240"
          cy="349"
          r="14"
          fill="#10212c"
          stroke="#d9e6e8"
          strokeWidth="1.5"
        />
        <ellipse
          cx="240"
          cy="349"
          rx="10"
          ry="4"
          fill="none"
          stroke="#71e5eb"
        />
        <circle cx="240" cy="349" r="3" fill="#71e5eb" />
        {animate && (
          <>
            <Pulse
              path="M150 405 C150 376 240 385 240 349"
              color="#71e5eb"
              from={0.5}
              to={0.77}
            />
            {[165, 315].map((x) => (
              <Pulse
                key={x}
                path={`M240 335 C240 310 ${x} 315 ${x} 286`}
                color="#fff"
                from={0.78}
              />
            ))}
          </>
        )}
        <text x="178" y="373" className="scale-ordinary-constituents">
          u, d, e
        </text>
      </g>
      {familyLanes.map((family) => (
        <g key={family.roman}>
          <rect
            x={family.x - 37}
            y="405"
            width="74"
            height="56"
            rx="6"
            fill="#10212c"
            stroke={family.color}
            strokeWidth="1.5"
          />
          <text
            x={family.x}
            y="420"
            textAnchor="middle"
            fill={family.color}
            className="scale-family-port-number"
          >
            {family.roman}
          </text>
          <text
            x={family.x - 17}
            y="437"
            textAnchor="middle"
            fill="#eef3f6"
            className="scale-family-particles"
          >
            {family.quarks.split(' · ')[0]}
          </text>
          <text
            x={family.x + 17}
            y="437"
            textAnchor="middle"
            fill="#eef3f6"
            className="scale-family-particles"
          >
            {family.quarks.split(' · ')[1]}
          </text>
          <text
            x={family.x - 17}
            y="451"
            textAnchor="middle"
            fill="#d5e4ec"
            className="scale-family-particles"
          >
            {family.leptons.split(' · ')[0]}
          </text>
          <text
            x={family.x + 17}
            y="451"
            textAnchor="middle"
            fill="#a9becb"
            className="scale-family-particles"
          >
            {family.leptons.split(' · ')[1]}
          </text>
        </g>
      ))}
      <MolecularMirrorPair />
    </g>
  );
}

// Anchor the family diagram at the core and grow the stack upward.
const pitch = 85;
const centerY = (level: number) => 604 - pitch * level;
const topY = centerY(layers.length - 1);
const pathFilters = [
  ['all', 'All paths'],
  ['families', 'Family paths'],
  ['charge', 'Electric charge'],
  ['holes', 'Black holes'],
  ['energy', 'Energy'],
] as const;

type PathFilter = (typeof pathFilters)[number][0];

function ScaleSculpture({
  selected,
  threads,
  paused,
}: {
  selected: number;
  threads: PathFilter;
  paused: boolean;
}) {
  const uid = useId().replace(/:/g, '');
  const art = useRef<SVGSVGElement>(null);
  useLayoutEffect(() => {
    const svg = art.current;
    if (!svg || threads === 'all') return;
    if (paused) svg.pauseAnimations();
    else svg.unpauseAnimations();
  }, [paused, threads]);
  const showEnergy = threads === 'all' || threads === 'energy';
  const showCharge = threads === 'all' || threads === 'charge';
  const showHoles = threads === 'all' || threads === 'holes';
  const showFamilies = threads === 'all' || threads === 'families';
  const description = [
    'Nine slices from the proposed hypersphere core to the cosmos.',
    'Gold flecks on the modes slice illustrate the BHSM virtual particle field.',
    showEnergy &&
      'White diamonds mark examples of energy transfer across the scales.',
    showFamilies &&
      'Three family paths reach the Standard Model. Only the first continues into ordinary atoms.',
    showCharge &&
      'One dotted line marks both signs of electric charge and skips neutral particles.',
    showHoles &&
      'The gold path shows how BHSM links all black holes to one hypersphere core.',
    'Select any of the nine slices to magnify it.',
  ]
    .filter(Boolean)
    .join(' ');
  return (
    <svg
      className="scale-sculpture"
      ref={art}
      viewBox={`20 ${topY - pitch / 2} 440 ${pitch * layers.length}`}
      aria-labelledby={`${uid}-title`}
      aria-describedby={`${uid}-description`}
    >
      <title id={`${uid}-title`}>BHSM Scale Atlas</title>
      <desc id={`${uid}-description`}>{description}</desc>
      <defs>
        {layers.map((layer, i) => (
          <linearGradient
            key={i}
            id={`${uid}-slice-${i}`}
            x1="0"
            y1="0"
            x2="1"
            y2="1"
          >
            <stop offset="0" stopColor={layer.color} stopOpacity=".2" />
            <stop offset="1" stopColor={layer.color} stopOpacity=".025" />
          </linearGradient>
        ))}
      </defs>
      <path
        d={`M240 ${topY - 40} V643`}
        stroke="#8ea2b7"
        strokeDasharray="2 8"
        opacity=".35"
      />
      {[...layers].reverse().map((layer, visualIndex) => {
        const level = layers.length - 1 - visualIndex;
        const y = centerY(level);
        const radius = [112, 158, 184, 198, 206, 198, 184, 158, 112][
          visualIndex
        ];
        const active = selected === level;
        return (
          <g
            key={layer.name}
            style={{ color: layer.color }}
            opacity={active ? 1 : 0.93}
          >
            <path
              d={`M${240 - radius} ${y} a${radius} 39 0 0 0 ${radius * 2} 0 v8 a${radius} 39 0 0 1 ${-radius * 2} 0 Z`}
              fill="currentColor"
              fillOpacity={active ? 0.2 : 0.08}
              stroke="currentColor"
              strokeOpacity=".35"
            />
            <ellipse
              cx="240"
              cy={y}
              rx={radius}
              ry="39"
              fill={`url(#${uid}-slice-${level})`}
              stroke="currentColor"
              strokeWidth={active ? 2.5 : 1}
            />
            <SliceContents level={level} y={y} />
            {level === 1 && <VirtualFieldBand y={y} />}
          </g>
        );
      })}
      <FamilyConnections
        showLines={showFamilies}
        animate={threads === 'families'}
      />
      {showCharge && <ChargeConnections animate={threads === 'charge'} />}
      {showHoles && <CoreConnection animate={threads === 'holes'} />}
      {showEnergy && <EnergyConnections animate={threads === 'energy'} />}
    </svg>
  );
}

function ParticleChart() {
  return (
    <div
      className="scale-particle-chart"
      id="standard-model-chart"
      aria-labelledby="scale-particle-title"
    >
      <div className="scale-chart-heading">
        <div>
          <p className="eyebrow">A closer look at slice 03</p>
          <h3 id="scale-particle-title">
            The Standard Model of fundamental particles
          </h3>
        </div>
        <span className="scale-evidence-tag">Conventional reference</span>
      </div>
      <div className="scale-particle-families">
        <div className="scale-matter-particles">
          <div className="scale-generations">
            <span>Generation I</span>
            <span>Generation II</span>
            <span>Generation III</span>
          </div>
          {[
            { name: 'Quarks', className: 'quarks', particles: quarks },
            { name: 'Leptons', className: 'leptons', particles: leptons },
          ].map((family) => (
            <div
              className={`scale-particle-family ${family.className}`}
              key={family.name}
            >
              <h4>
                {family.name} <small>Matter particles · spin ½</small>
              </h4>
              <ul>
                {family.particles.map(([symbol, name]) => (
                  <li key={name}>
                    <b aria-hidden="true">{symbol}</b>
                    <span>{name}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
        <div className="scale-interaction-particles">
          <div className="scale-particle-family bosons">
            <h4>
              Gauge bosons <small>Interaction carriers · spin 1</small>
            </h4>
            <ul>
              {bosons.map(([symbol, name, force]) => (
                <li key={name}>
                  <b aria-hidden="true">{symbol}</b>
                  <span>{name}</span>
                  <small>{force}</small>
                </li>
              ))}
            </ul>
          </div>
          <div className="scale-higgs">
            <b aria-hidden="true">H</b>
            <div>
              <h4>Higgs boson</h4>
              <p>
                Scalar particle · spin 0<br />
                Excitation of the Higgs field
              </p>
            </div>
          </div>
        </div>
      </div>
      <p className="scale-chart-note">
        Particle families are grouped for readability; antiparticles and gluon
        color states are not separately tiled. Gravity is outside the Standard
        Model, and neutrino masses require an extension of its minimal form.{' '}
        <a href="https://home.cern/science/physics/standard-model/">
          Explore the conventional framework at CERN ↗
        </a>
      </p>
    </div>
  );
}

function SliceCloseup({ level, step }: { level: number; step: number }) {
  switch (level) {
    case 0:
      return (
        <g transform="translate(160 79)">
          {Array.from({ length: 9 }, (_, i) => (
            <ellipse
              key={i}
              rx={32 + i * 13}
              ry={17 + i * 6}
              stroke="currentColor"
              fill="none"
              opacity={1 - i * 0.088}
            />
          ))}
          <ellipse
            rx="41"
            ry="65"
            fill="currentColor"
            fillOpacity=".08"
            stroke="currentColor"
          />
          <path
            d="M0 -69 V69 M-143 0 H143"
            stroke="currentColor"
            opacity=".42"
          />
          <circle r="9" fill="currentColor" />
          {step === 1 && (
            <path
              d="M-148 0 q12 -13 24 0 t24 0 q12 -24 24 0 t24 0 q13 -69 26 0 t26 0 q13 -69 26 0 t26 0 q12 -24 24 0 t24 0 q12 -13 24 0 t24 0"
              stroke="#71e5eb"
              strokeWidth="2.3"
              fill="none"
            />
          )}
        </g>
      );
    case 1:
      if (step === 3) return <VirtualFieldCloseup />;
      return (
        <g fill="none" transform="translate(160 80)">
          {[-1, 1].map((side) => (
            <g
              key={side}
              transform={`translate(${step * side * 19} 0)`}
              stroke={side === 1 ? '#ff968a' : '#71e5eb'}
            >
              {Array.from({ length: 22 }, (_, i) => (
                <ellipse key={i} rx={i * 5 + 9} ry={i * 3 + 6} opacity=".85" />
              ))}
            </g>
          ))}
        </g>
      );
    case 2: {
      const family = familyLanes[step];
      const particles = [
        quarks[step],
        quarks[step + 3],
        leptons[step],
        leptons[step + 3],
      ];
      return (
        <g textAnchor="middle">
          {particles.map(([symbol, name], i) => (
            <g
              key={symbol}
              transform={`translate(${85 + (i % 2) * 150} ${43 + Math.floor(i / 2) * 74})`}
            >
              <rect
                x="-69"
                y="-33"
                width="138"
                height="66"
                rx="7"
                fill={family.color}
                fillOpacity=".09"
                stroke={family.color}
                strokeOpacity=".55"
              />
              <text y="0" fill={family.color} fontSize="24" fontWeight="600">
                {symbol}
              </text>
              <text y="20" fill="#f1f5ff" fontSize="12">
                {name}
              </text>
              <text
                x="48"
                y="-14"
                fontSize="11"
                fill={['#ff998a', '#79bfff', '#79bfff', '#bac6d2'][i]}
              >
                {['+⅔', '−⅓', '−1', '0'][i]}
              </text>
            </g>
          ))}
        </g>
      );
    }
    case 3: {
      const column = [0, 13, 15][step];
      const period = step === 0 ? 0 : 1;
      return (
        <g transform="translate(9 25)">
          {Array.from({ length: 18 * 7 }, (_, i) => {
            const row = Math.floor(i / 18);
            const col = i % 18;
            if (
              (row === 0 && col > 0 && col < 17) ||
              ((row === 1 || row === 2) && col > 1 && col < 12)
            )
              return null;
            const active = col === column && row === period;
            return (
              <rect
                key={i}
                x={col * 17}
                y={row * 16}
                width="15"
                height="14"
                rx="2"
                fill={active ? '#f7ebff' : 'currentColor'}
                opacity={active ? 1 : 0.28 + (col % 3) * 0.12}
              />
            );
          })}
          <text
            x={column * 17 + 7.5}
            y={period * 16 + 11}
            textAnchor="middle"
            fontWeight="700"
            fontSize="11"
            fill="#120c23"
          >
            {['H', 'C', 'O'][step]}
          </text>
          <text
            x="120"
            y="26"
            fill="currentColor"
            fontSize="22"
            textAnchor="middle"
          >
            {['1 · H', '6 · C', '8 · O'][step]}
          </text>
        </g>
      );
    }
    case 4:
      if (step === 3) return <PlasmaCloseup />;
      return (
        <g
          transform={
            step === 0
              ? 'translate(160 76) scale(1.35) translate(-240 -264)'
              : `translate(160 78) scale(1.75) translate(${step === 1 ? -165 : -315} -264)`
          }
        >
          <MolecularMirrorPair sideShown={[0, 1, -1][step]} />
        </g>
      );
    case 5:
      return <ThermalWater step={step} />;
    case 6:
      return <ClusterCollision step={step} />;
    case 7:
      return (
        <g
          transform={
            [
              'translate(160 80) scale(1.23) translate(-240 0)',
              'translate(160 80) scale(5) translate(-176 -8)',
              'translate(160 80) scale(5) translate(-338 14)',
            ][step]
          }
        >
          <SliceContents level={7} y={0} />
        </g>
      );
    default:
      if (step === 3) return <SharedCoreCloseup />;
      if (step === 0)
        return (
          <g transform="translate(160 80) scale(1.68) translate(-240 0)">
            <SliceContents level={8} y={0} />
          </g>
        );
      if (step === 1)
        return (
          <g transform="translate(160 80)">
            {Array.from({ length: 62 }, (_, i) => (
              <ellipse
                key={i}
                transform={`rotate(${i * 137.5}) translate(${(i % 17) * 4} 0) rotate(${i * 51})`}
                rx={(i % 4) + 2}
                ry="1.5"
                fill={i % 3 === 0 ? '#ffd69c' : '#b9d4ff'}
              />
            ))}
          </g>
        );
      return (
        <g transform="translate(160 80) rotate(-12) scale(1 .49)">
          {[0, 90, 180, 270].map((angle) => (
            <g key={angle} transform={`rotate(${angle})`}>
              {Array.from({ length: 120 }, (_, i) => (
                <circle
                  key={i}
                  transform={`rotate(${i * 1.9 + Math.sin(22 * i) * 9}) translate(${i * 1.16} 0)`}
                  r={1 + (i % 5) * 0.5}
                  fill={i % 4 === 0 ? '#ffd69c' : '#a6c9ff'}
                  opacity={1 - i / 153}
                />
              ))}
            </g>
          ))}
          <circle r="15" fill="#ffe7bd" />
        </g>
      );
  }
}

function ExploreSlice({ level, open }: { level: number; open: boolean }) {
  const [view, setView] = useState<number | 'auto' | 'play'>(open ? 'auto' : 0);
  const inspect = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    inspect.current?.scrollTo(0, 0);
    inspect.current?.querySelector('.atlas-notes')?.scrollTo(0, 0);
  }, [view]);
  const layer = layers[level];
  const [label, caption] = layer.views[typeof view === 'number' ? view : 0];
  const options = (
    <>
      {' '}
      <div className="atlas-views">
        {layer.views.map(([name], i) => (
          <button
            key={name}
            type="button"
            aria-pressed={view === i}
            onClick={() => setView(i)}
          >
            {name}
          </button>
        ))}
      </div>
      <nav className="atlas-deeper" aria-label="Explore deeper">
        <strong>Explore deeper</strong>
        {deeper[level].map((id) => {
          const index = slides.findIndex(([key]) => key === id);
          return (
            <a
              key={id}
              href={`#${id}`}
              onClick={(e) => {
                if (!e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey)
                  e.currentTarget.closest('dialog')?.close();
              }}
            >
              <span>{String(index + 1).padStart(2, '0')}</span>
              {slides[index][1]} →
            </a>
          );
        })}
      </nav>
      <div className="scale-layer-detail">
        <p className="scale-layer-status">{layer.category}</p>
        <p>{layer.description}</p>
        <p className="scale-detail-context">{layer.detail}</p>
      </div>
    </>
  );
  return (
    <div className="atlas-inspect" ref={inspect}>
      {typeof view === 'number' ? (
        <>
          <div className="atlas-visual">
            <svg viewBox="0 0 320 160" aria-label={`${layer.name} · ${label}`}>
              <title>{`${layer.name} · ${label}`}</title>
              <desc>{caption}</desc>
              <SliceCloseup level={level} step={view} />
            </svg>
            <button
              className="atlas-return"
              type="button"
              onClick={() => setView('play')}
            >
              <Play size={15} fill="currentColor" aria-hidden="true" /> Play
              animation
            </button>
          </div>
          <AtlasNotes caption={caption}>{options}</AtlasNotes>
        </>
      ) : (
        <AtlasFilm level={level} name={layer.name} requested={view === 'play'}>
          {options}
        </AtlasFilm>
      )}
    </div>
  );
}

export function BHSMScaleSlices() {
  const [open, setOpen] = useState(false);
  const [selected, setSelected] = useState(2);
  const [threads, setThreads] = useState<PathFilter>('all');
  const [paused, setPaused] = useState(true);
  const [rotating, setRotating] = useState(false);
  const projection = useRef<HTMLDialogElement>(null);
  const [shareStatus, setShareStatus] = useState('');
  const [fallbackLink, setFallbackLink] = useState('');
  const layer = layers[selected];

  const dialog = useRef<HTMLDialogElement>(null);
  const theater = useRef<HTMLDialogElement>(null);
  const [tour, setTour] = useState<AtlasTourSession | null>(null);
  const [tourError, setTourError] = useState(false);
  useEffect(() => () => tour?.close(), [tour]);
  function zoom(index: number) {
    projection.current?.close();
    setSelected(index);
    setOpen(true);
    dialog.current?.showModal();
  }
  function playAll() {
    const session = startAtlasTour(window, () => theater.current?.close());
    setTourError(!session);
    if (!session) return;
    setTour(session);
    theater.current?.showModal();
  }
  function moveSlice(delta: 1 | -1) {
    dialog.current?.focus({ preventScroll: true });
    setSelected((previous) => Math.max(0, previous + delta) % layers.length);
  }

  async function copyAtlasLink() {
    const url = new URL(window.location.href);
    url.hash = 'bhsm-scale-map';
    const link = url.toString();
    try {
      if (!navigator.clipboard?.writeText)
        throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(link);
      setFallbackLink('');
      setShareStatus('Atlas link copied. Share it with someone curious.');
    } catch {
      setFallbackLink(link);
      setShareStatus('Select and copy the atlas link below.');
    }
  }

  return (
    <div id="bhsm-scale-map" className="bhsm-scale-map">
      <div className="scale-section-heading">
        <div>
          <h1 id="bhsm-scale-title">BHSM Scale Atlas</h1>
          <p>Follow nine slices from the core to the cosmos and back.</p>
        </div>
        <div className="atlas-actions">
          <button
            type="button"
            className="atlas-play-all"
            aria-label="Play All"
            aria-haspopup="dialog"
            aria-controls="scale-atlas-tour"
            onClick={playAll}
          >
            <Play aria-hidden="true" size={16} fill="currentColor" />
            Play All
          </button>
          <button
            type="button"
            className="atlas-mode"
            aria-haspopup="dialog"
            aria-controls="atlas-projection"
            onClick={() => {
              setRotating(true);
              projection.current?.showModal();
            }}
          >
            <Orbit size={17} aria-hidden="true" />
            3D view
          </button>
          <button
            type="button"
            className="atlas-mode"
            aria-haspopup="dialog"
            aria-controls="museum-cinema"
            onClick={() => window.dispatchEvent(new Event(cinemaEvent))}
          >
            <Clapperboard size={17} aria-hidden="true" />
            Cinema
          </button>
          <a className="scale-exhibits" href="#bhsm-lifecycle">
            Exhibits →
          </a>
        </div>
      </div>
      <dialog
        ref={projection}
        id="atlas-projection"
        className="atlas-dialog atlas-projection"
        aria-labelledby="projection-title"
        onClose={() => setRotating(false)}
        onKeyDown={(event) => event.stopPropagation()}
      >
        <div className="atlas-dialog-layout">
          <header>
            <h2 id="projection-title">Explore the hypersphere</h2>
            <button
              type="button"
              aria-label="Close 3D view"
              onClick={() => projection.current?.close()}
            >
              <X size={20} aria-hidden="true" />
            </button>
          </header>
          {rotating && <AtlasHypersphere layers={layers} onSlice={zoom} />}
        </div>
      </dialog>
      {tourError && (
        <output>
          The soundtrack is loading. Press Play All again in a moment.
        </output>
      )}
      <dialog
        ref={theater}
        id="scale-atlas-tour"
        className="atlas-dialog atlas-tour"
        aria-label="BHSM Scale Atlas tour"
        onKeyDown={(event) => {
          if (event.target instanceof HTMLInputElement) return;
          if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
            event.stopPropagation();
            event.preventDefault();
            tour?.jump(event.key === 'ArrowLeft' ? -1 : 1);
          }
        }}
        onClose={() => {
          tour?.close();
          setTour(null);
        }}
      >
        {tour && (
          <AtlasTour
            session={tour}
            layers={layers}
            exit={() => theater.current?.close()}
          />
        )}
      </dialog>
      <figure className="scale-sculpture-frame">
        <div className="scale-thread-controls" aria-label="Atlas paths">
          {pathFilters.map(([value, label]) => (
            <button
              key={value}
              type="button"
              data-path={value}
              aria-pressed={threads === value}
              onClick={() => {
                setThreads(value);
                setPaused(
                  window.matchMedia('(prefers-reduced-motion: reduce)').matches,
                );
              }}
            >
              {label}
            </button>
          ))}
        </div>
        <div className="atlas-path-note">
          <span aria-live="polite">{pathNotes[threads]}</span>
          {threads !== 'all' && (
            <button
              type="button"
              onClick={() => setPaused(!paused)}
              aria-label={
                paused ? 'Play path animation' : 'Pause path animation'
              }
            >
              {paused ? <Play size={18} /> : <Pause size={18} />}
            </button>
          )}
        </div>
        <div className="scale-atlas-layout">
          <ScaleSculpture
            key={threads}
            selected={selected}
            threads={threads}
            paused={paused || open || rotating || !!tour}
          />
          <ol className="scale-layer-list" reversed>
            {[...layers].reverse().map((item, i) => {
              const index = layers.length - 1 - i;
              return (
                <li
                  key={item.name}
                  style={{ '--slice-color': item.color } as CSSProperties}
                >
                  <button
                    type="button"
                    aria-label={`Zoom into slice ${index + 1}, ${item.name}`}
                    aria-haspopup="dialog"
                    aria-controls="scale-layer-detail"
                    data-slice={index + 1}
                    data-selected={selected === index}
                    onClick={() => zoom(index)}
                  >
                    <span className="scale-layer-number">
                      {String(index + 1).padStart(2, '0')}
                    </span>
                    <span className="scale-layer-label">
                      <strong>{item.name}</strong>
                      <small>{item.short}</small>
                    </span>
                    <ZoomIn size={21} aria-hidden="true" />
                  </button>
                </li>
              );
            })}
          </ol>
        </div>
        <figcaption>
          <strong className="core-key">Gold line</strong> · BHSM proposes that
          all black holes connect to one hypersphere core.{' '}
          <strong className="charge-key">Dotted line (±)</strong> · Both signs
          of electric charge share one path. The family paths trace three
          particle generations. Only the first continues into ordinary atoms.{' '}
          <strong>White diamonds</strong> mark examples of energy transfer.
        </figcaption>
      </figure>
      <dialog
        id="scale-layer-detail"
        aria-labelledby="atlas-detail-title"
        className="atlas-dialog"
        ref={dialog}
        onClose={() => setOpen(false)}
        style={{ '--slice-color': layer.color } as CSSProperties}
        onKeyDown={(event) => {
          if (event.target instanceof HTMLInputElement) return;
          if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
            event.preventDefault();
            event.stopPropagation();
            moveSlice(event.key === 'ArrowLeft' ? -1 : 1);
          }
        }}
      >
        <div className="atlas-dialog-layout">
          <header>
            <div aria-live="polite" aria-atomic="true">
              <p>
                SLICE {String(selected + 1).padStart(2, '0')} /{' '}
                {String(layers.length).padStart(2, '0')}{' '}
                <span className="atlas-destination">
                  {' '}
                  → {atlasFilms[selected].destination}
                </span>
              </p>
              <h2 id="atlas-detail-title">{layer.name}</h2>
            </div>
            <button
              type="button"
              aria-label="Close slice and return to atlas"
              onClick={() => dialog.current?.close()}
            >
              <X size={22} aria-hidden="true" />
            </button>
          </header>
          <ExploreSlice
            key={open ? selected : 'closed'}
            level={selected}
            open={open}
          />
          <div className="atlas-paging">
            <button
              type="button"
              disabled={selected === 0}
              onClick={() => moveSlice(-1)}
            >
              ← Previous slice
            </button>
            <button type="button" onClick={() => moveSlice(1)}>
              {selected === layers.length - 1
                ? 'Back to core ↺'
                : 'Next slice →'}
            </button>
          </div>
        </div>
      </dialog>
      <div className="scale-tools">
        <div
          className="scale-share-actions"
          aria-label="Take the scale atlas with you"
        >
          <a href="#museum-visitor-guide">Take the narrated tour ↓</a>
          <a href="#science-decays">Explore the electron collision →</a>
          <a
            href="./learn/bhsm-scale-atlas.svg"
            download="BHSM-scale-atlas.svg"
          >
            Download the atlas poster <span>SVG · printable at any size ↓</span>
          </a>
          <button type="button" onClick={copyAtlasLink}>
            Copy a link to the atlas ↗
          </button>
        </div>
        <output className="scale-share-status">{shareStatus}</output>
        {fallbackLink && (
          <label className="scale-share-fallback">
            Atlas link
            <input
              type="url"
              value={fallbackLink}
              readOnly
              onFocus={(event) => event.currentTarget.select()}
              onClick={(event) => event.currentTarget.select()}
            />
          </label>
        )}
      </div>
      <div
        className="scale-family-key"
        aria-labelledby="scale-family-key-title"
      >
        <h3 id="scale-family-key-title">
          Three families. Ordinary matter. Molecular handedness.
        </h3>
        <ul className="scale-family-legend">
          {familyLanes.map((family) => (
            <li
              key={family.roman}
              style={{ '--family-color': family.color } as CSSProperties}
            >
              <span>{family.roman}</span> {family.quarks} · {family.leptons}
            </li>
          ))}
        </ul>
        <p>
          Dashed lower paths show the conditional BHSM family interpretation,
          not computed trajectories or a derivation of the family masses. At the
          particle slice, I, II and III mark the three conventional fermion
          generations; gauge bosons and the Higgs are shared across them.
        </p>
        <p>
          The electron and up/down quarks supply the constituents of ordinary
          atoms. The II and III routes end before that slice because their
          heavier charged relatives do not build ordinary stable atoms. This
          does not erase their neutrinos, depict a decay chain, or cover muonic
          and other exotic atoms.
        </p>
        <div className="scale-charge-key">
          <h4>Electric charge through the scales</h4>
          <p>
            <span className="scale-charge-positive">Coral rings</span> mark up,
            charm and top quarks (+⅔e).{' '}
            <span className="scale-charge-negative">Blue rings</span> mark down,
            strange and bottom quarks (−⅓e) and the electron, muon and tau
            (−1e). Neutrinos carry no electric charge and have no ring.
          </p>
          <p>
            W+ and W− carry ±1e and appear in the shared boson group below.
            Photon, gluon, Z and Higgs have zero electric charge, so the
            electric charge line skips them. Gluon color charge is a different
            property.
          </p>
          <p>
            One dotted line starts at the Standard Model slice. The ± markers
            trace both nuclei and electrons in atoms and molecules, and charged
            matter in planets, stars and galaxies. A system can contain both
            signs and still have zero net charge. This map assigns no charge to
            the proposed core or modes.
          </p>
        </div>
        <p>
          Above atoms, the neutral fork changes the level of description: some
          molecular arrangements come in non-superposable mirror pairs. The two
          labels mean visual left and right, not assigned R/S or D/L
          configurations. Not all molecules are chiral, and molecular handedness
          is not a conversion of particle generation or particle chirality.{' '}
          <a href="https://goldbook.iupac.org/terms/view/C01058">
            IUPAC: chirality ↗
          </a>{' '}
          ·{' '}
          <a href="https://goldbook.iupac.org/terms/view/E02069">
            enantiomers ↗
          </a>
        </p>
      </div>
      <ParticleChart />
      <p className="scale-source-note">
        The core, the mode connections and the link from all black holes to one
        core are BHSM proposals. The gold field marks on Slice 02 illustrate the
        museum’s{' '}
        <a href="./research/mass-and-hypersphere-context.md">
          BHSM virtual particle field ↗
        </a>
        . For the standard role of virtual particles, see{' '}
        <a href="https://lss.fnal.gov/archive/thesis/2000/fermilab-thesis-2024-27.pdf#page=97">
          virtual particles in interaction diagrams ↗
        </a>
        . Thermodynamics and inertia apply at many scales. Here they describe
        groups of molecules. See the references on{' '}
        <a href="https://openstax.org/books/chemistry-2e/pages/10-3-phase-transitions">
          phase changes ↗
        </a>
        ,{' '}
        <a href="https://openstax.org/books/college-physics-2e/pages/8-2-impulse">
          impulse ↗
        </a>{' '}
        and{' '}
        <a href="https://openstax.org/books/college-physics-2e/pages/8-5-inelastic-collisions-in-one-dimension">
          inelastic collisions ↗
        </a>
        .{' '}
        <a href="./research/lifecycle-core-surface-amendment-20261022.md">
          Read the BHSM core and surface interpretation ↗
        </a>
      </p>
      <a className="scale-tour-link" href="#bhsm-lifecycle">
        Follow formation, persistence and change across the scales →
      </a>
    </div>
  );
}
