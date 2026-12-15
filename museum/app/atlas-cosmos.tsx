import type { ReactNode } from 'react';
import {
  filamentPoint,
  webEdges,
  webHubs,
  webNodes,
  webParticles,
  type Vec3,
} from '../lib/cosmic-web';

type Scene = { t: number; uid: string };
const turn = 2 * Math.PI;
const { cos, sin } = Math;
function ease(start: number, end: number, time: number) {
  const a = Math.min(1, Math.max(0, (time - start) / (end - start)));
  return a * a * (3 - 2 * a);
}

// Batch points into a few round-capped paths. Fixed, low-discrepancy samples
// give identical dust, stars and filaments on replay and when scrubbing.
const dot = (x: number, y: number) => `M${x.toFixed(1)} ${y.toFixed(1)}h.01`;
const sky = Array.from({ length: 460 }, (_, i) =>
  dot(((i * 267.531) % 386) - 193, ((i * 46.73) % 216) - 108),
).join('');

function Light({ id, color }: { id: string; color: string }) {
  return (
    <radialGradient id={id}>
      <stop stopColor={color} />
      <stop offset=".23" stopColor={color} stopOpacity=".38" />
      <stop offset="1" stopColor={color} stopOpacity="0" />
    </radialGradient>
  );
}

const worlds = [
  { orbit: 58, phase: 3.43, size: 5.5, color: '#dc8366' },
  { orbit: 98, phase: 0.72, size: 8, color: '#50aece' },
  { orbit: 146, phase: 5.85, size: 11, color: '#e1ac76' },
];
const speed = (r: number) => 13 * (98 / r) ** 1.5;
const belts = worlds.map(({ orbit, phase }, k) => ({
  angle: (t: number) => phase + (t - 0.37) * speed(orbit),
  grains: Array.from({ length: 270 }, (_, i) => {
    const dr = (7 + 4 * k) * sin(i * 232.07) * cos(i * 37.79);
    return {
      dr,
      da: (((i * 0.618034) % 1) - 0.5) * turn,
      rate: speed(orbit + dr) - speed(orbit),
      height: 5.7 * sin(i * 62.49) * sin(i * 33.75),
    };
  }),
}));

