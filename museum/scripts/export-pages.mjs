import { cp, mkdir, readdir, readFile, rm, writeFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { dirname, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { slides } from '../lib/museum-slides.mjs';
import {
  socialImageFile,
  freshSharePath,
  freshShareURL,
  makeFreshShareHTML,
} from '../lib/social-preview.mjs';

const museumRoot = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const distRoot = resolve(museumRoot, 'dist');
const clientRoot = resolve(distRoot, 'client');
const pagesRoot = resolve(distRoot, 'pages');
const serverUrl = 'http://127.0.0.1:8787/';
const publicUrl = 'https://ncarberry64.github.io/Berger-Hopf-Standard-Model/';

if (relative(distRoot, pagesRoot).startsWith('..')) {
  throw new Error('Refusing to export outside museum/dist.');
}

const wranglerCli = resolve(
  museumRoot,
  'node_modules',
  'wrangler',
  'bin',
  'wrangler.js',
);
const server = spawn(
  process.execPath,
  [
    wranglerCli,
    'dev',
    '--config',
    'dist/server/wrangler.json',
    '--port',
    '8787',
  ],
  { cwd: museumRoot, stdio: ['ignore', 'pipe', 'pipe'] },
);

let output = '';
server.stdout.on('data', (chunk) => {
  output += chunk;
});
server.stderr.on('data', (chunk) => {
  output += chunk;
});

function atlasPaths(markup) {
  const charge = markup.match(
    /<g data-atlas-path="charge">\s*<path d="([^"]+)"/,
  )?.[1];
  const core = markup.match(/<path data-to-core="" d="([^"]+)"/)?.[1];
  if (!charge || markup.match(/data-atlas-path="charge"/g)?.length !== 1)
    throw new Error('The atlas needs one electric charge path.');
  if (
    !core ||
    markup.match(/data-to-core=/g)?.length !== 1 ||
    markup.match(/data-black-hole=/g)?.length !== 3
  )
    throw new Error('The cosmic black holes must share one path to the core.');
  if (!markup.includes('data-virtual-field="band"'))
    throw new Error(
      'The modes slice is missing the BHSM virtual particle field.',
    );
  if (!markup.includes('data-atlas-path="energy"'))
    throw new Error('The atlas must show the energy transfer examples.');
  return { charge, core };
}

async function fetchWhenReady() {
  const deadline = Date.now() + 30_000;
  while (Date.now() < deadline) {
    try {
      const response = await fetch(serverUrl);
      if (response.ok) return response.text();
    } catch {
      // The local production worker is still starting.
    }
    await new Promise((resolveWait) => setTimeout(resolveWait, 250));
  }
  throw new Error(`Timed out waiting for the production build.\n${output}`);
}

