import { useId } from 'react';
import { smooth } from '../lib/atlas-motion';

// A separate sample of atomic hydrogen, with one free electron for each
// positive ion. Positions and trails are illustrative, not plasma kinetics.
const atoms = [
  // initial x, y, horizontal travel, electron lane
  [48, 72, 221, 45],
  [104, 124, 145, 153],
  [156, 69, -121, 98],
  [207, 124, -75, 99],
  [263, 73, 70, 46],
  [310, 126, -72, 99],
];

function Particle({
  t,
  uid,
  index,
}: {
  t: number;
  uid: string;
  index: number;
}) {
  const [x0, y0, travel, lane] = atoms[index];
  const start = 0.475 + x0 / 2000;
  const phase = index * 2.217;
  const x = x0 + 8 * Math.cos(phase + (t - start) * 23);
  const y = y0 + 3 * Math.sin(phase + (t - start) * 29);
  const ion = smooth(t, start - 0.014, start + 0.017);
  const burst = smooth(t, start - 0.006, start + 0.047);

  // The short trace follows the electron as it leaves its atom. All paths
  // are functions of the film position so scrubbing works in either direction.
  function electron(time: number) {
    const age = Math.max(0, time - start);
    const away = smooth(age, 0, 0.042);
    const u = age / (0.875 - start);
    return {
      x:
        x0 +
        8 * Math.cos(phase) +
        travel * u +
        away * 9 * Math.sin(u * 7 + phase),
      y:
        y0 +
        3 * Math.sin(phase) +
        away * (lane - y0 - 3 * Math.sin(phase) + 3 * Math.sin(u * 11 + phase)),
    };
  }
  const e = electron(t);
  const tail = Array.from({ length: 9 }, (_, i) => {
    const p = electron(t - i * 0.0042);
    return `${p.x},${p.y}`;
  }).join(' ');

  return (
    <g>
      <g transform={`translate(${x} ${y})`}>
        {ion < 1 && (
          <g opacity={1 - ion}>
            <circle r="32" fill={`url(#${uid}-cloud)`} />
            <circle r="14" stroke="#a4ccff" fill="#204975" />
            <text
              y="5"
              fill="#eefbff"
              fontWeight="600"
              fontSize="15"
              textAnchor="middle"
            >
              H
            </text>
          </g>
        )}
        {ion > 0 && (
          <g opacity={ion}>
            <circle r="32" fill={`url(#${uid}-amber)`} />
            {burst < 1 && (
              <circle
                r={12 + 24 * burst}
                fill="none"
                stroke="#ffde9b"
                opacity={1 - burst}
              />
            )}
            <circle r="11" fill={`url(#${uid}-ion)`} stroke="#ffdc9e" />
            <path
              d="M-5 0H5M0-5V5"
              stroke="#632b00"
              strokeWidth="2.4"
              strokeLinecap="round"
            />
          </g>
        )}
      </g>
      {t > start && (
        <g opacity={smooth(t, start, start + 0.014)}>
          <polyline
            points={tail}
            fill="none"
            stroke="#6edafa"
            strokeWidth="2"
            opacity=".42"
            strokeLinecap="round"
          />
          <g transform={`translate(${e.x} ${e.y})`}>
            <circle r="21" fill={`url(#${uid}-cloud)`} />
            <circle r="7.6" fill="#8cf2ff" stroke="#c7fbff" />
            <path
              d="M-3.9 0H3.9"
              stroke="#074467"
              strokeWidth="2.2"
              strokeLinecap="round"
            />
          </g>
        </g>
      )}
    </g>
  );
}

export function HydrogenPlasma({ uid, t }: { uid: string; t: number }) {
  const front = (t - 0.475) * 2000;
  const progress = smooth(t, 0.47, 0.64);
  return (
    <g>
      <defs>
        <radialGradient id={uid + '-field'}>
          <stop stopColor="#423179" />
          <stop offset="1" stopColor="#0b122c" />
        </radialGradient>
        <radialGradient id={uid + '-ion'} cx=".36" cy=".25" r=".78">
          <stop stopColor="#fff9ce" />
          <stop offset=".56" stopColor="#ffb456" />
          <stop offset="1" stopColor="#d75e1f" />
        </radialGradient>
        {['amber', 'cloud'].map((kind, i) => (
          <radialGradient key={kind} id={uid + '-' + kind}>
            <stop stopColor={i ? '#75eaff' : '#ffae4a'} stopOpacity=".84" />
            <stop
              offset="1"
              stopColor={i ? '#1ab5fb' : '#ff9024'}
              stopOpacity="0"
            />
          </radialGradient>
        ))}
        <linearGradient id={uid + '-energy'}>
          <stop stopColor="#7973ff" stopOpacity="0" />
          <stop offset="1" stopColor="#addfff" stopOpacity=".36" />
        </linearGradient>
      </defs>
      <rect
        x="5"
        y="3"
        width="350"
        height="190"
        rx="15"
        fill="#0b1728"
        stroke="#779ace"
        strokeOpacity=".45"
      />
      <rect
        x="6"
        y="4"
        width="348"
        height="188"
        rx="14"
        fill={`url(#${uid}-field)`}
        opacity={progress}
      />
      <text
        x="180"
        y="25"
        textAnchor="middle"
        fontSize="15"
        fontWeight="600"
        fill="#eef6ff"
      >
        {t < 0.485
          ? 'Atomic hydrogen'
          : t < 0.64
            ? 'Ionization'
            : 'Hydrogen plasma'}
      </text>
      {front > 12 && front < 350 && (
        <g
          transform={`translate(${front} 0)`}
          opacity={smooth(front, 12, 53) * (1 - smooth(front, 319, 350))}
        >
          <rect
            x="-32"
            y="34"
            width="32"
            height="126"
            fill={`url(#${uid}-energy)`}
          />
          <path d="M0 34V160" stroke="#c1dcff" strokeWidth="1.5" />
        </g>
      )}
      {atoms.map((_, i) => (
        <Particle key={i} index={i} uid={uid} t={t} />
      ))}
      <g fontSize="13.5" textAnchor="middle" fontWeight="500">
        <text
          x="180"
          y="181"
          fill="#b8d8f7"
          opacity={1 - smooth(t, 0.475, 0.5)}
        >
          Neutral atoms
        </text>
        <g opacity={smooth(t, 0.5, 0.535)}>
          <text x="109" y="181" fill="#ffd087">
            H⁺ Positive ions
          </text>
          <text x="251" y="181" fill="#99f4ff">
            e⁻ Free electrons
          </text>
        </g>
      </g>
    </g>
  );
}

export function PlasmaCloseup() {
  const uid = useId().replace(/[^a-z0-9_-]/gi, '');
  return (
    <g transform="translate(160 80) scale(.82) translate(-180 -98)">
      <HydrogenPlasma uid={uid} t={0.73} />
    </g>
  );
}
