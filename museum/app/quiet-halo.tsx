'use client';

import { useEffect, useRef, useState } from 'react';
import { Pause, Play, RotateCcw } from 'lucide-react';
import { useSceneClock } from './use-scene-clock';
import { restartExhibit } from '../lib/exhibit-navigation';
import { paintHalo, type View } from '../lib/draw-quiet-halo';
import { cycle, ramp } from '../lib/quiet-halo';

const scenes = [
  {
    start: 0,
    inspect: 2,
    label: 'Stellar disk',
    title: 'Beyond the starlight',
    caption:
      'Look for the gold rims among the stars. They mark older black holes that emit little light. Even when quiet, their gravity bends passing light.',
  },
  {
    start: 7,
    inspect: 12,
    label: 'Escape & return',
    title: 'Two paths out of the disk',
    caption:
      'Follow the lighter stellar material. Pink trails escape the galaxy. Gravity pulls the pale streams back to the disk. Launch speed and direction matter.',
  },
  {
    start: 19,
    inspect: 29,
    label: 'Halo orbits',
    title: 'A halo takes shape',
    caption:
      'Smaller black holes appear in greater numbers. Their tilted orbits cross the disk and fill the space above and below it. Try the edge-on view.',
  },
  {
    start: 32,
    inspect: 36.6,
    label: 'Mergers',
    title: 'Two close encounters',
    caption:
      'Two smaller companions spiral into an older black hole, one after the other. Each merger leaves a larger remnant. Rings mark energy carried away by gravitational waves.',
  },
  {
    start: 45,
    inspect: 48,
    label: 'Full halo',
    title: 'Quiet, but still detectable?',
    caption:
      'The disk shines inside a much thicker population. If these black holes lie in front of a distant quasar, their gravity could change how bright its images appear.',
  },
];
const views: View[] = ['Tour', 'Edge-on', 'Overhead'];

export function Galaxy({ seconds, view }: { seconds: number; view: View }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const draw = useRef<() => void>(() => {});
  const frame = useRef({ seconds, view });
  useEffect(() => {
    const node = canvas.current;
    const ctx = node?.getContext('2d', { alpha: false });
    if (!node || !ctx) return;
    const map = new Image();
    let preview: HTMLCanvasElement | undefined;
    let previewView: View | undefined;
    let active = false;
    let width = 0,
      height = 0;
    // Render a still while paused, including after a resize or texture load.
    draw.current = () => {
      if (!active || !width || !height) return;
      const { seconds: t, view: angle } = frame.current;
      paintHalo(ctx, map, width, height, t, angle);
      if (t <= 52) {
        preview = undefined;
        return;
      }
      if (!preview || previewView !== angle) {
        // Return to the opening view without reversing the mergers.
        preview = document.createElement('canvas');
        previewView = angle;
        preview.width = node.width;
        preview.height = node.height;
        const next = preview.getContext('2d');
        if (next) {
          next.scale(node.width / width, node.height / height);
          paintHalo(next, map, width, height, 0, angle);
        }
      }
      ctx.globalAlpha = ramp(52, cycle, t);
      ctx.drawImage(preview, 0, 0, width, height);
      ctx.globalAlpha = 1;
    };
    map.onload = () => {
      preview = undefined;
      draw.current();
    };
    const visibility = new IntersectionObserver(([entry]) => {
      active = entry.isIntersecting;
      if (active && !map.src) map.src = './galaxy-disk.webp';
      draw.current();
    });
    const size = new ResizeObserver(([entry]) => {
      width = entry.contentRect.width;
      height = entry.contentRect.height;
      if (!width || !height) return;
      preview = undefined;
      const dpr = Math.min(window.devicePixelRatio, 2, 1800 / width);
      node.width = Math.round(width * dpr);
      node.height = Math.round(height * dpr);
      ctx.setTransform(node.width / width, 0, 0, node.height / height, 0, 0);
      draw.current();
    });
    visibility.observe(node);
    size.observe(node);
    return () => {
      visibility.disconnect();
      size.disconnect();
      map.onload = null;
      draw.current = () => {};
    };
  }, []);
  useEffect(() => {
    frame.current = { seconds, view };
    draw.current();
  }, [seconds, view]);
  return (
    <canvas
      // oxlint-disable-next-line jsx-a11y/prefer-tag-over-role -- A canvas cannot be replaced by a static img.
      role="img"
      ref={canvas}
      aria-label="A rotating spiral galaxy. Stellar debris escapes or returns to the disk. Small black holes join inclined halo orbits, and two spiral into an older, larger remnant."
    />
  );
}

