"""Render the stellar disk's emission map from seeded density fields, offline.

The canvas projects this thin layer together with a 3D bulge, stellar tracers
and inclined orbits. All structure and colours are illustrative.
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

n = 1536
rng = np.random.default_rng(25103068)
y, x = np.mgrid[-1:1:complex(n), -1:1:complex(n)].astype(np.float32)
r = np.hypot(x, y)
theta = np.arctan2(y, x)
# Stretch turbulent clouds along the spiral arms.
winding = 3.9 * np.log(r + 0.16)
u = r * np.cos(theta - winding * 0.77)
v = r * np.sin(theta - winding * 0.77)


def clouds():
    field = np.zeros_like(r)
    for cells in (7, 14, 28, 56, 112, 224, 448, 896):
        grid = rng.standard_normal((cells, cells), dtype=np.float32)
        field += (cells / 7) ** -0.22 * map_coordinates(
            grid, (u * cells * 0.5, v * cells * 0.5), order=1, mode="grid-wrap"
        )
    return field / field.std()


def layer(strength, rgb):
    return strength[..., None] * np.array(rgb, dtype=np.float32)


clumps, haze, dust = clouds(), clouds(), clouds()
phase = theta - winding + 0.23 * np.sin(4 * theta - 9 * r) + haze * 0.09
arms = (0.5 + 0.5 * np.cos(2 * phase)) ** 5
arms += 0.52 * (0.5 + 0.5 * np.cos(4 * phase - 1.4 + 3 * r)) ** 9
taper = np.clip((1 - r) * 4, 0, 1) ** 2
old = np.exp(-r * 4.1) * taper
knots = (0.11 + arms) * np.exp(0.83 * clumps) * taper * np.exp(-1.7 * r)
knots *= np.clip(r * 6, 0, 1)
obscured = (0.21 + (0.5 + 0.5 * np.cos(2 * phase + 0.65)) ** 6)
obscured *= np.exp(dust * 0.85) * np.clip(r * 11, 0, 1) * taper
light = layer(old * (1.3 + 0.2 * haze), [0.8, 0.65, 0.58])
light += layer(knots, [0.48, 0.84, 1.59])
light += layer(np.maximum(clumps - 1.3, 0) ** 2 * knots, [0.94, 0.17, 0.38])
light *= np.exp(-layer(obscured, [0.56, 0.76, 0.96]))
light += layer(np.exp(-r * 17) * 2.5, [1.0, 0.77, 0.48])

# Resolve bright associations against the diffuse arms, with a soft optical bloom.
density = (old + knots * 1.8).flatten()
indices = rng.choice(n * n, 330000, p=density / density.sum())
stars = np.zeros((n, n), dtype=np.float32)
np.add.at(stars.ravel(), indices, rng.pareto(1.65, len(indices)).clip(0, 12))
fine = gaussian_filter(stars, 0.54)
bloom = gaussian_filter(stars, 2.4)
light += layer(fine * 0.64 + bloom * 0.23, [0.83, 0.91, 1.0])
light += layer(gaussian_filter(np.maximum(fine - 1.3, 0), 6), [0.57, 0.76, 1.0])
pixels = (255 * (1 - np.exp(-light * 0.94))).clip(0, 255).astype(np.uint8)
target = Path(__file__).resolve().parents[1] / "public" / "galaxy-disk.webp"
Image.fromarray(pixels).save(target, quality=92, method=6)
