'use client';

import { useEffect, useId, useState, type ReactNode } from 'react';
import { useSceneClock } from './use-scene-clock';
import { ExhibitReview } from './exhibit-review';
import { MuseumVisitorGuide } from './museum-visitor-guide';
import { MuseumEvidenceGuide } from './museum-evidence-guide';
import { followExhibit } from '../lib/exhibit-navigation';
import {
  PARTICLE_CYCLE_SECONDS,
  PARTICLE_SURFACE_Y,
  particleCyclePhases,
  particleCycleFrame,
  particleSurfaceHeight,
  bubbleOutline,
  cycleSmooth,
} from '../lib/particle-cycle';

type BubbleProps = {
  id: string;
  x: number;
  y: number;
  r: number;
  opacity: number;
  time: number;
  color: string;
  wobble?: number;
  seed?: number;
  squeeze?: number;
  pilot?: boolean;
  surfaceY: number;
  contactY: number;
  contactWidth: number;
  frame: ReturnType<typeof particleCycleFrame>;
};

/** A refractive membrane with moving wave fronts visible through its interior. */
function Bubble({
  id,
  x,
  y,
  r,
  opacity,
  time,
  color,
  wobble = 0.018,
  seed = 0,
  squeeze = 0,
  pilot = false,
  surfaceY,
  contactY,
  frame,
}: BubbleProps) {
  const outline = bubbleOutline(r, wobble, time, seed, squeeze);
  if (opacity <= 0.001) return null;
  return (
    <g transform={`translate(${x} ${y})`} opacity={opacity}>
      <defs>
        <clipPath id={`${id}-clip`}>
          <path d={outline} />
        </clipPath>
        <radialGradient id={`${id}-glass`} cx="31%" cy="23%" r="81%">
          <stop stopColor="#fffef5" stopOpacity=".99" />
          <stop offset=".17" stopColor="#e8f4f1" stopOpacity=".94" />
          <stop offset=".39" stopColor={color} stopOpacity=".78" />
          <stop offset=".64" stopColor="#7591b2" stopOpacity=".86" />
          <stop offset=".84" stopColor="#324c72" stopOpacity=".95" />
          <stop offset="1" stopColor="#102b43" stopOpacity=".99" />
        </radialGradient>
        <linearGradient id={`${id}-shade`} x1="0" y1="0" x2=".25" y2="1">
          <stop offset=".3" stopColor="#0b1d37" stopOpacity="0" />
          <stop offset=".76" stopColor="#102a43" stopOpacity=".23" />
          <stop offset="1" stopColor="#041222" stopOpacity=".82" />
        </linearGradient>
        <radialGradient id={`${id}-shine`}>
          <stop stopColor="#ffffff" stopOpacity=".95" />
          <stop offset=".4" stopColor="#f5ffff" stopOpacity=".6" />
          <stop offset="1" stopColor="#f3fdff" stopOpacity="0" />
        </radialGradient>
        <linearGradient id={`${id}-rim`} x1="0" y1="0" x2="1" y2="1">
          <stop stopColor="#f1fff9" />
          <stop offset=".35" stopColor={color} />
          <stop offset=".64" stopColor="#ba9ddd" />
          <stop offset=".84" stopColor="#668fbc" />
          <stop offset="1" stopColor="#aef3e8" />
        </linearGradient>
      </defs>
      <path
        d={outline}
        fill={`url(#${id}-glass)`}
        stroke={`url(#${id}-rim)`}
        strokeWidth="1.1"
      />
      <g clipPath={`url(#${id}-clip)`} fill="none">
        {Array.from({ length: pilot ? 5 : 3 }, (_, row) => {
          const points = Array.from({ length: 41 }, (_, point) => {
            const px = -r * 1.2 + (point / 40) * r * 2.4;
            const py =
              (row - (pilot ? 2 : 1)) * r * 0.28 +
              Math.sin(px * 0.085 - time * 2.7 + seed + row * 0.9) * r * 0.16;
            return `${point ? 'L' : 'M'}${px.toFixed(2)} ${py.toFixed(2)}`;
          }).join(' ');
          return (
            <path
              key={row}
              d={points}
              stroke={row % 2 ? '#f4d6ff' : '#b8f6ff'}
              strokeWidth={pilot ? 1.5 : 0.9}
              opacity={pilot ? 0.24 : 0.11}
            />
          );
        })}
        {Array.from({ length: 6 }, (_, row) => {
          const points = Array.from({ length: 35 }, (_, i) => {
            const px = (i / 34 - 0.5) * r * 2.3;
            const sampled = particleSurfaceHeight(
              x + px * 1.55,
              surfaceY + (row - 2) * 7,
              frame,
            );
            const bend = (px / r) ** 2 * r * 0.16;
            const py = r * 0.18 + (row - 2) * r * 0.14 - sampled * 0.16 + bend;
            return `${i ? 'L' : 'M'}${px.toFixed(2)} ${py.toFixed(2)}`;
          }).join(' ');
          return (
            <path
              key={`refracted-${row}`}
              d={points}
              stroke={row % 2 ? '#d0d9ff' : '#b6f6ec'}
              strokeWidth="1.1"
              opacity=".25"
            />
          );
        })}
        <ellipse
          cx={-r * 0.18}
          cy={r * 0.5}
          rx={r * 0.72}
          ry={r * 0.15}
          stroke={color}
          opacity=".32"
        />
      </g>
      <path d={outline} fill={`url(#${id}-shade)`} />
      <g clipPath={`url(#${id}-clip)`}>
        <ellipse
          cx={-r * 0.27}
          cy={-r * 0.43}
          rx={r * 0.61}
          ry={r * 0.27}
          fill={`url(#${id}-shine)`}
          transform={`rotate(-35 ${-r * 0.27} ${-r * 0.43})`}
        />
        <path
          d={`M${-r * 0.88} ${-r * 0.05} Q${-r * 0.35} ${-r * 0.42} ${r * 0.76} ${-r * 0.09} Q${r * 0.18} ${-r * 0.14} ${-r * 0.82} ${r * 0.08}Z`}
          fill="#edf8ff"
          opacity=".16"
        />
        <ellipse
          cx={r * 0.36}
          cy={r * 0.44}
          rx={r * 0.36}
          ry={r * 0.16}
          fill={color}
          opacity=".16"
          transform={`rotate(-25 ${r * 0.36} ${r * 0.44})`}
        />
        <ellipse
          cx="0"
          cy={contactY - y - r * 0.055}
          rx={r * 0.52}
          ry={r * 0.055}
          fill="#a7f2e9"
          opacity=".36"
        />
        <path
          d={`M${-r * 0.7} ${-r * 0.16} Q${-r * 0.63} ${-r * 0.7} ${-r * 0.08} ${-r * 0.79}`}
          fill="none"
          stroke="#f5fbff"
          strokeWidth="2.2"
          strokeLinecap="round"
          opacity=".68"
        />
        <path
          d={`M${r * 0.69} ${r * 0.16} Q${r * 0.65} ${r * 0.65} ${r * 0.22} ${r * 0.82}`}
          fill="none"
          stroke={color}
          strokeWidth="2"
          strokeLinecap="round"
          opacity=".66"
        />
        <ellipse
          cx={-r * 0.36}
          cy={-r * 0.55}
          rx={r * 0.1}
          ry={r * 0.06}
          fill="#fff"
          opacity=".8"
          transform="rotate(-30)"
        />
      </g>
    </g>
  );
}

