"""Variantes pour le thème sombre des figures PNG : results/figures/<nom>.png -> results/figures/sombre/<nom>.png.

Transformation : la luminosité (HLS) est inversée en conservant la teinte et la saturation, puis le résultat est
fondu dans la couleur de fond des cartes de l'application. Les figures du mémoire ne sont pas modifiées."""
import glob
import os

import numpy as np
from PIL import Image

RES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "figures")
FOND = np.array([31, 47, 68]) / 255.0   # fond des cartes en thème sombre


def inverser_luminosite(rgb: np.ndarray) -> np.ndarray:
    """rgb dans [0, 1], forme (h, w, 3) : inversion de la luminosité HLS (teinte et saturation conservées)."""
    mx, mn = rgb.max(-1), rgb.min(-1)
    l = (mx + mn) / 2
    d = mx - mn
    s = np.where(d == 0, 0, d / (1 - np.abs(2 * l - 1) + 1e-9))
    h = np.zeros_like(l)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    m = d > 0
    h = np.where(m & (mx == r), ((g - b) / (d + 1e-9)) % 6, h)
    h = np.where(m & (mx == g), (b - r) / (d + 1e-9) + 2, h)
    h = np.where(m & (mx == b), (r - g) / (d + 1e-9) + 4, h)
    l2 = 1 - l
    c = (1 - np.abs(2 * l2 - 1)) * s
    x = c * (1 - np.abs(h % 2 - 1))
    z = np.zeros_like(c)
    tab = [(c, x, z), (x, c, z), (z, c, x), (z, x, c), (x, z, c), (c, z, x)]
    out = np.zeros_like(rgb)
    k = np.floor(h).astype(int) % 6
    for i, (a, bb, cc) in enumerate(tab):
        sel = k == i
        out[..., 0] = np.where(sel, a, out[..., 0]); out[..., 1] = np.where(sel, bb, out[..., 1]); out[..., 2] = np.where(sel, cc, out[..., 2])
    return out + (l2 - c / 2)[..., None]


def assombrir(src: str, dst: str) -> None:
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im, dtype=float) / 255.0
    rgb = np.clip(inverser_luminosite(a[..., :3]), 0, 1)
    rgb = FOND + rgb * (1 - FOND)            # fondu : noir -> couleur de fond, blanc -> blanc
    rgb = rgb * a[..., 3:4] + FOND * (1 - a[..., 3:4])
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(dst, optimize=True)


if __name__ == "__main__":
    os.makedirs(os.path.join(RES, "sombre"), exist_ok=True)
    n = 0
    for f in sorted(glob.glob(os.path.join(RES, "fig*.png"))):
        assombrir(f, os.path.join(RES, "sombre", os.path.basename(f)))
        n += 1
    print(n, "figures assombries")
