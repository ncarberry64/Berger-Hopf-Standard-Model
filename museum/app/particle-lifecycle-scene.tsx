/* oxlint-disable jsx-a11y/prefer-tag-over-role -- The SVG is one accessible illustration. */
import {
  PARTICLE_CYCLE_SECONDS,
  PARTICLE_CYCLE_RATE,
  PARTICLE_SURFACE_Y,
  particleCycleFrame,
  particleSurfaceHeight,
  particleSurfacePoint,
  wavePacketCenters,
  bubbleOutline,
  fluidCrestOutline,
  fluidCrestUpperPath,
} from '../lib/particle-cycle';
import {
  collisionEvent,
  collisionProductPath,
} from '../lib/particle-collision';

type Frame = ReturnType<typeof particleCycleFrame>;
type Body = Frame['parent'];

/** Shallow viewing angle: complete circular waves lie on the water plane. */
function Ripple({
  x,
  y,
  radius,
  opacity = 1,
  frame,
}: {
  x: number;
  y: number;
  radius: number;
  opacity?: number;
  frame?: Frame;
}) {
  if (radius < 2 || opacity < 0.002) return null;
  if (frame) {
    const path =
      Array.from({ length: 97 }, (_, i) => {
        const angle = (i / 96) * Math.PI * 2;
        const point = particleSurfacePoint(
          x + Math.cos(angle) * radius,
          y + Math.sin(angle) * radius * 0.29,
          frame,
        );
        return `${i ? 'L' : 'M'}${point.x.toFixed(2)} ${point.y.toFixed(2)}`;
      }).join(' ') + 'Z';
    return (
      <g fill="none" opacity={opacity}>
        <path
          d={path}
          stroke="#051d2a"
          strokeWidth="4"
          opacity=".5"
          transform="translate(0 1.7)"
        />
        <path d={path} stroke="#b6e1e0" strokeWidth="1.7" opacity=".76" />
      </g>
    );
  }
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
      {radius > 2 && opacity > 0.002 && (
        <g fill="none" opacity={opacity}>
          <ellipse
            cx={x}
            cy={y + 3}
            rx={radius}
            ry={radius * 0.29}
            stroke="#062433"
            strokeWidth="10"
            opacity=".3"
          />
          <ellipse
            cx={x}
            cy={y}
            rx={radius}
            ry={radius * 0.29}
            stroke="#c9eeea"
            strokeWidth="4.5"
            opacity=".58"
          />
          <ellipse
            cx={x}
            cy={y - 1.5}
            rx={radius}
            ry={radius * 0.29}
            stroke="#f2ffef"
            strokeWidth="1.3"
            opacity=".8"
          />
        </g>
      )}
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
  const opening = formation ? 0 : body.ruptureProgress;
  const holeRadius = r * opening * 2.7;
  const holeX = r * (body.seed % 2 ? 0.22 : -0.2);
  const holeY = -r * 0.48;
  return (
    <g transform={`translate(${x} ${y})`} opacity={opacity}>
      <defs>
        <clipPath id={`${id}-shape`}>
          <path d={outline} />
        </clipPath>
        <mask
          id={`${id}-opening`}
          maskUnits="userSpaceOnUse"
          x={-r * 2}
          y={-r * 2}
          width={r * 4}
          height={r * 4}
        >
          <rect
            x={-r * 2}
            y={-r * 2}
            width={r * 4}
            height={r * 4}
            fill="white"
          />
          {opening > 0 && (
            <ellipse
              cx={holeX}
              cy={holeY}
              rx={holeRadius}
              ry={holeRadius * 0.94}
              fill="black"
            />
          )}
        </mask>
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
      <g mask={opening > 0 ? `url(#${id}-opening)` : undefined}>
        <path
          d={outline}
          fill={`url(#${id}-glass)`}
          fillOpacity={0.9 + material * 0.1}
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
      {opening > 0 && opening < 0.95 && (
        <g clipPath={`url(#${id}-shape)`} fill="none">
          <ellipse
            cx={holeX}
            cy={holeY}
            rx={holeRadius + 1.4}
            ry={(holeRadius + 1.4) * 0.94}
            stroke="#163d4c"
            strokeWidth="5"
            opacity=".65"
          />
          <ellipse
            cx={holeX}
            cy={holeY}
            rx={holeRadius + 2}
            ry={(holeRadius + 2) * 0.94}
            stroke="#e9fff5"
            strokeWidth="2.1"
          />
        </g>
      )}
    </g>
  );
}