function PlanetaryDisk({ t, uid }: Scene) {
  const orbits = worlds.map(({ orbit, size, color }, i) => {
    const a = belts[i].angle(t);
    const x = orbit * cos(a);
    const y = -0.36 * orbit * sin(a);
    // Project a circular orbit at a fixed inclination. Faster inner grains
    // shear past slower ones before settling onto their host's orbit.
    const gather = ease(0.015 + i * 0.036, 0.29 + i * 0.048, t);
    const dust = ['', ''];
    belts[i].grains.forEach(({ dr, da, height, rate }, j) => {
      const spread = 1 - gather * (j % 5 === 0 ? 0.02 : 1);
      const r = orbit + dr * spread;
      const angle = a + spread * (da + rate * t);
      dust[j % 5 === 0 ? 0 : 1] += dot(
        r * cos(angle),
        -0.36 * r * sin(angle) + spread * height,
      );
    });
    const radius = size * (0.12 + 0.88 * gather);
    const light = `${uid}-world-${i}`;
    const world = (
      <g key={i} transform={`translate(${x} ${y})`}>
        <radialGradient id={light} cx=".15" cy=".48" r=".79">
          <stop stopColor="#ffebce" />
          <stop offset=".47" stopColor={color} />
          <stop offset=".83" stopColor="#172338" />
          <stop offset="1" stopColor="#080e20" />
        </radialGradient>
        <circle
          r={radius * 2.4}
          fill={`url(#${uid}-warm)`}
          opacity={0.48 * (1 - gather)}
        />
        <circle
          r={radius}
          fill={`url(#${light})`}
          transform={`rotate(${(Math.atan2(y, x) * 360) / turn})`}
        />
        {i === 2 && (
          <path
            transform={`rotate(23) scale(${radius})`}
            d="M-.95 -.24 A1.72 .39 0 1 0 .95 -.24"
            stroke="#ffe3b6"
            strokeWidth=".17"
            fill="none"
            opacity={gather * 0.78}
          />
        )}
      </g>
    );
    return { dust, world, y };
  });
  return (
    <g transform="rotate(-9)">
      <ellipse rx="182" ry="75" fill={`url(#${uid}-warm)`} opacity=".48" />
      {worlds.map(({ orbit, color }, i) => (
        <g key={orbit} fill="none" stroke={color}>
          <ellipse
            rx={orbit}
            ry={0.36 * orbit}
            strokeWidth={10 + i * 3}
            opacity=".065"
          />
          <ellipse
            rx={orbit}
            ry={0.36 * orbit}
            strokeWidth=".7"
            opacity=".52"
          />
          <path d={orbits[i].dust[0]} strokeWidth="1" opacity=".74" />
          <path
            d={orbits[i].dust[1]}
            stroke={i === 1 ? '#acebff' : '#ffd3a9'}
            strokeWidth="1.35"
          />
        </g>
      ))}
      {orbits.map(({ world, y }) => y < 0 && world)}
      <circle r={68 + 1.8 * cos(t * 25)} fill={`url(#${uid}-warm)`} />
      <ellipse rx="104" ry="9" fill={`url(#${uid}-warm)`} />
      <radialGradient id={`${uid}-sun`} cx=".4" cy=".43" r=".57">
        <stop stopColor="#fffff3" />
        <stop offset=".62" stopColor="#ffeeb1" />
        <stop offset=".93" stopColor="#ffad50" />
        <stop offset="1" stopColor="#ff7947" />
      </radialGradient>
      <circle r="18" fill={`url(#${uid}-sun)`} stroke="#ffd189" />
      {orbits.map(({ world, y }) => y >= 0 && world)}
    </g>
  );
}

