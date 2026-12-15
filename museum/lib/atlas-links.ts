// Bottom to top. Use the deck's actual IDs so visits take the same restart path
// as a numbered link, including on mobile or when returning to an exhibit.
export const deeper = [
  ['berger-hopf', 'falsifiability'],
  ['science-predictions', 'bhsm-lifecycle'],
  ['science-decays', 'research-exhibit'],
  ['science-magnetic', 'science-unification'],
  ['science-unification', 'bhsm-lifecycle'],
  ['bhsm-lifecycle', 'science-decays'],
  ['science-decays', 'science-predictions'],
  ['blackhole-tracker', 'bhsm-lifecycle'],
  ['cosmology-original', 'other-work'],
] as const;
export const pathNotes = {
  all: 'Select a path to trace it, or tap a slice to zoom in.',
  families:
    'Three generations reach the particle slice. Only the first builds ordinary atoms. The split above shows molecular handedness.',
  charge:
    'Follow the ± markers from charged particles to charged matter in galaxies. Neutral particles have no ring.',
  holes:
    'Three black holes lead to the same proposed BHSM core. The gold line is a connection in the model, without a travel time.',
  energy:
    'Look for energy transfer in particle collisions, chemical bonds, heating and starlight. Each example has its own energy balance.',
};
