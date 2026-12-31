"""Exchange the two angular planes on the occupied, opposed winding pair."""
from types import SimpleNamespace as NS

import numpy as np

from .deformation_fields import FIELDS


def spinor(column, owner):
    """Map occupied (owner 0) to missing (1) or vice versa in the local spin frame."""
    def rotate(x):
        # Latitude reflection, conjugation, mass legs (-v2,v1), lower-row sign.
        y = x[::-1, :, ::-1].conj().copy()
        y[:, :, 0] *= -1
        y[:, 1, :] *= -1
        return -y if owner else y
    return NS(key=column.key[::-1], y=column.y, rows=rotate(column.rows),
              radial=-rotate(column.radial))


def reflect(wave):
    """Physical Fourier coefficient on the exchanged axis, at the same forward time.

    The latitude nodes must be symmetric about 1/2. A multiplier on the input
    coefficient is conjugated by this operation. Basis and solver metadata are
    deliberately excluded, since the reflected sector has a different basis.
    """
    out = NS(key=wave.key[::-1], z=-np.conj(wave.z))
    order = [0, 2, 1]
    for name in FIELDS:
        x = getattr(wave, name)[::-1].conj().copy()
        if name in ("q", "qr"):
            x = x[:, order, :][:, :, order]
        elif name in ("b", "br", "A", "B", "D", "gradV"):
            x = x[:, order]
        if name in ("V", "b", "ur", "hr", "qr"):
            x = -x
        setattr(out, name, x)
    for side in ("ket", "bra"):
        if hasattr(wave, side):
            pair = getattr(wave, side)
            setattr(out, side, [spinor(pair[1], 1), spinor(pair[0], 0)])
    return out
