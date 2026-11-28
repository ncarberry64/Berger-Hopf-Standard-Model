/* oxlint-disable jsx-a11y/prefer-tag-over-role -- The SVG is one accessible illustration. */
import {
  PARTICLE_CYCLE_SECONDS,
  PARTICLE_CYCLE_RATE,
  PARTICLE_SURFACE_Y,
  particleCycleFrame,
  particleSurfaceHeight,
  bubbleOutline,
  fluidCrestOutline,
  fluidCrestUpperPath,
} from '../lib/particle-cycle';

type Frame = ReturnType<typeof particleCycleFrame>;
type Body = Frame['parent'];

/** Shallow viewing angle: complete circular waves lie on the water plane. */
function Ripple({
  x,
  y,
  radius,
  opacity = 1,
}: {
  x: number;
  y: number;
  radius: number;
  opacity?: number;
}) {
  if (radius < 2 || opacity < 0.002) return null;
  return (
    <g fill="none" opacity={opacity}>
      <ellipse
        cx={x}
        cy={y + 1.7}
        rx={radius}
        ry={radius * 0.29}
        stroke="#051d2a"
        strokeWidth="4"
        opacity=".5"
      />
      <ellipse
        cx={x}
        cy={y}
        rx={radius}
        ry={radius * 0.29}
        stroke="#b6e1e0"
        strokeWidth="1.7"
        opacity=".76"
      />
      <ellipse
        cx={x}
        cy={y - 1.3}
        rx={radius - 1}
        ry={radius * 0.29 - 0.4}
        stroke="#e0eeeb"
        strokeWidth=".6"
        opacity=".5"
      />
    </g>
  );
}

function SpreadingRipples({
  x,
  y,
  radius,
  opacity,
}: {
  x: number;
  y: number;
  radius: number;
  opacity: number;
}) {
  return (
    <g>
      {[0, 18, 38, 60].map((offset, index) => (
        <Ripple
          key={index}
          x={x}
          y={y}
          radius={radius - offset}
          opacity={
            opacity *
            (1 - index * 0.16) *
            Math.min(1, Math.max(0, radius - offset) / 15)
          }
        />
      ))}
    </g>
  );
}

/** Every body has a shared contact point, a shallow dimple, and outward waves. */
function Contact({
  body,
  frame,
  bodyId,
  opacity = body.opacity,
}: {
  body: Body;
  frame: Frame;
  bodyId: string;
  opacity?: number;
}) {
  if (opacity < 0.002) return null;
  const { x, r, contactY, seed } = body;
  return (
    <g opacity={opacity}>
      {[0, 1, 2, 3].map((index) => {
        const progress =
          (frame.motionTime * 0.36 + index / 4 + seed * 0.11) % 1;
        // A wave stays where it was emitted while the droplet moves onward.
        const earlier = particleCycleFrame(
          Math.max(0, frame.t - progress / (PARTICLE_CYCLE_RATE * 0.18)),
        );
        const origin =
          bodyId === 'parent'
            ? earlier.parent
            : bodyId === 'incoming'
              ? earlier.incoming
              : earlier.daughters[Number(bodyId.split('-')[1])];
        return (
          <Ripple
            key={index}
            x={origin.x}
            y={origin.contactY}
            radius={r * 0.6 + progress * 94}
            opacity={Math.sin(progress * Math.PI) * 0.48}
          />
        );
      })}
      <ellipse
        cx={x + r * 0.15}
        cy={contactY + 3}
        rx={r * 0.85}
        ry={r * 0.17}
        fill="#071f2a"
        opacity=".38"
      />
      <ellipse
        cx={x}
        cy={contactY}
        rx={r * 0.51}
        ry={r * 0.12}
        fill="#0c2935"
        opacity=".8"
      />
      <ellipse
        cx={x}
        cy={contactY}
        rx={r * 0.62}
        ry={r * 0.15}
        fill="none"
        stroke="#a5d8d6"
        strokeWidth="1.2"
        opacity=".7"
      />
    </g>
  );
}