export function QuietHalo({
  motion,
  setMotion,
}: {
  motion: boolean;
  setMotion: (value: boolean) => void;
}) {
  const [view, setView] = useState<View>('Tour');
  const [playing, setPlaying] = useState(true);
  const [offset, setOffset] = useState(0);
  const [inspected, setInspected] = useState(false);
  const running = motion && playing;
  const { ref, time } = useSceneClock(
    running,
    Infinity,
    0,
    'musical',
    undefined,
    undefined,
    undefined,
    30,
  );
  const seconds =
    !motion && !inspected && time === 0 ? 48 : (time + offset) % cycle;
  const current = scenes.findLastIndex((scene) => seconds >= scene.start);
  const scene = scenes[current];
  function revealSky() {
    const top = ref.current?.getBoundingClientRect().top;
    const inset =
      document.querySelector('.deck-navigation')?.getBoundingClientRect()
        .bottom ?? 0;
    if (top !== undefined && top < inset) {
      window.scrollBy({ top: top - inset - 6, behavior: 'instant' });
    }
  }
  function seek(t: number) {
    setInspected(true);
    setOffset(t - time);
    setPlaying(false);
  }
  function toggle() {
    if (!running) revealSky();
    if (!motion) {
      setInspected(true);
      setOffset(seconds - time);
      setMotion(true);
    }
    setPlaying(!running);
  }
  return (
    <section
      className="quiet-halo"
      aria-label="Quiet black holes in a galactic halo"
    >
      <div className="halo-show">
        <div
          className="halo-sky"
          ref={ref}
          data-halo-scene={current}
          data-view={view}
        >
          <Galaxy seconds={seconds} view={view} />
          <span className="halo-tag">One possible history</span>
          <div className="halo-key">
            <span>Older black hole</span>
            <span>Smaller newcomer</span>
            <span>Escape</span>
            <span>Return</span>
          </div>
        </div>
        <div className="halo-reading">
          <div aria-live={running ? 'off' : 'polite'}>
            <p className="halo-label">
              0{current + 1} / 05 &nbsp; · &nbsp; {scene.label}
            </p>
            <h4>{scene.title}</h4>
            <p>{scene.caption}</p>
          </div>
          <fieldset className="halo-views" aria-label="Galactic camera">
            {views.map((angle) => (
              <button
                key={angle}
                type="button"
                aria-pressed={angle === view}
                onClick={() => {
                  setView(angle);
                  revealSky();
                }}
              >
                {angle}
              </button>
            ))}
          </fieldset>
        </div>
      </div>
      <div className="halo-controls">
        <button
          type="button"
          onClick={toggle}
          aria-label={
            running ? 'Pause galaxy animation' : 'Play galaxy animation'
          }
        >
          {running ? <Pause aria-hidden="true" /> : <Play aria-hidden="true" />}
        </button>
        <button
          type="button"
          onClick={() => {
            revealSky();
            restartExhibit(window, 'blackhole-tracker');
          }}
          aria-label="Replay galaxy with music"
          title="Replay with music"
        >
          <RotateCcw aria-hidden="true" />
        </button>
        <input
          type="range"
          min="0"
          max={cycle - 0.1}
          step="0.1"
          value={Math.min(seconds, cycle - 0.1)}
          aria-label="Explore the galactic halo sequence"
          aria-valuetext={scene.label + ', ' + Math.floor(seconds) + ' seconds'}
          onChange={(e) => seek(+e.currentTarget.value)}
        />
        <span>
          0:{String(Math.floor(seconds)).padStart(2, '0')} / 0:{cycle}
        </span>
      </div>
      <fieldset
        className="halo-chapters"
        aria-label="Inspect a chapter of the galaxy animation"
      >
        {scenes.map((s, i) => (
          <button
            key={s.label}
            type="button"
            aria-pressed={current === i}
            onClick={() => {
              if (s.label === 'Mergers') setView('Tour');
              seek(s.inspect);
              revealSky();
            }}
          >
            {s.label}
          </button>
        ))}
      </fieldset>
      <p className="halo-note">
        Rims identify quiet black holes. Sizes are exaggerated and time is
        compressed. The disk, orbits and mergers illustrate a proposed history.
        The paper tests how a population like this could bend light.
      </p>
    </section>
  );
}

