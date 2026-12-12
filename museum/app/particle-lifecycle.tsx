'use client';

import { useEffect, useId, useState, type ReactNode } from 'react';
import { useSceneClock } from './use-scene-clock';
import { ExhibitReview } from './exhibit-review';
import { MuseumVisitorGuide } from './museum-visitor-guide';
import { MuseumEvidenceGuide } from './museum-evidence-guide';
import {
  EXHIBIT_START_EVENT,
  followExhibit,
  startExhibit,
} from '../lib/exhibit-navigation';
import {
  PARTICLE_CYCLE_SECONDS,
  particleCycleFrame,
} from '../lib/particle-cycle';
import { LifecycleDrawing } from './particle-lifecycle-scene';
import { useExhibitRestart } from './exhibit-restart';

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
  const visit = useExhibitRestart('potential');
  const [playing, setPlaying] = useState(visit > 0);
  const running = playing && motion;
  const { ref, time } = useSceneClock(
    running,
    Infinity,
    0.05,
    'cadence',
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
      // button so returning to it requires one explicit Start gesture.
      if (slideId !== 'potential') setPlaying(false);
    });
    const start = (event: Event) => {
      const slideId = (event as CustomEvent<{ slideId: string }>).detail?.slideId;
      // Start and Exhibits are explicit motion gestures, including when the
      // device prefers reduced motion or a previous exhibit was paused.
      setMotion(true);
      setPlaying(slideId === 'potential');
    };
    window.addEventListener(EXHIBIT_START_EVENT, start);
    // Native exhibit pickers and browser controls can blur a still-visible page.
    // Pause only when the visitor actually leaves the page.
    window.addEventListener('pagehide', pauseWhenAway);
    document.addEventListener('visibilitychange', visibility);
    return () => {
      window.removeEventListener('pagehide', pauseWhenAway);
      document.removeEventListener('visibilitychange', visibility);
      window.removeEventListener(EXHIBIT_START_EVENT, start);
      stopFollowing();
    };
  }, [setMotion]);

  function pause() {
    setPlaying(false);
    // Pause this scene without silently disabling every other exhibit.
    window.dispatchEvent(new Event('bhsm:lifecycle-pause'));
  }
  function seek(next: number) {
    pause();
    setOffset(next - time);
  }
  function togglePlayback() {
    if (running) pause();
    else {
      startExhibit(window, 'potential');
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
            Follow an electron from a BHSM excitation picture and its pilot
            waves into the museum’s electron–positron collision demonstration.
          </p>
          <div className="particle-home-links">
            <a href="#museum-visitor-guide">Take the three-minute tour ↓</a>
            <a href="#bhsm-scale-map">Explore the scales ↓</a>
            <a href="#science-decays">Explore the electron collision →</a>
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
        <h2 className="sr-only">
          The life of an excitation: a continuous conceptual BHSM cycle
        </h2>
        <LifecycleDrawing seconds={frame.t} prefix={prefix} />
        <div className="particle-transport">
          <button
            className="particle-play"
            type="button"
            onClick={togglePlayback}
            aria-label={
              running
                ? 'Pause particle lifecycle and music'
                : 'Start particle lifecycle with music'
            }
          >
            {running ? 'Pause' : 'Start'}
          </button>
          <button
            className="particle-exhibits"
            type="button"
            onClick={() => startExhibit(window, 'bhsm-lifecycle')}
            aria-label="Exhibits: start the tour with music"
          >
            Exhibits <span aria-hidden="true">→</span>
          </button>
          <label className="sr-only" htmlFor={`${prefix}-progress`}>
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
        <p className="sr-only">
          BHSM proposes a geometric picture of particle formation. This birth
          and pilot-wave picture is conceptual. The selected electron–positron
          to muon-pair event reuses the collision exhibit’s conventional
          two-body kinematics. Membranes rupture and reform, and the unstable
          daughter envelopes pop into surface ripples. Those ripples visualize
          the proposed return of energy to the field; their amplitudes are not
          calibrated energies, and the pops are not a physical muon-decay
          sequence.
        </p>
      </div>
      <MuseumVisitorGuide />
      {children}
      <MuseumEvidenceGuide />
      <ExhibitReview id="potential" />
    </section>
  );
}