/** A simple rounded, glossy membrane; its lower pole is supplied by the surface. */
function Bubble({
  body,
  frame,
  id,
  formation = false,
  color = '#a8ced3',
}: {
  body: Body;
  frame: Frame;
  id: string;
  formation?: boolean;
  color?: string;
}) {
  const opacity = formation ? frame.formation.visibility : body.opacity;
  if (opacity < 0.002) return null;
  const { x, y, r } = body;
  const outline = formation
    ? fluidCrestOutline(frame)
    : bubbleOutline(r, body.wobble, frame.motionTime, body.seed, body.squeeze);
  const edge = formation ? fluidCrestUpperPath(frame) : outline;
  const material = formation ? 0.3 + frame.formation.progress * 0.7 : 1;
  return (
    <g transform={`translate(${x} ${y})`} opacity={opacity}>
      <defs>
        <clipPath id={`${id}-shape`}>
          <path d={outline} />
        </clipPath>
        <radialGradient id={`${id}-glass`} cx="33%" cy="24%" r="80%">
          <stop stopColor="#f2f5ed" />
          <stop offset=".2" stopColor="#d5e7e5" />
          <stop offset=".42" stopColor={color} />
          <stop offset=".68" stopColor="#527a89" />
          <stop offset=".88" stopColor="#193d51" />
          <stop offset="1" stopColor="#719fa9" />
        </radialGradient>
        <radialGradient id={`${id}-glint`}>
          <stop stopColor="white" stopOpacity=".96" />
          <stop offset=".45" stopColor="#f9ffff" stopOpacity=".55" />
          <stop offset="1" stopColor="white" stopOpacity="0" />
        </radialGradient>
        <linearGradient id={`${id}-refraction`} x1="0" y1="0" x2="0" y2="1">
          <stop stopColor="#071b31" stopOpacity="0" />
          <stop offset=".6" stopColor="#071b31" stopOpacity="0" />
          <stop offset=".78" stopColor="#071b31" stopOpacity=".55" />
          <stop offset="1" stopColor="#bfe5df" stopOpacity=".15" />
        </linearGradient>
      </defs>
      <path
        d={outline}
        fill={`url(#${id}-glass)`}
        fillOpacity={0.75 + material * 0.25}
      />
      <g clipPath={`url(#${id}-shape)`}>
        <path d={outline} fill={`url(#${id}-refraction)`} />
        <ellipse
          cx={-r * 0.29}
          cy={-r * 0.44}
          rx={r * 0.52}
          ry={r * 0.27}
          fill={`url(#${id}-glint)`}
          opacity={material}
          transform={`rotate(-30 ${-r * 0.29} ${-r * 0.44})`}
        />
        <path
          d={`M${-r} ${r * 0.35} Q0 ${r * 0.05} ${r} ${r * 0.37} L${r} ${r * 0.48} Q0 ${r * 0.23} ${-r} ${r * 0.47}Z`}
          fill="#b8d8dd"
          opacity={0.17 * material}
        />
        <path
          d={`M${-r * 0.77} ${-r * 0.15} Q${-r * 0.67} ${-r * 0.69} ${-r * 0.16} ${-r * 0.79}`}
          fill="none"
          stroke="#f0faf4"
          strokeWidth="1.7"
          strokeLinecap="round"
          opacity={0.75 * material}
        />
      </g>
      <path
        d={edge}
        fill="none"
        stroke="#d0eeea"
        strokeWidth="1.05"
        opacity=".85"
      />
    </g>
  );
}