/** Shadow, caustic and meniscus are drawn before every membrane for consistent depth. */
function ContactPatch({
  id,
  x,
  contactY,
  contactWidth,
  r,
  opacity,
  time,
  color,
  activity = 1,
}: {
  id: string;
  x: number;
  contactY: number;
  contactWidth: number;
  r: number;
  opacity: number;
  time: number;
  color: string;
  activity?: number;
}) {
  if (opacity <= 0.001) return null;
  const width = Math.max(r * 0.6, contactWidth);
  return (
    <g opacity={opacity}>
      <defs>
        <radialGradient id={`${id}-contact-shadow`}>
          <stop stopColor="#020710" stopOpacity=".92" />
          <stop offset=".45" stopColor="#061323" stopOpacity=".63" />
          <stop offset="1" stopColor="#061323" stopOpacity="0" />
        </radialGradient>
        <radialGradient id={`${id}-contact-caustic`}>
          <stop stopColor={color} stopOpacity=".32" />
          <stop offset=".6" stopColor={color} stopOpacity=".12" />
          <stop offset="1" stopColor={color} stopOpacity="0" />
        </radialGradient>
      </defs>
      <ellipse
        cx={x + r * 0.16}
        cy={contactY + 5}
        rx={width * 1.65}
        ry={r * 0.24}
        fill={`url(#${id}-contact-shadow)`}
      />
      <ellipse
        cx={x - r * 0.15}
        cy={contactY + 1}
        rx={width * 1.35}
        ry={r * 0.19}
        fill={`url(#${id}-contact-caustic)`}
      />
      <g fill="none" stroke={color} strokeWidth="1.2">
        {[0, 1, 2].map((ring) => {
          const ripple = (time * 0.24 + ring / 3) % 1;
          return (
            <ellipse
              key={ring}
              cx={x - ripple * 18 * activity}
              cy={contactY + 2}
              rx={width * (0.7 + ripple * 1.6)}
              ry={r * (0.07 + ripple * 0.22)}
              opacity={Math.sin(ripple * Math.PI) * 0.32 * activity}
            />
          );
        })}
        <path
          d={`M${x - width} ${contactY}Q${x} ${contactY - r * 0.17} ${x + width} ${contactY}Q${x} ${contactY + r * 0.14} ${x - width} ${contactY}`}
          strokeWidth="1.5"
          opacity=".58"
        />
        <path
          d={`M${x - width * 0.68} ${contactY + 2}Q${x} ${contactY + r * 0.14} ${x + width * 0.68} ${contactY + 2}`}
          stroke="#e6fff2"
          strokeWidth="1.7"
          opacity=".56"
        />
      </g>
    </g>
  );
}