// The pullback keeps the host star on one of the galaxy's spiral arms.
const spiral = (r: number) => r * 0.044 - 2.2;
const arms = Array.from({ length: 4 }, (_, arm) => {
  let traces = '';
  const stars = ['', '', ''];
  for (let j = 0; j < 560; j++) {
    const r = 5 + (arm % 2 ? 110 : 136) * (j / 560) ** 1.3;
    const a = (arm * turn) / 4 + spiral(r);
    if (j % 6 === 0)
      traces +=
        (j === 0 ? 'M' : 'L') +
        `${(r * cos(a)).toFixed(1)} ${(r * sin(a)).toFixed(1)}`;
    const spread = (13 + r * 0.29) * sin(j * 4.79 + arm) * cos(j * 9.81);
    stars[j % 3] += dot(
      r * cos(a) + spread * sin(j * 12.07),
      r * sin(a) + spread * cos(j * 12.07),
    );
  }
  return { traces, stars };
});
function SpiralGalaxy({ uid }: { uid: string }) {
  return (
    <g>
      <circle r="154" fill={`url(#${uid}-cool)`} opacity=".38" />
      <radialGradient
        id={`${uid}-arms`}
        gradientUnits="userSpaceOnUse"
        cx="0"
        cy="0"
        r="130"
      >
        <stop stopColor="#ffdebc" />
        <stop offset=".44" stopColor="#a9cbff" />
        <stop offset=".78" stopColor="#808eea" stopOpacity=".6" />
        <stop offset="1" stopColor="#6985ff" stopOpacity="0" />
      </radialGradient>
      {arms.map(({ traces, stars }, i) => (
        <g key={i} fill="none" opacity={i % 2 ? 0.68 : 1}>
          <path
            d={traces}
            stroke={`url(#${uid}-arms)`}
            opacity=".12"
            strokeWidth="31"
          />
          <path
            d={traces}
            stroke={`url(#${uid}-arms)`}
            opacity=".15"
            strokeWidth="12"
          />
          <path d={stars[0]} stroke="#818def" strokeWidth="4.8" opacity=".26" />
          <path
            d={stars[1]}
            stroke="#fff3cf"
            strokeWidth="1.55"
            opacity=".78"
          />
          <path
            d={stars[2]}
            stroke="#c3eaff"
            strokeWidth="1.95"
            opacity=".85"
          />
        </g>
      ))}
      <circle r="65" fill={`url(#${uid}-warm)`} />
      <circle r="29" fill={`url(#${uid}-warm)`} />
      <circle r="14" fill={`url(#${uid}-white)`} />
    </g>
  );
}
// Use the same synthetic filaments and three entrances as the full cosmic
// enclosure exhibit. Both close-ups meet at exactly the same camera pose.
const strands = webEdges.map((edge) =>
  Array.from({ length: 9 }, (_, i) => filamentPoint(edge, i / 8)),
);
const knots = webParticles.filter((_, i) => i % 5 === 0);
const localGroup = webNodes.reduce((best, p) => (best[2] > p[2] ? best : p));
function camera(s: number) {
  const radius =
    196 + 540 * (1 - ease(-0.37, -0.015, s)) - 112 * ease(0.04, 0.34, s);
  const turnAngle = 0.48 * s;
  const c = cos(turnAngle),
    d = sin(turnAngle);
  const [lx, ly, lz] = localGroup;
  const focus = 1 - ease(-0.32, -0.02, s);
  function project([x, y, z]: Vec3): Vec3 {
    return [
      radius * (c * x + d * z - focus * (c * lx + d * lz)),
      radius * (focus * ly - y),
      c * z - d * x,
    ];
  }
  return { radius, project };
}
type View = ReturnType<typeof camera>;
function Filaments({ t, uid, view }: Scene & { view: View }) {
  const { project } = view;
  let lines = '';
  for (const strand of strands) {
    let active = false;
    for (const point of strand) {
      const [x, y, z] = project(point);
      if (z > 0)
        lines += `${active ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`;
      active = z > 0;
    }
  }
  const dots = ['', '', ''];
  const spread = view.radius * 0.026;
  for (const { position, warm, brightness, size } of knots) {
    const [x, y, z] = project(position);
    if (z <= 0 || Math.abs(x) > 210 || Math.abs(y) > 125) continue;
    dots[warm ? 1 : 0] += dot(x, y);
    const dx = (brightness - 0.54) * spread * 5;
    const dy = (size - 0.44) * spread * 3;
    dots[2] += dot(x + dx, y + dy) + dot(x - dy, y + dx);
  }
  return (
    <g opacity={ease(-0.34, -0.1, t) * (1 - ease(0.33, 0.72, t))}>
      <path
        d={lines}
        stroke="#7e5bd8"
        strokeWidth="8"
        fill="none"
        opacity=".14"
      />
      <path
        d={lines}
        stroke="#a5c6ff"
        strokeWidth="2.5"
        fill="none"
        opacity=".22"
      />
      <path
        d={lines}
        stroke="#ceecff"
        strokeWidth=".65"
        fill="none"
        opacity=".54"
      />
      <path
        d={dots[2]}
        fill="none"
        stroke="#9da6ff"
        opacity=".58"
        strokeWidth="1.15"
      />
      <path
        d={dots[0]}
        fill="none"
        stroke="#b5d8ff"
        opacity=".85"
        strokeWidth="1.4"
      />
      <path d={dots[1]} fill="none" stroke="#ffdfad" strokeWidth="2.1" />
      {webNodes.map((p, i) => {
        const [x, y, z] = project(p);
        if (z <= 0 || Math.abs(x) > 216 || Math.abs(y) > 135) return null;
        const r = webHubs.includes(i) ? 19 : 7 + (i % 7);
        return (
          <g key={i} opacity={ease(0, 0.22, z)}>
            <circle
              cx={x}
              cy={y}
              r={r * (1 + 0.16 * sin(i + 13 * t))}
              fill={`url(#${uid}-${i % 3 === 0 ? 'warm' : 'cool'})`}
            />
            <circle cx={x} cy={y} r={r * 0.12} fill="#fff6dc" />
          </g>
        );
      })}
    </g>
  );
}