// Table 4, single-image ensemble scatter. These four inputs are not samples
// from the animation or an estimate of the actual abundance in the galaxy.
const results = [
  [0, 0.132],
  [10, 0.4061],
  [50, 0.8689],
  [100, 1.2217],
];
export function HaloPaper() {
  return (
    <section className="halo-paper" aria-labelledby="halo-test-title">
      <div>
        <p className="halo-label">From the paper · Table 4</p>
        <h4 id="halo-test-title">Can light reveal the hidden population?</h4>
        <p>
          Hold the galaxy’s average gravitational field fixed. Put more of its
          halo mass into individual black holes. In the model, the same distant
          quasar image now varies more in brightness across different
          arrangements of those lenses.
        </p>
        <a
          href="https://zenodo.org/records/25103068/files/BHSM_Lensing_Manuscript_MDPI_Final_2026-12-10.pdf"
          target="_blank"
          rel="noreferrer"
        >
          Read the preprint (PDF) ↗
        </a>
        <a
          href="https://doi.org/10.5281/zenodo.25103068"
          target="_blank"
          rel="noreferrer"
        >
          Research archive ↗
        </a>
      </div>
      <figure>
        <table>
          <thead>
            <tr>
              <th>Halo mass in black holes</th>
              <th>Brightness scatter (RMS)</th>
            </tr>
          </thead>
          <tbody>
            {results.map(([fraction, rms]) => (
              <tr key={fraction}>
                <th scope="row">{fraction}%</th>
                <td>
                  <span className="halo-bars">
                    <i
                      aria-hidden="true"
                      style={{ width: (100 * rms) / results[3][1] + '%' }}
                    />
                  </span>
                  {rms.toFixed(4)}%
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        <figcaption>
          Model comparisons for image D of HE 0435−1223. The percentages compare
          possible arrangements, not changes over time or a measured black hole
          abundance.
        </figcaption>
      </figure>
      <details>
        <summary>Source and assumptions</summary>
        <p>
          Norman P. Carberry,{' '}
          <cite>
            Lensing Signatures of Spatially Extended Black-Hole Populations in
            Galaxies
          </cite>
          , 10 December 2026, version 1.0. The calculation uses a spherical
          galaxy, a Gaussian light source with a half-light radius of 3.053
          parsecs and a 1% black hole share in the central component. The four
          bars show root-mean-square fractional flux scatter. The size of the
          source and the distribution of lens masses also affect this signal.
        </p>
        <p>
          The illustration borrows the paper’s 5–50 solar mass range and
          preference for more numerous small remnants. The ages, production
          history and two mergers are illustrative. The calculation in the paper
          excludes binaries and disk rotation. Whether enough black holes can
          form and remain in the halo is an open question.
        </p>
      </details>
    </section>
  );
}