function LifecycleDrawing({
  seconds,
  prefix,
}: {
  seconds: number;
  prefix: string;
}) {
  const f = particleCycleFrame(seconds);
  const y = PARTICLE_SURFACE_Y;
  const wavePath = (baseY: number) =>
    Array.from({ length: 151 }, (_, i) => {
      const x = 20 + i * 6.4;
      return `${i ? 'L' : 'M'}${x.toFixed(1)} ${(baseY - particleSurfaceHeight(x, baseY, f)).toFixed(1)}`;
    }).join(' ');
  const waveFace = wavePath(y);
  const neckHalf = 25 * (1 - f.detach) ** 1.8 + 0.2;
  const neckTop = f.parent.y + f.parent.r * 0.72;
  const ruptureAngles = [-2.75, -1.9, -0.9, 0.15, 1.1, 2.05];

  return (
    <svg
      viewBox="0 0 1000 500"
      role="img"
      aria-labelledby={`${prefix}-title ${prefix}-description`}
    >
      <title
        id={`${prefix}-title`}
      >{`Particle lifecycle: ${f.phase.name.toLowerCase()}`}</title>
      <desc id={`${prefix}-description`}>
        A continuous conceptual BHSM cycle: converging ripples construct a rogue
        wave; its crest pinches off into a rounded, translucent bubble that
        remains supported by the rippled surface. Pilot waves pass through the
        traveling bubble while its contact meniscus and wake deform the field.
        It collides with another surface-supported bubble and forms three
        independently wobbling daughters. Each daughter flattens and ruptures at
        its contact with the surface, spreading ripples outward until the
        starting ripple pattern returns. The scene illustrates the proposed
        return of residual inertia without calculating a decay channel or
        transfer law.
      </desc>
      <defs>
        <radialGradient id={`${prefix}-atmosphere`}>
          <stop stopColor="#20475b" stopOpacity=".58" />
          <stop offset="1" stopColor="#08101d" stopOpacity="0" />
        </radialGradient>
        <linearGradient id={`${prefix}-surface`} x1="0" y1="0" x2="0" y2="1">
          <stop stopColor="#4ccbd3" stopOpacity=".2" />
          <stop offset=".58" stopColor="#152e48" stopOpacity=".34" />
          <stop offset="1" stopColor="#0c1526" stopOpacity="0" />
        </linearGradient>
        <linearGradient id={`${prefix}-crest`}>
          <stop stopColor="#74eced" stopOpacity=".12" />
          <stop offset=".46" stopColor="#d3ffff" stopOpacity=".58" />
          <stop offset="1" stopColor="#9f96fb" stopOpacity=".14" />
        </linearGradient>
        <radialGradient id={`${prefix}-impact`}>
          <stop stopColor="#fff6d8" stopOpacity=".65" />
          <stop offset=".2" stopColor="#ffb3b0" stopOpacity=".25" />
          <stop offset="1" stopColor="#a88cf3" stopOpacity="0" />
        </radialGradient>
        <linearGradient id={`${prefix}-membrane`} x1="0" y1="0" x2="1" y2="1">
          <stop stopColor="#8ff3ee" stopOpacity=".28" />
          <stop offset=".5" stopColor="#ffb6cd" stopOpacity=".38" />
          <stop offset="1" stopColor="#c0a3ff" stopOpacity=".2" />
        </linearGradient>
      </defs>
      <ellipse
        cx="500"
        cy="260"
        rx="480"
        ry="230"
        fill={`url(#${prefix}-atmosphere)`}
      />
      <g className="particle-scene-label">
        <text x="30" y="35">
          A CONTINUOUS FIELD–BUBBLE CYCLE
        </text>
        <text x="970" y="35" textAnchor="end">
          {String(f.phaseIndex + 1).padStart(2, '0')} / 07
        </text>
        <text x="30" y="478">
          CONCEPTUAL BHSM INTERPRETATION · NO PHYSICAL SIZE OR TIME SCALE
        </text>
      </g>

      <path d={`${waveFace} L980 462H20Z`} fill={`url(#${prefix}-surface)`} />
      <g fill="none" strokeWidth=".9">
        {Array.from({ length: 20 }, (_, row) => (
          <path
            key={row}
            d={wavePath(294 + row * 8.2)}
            stroke={row % 4 === 0 ? '#8cebf0' : '#5b91ae'}
            opacity={row % 4 === 0 ? 0.42 : 0.2}
          />
        ))}
        {Array.from({ length: 31 }, (_, column) => {
          const points = Array.from({ length: 34 }, (_, row) => {
            const baseY = 292 + row * 4.9;
            const x = 500 + (column - 15) * (19 + row * 0.38);
            return `${row ? 'L' : 'M'}${x.toFixed(1)} ${(baseY - particleSurfaceHeight(x, baseY, f)).toFixed(1)}`;
          }).join(' ');
          return (
            <path key={column} d={points} stroke="#75b8c9" opacity=".13" />
          );
        })}
      </g>
      <path
        d={waveFace}
        fill="none"
        stroke="#a2f5ec"
        strokeWidth="1.9"
        opacity=".75"
      />

      {f.crest > 0.01 && (
        <>
          <path
            d={`${waveFace} L980 458H20Z`}
            fill={`url(#${prefix}-crest)`}
            opacity={f.crest * 0.3}
          />
          <g
            className="particle-scene-annotation"
            opacity={cycleSmooth((f.motionTime - 4) / 2) * (1 - f.detach)}
          >
            <path
              d={`M300 ${y - f.crest * 156 - 12}V88H365`}
              stroke="#9ae9ea"
              fill="none"
              opacity=".55"
            />
            <text x="376" y="93" fill="#b9f8f1">
              Constructive interference
            </text>
          </g>
        </>
      )}

      {f.neck > 0.001 && (
        <path
          d={`M${300 - neckHalf * 2.5} ${y} C${300 - neckHalf} ${y - 20} ${300 - neckHalf * 0.28} ${neckTop + 24} ${300 - neckHalf} ${neckTop} Q300 ${neckTop - 20} ${300 + neckHalf} ${neckTop} C${300 + neckHalf * 0.28} ${neckTop + 24} ${300 + neckHalf} ${y - 20} ${300 + neckHalf * 2.5} ${y}`}
          fill={`url(#${prefix}-crest)`}
          stroke="#b9f7ec"
          strokeWidth="1.2"
          opacity={f.neck}
        />
      )}

      {/* Contact shadows and menisci share the surface depth before any body is painted. */}
      <ContactPatch
        id={`${prefix}-parent-foot`}
        {...f.parent}
        time={f.motionTime}
        color="#9be8e5"
        activity={0.55 + f.travel * 0.45}
      />
      <ContactPatch
        id={`${prefix}-incoming-foot`}
        {...f.incoming}
        time={f.motionTime + 1.2}
        color="#edc4a5"
      />
      <ContactPatch
        id={`${prefix}-merge-foot`}
        {...f.mergeBody}
        time={f.motionTime}
        color="#d6b8f0"
        activity={0.6}
      />
      {f.daughters.map((daughter, index) => (
        <ContactPatch
          key={`foot-${index}`}
          id={`${prefix}-daughter-foot-${index}`}
          {...daughter}
          opacity={Math.max(daughter.opacity, daughter.returnOpacity * 0.65)}
          time={f.motionTime + index}
          color={daughter.color}
          activity={0.7}
        />
      ))}

      {f.daughters.map((daughter, index) => {
        const burstRadius = daughter.radius;
        return (
          <g key={`surface-return-${index}`}>
            {daughter.returnOpacity > 0.001 && (
              <g opacity={daughter.returnOpacity}>
                <ellipse
                  cx={daughter.x}
                  cy={daughter.contactY + 2}
                  rx={burstRadius * (1 + daughter.collapseProgress * 0.7)}
                  ry={burstRadius * 0.15}
                  fill={daughter.color}
                  opacity=".19"
                />
                {[0, 1, 2].map((arc) => (
                  <path
                    key={arc}
                    d={`M${daughter.x - burstRadius * (1 + arc * 0.2)} ${daughter.contactY} Q${daughter.x} ${daughter.contactY - (12 + arc * 4) * (1 - daughter.collapseProgress)} ${daughter.x + burstRadius * (1 + arc * 0.2)} ${daughter.contactY}`}
                    fill="none"
                    stroke={daughter.color}
                    strokeWidth="1.4"
                    opacity={0.65 - arc * 0.13}
                  />
                ))}
              </g>
            )}
            {daughter.ringOpacity > 0.001 && (
              <g
                fill="none"
                stroke={daughter.color}
                opacity={daughter.ringOpacity}
                strokeWidth="1.5"
              >
                {[0, 1, 2].map((ring) => (
                  <ellipse
                    key={ring}
                    cx={daughter.x}
                    cy={daughter.contactY + 1}
                    rx={Math.max(1, daughter.ringRadius - ring * 17)}
                    ry={Math.max(1, daughter.ringRadius - ring * 17) * 0.25}
                    opacity={1 - ring * 0.22}
                  />
                ))}
              </g>
            )}
          </g>
        );
      })}

      <Bubble
        id={`${prefix}-parent`}
        {...f.parent}
        time={f.motionTime}
        color="#b9e8e3"
        frame={f}
        pilot
      />
      <Bubble
        id={`${prefix}-incoming`}
        {...f.incoming}
        time={f.motionTime}
        color="#f2c6ac"
        frame={f}
        pilot
      />

      {f.merge > 0.001 && (
        <>
          <ellipse
            cx={f.mergeBody.x}
            cy={f.mergeBody.contactY}
            rx={f.mergeBody.r * 1.9}
            ry={f.mergeBody.r * 0.37}
            fill={`url(#${prefix}-impact)`}
            opacity={f.merge * 0.5}
          />
          <Bubble
            id={`${prefix}-merge`}
            {...f.mergeBody}
            time={f.motionTime}
            color="#e4c7ee"
            frame={f}
            pilot
          />
        </>
      )}

      {f.daughters
        .map((daughter, index) => ({ daughter, index }))
        .sort((a, b) => a.daughter.surfaceY - b.daughter.surfaceY)
        .map(({ daughter, index }) => {
          const burstRadius = daughter.radius;
          const spread = burstRadius * (1 + daughter.collapseProgress * 0.5);
          const height = burstRadius * (1 - daughter.collapseProgress * 0.96);
          return (
            <g key={index}>
              <Bubble
                id={`${prefix}-daughter-${index}`}
                {...daughter}
                time={f.motionTime}
                frame={f}
              />
              {daughter.ruptureOpacity > 0.001 && (
                <g
                  transform={`translate(${daughter.x} ${daughter.contactY})`}
                  fill="none"
                  stroke={daughter.color}
                  opacity={daughter.ruptureOpacity}
                  strokeWidth="1.65"
                >
                  {ruptureAngles.map((angle, piece) => (
                    <path
                      key={piece}
                      d={`M${Math.cos(angle) * spread} ${Math.sin(angle) * height - height} Q${Math.cos(angle + 0.18) * spread * 1.08} ${Math.sin(angle + 0.18) * height * 1.08 - height} ${Math.cos(angle + 0.43) * spread} ${Math.sin(angle + 0.43) * height - height}`}
                    />
                  ))}
                </g>
              )}
            </g>
          );
        })}

      <g className="particle-scene-annotation">
        {f.phaseIndex === 0 && (
          <>
            <text x="100" y="246" fill="#9ee9ec">
              Converging ripples
            </text>
            <path
              d="M175 258L250 300M760 260L665 300"
              fill="none"
              stroke="#91dbe2"
              opacity=".45"
            />
          </>
        )}
        {f.phaseIndex === 2 && (
          <>
            <text x="395" y="160" fill="#d6c4fb">
              A crest becomes a bubble
            </text>
            <path
              d={`M382 169L${f.parent.x + 44} ${f.parent.y}`}
              fill="none"
              stroke="#cbb8f4"
              opacity=".5"
            />
          </>
        )}
        {f.phaseIndex === 3 && (
          <>
            <text x="365" y="90" fill="#f5d5a5">
              Pilot waves through a surface-supported bubble
            </text>
            <text x="750" y="130" fill="#e8c5b2" opacity={f.incoming.opacity}>
              Incoming bubble
            </text>
          </>
        )}
        {f.phaseIndex === 4 && (
          <text x="590" y="85" textAnchor="middle" fill="#ffd1c9">
            Collision → decay event
          </text>
        )}
        {f.phaseIndex === 5 && (
          <text x="80" y="110" fill="#ddc8ff">
            Daughters wobble against the surface
          </text>
        )}
        {f.phaseIndex === 6 && (
          <text x="500" y="105" textAnchor="middle" fill="#afece8">
            Collapse at the surface → returning ripples
          </text>
        )}
      </g>
    </svg>
  );
}