export function LifecycleDrawing({
  seconds,
  prefix,
}: {
  seconds: number;
  prefix: string;
}) {
  const f = particleCycleFrame(seconds);
  const phase = (f.t / PARTICLE_CYCLE_SECONDS) * Math.PI * 2;
  const surfaceY = (x: number, y = PARTICLE_SURFACE_Y) =>
    y - particleSurfaceHeight(x, y, f);
  const bodies = [
    {
      body: f.parent,
      id: 'parent',
      color: '#a8ced3',
      formation: f.formation.active,
    },
    { body: f.incoming, id: 'incoming', color: '#c6d4d4', formation: false },
    ...f.daughters.map((body, i) => ({
      body,
      id: `daughter-${i}`,
      color: '#b1ccd3',
      formation: false,
    })),
  ];
  return (
    <svg
      viewBox="70 145 880 330"
      role="img"
      aria-labelledby={`${prefix}-title ${prefix}-description`}
    >
      <title
        id={`${prefix}-title`}
      >{`Particle lifecycle: ${f.phase.name.toLowerCase()}`}</title>
      <desc id={`${prefix}-description`}>
        A conceptual BHSM cycle: overlapping ripples build an upright rogue
        wave. Its thickness gathers at the top, rounds into a bulb, and pinches
        off at the water surface. The bubble rides the water and interacts with
        another surface-supported bubble. Three daughters spread along the same
        surface, wobble slightly and pop, leaving expanding circular ripples.
        This is an illustration, not a calculated fluid law, decay channel or
        energy transfer.
      </desc>
      <defs>
        <linearGradient id={`${prefix}-water`} x1="0" y1="0" x2=".15" y2="1">
          <stop stopColor="#163340" />
          <stop offset=".3" stopColor="#547d86" />
          <stop offset=".53" stopColor="#2b5969" />
          <stop offset=".73" stopColor="#467581" />
          <stop offset="1" stopColor="#15394a" />
        </linearGradient>
        <linearGradient id={`${prefix}-reflection`} x1="0" y1="0" x2="1" y2="0">
          <stop stopColor="#c7dad4" stopOpacity="0" />
          <stop offset=".45" stopColor="#c7dad4" stopOpacity=".13" />
          <stop offset="1" stopColor="#c7dad4" stopOpacity="0" />
        </linearGradient>
        <filter
          id={`${prefix}-soft`}
          x="-10%"
          y="-70%"
          width="120%"
          height="240%"
        >
          <feGaussianBlur stdDeviation="5" />
        </filter>
      </defs>
      {/* Water fills the view, including behind the droplets. No side-view edge. */}
      <rect
        x="70"
        y="145"
        width="880"
        height="330"
        fill={`url(#${prefix}-water)`}
      />
      <g filter={`url(#${prefix}-soft)`}>
        {[0, 1, 2, 3, 4, 5].map((i) => {
          const y = 179 + i * 53 + Math.sin(phase * 2 + i) * 7;
          return (
            <path
              key={i}
              d={`M40 ${y} Q320 ${y - 25 + Math.sin(phase * 3 + i) * 10} 520 ${y + 8} T980 ${y - 4} L980 ${y + 9} Q680 ${y + 18} 490 ${y + 20} T40 ${y + 13}Z`}
              fill={`url(#${prefix}-reflection)`}
            />
          );
        })}
      </g>
      {/* Quiet ambient wave trains give the surface depth without a line mesh. */}
      {[
        { x: 185, y: 280 },
        { x: 795, y: 369 },
      ].map((center, index) => (
        <g key={index}>
          {[0, 1, 2, 3, 4].map((ring) => {
            const p =
              ((f.t / PARTICLE_CYCLE_SECONDS) * 3 + ring / 5 + index * 0.23) %
              1;
            return (
              <Ripple
                key={ring}
                x={center.x}
                y={center.y}
                radius={25 + p * 230}
                opacity={Math.sin(p * Math.PI) * 0.13}
              />
            );
          })}
        </g>
      ))}
      {f.packets > 0.001 &&
        [205, 395].map((x, index) => (
          <g key={index}>
            {[0, 1, 2, 3].map((ring) => {
              const p = (f.motionTime * 0.18 + ring / 4 + index * 0.12) % 1;
              return (
                <Ripple
                  key={ring}
                  x={x}
                  y={344}
                  radius={15 + p * 160}
                  opacity={f.packets * Math.sin(p * Math.PI) * 0.44}
                />
              );
            })}
          </g>
        ))}
      <SpreadingRipples
        x={f.impactRipple.x}
        y={surfaceY(f.impactRipple.x)}
        radius={f.impactRipple.radius}
        opacity={f.impactRipple.opacity * 0.88}
      />
      {f.daughters.map((body, index) => (
        <SpreadingRipples
          key={index}
          x={body.x}
          y={surfaceY(body.x)}
          radius={body.ringRadius}
          opacity={body.ringOpacity}
        />
      ))}
      {bodies.map(({ body, id, formation }) => (
        <Contact
          key={id}
          body={body}
          frame={f}
          bodyId={id}
          opacity={formation ? f.formation.visibility * 0.8 : body.opacity}
        />
      ))}
      {bodies.map(
        ({ body, id, color, formation }) =>
          (id !== 'parent' || f.formation.active || f.formation.formed) && (
            <Bubble
              key={id}
              body={body}
              frame={f}
              id={`${prefix}-${id}`}
              color={color}
              formation={formation}
            />
          ),
      )}
      {/* Foreground menisci lap the lower poles so the bodies sit in the water. */}
      {bodies.map(({ body, id, formation }) => {
        const opacity = formation ? f.formation.progress : body.opacity;
        return (
          opacity > 0.001 && (
            <path
              key={id}
              d={`M${body.x - body.r * 0.45} ${body.contactY} Q${body.x} ${body.contactY + body.r * 0.13} ${body.x + body.r * 0.45} ${body.contactY}`}
              fill="none"
              stroke="#c0e6df"
              strokeWidth="1.6"
              opacity={opacity * 0.72}
            />
          )
        );
      })}
    </svg>
  );
}
