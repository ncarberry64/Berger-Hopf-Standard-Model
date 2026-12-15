// Times are fractions of a museum sequence, not physical durations.
export const atlasFilms = [
  {
    seconds: 10,
    destination: 'Excitations & modes',
    cues: [
      [0, 'The white sphere represents the common core proposed by BHSM.'],
      [0.32, 'Blue and coral ripples travel across the surface of the sphere.'],
      [
        0.65,
        'As the view moves closer, overlapping ripples reveal a pattern of field excitations.',
      ],
    ],
  },
  {
    seconds: 10,
    destination: 'Standard Model',
    cues: [
      [
        0,
        'Gold flecks illustrate the BHSM virtual particle field. Overlapping waves form a moiré pattern.',
      ],
      [
        0.32,
        'Three colored paths trace the proposed link from modes to particle families.',
      ],
      [
        0.65,
        'Each generation has two quarks and two leptons. Follow the first family into ordinary matter.',
      ],
    ],
  },
  {
    seconds: 10,
    destination: 'Periodic table',
    cues: [
      [
        0,
        'The strong interaction binds a proton. Its three valence quarks are two up and one down.',
      ],
      [
        0.33,
        'Zoom out. The proton acts as a single positively charged nucleus.',
      ],
      [
        0.65,
        'One electron bound to that proton makes neutral hydrogen, the first element in the periodic table.',
      ],
    ],
  },
  {
    seconds: 10,
    destination: 'Molecules',
    cues: [
      [0, 'Find hydrogen and oxygen in the periodic table.'],
      [0.32, 'Pick out two hydrogen atoms and one oxygen atom.'],
      [
        0.65,
        'Two O–H bonds meet at an angle. The bent shape belongs to a single water molecule, H₂O.',
      ],
    ],
  },
  {
    seconds: 20,
    destination: 'Thermodynamics',
    cues: [
      [0, 'Each water molecule holds its bent shape as it turns and travels.'],
      [
        0.2,
        'Pull back to see neutral water vapor. Each molecule is still H₂O.',
      ],
      [
        0.39,
        'Compare a different gas. Each neutral hydrogen atom has one proton and one electron.',
      ],
      [
        0.55,
        'Energy frees electrons from hydrogen atoms. The positive ions and free electrons form a plasma.',
      ],
      [
        0.84,
        'Back to water vapor. What happens when these molecules lose energy?',
      ],
    ],
  },
  {
    seconds: 14,
    destination: 'Inertia',
    cues: [
      [
        0,
        'In warm vapor the molecules move quickly. Most encounters are brief.',
      ],
      [
        0.23,
        'As this vapor cools, molecules slow down on average. Attractions can hold neighbors close.',
      ],
      [
        0.48,
        'Water condenses. Dots trace fleeting hydrogen bonds. Gold waves show energy flowing out.',
      ],
      [
        0.79,
        'Look closer at one molecule approaching a cluster of four. Will it bounce away or join them?',
      ],
    ],
  },
  {
    seconds: 16,
    destination: 'Planets & stars',
    cues: [
      [
        0,
        'A molecule approaches a cluster four times as massive. The arrows show velocity.',
      ],
      [
        0.163,
        'They rebound. The lighter molecule changes velocity four times as much as the cluster.',
      ],
      [
        0.338,
        'Same approach, different outcome. Watch some energy of motion go into vibrations.',
      ],
      [
        0.5,
        'Attraction holds them together. Five times the mass now moves at one fifth the incoming speed.',
      ],
      [
        0.724,
        'Now change scale. In a young star’s disk, collisions can also help grains of dust and ice stick and grow.',
      ],
    ],
  },
  {
    seconds: 11,
    destination: 'Cosmic scale',
    cues: [
      [
        0,
        'Grains orbit a young star. As larger bodies grow, gravity helps gather more material into worlds.',
      ],
      [0.37, 'Pull back from one planetary system to a galaxy of stars.'],
      [
        0.68,
        'On larger scales, galaxies gather in clusters and filaments along the cosmic web.',
      ],
    ],
  },
  {
    seconds: 12,
    destination: 'Hypersphere core',
    cues: [
      [
        0,
        'Astronomers observe galaxies tracing a web of filaments around enormous voids.',
      ],
      [
        0.37,
        'BHSM proposes that every black hole connects to the same hypersphere core.',
      ],
      [
        0.66,
        'In this proposed cycle the black holes evaporate as the universe approaches heat death.',
      ],
      [
        0.845,
        'In BHSM, a white sphere marks balance between core and surface. Return to the core to begin again.',
      ],
    ],
  },
] as const;

export function filmCaption(level: number, fraction: number) {
  const { cues } = atlasFilms[level];
  return cues.findLast(([at]) => at <= fraction)![1];
}

// Only the complete atlas pans back to the opening illustration. The
// standalone cosmic film holds the white sphere for inspection.
export function tourCaption(level: number, fraction: number) {
  return level === 8 && fraction >= 0.845
    ? 'The white sphere marks balance in BHSM. The tour returns to the core.'
    : filmCaption(level, fraction);
}

export function ramp(t: number, from: number, to: number) {
  return Math.max(0, Math.min(1, (t - from) / (to - from)));
}

export function smooth(t: number, from: number, to: number) {
  const x = ramp(t, from, to);
  return x * x * (3 - 2 * x);
}

// Head-on encounter. One mass unit arrives at speed 5; four start at rest.
// Rebound uses the elastic solution. Capture uses their common center-of-mass
// speed. Measurements use the same arbitrary units as the inspection views.
export function encounter(t: number) {
  const capture = t >= 0.338;
  const time = (t - (capture ? 0.5 : 0.162)) * 160;
  const [speed, bulkSpeed] = time < 0 ? [5, 0] : capture ? [1, 1] : [-3, 2];
  return {
    time,
    capture,
    speed,
    bulkSpeed,
    single: 177 + speed * time,
    cluster: 226 + bulkSpeed * time,
  };
}