export function ParticleLifecycle({
  motion,
  setMotion,
  children,
}: {
  motion: boolean;
  setMotion: (enabled: boolean) => void;
  children?: ReactNode;
}) {
  const prefix = useId().replace(/:/g, '');
  const [playing, setPlaying] = useState(false);
  const running = playing && motion;
  const { ref, time } = useSceneClock(
    running,
    Infinity,
    0.05,
    'independent',
    undefined,
    undefined,
    undefined,
    30,
  );
  const [offset, setOffset] = useState(0);
  const frame = particleCycleFrame(time + offset);

  useEffect(() => {
    const pauseWhenAway = () => {
      setPlaying(false);
      window.dispatchEvent(new Event('bhsm:lifecycle-pause'));
    };
    const visibility = () => {
      if (document.hidden) pauseWhenAway();
    };
    const stopFollowing = followExhibit(window, (slideId) => {
      // The destination exhibit owns its soundtrack; only reset this scene's
      // button so returning to it requires one explicit Play gesture.
      if (slideId !== 'potential') setPlaying(false);
    });
    window.addEventListener('blur', pauseWhenAway);
    document.addEventListener('visibilitychange', visibility);
    return () => {
      window.removeEventListener('blur', pauseWhenAway);
      document.removeEventListener('visibilitychange', visibility);
      stopFollowing();
    };
  }, []);

  function pause() {
    setPlaying(false);
    setMotion(false);
    window.dispatchEvent(new Event('bhsm:lifecycle-pause'));
  }
  function seek(next: number) {
    pause();
    setOffset(next - time);
  }
  function togglePlayback() {
    if (running) pause();
    else {
      setPlaying(true);
      setMotion(true);
      // Dispatch inside the visitor gesture so music can begin on mobile.
      window.dispatchEvent(new Event('bhsm:lifecycle-play'));
    }
  }

  return (
    <section
      id="potential"
      className="engine-hero particle-home"
      aria-labelledby="potential-title"
    >
      <div className="particle-home-overline">
        <span>BERGER–HOPF STANDARD MODEL</span>
        <span>THE MUSEUM / BEGIN HERE</span>
      </div>
      <div className="particle-home-intro">
        <div>
          <p className="eyebrow">A journey through scale</p>
          <h1 id="potential-title">
            One framework.
            <br />
            <em>Many forms of matter.</em>
          </h1>
        </div>
        <div className="particle-home-invitation">
          <p>
            BHSM proposes geometric organization across scales. Follow one
            excitation from overlapping ripples to a bubble, a collision and a
            return to the surface.
          </p>
          <div className="particle-home-links">
            <a href="#museum-visitor-guide">Take the three-minute tour ↓</a>
            <a href="#bhsm-scale-map">Explore the scales ↓</a>
            <a href="#bhsm-lifecycle">Enter the exhibits →</a>
          </div>
        </div>
      </div>

      <div
        id="particle-lifecycle-theatre"
        ref={ref}
        className="particle-theatre"
        data-lifecycle-phase={frame.phaseIndex}
        data-lifecycle-playing={running ? 'true' : 'false'}
      >
        <div className="particle-theatre-heading">
          <div>
            <span className="particle-label">THE LIFE OF AN EXCITATION</span>
            <h2>From a ripple. Back to ripples.</h2>
          </div>
          <button
            className="particle-play"
            type="button"
            onClick={togglePlayback}
            aria-label={
              running
                ? 'Pause particle lifecycle and music'
                : 'Play particle lifecycle with music'
            }
          >
            {running ? 'Pause' : 'Play'}
          </button>
        </div>
        <LifecycleDrawing seconds={frame.t} prefix={prefix} />
        <div
          className="particle-phase-buttons"
          aria-label="Particle lifecycle phases"
        >
          {particleCyclePhases.map((phase, index) => (
            <button
              key={phase.name}
              type="button"
              aria-pressed={index === frame.phaseIndex}
              onClick={() =>
                seek(phase.start + (phase.end - phase.start) * 0.55)
              }
            >
              <span>{String(index + 1).padStart(2, '0')}</span>
              {phase.name}
            </button>
          ))}
        </div>
        <div className="particle-phase-copy">
          <h3>{frame.phase.title}</h3>
          <p>{frame.phase.copy}</p>
        </div>
        <div className="particle-transport">
          <label htmlFor={`${prefix}-progress`}>
            Explore the {PARTICLE_CYCLE_SECONDS}-second cycle
          </label>
          <input
            id={`${prefix}-progress`}
            type="range"
            min="0"
            max={PARTICLE_CYCLE_SECONDS - 0.01}
            step=".05"
            value={frame.t}
            aria-valuetext={`${frame.phase.name}, ${Math.round((frame.t / PARTICLE_CYCLE_SECONDS) * 100)} percent of the conceptual cycle`}
            onChange={(event) => seek(Number(event.target.value))}
          />
          <button type="button" onClick={() => seek(0)}>
            Restart
          </button>
        </div>
        <p className="particle-science-note">
          Conceptual BHSM cycle · The return to ripples depicts the proposed
          transfer of residual inertia to the surface. Wave heights, timing,
          decay channels and inertia transfer are illustrative; no quantitative
          law is calculated.
        </p>
      </div>
      <MuseumVisitorGuide />
      {children}
      <MuseumEvidenceGuide />
      <ExhibitReview id="potential" />
    </section>
  );
}
