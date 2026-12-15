'use client';

import { memo } from 'react';
import { AtlasCinema } from './atlas-tour';
import { lifecycleFrame } from '../lib/lifecycle-tour';
import { LifecycleScene } from './bhsm-lifecycle';
import { BergerHopf } from './berger-hopf';
import { ForceLines } from './force-lines';
import { MassVisual } from './mass-visual';
import { MagneticLab } from './magnetic-lab';
import { CollisionTheatre } from './collision-theatre';
import { Galaxy } from './quiet-halo';
import { CosmicEnclosure } from './cosmic-enclosure';
import { CosmologyRealization } from './cosmology-realization';
import { ScienceGallery } from './science-gallery';
import { CMSExplorer } from './cms-explorer';
import { BhsmFalsifiability } from './bhsm-falsifiability';
import { BigQuestionVisual } from './big-question-visual';
import { CinemaRecord } from './cinema-records';

// Reuse the exhibit clocks and original measured choreography. Transport
// controls live outside the film so the audience sees just the instrument.
const noControls = () => {};
const Instrument = memo(function Instrument({
  id,
  motion,
}: {
  id: string;
  motion: boolean;
}) {
  switch (id) {
    case 'berger-hopf':
      return <BergerHopf motion={motion} setMotion={noControls} />;
    case 'science-unification':
      return <ForceLines motion={motion} />;
    case 'science-predictions':
      return <MassVisual motion={motion} />;
    case 'science-magnetic':
      return <MagneticLab motion={motion} />;
    case 'science-decays':
      return <CollisionTheatre motion={motion} cinema />;
    case 'cosmology-original':
      return <CosmicEnclosure motion={motion} />;
    case 'other-work':
      return <CosmologyRealization motion={motion} setMotion={noControls} />;
    case 'science-test':
      return <ScienceGallery motion={motion} />;
    case 'research-exhibit':
      return <CMSExplorer motion={motion} />;
    case 'big-questions':
      return (
        <BigQuestionVisual
          motion={motion}
          kind="darkmatter"
          variant="dark-matter"
        />
      );
  }
  return null;
});

export function CinemaScene({
  id,
  time,
  playing,
}: {
  id: string;
  time: number;
  playing: boolean;
}) {
  switch (id) {
    case 'potential':
      return <AtlasCinema time={time} />;
    case 'bhsm-lifecycle':
      return <LifecycleScene time={time} {...lifecycleFrame(time)} />;
    case 'blackhole-tracker':
      return (
        <div className="halo-sky">
          <Galaxy seconds={time} view="Tour" />
        </div>
      );
    case 'falsifiability':
      return <BhsmFalsifiability cinemaTime={time} />;
    case 'details':
    case 'creator':
    case 'museum-exit':
      return <CinemaRecord id={id} time={time} />;
    default:
      return <Instrument id={id} motion={playing} />;
  }
}