function Worlds({ t, uid }: Scene) {
  const view = camera(t - 1);
  const [hx, hy] = view.project(localGroup);
  const pull = ease(0.36, 0.595, t);
  const leave = ease(0.66, 0.925, t);
  const scale = 0.01 + (1 - leave) ** 2 * 0.99 + 3.8 * (1 - pull) ** 2;
  const spin = -1.95 * (t - 0.57);
  const tilt = -turn / 30;
  const dx = 66 * cos(spiral(66) + spin) * scale;
  const dy = 66 * sin(spiral(66) + spin) * scale * 0.57;
  const ax = dx * cos(tilt) - dy * sin(tilt);
  const ay = dx * sin(tilt) + dy * cos(tilt);
  const x = hx - ax * (1 - pull),
    y = hy - ay * (1 - pull);
  return (
    <g>
      {t > 0.66 && <Filaments uid={uid} t={t - 1} view={view} />}
      {t > 0.38 && t < 0.96 && (
        <g
          opacity={ease(0.38, 0.54, t) * (1 - ease(0.88, 0.96, t))}
          transform={`translate(${x} ${y}) scale(${scale}) rotate(-12) scale(1 .57) rotate(${(spin * 360) / turn})`}
        >
          <SpiralGalaxy uid={uid} />
        </g>
      )}
      {t < 0.64 && (
        <g
          transform={`translate(${x + ax} ${y + ay}) scale(${0.106 ** pull})`}
          opacity={1 - ease(0.52, 0.64, t)}
        >
          <PlanetaryDisk t={t} uid={uid} />
        </g>
      )}
    </g>
  );
}