try {
  const sourceHtml = await fetchWhenReady();
  // The lazy page loader resolves its route CSS from the hostname root.
  // GitHub Pages serves this project under a subdirectory. Keep exhibit
  // styles in the layout so the relative links below cover every stylesheet.
  const styles = await readdir(resolve(clientRoot, '_next/static/css'));
  if (styles.some((name) => /^page[.-].*\.css$/.test(name))) {
    throw new Error(
      'Import exhibit CSS from app/layout.tsx for the GitHub Pages subdirectory.',
    );
  }
  await rm(pagesRoot, { recursive: true, force: true });
  await mkdir(pagesRoot, { recursive: true });
  await cp(clientRoot, pagesRoot, { recursive: true });

  const html = sourceHtml.replaceAll('/_next/', './_next/');

  await writeFile(resolve(pagesRoot, 'index.html'), html, 'utf8');
  const shareDirectory = resolve(pagesRoot, freshSharePath);
  await mkdir(shareDirectory, { recursive: true });
  const shareHTML = makeFreshShareHTML(html);
  for (const expected of [
    `<base href="${publicUrl}"`,
    `rel="canonical" href="${freshShareURL}"`,
    `property="og:url" content="${freshShareURL}"`,
  ]) {
    if (!shareHTML.includes(expected))
      throw new Error(`Fresh share is missing: ${expected}`);
  }
  await writeFile(resolve(shareDirectory, 'index.html'), shareHTML, 'utf8');
  await writeFile(resolve(pagesRoot, '.nojekyll'), '', 'utf8');

  const written = await readFile(resolve(pagesRoot, 'index.html'), 'utf8');
  // Social crawlers read this static HTML without running the museum app.
  const socialImage = `${publicUrl}${socialImageFile}`;
  for (const tag of [
    `property="og:image" content="${socialImage}"`,
    'property="og:image:width" content="1200"',
    'property="og:image:height" content="630"',
    'name="twitter:card" content="summary_large_image"',
    `name="twitter:image" content="${socialImage}"`,
  ]) {
    if (!written.includes(tag))
      throw new Error(`Missing social metadata: ${tag}`);
  }
  const preview = await readFile(resolve(pagesRoot, socialImageFile));
  if (preview.readUInt32BE(16) !== 1200 || preview.readUInt32BE(20) !== 630)
    throw new Error('Social preview must be a 1200 × 630 PNG.');
  for (const expected of [
    'BHSM Museum',
    'Published reference',
    'COMPARISON ONLY',
    './_next/',
    'Magnetic moments in motion',
    'id="latest-findings"',
    'id="bare-ratios"',
    'id="scale-translation"',
    'id="neutral-phase"',
    'id="muon-response"',
    '0.758461579404',
    'operation_muon_family_pauli_20261215/README.md',
    'Historical screens and reference data',
    'Collision theatre',
    'Five geometric studies',
    'force-atlas',
    'museum-track',
    'Follow the force lines.',
    'r1-realization',
    'cosmology-original',
    'CMS · Data',
    'Original CMS animation',
    'pr98_cms_engine_validation.png',
    'Two mathematical ideas. One deeper question.',
    'The path from geometry to predictive tests',
    'BHSM Transition Diagram',
    'Active boundary imbalance',
    'Download transition record',
    'The questions that keep us curious.',
    'physics-question-answer',
    'Follow the lens. Test the interpretation.',
    'A halo of quiet black holes',
    'data-halo-scene',
    'BHSM_Lensing_Manuscript_MDPI_Final_2026-12-10.pdf',
    'SYNTHETIC FORWARD VIEW',
    'Download the app',
    './research/blackhole-tracker/BHSM_Blackhole_Tracker_Product.zip',
  ]) {
    if (!written.includes(expected))
      throw new Error(`Static export is missing: ${expected}`);
  }
  const sections = slides.map(([id]) => id);
  // The scale atlas opens Exhibit 1, ahead of the tour and evidence desk.
  const welcome = written.slice(
    written.indexOf('id="potential"'),
    written.indexOf('id="bhsm-lifecycle"'),
  );
  for (const expected of [
    'id="bhsm-scale-map"',
    'aria-label="Play All"',
    'id="scale-atlas-tour"',
    'id="atlas-projection"',
    'aria-controls="museum-cinema"',
    'aria-label="Explore deeper"',
    'hydrogen plasma',
    '<h1 id="bhsm-scale-title">BHSM Scale Atlas</h1>',
    'class="scale-sculpture"',
    'href="#bhsm-lifecycle"',
    'href="#science-decays"',
    'Hypersphere core',
    'Moiré organization',
    'id="standard-model-chart"',
    'Periodic table',
    'Molecules',
    'Thermodynamics',
    'Inertia',
    '<dialog id="scale-layer-detail"',
    'Cosmic scale',
    'id="museum-visitor-guide"',
    'id="museum-evidence-guide"',
    './learn/bhsm-scale-atlas.svg',
    './learn/bhsm-visitor-guide.html',
  ]) {
    if (!welcome.includes(expected))
      throw new Error(`Welcome exhibit is missing: ${expected}`);
  }
  if (
    welcome.indexOf('class="scale-sculpture"') >
    welcome.indexOf('id="museum-visitor-guide"')
  )
    throw new Error('Show the atlas before the visitor guide.');
  for (const retired of [
    'class="geometry-field',
    'class="children-of-bhsm',
    'particle-theatre',
    'data-lifecycle-phase',
    'particle-lifecycle-theatre',
  ]) {
    if (welcome.includes(retired))
      throw new Error('Welcome retained a retired animation: ' + retired);
  }
  if (/author(?:['’]s)?\s+interpretation/i.test(written))
    throw new Error('Exhibits should omit author interpretation labels.');
  if (!written.includes('data-white-hole-shape="sphere"'))
    throw new Error('Cosmic white-hole event lost its sphere.');
  const targets = [
    ...welcome.matchAll(/<button\b[^>]*data-slice="(\d+)"[^>]*>/g),
  ];
  if (
    targets.length !== 9 ||
    targets.some(
      ([button, number], index) =>
        Number(number) !== 9 - index ||
        !button.includes('aria-haspopup="dialog"') ||
        !button.includes('aria-controls="scale-layer-detail"'),
    )
  )
    throw new Error('Each of the nine atlas slices must open its close-up.');
  if (!welcome.includes('<title>Standard Model · Family I</title>'))
    throw new Error('The initial close-up needs a server-rendered SVG title.');
  const paths = atlasPaths(welcome);
  for (const file of ['bhsm-scale-atlas.svg', 'bhsm-visitor-guide.html']) {
    const resource = await readFile(resolve(pagesRoot, 'learn', file), 'utf8');
    if (!resource.includes('BHSM'))
      throw new Error(`Missing visitor resource: ${file}`);
    if (!/thermodynamics/i.test(resource) || !/inertia/i.test(resource))
      throw new Error(`Missing molecular views in ${file}`);
    if (
      file.endsWith('.svg') &&
      targets.some(([, n]) => !resource.includes(`id="slice-${n}"`))
    )
      throw new Error('The poster must include all nine atlas slices.');
    if (file.endsWith('.svg')) {
      const poster = atlasPaths(resource);
      if (poster.charge !== paths.charge || poster.core !== paths.core)
        throw new Error('The poster and interactive atlas paths must match.');
    }
  }
  const narration = resolve(pagesRoot, 'learn/narration');
  const cinema = resolve(pagesRoot, 'learn/cinema');
  const { clips } = JSON.parse(
    await readFile(resolve(cinema, 'credits.json'), 'utf8'),
  );
  for (const clip of clips) {
    const bytes = await readFile(resolve(cinema, clip.file));
    if (createHash('sha256').update(bytes).digest('hex') !== clip.sha256)
      throw new Error('Cinema voice recording mismatch: ' + clip.file);
  }
  const { tracks } = JSON.parse(
    await readFile(resolve(narration, 'credits.json'), 'utf8'),
  );
  if (
    tracks.length !== 3 ||
    tracks[0].title !== 'Read the map from the core upward.'
  )
    throw new Error('The three-stop tour must start with the atlas.');
  const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');
  for (const [index, track] of tracks.entries()) {
    const stop = index + 1;
    const name = `tour-${String(stop).padStart(2, '0')}-andrew`;
    const clip = await readFile(resolve(narration, `${name}.mp3`));
    const captions = await readFile(resolve(narration, `${name}.vtt`), 'utf8');
    if (
      track.stop !== stop ||
      track.audio_file !== `${name}.mp3` ||
      track.captions_file !== `${name}.vtt` ||
      !captions.startsWith('WEBVTT') ||
      sha256(clip) !== track.sha256 ||
      sha256(captions.replaceAll('\r\n', '\n')) !== track.captions_sha256
    )
      throw new Error(
        `Narration or captions disagree with credits at stop ${stop}.`,
      );
  }
  const positions = sections.map((id) => written.indexOf(`id="${id}"`));
  if (
    positions.some(
      (position, index) =>
        position < 0 || (index > 0 && position <= positions[index - 1]),
    )
  ) {
    throw new Error(
      'Static export does not preserve the public science section order.',
    );
  }
  const data = JSON.parse(
    await readFile(resolve(pagesRoot, 'data/sandbox-comparison.json'), 'utf8'),
  );
  const aiIndex = JSON.parse(
    await readFile(resolve(pagesRoot, 'ai/index.json'), 'utf8'),
  );
  const aiPacket = JSON.parse(
    await readFile(resolve(pagesRoot, 'ai/handoff.json'), 'utf8'),
  );
  if (
    aiIndex.exhibits.map(({ id }) => id).join(',') !== sections.join(',') ||
    aiPacket.schema !== 'bhsm-ai-handoff/v2' ||
    !aiPacket.embedded_source_snapshot?.sources?.every(
      (source) => source.text && source.revision,
    ) ||
    !written.includes('Copy BHSM for AI')
  ) {
    throw new Error('Static export lost the AI interface or its exhibit map.');
  }
  await readFile(resolve(pagesRoot, 'llms.txt'), 'utf8');
  const questions = JSON.parse(
    await readFile(resolve(pagesRoot, 'data/physics-questions.json'), 'utf8'),
  );
  if (
    questions.schema !== 'bhsm-physics-questions/v1' ||
    !questions.questions.length ||
    !questions.questions.every(
      (question) => question.boundary && question.sources.length,
    )
  )
    throw new Error(
      'Static export lost the physics question catalog or its claim boundaries.',
    );
  if (
    data.classification !== 'COMPARISON_ONLY' ||
    data.rows.length !== 10 ||
    data.physical_prediction !== false
  ) {
    throw new Error(
      'Static export lost the sandbox data or its claim boundary.',
    );
  }
  console.log(
    `Exported GitHub Pages package to ${relative(museumRoot, pagesRoot)}.`,
  );
} finally {
  server.kill();
}
