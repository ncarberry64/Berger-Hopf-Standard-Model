import assert from 'node:assert/strict';
import test from 'node:test';
import { pickRim, sphereView } from '../lib/atlas-hypersphere.ts';

const stageSizes = [
  [298, 204],
  [510, 390],
  [688, 510],
];

test('The nine sections fit the projection as it opens, turns and tilts', () => {
  for (const [width, height] of stageSizes) {
    for (const separation of [0, 0.25, 0.5, 0.75, 1]) {
      for (const pitch of [-1.25, 0, 0.32, 1.35]) {
        const { rims, layers } = sphereView(width, height, {
          yaw: 0.6,
          pitch,
          separation,
        });
        assert.equal(rims.length, 9);
        for (const [i, rim] of rims.entries()) {
          const { r, y } = layers[i];
          if (separation === 0)
            assert.ok(Math.abs(Math.hypot(r, y) - 1) < 1e-12);
          for (const p of rim) {
            assert.ok(
              p.x > 0 &&
                p.x < width &&
                p.y > 0 &&
                p.y < height &&
                Number.isFinite(p.z),
            );
          }
        }
      }
    }
  }
});

test('Tapping the picture or its rim selects the intended open slice across a full rotation', () => {
  for (const [width, height] of stageSizes) {
    for (let frame = 0; frame < 48; frame++) {
      const { layers, rims, project } = sphereView(width, height, {
        yaw: (Math.PI * frame) / 24,
        pitch: 0.32,
        separation: 1,
      });
      assert.equal(pickRim(rims, 0, 0, true), -1);
      for (const [i, layer] of layers.entries()) {
        const center = project(0, layer.y, 0);
        const edge = rims[i].reduce((a, b) => (a.x > b.x ? a : b));
        assert.equal(pickRim(rims, center.x, center.y, true), i);
        assert.equal(pickRim(rims, edge.x, edge.y, true), i);
      }
    }
  }
});