function SharedCore({ t, uid, view }: Scene & { view: View }) {
  const concentration = ease(0.28, 0.49, t);
  const evaporation = ease(0.66, 0.85, t);
  const link = ease(0.39, 0.625, t);
  // A reading cue on the gold line, not a particle entering the core.
  // Use the same path for both strokes so the glint follows the rotation.
  const highlight = t < 0.625 ? link : ease(0.625, 0.8, t);
  const strength = sin(Math.PI * highlight);
  const r = 10 * concentration * (1 - evaporation);
  return (
    <g opacity={concentration}>
      {webHubs.map((index, i) => {
        const [x, y] = view.project(webNodes[index]);
        const curve = `M${x} ${y} Q${x * 0.6 - y * 0.44} ${y * 0.6 + x * 0.44} 0 0`;
        return (
          <g key={index}>
            <g opacity={1 - ease(0.75, 0.85, t)} fill="none">
              <path
                d={curve}
                pathLength={1}
                stroke="#ff9944"
                strokeOpacity=".28"
                strokeWidth="4"
                strokeDasharray={`${link} 1`}
              />
              <path
                d={curve}
                pathLength={1}
                stroke="#ffdcab"
                strokeWidth="1.2"
                strokeDasharray={`${link} 1`}
              />
              {strength > 0.001 && (
                <path
                  d={curve}
                  pathLength={1}
                  stroke="#fffce8"
                  strokeWidth={1.3 + 1.6 * strength}
                  strokeOpacity={strength}
                  strokeDasharray=".07 1"
                  strokeDashoffset={0.07 - highlight}
                />
              )}
            </g>
            <g transform={`translate(${x} ${y}) rotate(${i * 28 - 30})`}>
              <circle
                r={27 + evaporation * 18}
                fill={`url(#${uid}-warm)`}
                opacity={0.95 - evaporation * 0.9}
              />
              <circle
                r={r + evaporation * 32}
                stroke="#ffe3ca"
                strokeOpacity={evaporation * (1 - evaporation) * 2.7}
                fill="none"
              />
              <g transform={`scale(${r * 0.1})`}>
                <ellipse
                  rx="22"
                  ry="5"
                  stroke="#ff954a"
                  strokeWidth="3"
                  fill="none"
                />
                <circle
                  r="10"
                  fill="#010106"
                  stroke="#fff1c5"
                  strokeWidth="1.2"
                />
                <path
                  d="M-22 0 A22 5 0 0 0 22 0"
                  fill="none"
                  stroke="#ffd996"
                  strokeWidth="2.3"
                />
              </g>
            </g>
          </g>
        );
      })}
      <circle r={40 * link} fill={`url(#${uid}-white)`} />
      <circle r={6.5 * link} fill="#fff" />
    </g>
  );
}
function CosmicCycle({
  t,
  uid,
  returnProgress,
}: Scene & { returnProgress: number }) {
  const view = camera(t);
  // The proposed endpoint is one instantaneous global change, never a set
  // of individual white-hole flashes or a front sweeping over the surface.
  const release = t >= 0.85;
  return (
    <g
      opacity={1 - ease(0.35, 1, returnProgress)}
      transform={`scale(${1 - 0.5 * returnProgress})`}
    >
      <circle
        r={view.radius}
        stroke="#acdcff"
        strokeWidth=".85"
        strokeOpacity={ease(0.21, 0.35, t)}
        fill={`url(#${uid}-${release ? 'sphere' : 'shell'})`}
        fillOpacity={ease(0.2, 0.35, t)}
      />
      {t < 0.72 && <Filaments t={t} uid={uid} view={view} />}
      {t > 0.28 && !release && <SharedCore t={t} uid={uid} view={view} />}
      {release && (
        <g>
          <circle
            r={143 + 12 * ease(0.85, 1, t)}
            fill={`url(#${uid}-white)`}
            opacity=".6"
          />
          <ellipse
            rx={184 - 50 * ease(0.85, 1, t)}
            ry="9"
            fill={`url(#${uid}-white)`}
          />
        </g>
      )}
    </g>
  );
}

export function CosmicBuild({
  level,
  t,
  uid,
  core,
}: Scene & { level: number; core?: ReactNode }) {
  // The white sphere appears everywhere at once. Hold it, then match its
  // 84-unit radius to the 42-unit opening core. The camera transition
  // belongs to the tour, not to the proposed white-hole event.
  const returnProgress = core ? ease(0.901, 1, t) : 0;
  if (returnProgress === 1) return core;
  return (
    <>
      {returnProgress > 0 && (
        <g opacity={ease(0, 0.49, returnProgress)}>{core}</g>
      )}
      <g transform="translate(180 98)" strokeLinecap="round">
        <defs>
          <Light id={`${uid}-warm`} color="#ffa253" />
          <Light id={`${uid}-cool`} color="#829cff" />
          <Light id={`${uid}-white`} color="#ffffff" />
          <radialGradient id={`${uid}-shell`}>
            <stop stopColor="#080c1d" />
            <stop offset=".8" stopColor="#17223c" />
            <stop offset="1" stopColor="#476890" />
          </radialGradient>
          <radialGradient id={`${uid}-sphere`} cx=".39" cy=".32" r=".71">
            <stop stopColor="#ffffff" />
            <stop offset=".66" stopColor="#ffffff" />
            <stop offset=".95" stopColor="#d1e6ff" />
            <stop offset="1" stopColor="#f3fcff" />
          </radialGradient>
        </defs>
        <path
          d={sky}
          fill="none"
          stroke="#c5d5fe"
          strokeWidth=".84"
          opacity={0.53 * (1 - returnProgress)}
        />
        {level === 7 ? (
          <Worlds t={t} uid={uid} />
        ) : (
          <CosmicCycle t={t} uid={uid} returnProgress={returnProgress} />
        )}
      </g>
    </>
  );
}