/** Retracting membrane ribbons flatten into the same contact patch as the waves. */
function RuptureRim({ body, color }: { body: Body; color: string }) {
  if (body.ruptureOpacity < 0.002) return null;
  const spread = body.ruptureProgress;
  const width = body.r * (1 + spread * 1.4);
  const height = body.r * (1.1 - spread * 0.78);
  return (
    <g fill="none" strokeLinecap="round" opacity={body.ruptureOpacity}>
      {[-1, 1].map((side) => (
        <path
          key={side}
          d={`M${body.x + side * width * 0.3} ${body.contactY - height} Q${body.x + side * width * 1.15} ${body.contactY - height * 0.78} ${body.x + side * width} ${body.contactY} Q${body.x + side * width * 0.76} ${body.contactY + width * 0.12} ${body.x + side * width * 0.42} ${body.contactY + width * 0.08}`}
          stroke={color}
          strokeWidth="2.6"
        />
      ))}
      <path
        d={`M${body.x - width} ${body.contactY} Q${body.x} ${body.contactY + width * 0.35} ${body.x + width} ${body.contactY}`}
        stroke="#e5fff1"
        strokeWidth="1.8"
        opacity=".8"
      />
    </g>
  );
}

/** Short, drifting reflections reveal the moving water without drawing a mesh. */
function SurfaceFlow({ frame, prefix }: { frame: Frame; prefix: string }) {
  const phase = (frame.t / PARTICLE_CYCLE_SECONDS) * Math.PI * 2;
  return (
    <g data-water-flow="continuous">
      {Array.from({ length: 9 }, (_, index) => {
        const centerX = 510 + Math.sin(phase + index * 2.399) * 390;
        const row = 164 + index * 37 + Math.sin(phase * 2 + index * 1.7) * 9;
        const halfWidth = 150 + (index % 3) * 44;
        const thickness = 3 + (1 + Math.sin(phase * 3 + index)) * 2.5;
        const points = Array.from({ length: 49 }, (_, sample) => {
          const u = sample / 48;
          const point = particleSurfacePoint(
            centerX + (u - 0.5) * halfWidth * 2,
            row +
              Math.sin(u * Math.PI) * 12 +
              (u - 0.5) * 18 * Math.sin(phase + index),
            frame,
          );
          return { ...point, width: Math.sin(u * Math.PI) ** 1.5 * thickness };
        });
        const top = points
          .map(
            (point, i) =>
              `${i ? 'L' : 'M'}${point.x.toFixed(2)} ${(point.y - point.width * 0.35).toFixed(2)}`,
          )
          .join(' ');
        const bottom = [...points]
          .reverse()
          .map(
            (point) =>
              `L${point.x.toFixed(2)} ${(point.y + point.width).toFixed(2)}`,
          )
          .join(' ');
        const path = `${top} ${bottom}Z`;
        return (
          <g
            key={index}
            opacity={0.75 + 0.25 * Math.sin(phase * 2 + index) ** 2}
          >
            <path
              d={path}
              fill="#032637"
              opacity=".24"
              transform="translate(0 4)"
              filter={`url(#${prefix}-soft)`}
            />
            <path d={path} fill="#bbddd9" opacity=".19" />
            <path
              d={path}
              fill="#d6ece3"
              opacity=".08"
              filter={`url(#${prefix}-soft)`}
            />
          </g>
        );
      })}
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
  const surfaceY = (x: number, y = PARTICLE_SURFACE_Y) =>
    y - particleSurfaceHeight(x, y, f);
  const bodies = [
    {
      body: f.parent,
      id: 'parent',
      color: collisionEvent.incoming[0].color,
      formation: f.formation.active,
    },
    {
      body: f.incoming,
      id: 'incoming',
      color: collisionEvent.incoming[1].color,
      formation: false,
    },
    ...f.daughters.map((body, i) => ({
      body,
      id: `daughter-${i}`,
      color: collisionEvent.outgoing[i].color,
      formation: false,
    })),
  ].sort((a, b) => a.body.surfaceY - b.body.surfaceY);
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
        off with a short recoil and a spreading surface wave. This BHSM picture
        represents an electron, carried by pilot waves into an electron–positron
        collision. The scene reuses the museum’s selected ten-GeV two-body
        demonstration: a negative and a positive muon leave the encounter with
        conserved four-momentum. Incoming membranes rupture and reform as two
        irregular daughter envelopes. These wobble and pop in turn, sending
        ripples from their surface contacts. Ripples visualize proposed energy
        release in the BHSM picture; their amplitudes and the{' '}
        {PARTICLE_CYCLE_SECONDS}-second pace are illustrative, not a calibrated
        energy transfer or a physical muon-decay sequence.
      </desc>
      <defs>
        <linearGradient id={`${prefix}-water`} x1="0" y1="0" x2=".15" y2="1">
          <stop stopColor="#163340" />
          <stop offset=".3" stopColor="#547d86" />
          <stop offset=".53" stopColor="#2b5969" />
          <stop offset=".73" stopColor="#467581" />
          <stop offset="1" stopColor="#15394a" />
        </linearGradient>
        <linearGradient
          id={`${prefix}-crest-reflection`}
          x1="0"
          y1="0"
          x2="1"
          y2="0"
        >
          <stop stopColor="#c1e2df" stopOpacity="0" />
          <stop offset=".25" stopColor="#c1e2df" stopOpacity=".62" />
          <stop offset=".75" stopColor="#c1e2df" stopOpacity=".62" />
          <stop offset="1" stopColor="#c1e2df" stopOpacity="0" />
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
      <SurfaceFlow frame={f} prefix={prefix} />
      {/* These reflections sample the very same rising profile as the birth contour. */}
      {f.formation.progress < 1 &&
        [320, 344, 368].map((row, index) => {
          const points = Array.from({ length: 81 }, (_, i) =>
            particleSurfacePoint(145 + (i / 80) * 310, row, f),
          );
          const path = points
            .map(
              (p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(2)} ${p.y.toFixed(2)}`,
            )
            .join(' ');
          return (
            <g
              key={`gathering-${row}`}
              opacity={f.crest * (1 - f.formation.progress) * 0.38}
            >
              <path
                d={path}
                fill="none"
                stroke={`url(#${prefix}-crest-reflection)`}
                strokeWidth="7"
                opacity=".35"
                transform="translate(0 3)"
              />
              <path
                d={path}
                fill="none"
                stroke={`url(#${prefix}-crest-reflection)`}
                strokeWidth={index === 1 ? 2.4 : 1.3}
              />
            </g>
          );
        })}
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
                opacity={Math.sin(p * Math.PI) * 0.18}
                frame={f}
              />
            );
          })}
        </g>
      ))}
      {f.packets > 0.001 &&
        wavePacketCenters(f).map((x, index) => (
          <g key={index}>
            {[0, 1, 2, 3].map((ring) => {
              const p = (f.motionTime * 0.18 + ring / 4 + index * 0.12) % 1;
              return (
                <Ripple
                  key={ring}
                  x={x}
                  y={344}
                  radius={15 + p * 160}
                  opacity={
                    f.packets *
                    Math.sin(p * Math.PI) *
                    0.44 *
                    (1 - 0.65 * f.crest)
                  }
                  frame={f}
                />
              );
            })}
          </g>
        ))}
      <SpreadingRipples
        x={f.formation.pinchRipple.x}
        y={surfaceY(
          f.formation.pinchRipple.x,
          f.formation.pinchRipple.surfaceY,
        )}
        radius={f.formation.pinchRipple.radius}
        opacity={f.formation.pinchRipple.opacity}
      />
      <SpreadingRipples
        x={f.impactRipple.x}
        y={surfaceY(f.impactRipple.x)}
        radius={f.impactRipple.radius}
        opacity={f.impactRipple.opacity}
      />
      {/* Actual selected event momenta supply both the product paths and their endpoints. */}
      {f.eventReveal > 0 &&
        collisionEvent.outgoing.map((product, index) => {
          const points = collisionProductPath(
            index,
            f.eventReveal,
            f.eventVertex,
          );
          const path = points
            .map((point, i) => {
              const projected = particleSurfacePoint(
                point.x,
                point.surfaceY,
                f,
              );
              return `${i ? 'L' : 'M'}${projected.x.toFixed(2)} ${projected.y.toFixed(2)}`;
            })
            .join(' ');
          return (
            <g
              key={`event-track-${index}`}
              opacity={f.daughters[index].opacity}
              fill="none"
            >
              <path
                d={path}
                stroke={product.color}
                strokeWidth="8"
                opacity=".14"
              />
              <path
                d={path}
                stroke={product.color}
                strokeWidth="2.2"
                opacity=".85"
              />
            </g>
          );
        })}
      {f.collisionBurst.opacity > 0.002 && (
        <g opacity={f.collisionBurst.opacity} fill="none">
          <ellipse
            cx={f.collisionBurst.x}
            cy={surfaceY(f.collisionBurst.x)}
            rx={f.collisionBurst.radius}
            ry={f.collisionBurst.radius * 0.29}
            stroke="#e9fff5"
            strokeWidth="8"
            opacity=".28"
          />
          <ellipse
            cx={f.collisionBurst.x}
            cy={surfaceY(f.collisionBurst.x)}
            rx={f.collisionBurst.radius}
            ry={f.collisionBurst.radius * 0.29}
            stroke="#fbfff4"
            strokeWidth="2.2"
            opacity=".9"
          />
        </g>
      )}
      {f.daughters.map((body, index) => (
        <SpreadingRipples
          key={index}
          x={body.x}
          y={body.contactY}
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
      {bodies.map(({ body, id, color }) => (
        <RuptureRim key={`rupture-${id}`} body={body} color={color} />
      ))}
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
