#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sci_figs — scientific figures that are COMPUTED or CONSTRUCTED, never drawn to look right.

A science slide fails in a way a business slide does not: the picture can be wrong. A k-space whose
centre is not the bright part, an aliasing demo whose alias does not pass through the samples, a
U-Net whose skips land on the wrong level, a "gradient descent" path sketched by hand — each looks
plausible and is false, and the expert in the room sees it at once. So every recipe here either
COMPUTES its picture from the mathematics it shows (an actual FFT, an actual optimiser run, an actual
bias-variance experiment) or CONSTRUCTS a diagram from a structural description (layers, nodes,
edges) with the geometry derived, not hand-placed.

Two kinds of output, chosen by what the figure is:

  COMPUTED (matplotlib → transparent PNG, placed with ``dk.picture(..., fit="contain")``) — the
  picture IS data. Themed like ``designed_charts`` (deck palette, dark grounds, CJK-capable font
  stack, tofu refused). No title is baked in: the slide's assertion title and caption stay editable.

    Imaging & signal
      kspace_pair       an image and its centred k-space (log magnitude), from a real 2-D FFT
      undersampling     sampling mask → zero-filled reconstruction (→ error), computed for
                        cartesian | random | radial | spiral | vd_random_2d at acceleration R
      aliasing_1d       a sinusoid sampled below Nyquist and the alias that fits the same samples
      coil_sensitivity  simulated receive-coil sensitivities, the coil images, and their RSS combination
      pulse_sequence    gradient-echo or spin-echo timing diagram with balanced gradient areas and TE
    Statistics & optimisation
      test_statistic    a null distribution (normal or Student t) with rejection region, the observed
                        statistic and its p-value area, all computed
      ci_coverage       repeated-sample confidence intervals: which ones cover the true mean
      bias_variance     bias², variance and test error vs model complexity from a real experiment
      optimizer_paths   gradient descent / momentum / Adam run on a loss surface, over its contours

  CONSTRUCTED (native, editable pptx shapes on a slide) — the picture is structure. Labels stay
  text, colours follow the deck (``dk.BLUE``/``dk.MUTE`` read at call time, so presets and visual
  languages re-colour them), connectors are edge-docked.

    Deep learning
      encoder_decoder   U-Net / encoder-decoder: block size ∝ resolution, skips at matching levels
      cnn_pipeline      a feature-extraction chain: spatial size shrinks, channels grow, then a head
      transformer_block the encoder or decoder block of Vaswani et al. (2017), post- or pre-norm
      unrolled_network  a model-based unrolled reconstruction: K × (regulariser → data consistency)
    Graphs
      graph             nodes + edges laid out layered (DAG) | force | circular, edges docked

Every computed recipe takes ``palette=None, dark=None, font=None`` like ``designed_charts`` (None =
the active visual language, else the deck default); labels in Chinese/Japanese/Korean need
``font=deckkit.EAFONT`` — a glyph the face lacks is refused, never drawn as tofu — and ``labels=``
replaces any default label by key. Every constructed recipe takes ``accent=`` and
returns the geometry it drew so the caller can annotate beside it.
"""
from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import designed_charts as _dc  # noqa: E402  — one theme, one font stack, one tofu guard


# ══ shared: theme, panels, images ═════════════════════════════════════════════════════════════════
def _setup(palette, dark, font):
    palette, dark, font = _dc._theme(palette, dark, font)
    plt, ink, grid, muted = _dc._mpl(dark, font)
    pal = list(palette) if palette else ["#1F6FB2", "#D9463B", "#2E8B57", "#F2A03D", "#6A4C93"]
    return plt, ink, grid, muted, pal, bool(dark)


def _np():
    import numpy as np
    return np


def _accent_cmap(hex_color, dark):
    """A sequential map from the ground to one accent — for a magnitude map that must not shout."""
    from matplotlib.colors import LinearSegmentedColormap
    base = "#10131A" if dark else "#FFFFFF"
    return LinearSegmentedColormap.from_list("acc", [base, hex_color])


def shepp_logan(n=256):
    """The modified Shepp–Logan phantom (Toft 1996), n × n, values 0..1, row 0 at the TOP.

    The standard test object of tomography and MRI reconstruction, computed from its ellipse table
    — so the figure is reproducible and owes no image licence."""
    np = _np()
    if not isinstance(n, int) or n < 16:
        raise ValueError("shepp_logan: n must be an integer >= 16")
    # intensity, a, b, x0, y0, phi(deg)
    E = [(1.0, .69, .92, 0, 0, 0), (-.8, .6624, .8740, 0, -.0184, 0),
         (-.2, .1100, .3100, .22, 0, -18), (-.2, .1600, .4100, -.22, 0, 18),
         (.1, .2100, .2500, 0, .35, 0), (.1, .0460, .0460, 0, .1, 0),
         (.1, .0460, .0460, 0, -.1, 0), (.1, .0460, .0230, -.08, -.605, 0),
         (.1, .0230, .0230, 0, -.606, 0), (.1, .0230, .0460, .06, -.605, 0)]
    ax = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(ax, -ax)                     # y up: row 0 is y = +1 (the top of the head)
    img = np.zeros((n, n))
    for A, a, b, x0, y0, phi in E:
        t = math.radians(phi)
        xr = (X - x0) * math.cos(t) + (Y - y0) * math.sin(t)
        yr = -(X - x0) * math.sin(t) + (Y - y0) * math.cos(t)
        img[(xr / a) ** 2 + (yr / b) ** 2 <= 1] += A
    return np.clip(img, 0, None)


def _image(image, n):
    """A 2-D float array in 0..1: the phantom by default, a numpy array, or an image file (greyscale)."""
    np = _np()
    if image is None:
        return shepp_logan(n)
    if isinstance(image, (str, os.PathLike)):
        from PIL import Image
        with Image.open(image) as im:
            arr = np.asarray(im.convert("L"), dtype=float)
    else:
        arr = np.asarray(image, dtype=float)
        if arr.ndim == 3:
            arr = arr[..., :3].mean(axis=2)
    if arr.ndim != 2 or min(arr.shape) < 16:
        raise ValueError("sci_figs: the image must be 2-D and at least 16 × 16 pixels")
    if np.iscomplexobj(arr):
        arr = np.abs(arr)
    if not np.all(np.isfinite(arr)):
        raise ValueError("sci_figs: the image holds NaN or inf values — replace them (np.nan_to_num) first")
    lo, hi = float(arr.min()), float(arr.max())
    if hi <= lo:
        raise ValueError("sci_figs: the image is constant — there is nothing to transform")
    return (arr - lo) / (hi - lo)


def _fft2c(x):
    np = _np()
    return np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(x), norm="ortho"))


def _ifft2c(k):
    np = _np()
    return np.fft.fftshift(np.fft.ifft2(np.fft.ifftshift(k), norm="ortho"))


def _show(ax, data, cmap="gray", vmin=None, vmax=None):
    ax.imshow(data, cmap=cmap, vmin=vmin, vmax=vmax, interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)


def _label(ax, text, ink, size=11):
    """The panel's own name, set under it (never a slide title)."""
    if text:
        ax.set_xlabel(text, fontsize=size, color=ink, labelpad=6)


def _labels(labels, defaults):
    """Caller labels override defaults key by key, so a Chinese deck passes only what it translates."""
    out = dict(defaults)
    if labels:
        unknown = set(labels) - set(defaults)
        if unknown:
            raise ValueError("unknown label key(s) {}; this recipe takes {}".format(
                sorted(unknown), sorted(defaults)))
        out.update(labels)
    return out


# ══ imaging & signal ══════════════════════════════════════════════════════════════════════════════
def kspace_pair(out, image=None, *, n=256, labels=None, palette=None, dark=None, font=None,
                figsize=(7.2, 3.6)):
    """An image beside its centred k-space (log magnitude), from an actual 2-D FFT.

    The k-space panel is computed, so its centre is bright (low spatial frequencies carry the
    contrast) and its periphery dim (edges, detail) — the property the slide usually exists to show.
    ``image`` = None (Shepp–Logan) | a 2-D array | an image path."""
    np = _np()
    plt, ink, grid, muted, pal, dark = _setup(palette, dark, font)
    L = _labels(labels, {"image": "image", "kspace": "k-space (log |S|)"})
    img = _image(image, n)
    k = np.log1p(np.abs(_fft2c(img)) * 50)
    fig, axs = plt.subplots(1, 2, figsize=figsize)
    _show(axs[0], img)
    _show(axs[1], k, cmap="gray")
    _label(axs[0], L["image"], ink)
    _label(axs[1], L["kspace"], ink)
    fig.subplots_adjust(wspace=0.08)
    return _dc._save(fig, out)


_PATTERNS = ("cartesian", "random", "radial", "spiral", "vd_random_2d")


def sampling_mask(n, pattern="cartesian", accel=4.0, *, center=0.08, seed=0):
    """A binary n × n k-space sampling mask at nominal acceleration ``accel``.

    cartesian    every R-th phase-encode line (rows) + a fully sampled centre band (ACS)
    random       phase-encode lines drawn at random, denser near the centre, + the centre band
    radial       spokes through the centre, ~ (π/2)·n / R of them, gridded to the Cartesian grid
    spiral       Archimedean interleaves from the centre out, gridded to the Cartesian grid
    vd_random_2d points drawn with a density falling off from the centre (a 3-D ky–kz mask)

    The radial and spiral masks are the CARTESIAN-GRIDDED convention of compressed-sensing
    illustrations (nearest grid point per sample), not a non-uniform FFT. The ACHIEVED acceleration
    is ``mask.size / mask.sum()`` and is what the figure reports — never the nominal one."""
    np = _np()
    if pattern not in _PATTERNS:
        raise ValueError("sampling_mask: pattern must be one of {}".format(", ".join(_PATTERNS)))
    if not accel or accel < 1:
        raise ValueError("sampling_mask: accel must be >= 1")
    rng = np.random.default_rng(seed)
    m = np.zeros((n, n), dtype=bool)
    c = n // 2
    acs = max(2, int(round(center * n)))
    if pattern in ("cartesian", "random"):
        lo, hi = c - acs // 2, c - acs // 2 + acs
        m[lo:hi, :] = True
        target = int(round(n / accel))
        if pattern == "cartesian":
            m[::max(1, int(round(accel))), :] = True
        else:
            rows = np.setdiff1d(np.arange(n), np.arange(lo, hi))
            need = max(0, target - acs)
            if need:
                d = np.abs(rows - c) / (n / 2)
                p = (1 - d) ** 3 + 1e-3
                pick = rng.choice(rows, size=min(need, rows.size), replace=False, p=p / p.sum())
                m[pick, :] = True
    elif pattern == "radial":
        spokes = max(4, int(math.ceil(math.pi / 2 * n / accel)))
        r = np.linspace(-c, c - 1, 2 * n)
        for i in range(spokes):
            t = math.pi * i / spokes                   # 0..π: a full diameter per spoke
            xs = np.clip(np.round(c + r * math.cos(t)).astype(int), 0, n - 1)
            ys = np.clip(np.round(c + r * math.sin(t)).astype(int), 0, n - 1)
            m[ys, xs] = True
    elif pattern == "spiral":
        # interleaves scale with R so the ring spacing grows with acceleration
        inter = max(2, int(math.ceil(16 / accel * n / 128)))
        turns = c / (inter * accel)                # Nyquist: inter·turns = c rings; R thins them
        t = np.linspace(0, 1, 40 * n)
        for j in range(inter):
            th = 2 * math.pi * turns * t + 2 * math.pi * j / inter
            rad = (c - 1) * t
            xs = np.clip(np.round(c + rad * np.cos(th)).astype(int), 0, n - 1)
            ys = np.clip(np.round(c + rad * np.sin(th)).astype(int), 0, n - 1)
            m[ys, xs] = True
    else:  # vd_random_2d
        yy, xx = np.mgrid[0:n, 0:n]
        d = np.hypot(yy - c, xx - c) / (c * math.sqrt(2))
        p = (1 - d) ** 4
        p = p / p.mean() / accel
        m = rng.random((n, n)) < np.clip(p, 0, 1)
        m[c - acs // 2:c - acs // 2 + acs, c - acs // 2:c - acs // 2 + acs] = True
    return m


def undersampling(out, pattern="cartesian", accel=4.0, *, image=None, n=256, center=0.08, seed=0,
                  panels=("mask", "zero_filled", "error"), labels=None, palette=None, dark=None,
                  font=None, figsize=None):
    """Sampling mask → zero-filled reconstruction (→ error map), computed at acceleration R.

    The reconstruction is |IFFT(mask · FFT(image))| — exactly what an undersampled scan gives before
    any recovery — so a regular Cartesian mask shows COHERENT folded copies (shifted by n/R) and a
    random or non-Cartesian one shows INCOHERENT noise-like artefact: the contrast compressed sensing
    and learned reconstruction are built on. ``panels`` picks from "reference", "mask",
    "zero_filled", "error" in that order. The mask panel reports the achieved R and sampled share."""
    np = _np()
    allowed = ("reference", "mask", "zero_filled", "error")
    if not panels or any(p not in allowed for p in panels):
        raise ValueError("undersampling: panels are chosen from {}".format(allowed))
    plt, ink, grid, muted, pal, dark = _setup(palette, dark, font)
    L = _labels(labels, {"reference": "fully sampled", "mask": "sampling mask\n{pct:.0f}% sampled · R_eff = {r:.1f}",
                         "zero_filled": "zero-filled reconstruction", "error": "error ×{gain:g}"})
    img = _image(image, n)
    if img.shape[0] != img.shape[1]:
        raise ValueError("undersampling: the image must be square (n × n) for a k-space mask")
    m = sampling_mask(img.shape[0], pattern, accel, center=center, seed=seed)
    k = _fft2c(img)
    zf = np.abs(_ifft2c(k * m))
    r = m.size / max(1, int(m.sum()))
    err = np.abs(zf - img)
    gain = 5 if err.max() < 0.25 else 2
    order = [p for p in allowed if p in panels]
    fs = figsize or (3.3 * len(order), 3.6)
    fig, axs = plt.subplots(1, len(order), figsize=fs)
    axs = np.atleast_1d(axs)
    for ax, p in zip(axs, order):
        if p == "reference":
            _show(ax, img, vmin=0, vmax=1); _label(ax, L["reference"], ink)
        elif p == "mask":
            _show(ax, m.astype(float), cmap=_accent_cmap(pal[0], dark), vmin=0, vmax=1)
            _label(ax, L["mask"].format(r=r, pct=100.0 / r), ink)
        elif p == "zero_filled":
            _show(ax, zf, vmin=0, vmax=1); _label(ax, L["zero_filled"], ink)
        else:
            _show(ax, np.clip(err * gain, 0, 1), cmap="magma", vmin=0, vmax=1)
            _label(ax, L["error"].format(gain=gain), ink)
    fig.subplots_adjust(wspace=0.08)
    return _dc._save(fig, out)


def alias_of(f_signal, f_sample):
    """The SIGNED alias frequency a sinusoid at ``f_signal`` shows when sampled at ``f_sample``:
    f − round(f / fs) · fs, so sin(2π·alias·t) equals sin(2π·f·t) at every sample t = j / fs."""
    return f_signal - round(f_signal / f_sample) * f_sample


def aliasing_1d(out, f_signal=7.0, f_sample=8.0, *, duration=1.0, labels=None, palette=None,
                dark=None, font=None, figsize=(7.6, 3.0)):
    """A sinusoid sampled below its Nyquist rate, and the lower-frequency alias that fits the SAME
    samples exactly: sin(2π f t) and sin(2π (f − k·fs) t) agree at every t = j / fs, k = round(f/fs).

    Raises when the sampling is NOT below Nyquist — then there is no alias to show, and a figure
    claiming one would be false."""
    np = _np()
    if f_sample <= 0 or f_signal <= 0:
        raise ValueError("aliasing_1d: frequencies must be positive")
    if f_sample > 2 * f_signal:
        raise ValueError("aliasing_1d: f_sample = {:g} is above the Nyquist rate 2·f = {:g} — the samples "
                         "are faithful and there is no alias".format(f_sample, 2 * f_signal))
    plt, ink, grid, muted, pal, dark = _setup(palette, dark, font)
    fa = alias_of(f_signal, f_sample)              # signed: sin(2π fa t) passes through every sample
    L = _labels(labels, {"signal": "signal  {f:g} Hz", "samples": "samples  {fs:g} Hz",
                         "alias": "alias  {fa:g} Hz", "time": "time (s)"})
    t = np.linspace(0, duration, 4000)
    ts = np.arange(0, duration + 1e-9, 1.0 / f_sample)
    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(t, np.sin(2 * np.pi * f_signal * t), color=muted, lw=1.3, label=L["signal"].format(f=f_signal))
    ax.plot(t, np.sin(2 * np.pi * fa * t), color=pal[1 % len(pal)], lw=2.0, ls="--",
            label=L["alias"].format(fa=abs(fa)))
    ax.plot(ts, np.sin(2 * np.pi * f_signal * ts), "o", color=pal[0], ms=6, zorder=4,
            label=L["samples"].format(fs=f_sample))
    ax.axhline(0, color=grid, lw=0.8)
    ax.set_xlim(0, duration); ax.set_ylim(-1.25, 1.25)
    ax.set_yticks([])
    ax.set_xlabel(L["time"], color=ink, fontsize=10)
    ax.tick_params(colors=muted, labelsize=9)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(grid)
    leg = ax.legend(frameon=False, fontsize=9, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.16))
    for tx in leg.get_texts():
        tx.set_color(ink)
    return _dc._save(fig, out)


def coil_maps(n, n_coils=8, *, radius=1.25, width=0.9):
    """Simulated receive-coil sensitivities: coils evenly spaced on a ring around the field of view,
    magnitude falling off with distance (Gaussian, ``width`` in FOV half-widths), phase varying
    smoothly with position. A teaching model, not a Biot–Savart field solution."""
    np = _np()
    ax = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(ax, -ax)
    maps = []
    for c in range(n_coils):
        t = 2 * math.pi * c / n_coils
        cx, cy = radius * math.cos(t), radius * math.sin(t)
        d2 = (X - cx) ** 2 + (Y - cy) ** 2
        mag = np.exp(-d2 / (2 * width ** 2))
        ph = np.arctan2(Y - cy, X - cx)
        maps.append(mag * np.exp(1j * ph))
    S = np.array(maps)
    return S / np.sqrt((np.abs(S) ** 2).sum(axis=0)).max()


def coil_sensitivity(out, n_coils=8, *, image=None, n=192, show=("maps", "images", "rss"),
                     labels=None, palette=None, dark=None, font=None, figsize=None):
    """Receive-coil sensitivities, the images each coil sees, and the root-sum-of-squares combination
    — all computed (coil image = sensitivity × object; RSS = sqrt(Σ|coil image|²)).

    ``show`` picks rows from "maps" and "images", plus "rss" as a final panel. Up to 8 coils are drawn;
    more are computed into the RSS but a slide cannot read 16 thumbnails."""
    np = _np()
    if n_coils < 2:
        raise ValueError("coil_sensitivity: n_coils must be >= 2")
    rows = [r for r in ("maps", "images") if r in show]
    if not rows and "rss" not in show:
        raise ValueError("coil_sensitivity: show nothing? pick from 'maps', 'images', 'rss'")
    plt, ink, grid, muted, pal, dark = _setup(palette, dark, font)
    L = _labels(labels, {"maps": "sensitivity", "images": "coil image", "rss": "RSS combination",
                         "coil": "coil {i}"})
    img = _image(image, n)
    S = coil_maps(img.shape[0], n_coils)
    ims = S * img[None]
    rss = np.sqrt((np.abs(ims) ** 2).sum(axis=0))
    k = min(n_coils, 8) if rows else 0
    extra = (2 if len(rows) == 2 else 1) if "rss" in show else 0     # RSS spans the rows: as wide as it is tall
    cols = k + extra
    nrow = max(1, len(rows))
    fig = plt.figure(figsize=figsize or (1.25 * cols + 0.6, 1.45 * nrow + 0.4))
    gs = fig.add_gridspec(nrow, cols, wspace=0.06, hspace=0.18)
    for ri, row in enumerate(rows):
        for ci in range(k):
            ax = fig.add_subplot(gs[ri, ci])
            data = np.abs(S[ci]) if row == "maps" else np.abs(ims[ci])
            _show(ax, data, cmap=_accent_cmap(pal[0], dark) if row == "maps" else "gray", vmin=0,
                  vmax=float(np.abs(S).max() if row == "maps" else np.abs(ims).max()))
            if ri == nrow - 1:
                _label(ax, L["coil"].format(i=ci + 1), muted, size=9)
            if ci == 0:
                ax.set_ylabel(L[row], fontsize=9, color=ink)
    if "rss" in show:
        ax = fig.add_subplot(gs[:, k:])
        _show(ax, rss / rss.max(), vmin=0, vmax=1)
        _label(ax, L["rss"], ink, size=10)
    return _dc._save(fig, out)


def _trap(t0, flat, ramp, amp):
    """A trapezoid's (t, g) outline and its area = amp · (flat + ramp)."""
    return ([t0, t0 + ramp, t0 + ramp + flat, t0 + 2 * ramp + flat], [0, amp, amp, 0], amp * (flat + ramp))


def pulse_sequence(out, kind="gre", *, te=None, labels=None, palette=None, dark=None, font=None,
                   figsize=(7.8, 4.4)):
    """A gradient-echo ("gre") or spin-echo ("se") timing diagram: RF, slice, phase, readout, ADC.

    Built from the physics, and checked: the slice-select rephaser cancels the half-area after the
    RF centre; the readout prephaser carries half the readout area — NEGATIVE in a gradient echo, the
    SAME sign in a spin echo because the 180° pulse inverts the phase it accrued; the echo (centre
    of the ADC window) falls at TE, and in a spin echo the 180° sits at TE/2. The phase-encode table
    is drawn as stacked steps. Times are in arbitrary units; ``te`` defaults to 3 (gre) / 6 (se)."""
    np = _np()
    if kind not in ("gre", "se"):
        raise ValueError("pulse_sequence: kind is 'gre' or 'se'")
    plt, ink, grid, muted, pal, dark = _setup(palette, dark, font)
    L = _labels(labels, {"rf": "RF", "slice": "G slice", "phase": "G phase", "read": "G read",
                         "adc": "ADC / echo", "te": "TE", "te2": "TE/2"})
    acc, acc2 = pal[0], pal[1 % len(pal)]
    rows = ["rf", "slice", "phase", "read", "adc"]
    fig, axs = plt.subplots(len(rows), 1, figsize=figsize, sharex=True)
    ramp, amp = 0.12, 1.0
    rf1, half = 1.0, 0.45                          # excitation centre, half-duration
    te = float(te if te is not None else (3.0 if kind == "gre" else 6.0))
    ro_flat = 1.6
    ro_start = rf1 + te - ro_flat / 2 - ramp        # readout plateau centred on the echo
    areas = {}

    def draw(ax, xs, ys, color, alpha=0.30):
        ax.fill(xs, ys, color=color, alpha=alpha, lw=0)
        ax.plot(xs, ys, color=color, lw=1.4)

    def rf(ax, c, flip, color):
        t = np.linspace(c - half, c + half, 400)
        x = (t - c) / half * 3 * math.pi
        y = np.sinc(x / math.pi) * (1.0 if flip == 90 else 1.0)
        h = 0.55 if flip == 90 else 0.95
        ax.fill_between(t, 0, y * h, color=color, alpha=0.30, lw=0)
        ax.plot(t, y * h, color=color, lw=1.4)
        ax.text(c, h + 0.12, "{}°".format(flip) if kind == "se" else "α", ha="center", va="bottom",
                fontsize=9, color=ink)

    # RF + slice select around each pulse
    pulses = [(rf1, 90)] + ([(rf1 + te / 2, 180)] if kind == "se" else [])
    for c, flip in pulses:
        rf(axs[0], c, flip, acc)
        xs, ys, a = _trap(c - half - ramp, 2 * half, ramp, amp * 0.6)
        draw(axs[1], xs, ys, muted)
        if flip == 90 or kind == "gre":
            # rephaser: cancel the area from the RF centre to the end of the lobe = a / 2
            reph_area = -a / 2
            flat = abs(reph_area) / (amp * 0.6) - ramp
            xs2, ys2, a2 = _trap(c + half + ramp + 0.04, max(flat, 0.02), ramp, -amp * 0.6)
            draw(axs[1], xs2, ys2, muted)
            areas["slice_balance"] = a / 2 + a2
    # phase encode: a table of steps between excitation and readout (or the 180)
    pe_t0 = rf1 + half + 2 * ramp + 0.30
    for j, s in enumerate(np.linspace(-1, 1, 9)):
        xs, ys, _ = _trap(pe_t0, 0.45, ramp, amp * 0.7 * s)
        axs[2].plot(xs, ys, color=acc2 if j in (0, 8) else muted, lw=1.0 if j not in (0, 8) else 1.4)
    # readout: prephaser of half the readout area (sign per sequence), then the readout plateau
    xs_ro, ys_ro, a_ro = _trap(ro_start, ro_flat, ramp, amp * 0.7)
    sign = -1 if kind == "gre" else +1
    pre_flat = (a_ro / 2) / (amp * 0.7) - ramp
    xs_pp, ys_pp, a_pp = _trap(pe_t0, pre_flat, ramp, sign * amp * 0.7)
    # timing that cannot be drawn honestly is refused, never squeezed into overlap
    if xs_pp[-1] > ro_start - 0.02:
        raise ValueError("pulse_sequence: te = {:g} is too short — the readout prephaser would run into "
                         "the readout. Use te >= {:g}.".format(te, te + (xs_pp[-1] - ro_start) + 0.05))
    if kind == "se" and xs_pp[-1] > rf1 + te / 2 - half - ramp - 0.02:
        raise ValueError("pulse_sequence: te = {:g} is too short for a spin echo — the prephaser must end "
                         "before the 180° pulse's slice gradient.".format(te))
    draw(axs[3], xs_pp, ys_pp, acc2)
    draw(axs[3], xs_ro, ys_ro, acc2)
    # echo condition: the readout moment accumulated at the echo centre is zero
    areas["readout_at_echo"] = (a_pp * (1 if kind == "gre" else -1)) + a_ro / 2
    # ADC window over the plateau, echo centred
    echo = rf1 + te
    axs[4].fill_between([ro_start + ramp, ro_start + ramp + ro_flat], -0.45, 0.45, color=muted, alpha=0.22, lw=0)
    t = np.linspace(ro_start + ramp, ro_start + ramp + ro_flat, 600)
    axs[4].plot(t, 0.8 * np.exp(-((t - echo) / (ro_flat / 5)) ** 2) * np.cos((t - echo) * 2 * math.pi * 3),
                color=acc, lw=1.2)              # the echo: peaks at TE, decays both sides
    for name, v in areas.items():
        if abs(v) > 1e-6:
            raise AssertionError("pulse_sequence: {} = {:.4f}, not balanced — the diagram would be "
                                 "physically wrong".format(name, v))
    # TE (and TE/2) markers along the RF row
    y = -0.55
    axs[0].annotate("", xy=(echo, y), xytext=(rf1, y),
                    arrowprops=dict(arrowstyle="<->", color=ink, lw=1.0))
    axs[0].text((rf1 + echo) / 2, y - 0.08, L["te"], ha="center", va="top", fontsize=9, color=ink)
    if kind == "se":
        y2 = -0.25
        axs[0].annotate("", xy=(rf1 + te / 2, y2), xytext=(rf1, y2),
                        arrowprops=dict(arrowstyle="<->", color=muted, lw=0.9))
        axs[0].text(rf1 + te / 4, y2 + 0.10, L["te2"], ha="center", va="bottom", fontsize=9, color=muted)
    for ax in axs:
        ax.axvline(echo, color=grid, lw=0.8, ls=":")
    if kind == "se":
        axs[0].axvline(rf1 + te / 2, color=grid, lw=0.8, ls=":")
    t_end = ro_start + 2 * ramp + ro_flat + 0.3
    for ax, r in zip(axs, rows):
        ax.axhline(0, color=grid, lw=0.8)
        ax.set_xlim(0, t_end)
        ax.set_ylim(-1.0, 1.15)
        ax.set_yticks([])
        ax.set_ylabel(L[r], rotation=0, ha="right", va="center", fontsize=10, color=ink)
        for s in ("top", "right", "left", "bottom"):
            ax.spines[s].set_visible(False)
    axs[0].set_ylim(-1.0, 1.35)
    axs[-1].set_xticks([])
    fig.subplots_adjust(hspace=0.05)
    return _dc._save(fig, out)


# ══ statistics & optimisation ═════════════════════════════════════════════════════════════════════
def _norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _t_pdf(x, df):
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    return c * (1 + x * x / df) ** (-(df + 1) / 2)


def _t_cdf(x, df):
    """Student t CDF by the regularised incomplete beta relation, via a continued fraction."""
    if x == 0:
        return 0.5
    xx = df / (df + x * x)
    ib = _betainc(df / 2, 0.5, xx)
    return 1 - 0.5 * ib if x > 0 else 0.5 * ib


def _betainc(a, b, x):
    """Regularised incomplete beta I_x(a, b) (Numerical Recipes continued fraction)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lb) * _betacf(a, b, x) / a
    return 1 - math.exp(lb) * _betacf(b, a, 1 - x) / b


def _betacf(a, b, x, it=300, eps=3e-14):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, it + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c if abs(1 + aa / c) > 1e-300 else 1e-300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c if abs(1 + aa / c) > 1e-300 else 1e-300
        de = d * c
        h *= de
        if abs(de - 1) < eps:
            break
    return h


def _quantile(cdf, p):
    lo, hi = -60.0, 60.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def test_statistic(out, observed, *, alpha=0.05, tails="two", df=None, labels=None, palette=None,
                   dark=None, font=None, figsize=(7.0, 3.4)):
    """A null distribution — standard normal, or Student t when ``df`` is given — with the rejection
    region for ``alpha`` (dashed critical value(s), grey tail), the observed statistic, and its
    p-value area (accent); critical values and p are COMPUTED (no table look-up) and printed.

    ``tails`` = "two" | "greater" | "less"."""
    np = _np()
    if tails not in ("two", "greater", "less"):
        raise ValueError("test_statistic: tails is 'two', 'greater' or 'less'")
    if not 0 < alpha < 0.5:
        raise ValueError("test_statistic: alpha must be in (0, 0.5)")
    if df is not None and df < 1:
        raise ValueError("test_statistic: df must be >= 1")
    if not math.isfinite(observed):
        raise ValueError("test_statistic: observed must be a finite number")
    plt, ink, grid, muted, pal, dark = _setup(palette, dark, font)
    acc = pal[1 % len(pal)]
    if df is None:
        pdf = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
        cdf = _norm_cdf
    else:
        pdf = lambda x: _t_pdf(x, df)
        cdf = lambda x: _t_cdf(x, df)
    if tails == "two":
        crit = _quantile(cdf, 1 - alpha / 2)
        crits = [-crit, crit]
        p = 2 * (1 - cdf(abs(observed)))
    elif tails == "greater":
        crits = [_quantile(cdf, 1 - alpha)]
        p = 1 - cdf(observed)
    else:
        crits = [_quantile(cdf, alpha)]
        p = cdf(observed)
    L = _labels(labels, {"null": "null distribution" + (" (t, df = {df})" if df else " (normal)"),
                         "reject": "rejection region, α = {alpha:g}", "observed": "observed {obs:.2f}",
                         "p": "p = {p}", "p_small": "p < 0.0001", "pmass": "p-value area"})
    span = max(4.0, abs(observed) + 1.0)
    x = np.linspace(-span, span, 1200)
    y = np.array([pdf(v) for v in x])
    top = float(y.max())
    fig, ax = plt.subplots(figsize=figsize)
    if tails == "two":
        rej = np.abs(x) >= crits[1]
        pm = np.abs(x) >= abs(observed)
    elif tails == "greater":
        rej, pm = x >= crits[0], x >= observed
    else:
        rej, pm = x <= crits[0], x <= observed
    ax.fill_between(x, 0, y, where=rej, color=muted, alpha=0.45, lw=0, label=L["reject"].format(alpha=alpha))
    ax.fill_between(x, 0, y * 0.999, where=pm, facecolor="none", edgecolor=acc, hatch="////", lw=0,
                    label=L["pmass"])
    for c in crits:
        ax.vlines(c, 0, pdf(c) + top * 0.12, color=muted, lw=1.1, ls="--")
    ax.plot(x, y, color=ink, lw=1.6, label=L["null"].format(df=df))
    h = max(0.55, pdf(observed) / top + 0.22) * top  # the marker rises clear above the curve
    ax.vlines(observed, 0, h, color=acc, lw=2.2)
    p_line = L["p"].format(p="{:.3g}".format(p)) if p >= 1e-4 else L["p_small"]
    away = 1 if observed >= 0 else -1                # label on the tail side, where the curve falls away
    ax.text(observed + away * span * 0.03, h, L["observed"].format(obs=observed) + "\n" + p_line, ha="left" if away > 0 else "right", va="top", fontsize=10, color=acc)
    ax.set_xlim(-span, span)
    ax.set_ylim(0, max(top * 1.12, h * 1.04))
    ax.set_yticks([])
    ax.tick_params(colors=muted, labelsize=9)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(grid)
    leg = ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    for t in leg.get_texts():
        t.set_color(ink)
    return _dc._save(fig, out)


def ci_intervals(*, n_intervals=20, n=25, level=0.95, mu=0.0, sigma=1.0, seed=None):
    """[(mean, lo, hi), …]: the t-intervals of ``n_intervals`` samples of size ``n`` from N(mu, sigma²).
    ``seed=None`` takes the first seed whose miss count is the expected round(n_intervals·(1 − level))."""
    np = _np()
    if not 0 < level < 1 or n < 2 or n_intervals < 1:
        raise ValueError("ci_coverage: need 0 < level < 1, n >= 2, n_intervals >= 1")
    tq = _quantile(lambda x: _t_cdf(x, n - 1), 0.5 + level / 2)

    def draw(sd):
        rng = np.random.default_rng(sd)
        rows = []
        for _ in range(n_intervals):
            smp = rng.normal(mu, sigma, n)
            m, se = smp.mean(), smp.std(ddof=1) / math.sqrt(n)
            rows.append((float(m), float(m - tq * se), float(m + tq * se)))
        return rows

    if seed is not None:
        return draw(seed)
    want = int(round(n_intervals * (1 - level)))
    for sd in range(500):
        rows = draw(sd)
        if sum(not (lo <= mu <= hi) for _, lo, hi in rows) == want:
            return rows
    return rows                                    # no typical draw in 500 seeds: the last one, honestly counted


def ci_coverage(out, *, n_intervals=20, n=25, level=0.95, mu=0.0, sigma=1.0, seed=None, labels=None,
                palette=None, dark=None, font=None, figsize=(6.4, 4.4)):
    """Repeated-sample confidence intervals: ``n_intervals`` samples of size ``n`` from N(mu, sigma²),
    each with its t-interval at ``level``; intervals that MISS the true mean are drawn in the accent,
    and the count printed is computed from the draws.

    ``seed=None`` picks the first seed whose miss count equals the EXPECTED count
    round(n_intervals · (1 − level)) — a typical draw, so the figure shows what "95% of such
    intervals" looks like rather than a lucky 20 of 20. Pass ``seed=`` to fix a draw yourself."""
    plt, ink, grid, muted, pal, dark = _setup(palette, dark, font)
    L = _labels(labels, {"truth": "true mean μ", "summary": "{k} of {N} intervals cover μ",
                         "axis": "value"})
    rows = ci_intervals(n_intervals=n_intervals, n=n, level=level, mu=mu, sigma=sigma, seed=seed)
    fig, ax = plt.subplots(figsize=figsize)
    cover = 0
    for i, (m, lo, hi) in enumerate(rows):
        hit = lo <= mu <= hi
        cover += hit
        c = muted if hit else pal[1 % len(pal)]
        ax.plot([lo, hi], [i, i], color=c, lw=1.6 if hit else 2.4, solid_capstyle="round")
        ax.plot([m], [i], "o", color=c, ms=4)
    ax.vlines(mu, -0.6, n_intervals - 0.4, color=ink, lw=1.4)
    ax.text(mu, n_intervals - 0.1, L["truth"], ha="center", va="bottom", fontsize=10, color=ink)
    ax.set_ylim(-1, n_intervals + 1.2)
    ax.set_yticks([])
    ax.set_xlabel(L["axis"], fontsize=10, color=ink)
    ax.tick_params(colors=muted, labelsize=9)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(grid)
    ax.set_title(L["summary"].format(k=cover, N=n_intervals), fontsize=11, color=ink, loc="left")
    return _dc._save(fig, out)


def bias_variance_curve(*, max_degree=12, n_train=15, n_sets=400, noise=0.3, seed=0):
    """(degrees, bias², variance, expected test error) measured as ``bias_variance`` draws them."""
    np = _np()
    if max_degree < 2 or n_train <= max_degree + 1:
        raise ValueError("bias_variance: need max_degree >= 2 and n_train > max_degree + 1")
    rng = np.random.default_rng(seed)
    f = lambda x: np.sin(2 * np.pi * x)
    x = np.linspace(0, 1, n_train)
    xt = np.linspace(0, 1, 201)
    degs = np.arange(1, max_degree + 1)
    b2, var = [], []
    Y = f(x)[None, :] + rng.normal(0, noise, (n_sets, n_train))
    for d in degs:
        preds = np.array([np.polynomial.Polynomial.fit(x, Y[s_], int(d))(xt) for s_ in range(n_sets)])
        mean = preds.mean(axis=0)
        b2.append(float(((mean - f(xt)) ** 2).mean()))
        var.append(float(preds.var(axis=0).mean()))
    b2, var = np.array(b2), np.array(var)
    return degs, b2, var, b2 + var + noise ** 2


def bias_variance(out, *, max_degree=12, n_train=15, n_sets=400, noise=0.3, seed=0, labels=None,
                  palette=None, dark=None, font=None, figsize=(6.8, 4.0)):
    """The bias–variance trade-off MEASURED, not sketched: polynomials of degree 1..max_degree fitted
    to ``n_sets`` noisy samples of sin(2πx) on a FIXED design (``n_train`` equally spaced x, fresh
    noise in y — the textbook setting of the decomposition); at each degree the squared bias of the
    mean fit, the variance across fits and their sum plus the noise floor σ² are computed on a grid
    inside the design. The minimum of the expected test error is marked where it actually falls."""
    np = _np()
    if max_degree < 2 or n_train <= max_degree + 1:
        raise ValueError("bias_variance: need max_degree >= 2 and n_train > max_degree + 1")
    plt, ink, grid, muted, pal, dark = _setup(palette, dark, font)
    L = _labels(labels, {"bias": "bias²", "variance": "variance", "total": "expected test error",
                         "noise": "noise floor σ²", "x": "model complexity (polynomial degree)",
                         "best": "lowest error: degree {d}"})
    degs, b2, var, tot = bias_variance_curve(max_degree=max_degree, n_train=n_train, n_sets=n_sets,
                                             noise=noise, seed=seed)
    bi = int(np.argmin(tot))
    best = int(degs[bi])
    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(degs, b2, color=pal[0], lw=2, marker="o", ms=3.5, label=L["bias"])
    ax.plot(degs, var, color=pal[2 % len(pal)], lw=2, marker="o", ms=3.5, label=L["variance"])
    ax.plot(degs, tot, color=ink, lw=2.4, label=L["total"])
    ax.axhline(noise ** 2, color=muted, lw=1, ls="--", label=L["noise"])
    ax.plot([best], [tot[bi]], "o", ms=10, mfc="none", mec=pal[1 % len(pal)], mew=2, zorder=5)
    ax.annotate(L["best"].format(d=best), xy=(best, tot[bi]), xytext=(0, 26), textcoords="offset points",
                ha="center", fontsize=10, color=pal[1 % len(pal)],
                arrowprops=dict(arrowstyle="-", color=pal[1 % len(pal)], lw=1))
    ax.set_yscale("log")
    ax.set_xticks(degs)
    ax.set_xlabel(L["x"], fontsize=10, color=ink)
    ax.tick_params(colors=muted, labelsize=9)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(grid)
    leg = ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    for t in leg.get_texts():
        t.set_color(ink)
    return _dc._save(fig, out)


_SURFACES = {
    # f, grad, view box (x0, x1, y0, y1), start, minima
    "rosenbrock": (lambda x, y: (1 - x) ** 2 + 100 * (y - x * x) ** 2,
                   lambda x, y: (-2 * (1 - x) - 400 * x * (y - x * x), 200 * (y - x * x)),
                   (-2.0, 2.0, -1.0, 3.0), (-1.2, 1.0), [(1.0, 1.0)]),
    "ill_conditioned": (lambda x, y: 0.5 * (x * x + 25 * y * y),
                        lambda x, y: (x, 25 * y),
                        (-5.0, 5.0, -2.0, 2.0), (-4.5, 1.5), [(0.0, 0.0)]),
    "himmelblau": (lambda x, y: (x * x + y - 11) ** 2 + (x + y * y - 7) ** 2,
                   lambda x, y: (4 * x * (x * x + y - 11) + 2 * (x + y * y - 7),
                                 2 * (x * x + y - 11) + 4 * y * (x + y * y - 7)),
                   (-5.0, 5.0, -5.0, 5.0), (-0.5, -0.5),
                   [(3.0, 2.0), (-2.805118, 3.131312), (-3.779310, -3.283186), (3.584428, -1.848126)]),
}
# Measured (2026-12-14): from each surface's start, every method stays stable (largest step < 0.25 on
# Rosenbrock) and the methods differ in the way the figure is for — on Rosenbrock after 1500 steps GD is
# still crawling the valley, momentum is close, Adam has arrived.
_DEFAULT_LR = {"rosenbrock": {"gd": 1e-3, "momentum": 4e-4, "adam": 0.02},
               "ill_conditioned": {"gd": 0.07, "momentum": 0.01, "adam": 0.2},
               "himmelblau": {"gd": 0.01, "momentum": 0.005, "adam": 0.1}}


def run_optimizer(grad, start, method="gd", lr=0.01, steps=200, beta=0.9, beta2=0.999, eps=1e-8,
                  bound=1e6):
    """Iterates of plain gradient descent, heavy-ball momentum or Adam (Kingma & Ba 2015) from
    ``start``. Stops early, and says so, when the iterate blows up."""
    np = _np()
    x = np.array(start, dtype=float)
    path = [x.copy()]
    v = np.zeros(2); m = np.zeros(2); s = np.zeros(2)
    for t in range(1, steps + 1):
        g = np.array(grad(*x), dtype=float)
        if method == "gd":
            x = x - lr * g
        elif method == "momentum":
            v = beta * v + g
            x = x - lr * v
        elif method == "adam":
            m = beta * m + (1 - beta) * g
            s = beta2 * s + (1 - beta2) * g * g
            mh, sh = m / (1 - beta ** t), s / (1 - beta2 ** t)
            x = x - lr * mh / (np.sqrt(sh) + eps)
        else:
            raise ValueError("run_optimizer: method is 'gd', 'momentum' or 'adam'")
        if not np.all(np.isfinite(x)) or np.abs(x).max() > bound:
            return np.array(path), True
        path.append(x.copy())
    return np.array(path), False


def optimizer_paths(out, surface="rosenbrock", methods=("gd", "momentum", "adam"), *, lr=None, steps=None,
                    start=None, labels=None, palette=None, dark=None, font=None, figsize=(6.4, 4.6)):
    """Optimiser trajectories RUN on a loss surface, over its log-spaced contours.

    ``surface`` = "rosenbrock" (a curved valley) | "ill_conditioned" (an elongated bowl, κ = 25) |
    "himmelblau" (four minima) | a tuple ``(f, grad, (x0, x1, y0, y1), start)`` for your own loss.
    ``lr`` = one float or a {method: lr} dict. A run that diverges is drawn up to where it left and
    marked "(diverged)" in the legend — never silently dropped."""
    np = _np()
    if isinstance(surface, str):
        if surface not in _SURFACES:
            raise ValueError("optimizer_paths: surface is one of {} or a (f, grad, box, start) tuple"
                             .format(", ".join(_SURFACES)))
        f, grad, box, st, minima = _SURFACES[surface]
        lrs = dict(_DEFAULT_LR[surface])
    else:
        f, grad, box, st = surface
        minima = []
        lrs = {"gd": 0.01, "momentum": 0.005, "adam": 0.05}
    if isinstance(lr, (int, float)):
        lrs = {m: float(lr) for m in methods}
    elif isinstance(lr, dict):
        lrs.update(lr)
    start = start or st
    steps = steps or (1500 if surface == "rosenbrock" else 150)
    plt, ink, grid, muted, pal, dark = _setup(palette, dark, font)
    names = _labels(labels, {"gd": "gradient descent", "momentum": "momentum", "adam": "Adam",
                             "diverged": "(diverged)", "minimum": "minimum", "start": "start"})
    x0, x1, y0, y1 = box
    X, Y = np.meshgrid(np.linspace(x0, x1, 400), np.linspace(y0, y1, 400))
    Z = f(X, Y)
    fig, ax = plt.subplots(figsize=figsize)
    zmin = float(Z.min())
    Zs = Z - zmin + 1e-3                            # strictly positive, so log-spaced levels exist
    ax.contour(X, Y, Zs, levels=np.geomspace(float(Zs.min()) * 1.5, float(Zs.max()), 18), colors=[muted],
               linewidths=0.6, alpha=0.7)
    for i, mth in enumerate(methods):
        path, div = run_optimizer(grad, start, mth, lrs.get(mth, 0.01), steps)
        lab = names[mth] + (" " + names["diverged"] if div else "")
        ax.plot(path[:, 0], path[:, 1], color=pal[i % len(pal)], lw=1.8, label=lab, zorder=3)
        ax.plot(path[-1, 0], path[-1, 1], "o", color=pal[i % len(pal)], ms=5, zorder=4)
    ax.plot([start[0]], [start[1]], "s", color=ink, ms=6, zorder=5, label=names["start"])
    for j, (mx, my) in enumerate(minima):
        ax.plot([mx], [my], "*", color=ink, ms=12, zorder=5, label=names["minimum"] if j == 0 else None)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
    ax.set_aspect("equal", adjustable="box")
    ax.tick_params(colors=muted, labelsize=9)
    for s in ax.spines.values():
        s.set_color(grid)
    leg = ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    for t in leg.get_texts():
        t.set_color(ink)
    return _dc._save(fig, out)


# ══ constructed: native, editable diagrams ════════════════════════════════════════════════════════
# Colours are read from deckkit AT CALL TIME (set_palette / a visual language rebinds them), labels are
# real text at or above the language's type floor, and every connector is docked on a block edge.
def _dk():
    import deckkit as dk
    return dk


def _lbl(dk, slide, x, y, w, h, s, *, size=12, color=None, bold=False, align="center", anchor="middle"):
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    al = {"center": PP_ALIGN.CENTER, "left": PP_ALIGN.LEFT, "right": PP_ALIGN.RIGHT}[align]
    an = {"middle": MSO_ANCHOR.MIDDLE, "top": MSO_ANCHOR.TOP, "bottom": MSO_ANCHOR.BOTTOM}[anchor]
    return dk.text(slide, x, y, w, h, [[(s, dk._fl(size), color if color is not None else dk.SLATE, bold, False)]],
                   align=al, anchor=an, space_after=0)


def _block(dk, slide, rect, label, *, fill, line, size=12, bold=True, repeat=False):
    """A filled block with its label inside, the ink chosen against the fill actually painted.
    ``repeat=True`` tags a label the architecture itself repeats, so DUPLICATE_TEXT stays quiet on it."""
    x, y, w, h = rect
    dk.box(slide, x, y, w, h, fill=fill, line=line, line_w=1.2, round=True)
    if label:
        tb = _lbl(dk, slide, x + 0.04, y, w - 0.08, h, label, size=size, color=dk.on(fill), bold=bold)
        if repeat:
            tb.name = dk.REPEAT_TAG


def _fit_w(dk, label, size=12, bold=True):
    """The narrowest block width (inches, padding included) that sets ``label`` on ONE line."""
    lo, hi = 0.2, 6.0
    if dk.measure_lines([(label, bold)], dk._fl(size), hi - 0.18) > 1:
        return hi
    for _ in range(18):
        mid = (lo + hi) / 2
        if dk.measure_lines([(label, bold)], dk._fl(size), mid - 0.18) > 1:
            lo = mid
        else:
            hi = mid
    return hi


def _need(cond, msg):
    if not cond:
        raise ValueError(msg)


def encoder_decoder(slide, x, y, w, h, channels=(64, 128, 256, 512, 1024), *, skips=True, labels=None,
                    accent=None):
    """A U-Net-style encoder–decoder (Ronneberger et al. 2015) as native shapes.

    ``channels`` = feature channels per level, finest first; the LAST entry is the bottleneck, so
    (64, 128, 256, 512, 1024) is the original U-Net's four levels + bottleneck. Encoder blocks descend
    on the left, decoder blocks rise on the right, each decoder level mirrors its encoder level's
    channels. Geometry ENCODES the architecture: deeper level = lower row AND shorter block (lower
    spatial resolution — each level halves it), wider block = more channels (log scale), and the skip
    connection joins the two blocks of the SAME resolution. ``skips=False`` draws a plain
    encoder–decoder (an autoencoder). Returns {"encoder": [rect…], "bottleneck": rect,
    "decoder": [rect…]} with decoder[i] at the same level as encoder[i]."""
    dk = _dk()
    ch = [int(c) for c in channels]
    _need(len(ch) >= 2 and all(c > 0 for c in ch), "encoder_decoder: channels needs >= 2 positive entries")
    L = len(ch) - 1
    _need(L <= 6, "encoder_decoder: more than 6 levels cannot be read on a slide")
    T = _labels(labels, {"input": "input", "output": "output", "skip": "skip connection (copy & concat)",
                         "down": "downsample ×½", "up": "upsample ×2"})
    acc = accent if accent is not None else dk.BLUE
    acc2 = dk.TEAL
    keys = [k_ for k_ in (("skip",) if skips else ()) + ("down", "up")]
    item_w = [0.52 + _fit_w(dk, T[k_], bold=False) for k_ in keys]
    one_row = sum(item_w) + 0.4 * (len(keys) - 1) <= w
    legend_h = 0.42 if one_row else 0.1 + 0.32 * len(keys)
    cols = 2 * L + 1
    side = 0.75                                          # room for the input / output labels
    cw = (w - 2 * side) / cols
    _need(cw >= 0.35, "encoder_decoder: the region is too narrow for {} levels".format(L))
    rows = L + 1
    top_pad = 0.3                                        # room for the top level's channel count
    rh = (h - legend_h - top_pad) / rows
    lmin, lmax = math.log2(min(ch)), math.log2(max(ch))
    def bw(c):                                           # width: log channels, 35%..80% of a column
        t = 0.5 if lmax == lmin else (math.log2(c) - lmin) / (lmax - lmin)
        return cw * (0.35 + 0.45 * t)
    def bh(level):                                       # height: halves the excess each level down
        return rh * (0.30 + 0.62 * 0.5 ** level)
    def rect(col, level, c):
        cx = x + side + (col + 0.5) * cw
        cy = y + top_pad + (level + 0.5) * rh
        bwi, bhi = bw(c), bh(level)
        return (cx - bwi / 2, cy - bhi / 2, bwi, bhi)
    enc = [rect(i, i, ch[i]) for i in range(L)]
    bott = rect(L, L, ch[L])
    dec = [rect(2 * L - i, i, ch[i]) for i in range(L)]
    line_c = dk.MUTE
    # connectors first (z-order), then blocks, then labels
    chain = enc + [bott]
    for i in range(L):                                   # encoder: down the left of the U
        a, b = chain[i], chain[i + 1]
        dk.elbow_connector(slide, [(a[0] + a[2] / 2, a[1] + a[3]), (a[0] + a[2] / 2, b[1] + b[3] / 2),
                                   (b[0], b[1] + b[3] / 2)], color=line_c, width=1.4)
    up = [bott] + dec[::-1]
    for i in range(L):                                   # decoder: up the right of the U
        a, b = up[i], up[i + 1]
        dk.elbow_connector(slide, [(a[0] + a[2], a[1] + a[3] / 2), (b[0] + b[2] / 2, a[1] + a[3] / 2),
                                   (b[0] + b[2] / 2, b[1] + b[3])], color=line_c, width=1.4)
    if skips:
        for i in range(L):
            e, d = enc[i], dec[i]
            dk.connector(slide, (e[0] + e[2] + 0.04, e[1] + e[3] / 2), (d[0] - 0.04, d[1] + d[3] / 2),
                         style="dashed", color=acc, width=1.4)
    e0, d0 = enc[0], dec[0]
    dk.connector(slide, (x + side - 0.1, e0[1] + e0[3] / 2), (e0[0] - 0.02, e0[1] + e0[3] / 2), color=line_c, width=1.4)
    dk.connector(slide, (d0[0] + d0[2] + 0.02, d0[1] + d0[3] / 2), (x + w - side + 0.1, d0[1] + d0[3] / 2),
                 color=line_c, width=1.4)
    for i in range(L):
        _block(dk, slide, enc[i], "", fill=dk.tint(acc, 0.22), line=acc)
        _block(dk, slide, dec[i], "", fill=dk.tint(acc2, 0.22), line=acc2)
    _block(dk, slide, bott, "", fill=acc, line=acc)
    for r, c in [(enc[i], ch[i]) for i in range(L)] + [(bott, ch[L])] + [(dec[i], ch[i]) for i in range(L)]:
        _lbl(dk, slide, r[0] + r[2] / 2 - cw / 2, r[1] - 0.27, cw, 0.26, str(c), size=12, color=dk.MUTE,
             anchor="bottom")                            # above: the one side no connector uses
    _lbl(dk, slide, x, e0[1], side - 0.12, e0[3], T["input"], align="right")
    _lbl(dk, slide, x + w - side + 0.14, d0[1], side - 0.14, d0[3], T["output"], align="left")
    # legend: one sample per stroke kind, in a row under the U (stacked when the row would not fit)
    ly, lx = y + h - legend_h + 0.08, x
    for key, iw_ in zip(keys, item_w):
        style, col = ("dashed", acc) if key == "skip" else ("solid", line_c)
        dk.connector(slide, (lx, ly + 0.15), (lx + 0.45, ly + 0.15), style=style, color=col, width=1.4)
        _lbl(dk, slide, lx + 0.52, ly, iw_ - 0.52 + 0.05, 0.3, T[key], size=12, color=dk.MUTE, align="left")
        if one_row:
            lx += iw_ + 0.4
        else:
            ly += 0.32
    return {"encoder": enc, "bottleneck": bott, "decoder": dec}


def cnn_pipeline(slide, x, y, w, h, stages, *, head=None, labels=None, accent=None):
    """A convolutional feature-extraction chain, left to right, as native shapes.

    ``stages`` = [(name, spatial, channels), …] in order, e.g. [("input", 224, 3), ("conv1", 112, 64),
    …]. Block HEIGHT is proportional to the spatial size (largest = full height; a floor of 15% keeps a
    7×7 map visible — the printed size, not the pixel height, is the exact value), block WIDTH grows
    with log channels, and each block is captioned "name / S² × C" from the numbers given. ``head`` =
    an optional final block (e.g. "classifier") reached after the last stage. Returns the rects."""
    dk = _dk()
    _need(len(stages) >= 2, "cnn_pipeline: give at least two stages")
    for st in stages:
        _need(len(st) == 3 and st[1] > 0 and st[2] > 0, "cnn_pipeline: each stage is (name, spatial>0, channels>0)")
    T = _labels(labels, {"size": "{s}² × {c}"})
    acc = accent if accent is not None else dk.BLUE
    n = len(stages) + (1 if head else 0)
    cap_h = 0.62
    gap = 0.32
    cw = (w - gap * (n - 1)) / n
    _need(cw >= 0.5, "cnn_pipeline: too many stages for the width")
    smax = max(s for _, s, _ in stages)
    lc = [math.log2(c) for _, _, c in stages]
    lo, hi = min(lc), max(lc)
    body = h - cap_h
    rects = []
    for i, (name, s, c) in enumerate(stages):
        t = 0.5 if hi == lo else (math.log2(c) - lo) / (hi - lo)
        bwi = cw * (0.3 + 0.7 * t)
        bhi = body * max(0.15, s / smax)
        cx = x + i * (cw + gap) + cw / 2
        rects.append((cx - bwi / 2, y + (body - bhi) / 2, bwi, bhi))
    if head:
        hx = x + len(stages) * (cw + gap)
        hh = max(dk.measure_node(head, "", cw), body * 0.3)
        rects.append((hx, y + (body - hh) / 2, cw, hh))
    for a, b in zip(rects, rects[1:]):
        dk.connector(slide, (a[0] + a[2] + 0.03, y + body / 2), (b[0] - 0.03, y + body / 2), color=dk.MUTE, width=1.4)
    for i, (name, s, c) in enumerate(stages):
        r = rects[i]
        _block(dk, slide, r, "", fill=dk.tint(acc, 0.18 + 0.5 * i / max(1, len(stages) - 1)), line=acc)
        cx = x + i * (cw + gap)
        _lbl(dk, slide, cx - gap / 2 + 0.02, y + body + 0.02, cw + gap - 0.04, 0.3, name, size=12, bold=True)
        _lbl(dk, slide, cx - gap / 2 + 0.02, y + body + 0.30, cw + gap - 0.04, 0.3, T["size"].format(s=s, c=c),
             size=12, color=dk.MUTE)
    if head:
        _block(dk, slide, rects[-1], head, fill=acc, line=acc)
    return rects


_TF_DEFAULT = {"mha": "Multi-Head Attention", "masked": "Masked Multi-Head Attention",
               "cross": "Multi-Head Attention", "ffn": "Feed Forward", "addnorm": "Add & Norm",
               "norm": "Layer Norm", "add": "Add", "input": "embedding + positional encoding",
               "output": "to next layer", "enc_kv": "encoder output (K, V)", "repeat": "{n}×"}


def transformer_block(slide, x, y, w, h, kind="encoder", *, norm="post", n="N", labels=None, accent=None):
    """The encoder or decoder layer of the Transformer (Vaswani et al. 2017), bottom-to-top as in the
    paper, as native shapes.

    encoder: self-attention → Add & Norm → feed-forward → Add & Norm.
    decoder: MASKED self-attention → Add & Norm → cross-attention over the encoder output (K, V from
    the encoder, Q from below) → Add & Norm → feed-forward → Add & Norm.
    ``norm="post"`` is the paper's arrangement (LayerNorm after each residual add); ``norm="pre"`` the
    pre-LN variant most current models train with (LayerNorm on the branch, before the sublayer, and a
    plain Add after). Each residual connection bypasses exactly its own sublayer, drawn as an elbow on
    the left. The repeated layer is framed and marked ``n``× (pass an int or "N"). Returns the rects of
    the drawn blocks, bottom to top, as (role, rect) pairs."""
    dk = _dk()
    _need(kind in ("encoder", "decoder"), "transformer_block: kind is 'encoder' or 'decoder'")
    _need(norm in ("post", "pre"), "transformer_block: norm is 'post' or 'pre'")
    T = _labels(labels, _TF_DEFAULT)
    acc = accent if accent is not None else dk.BLUE
    subl = (["masked", "cross", "ffn"] if kind == "decoder" else ["mha", "ffn"])
    # the stack, bottom to top: each sublayer becomes (sub, addnorm) post-LN or (norm, sub, add) pre-LN
    seq = []
    for sname in subl:
        seq += ([(sname, True), ("addnorm", False)] if norm == "post"
                else [("norm", False), (sname, True), ("add", False)])
    ends = 2                                              # input row below, output row above
    k = len(seq) + ends
    gap_ratio = 0.55
    bh = h / (k + (k - 1) * gap_ratio)
    gap = bh * gap_ratio
    _need(bh >= 0.26, "transformer_block: the region is too short for an {} block — give it more height".format(kind))
    side_l, side_r = 0.95, (1.5 if kind == "decoder" else 0.4)
    bw = w - side_l - side_r
    _need(bw >= 1.6, "transformer_block: the region is too narrow")
    bx = x + side_l
    def row_y(i):                                         # row 0 at the bottom
        return y + h - (i + 1) * bh - i * gap
    rects = []
    inp = (bx + bw * 0.1, row_y(0), bw * 0.8, bh)
    rects.append(("input", inp))
    for i, (role, _) in enumerate(seq):
        rects.append((role, (bx, row_y(i + 1), bw, bh)))
    out = (bx + bw * 0.1, row_y(len(seq) + 1), bw * 0.8, bh)
    rects.append(("output", out))
    mid = bx + bw / 2
    line_c = dk.MUTE
    # main path
    for (_, a), (_, b) in zip(rects, rects[1:]):
        dk.connector(slide, (mid, a[1] - 0.02), (mid, b[1] + b[3] + 0.02), color=line_c, width=1.4)
    # residuals: from the junction just below a sublayer's branch to the add that closes it
    x_res = bx - 0.32
    blocks = rects[1:-1]
    sub_idx = [i for i, (role, _) in enumerate(blocks) if role in ("mha", "masked", "cross", "ffn")]
    for si in sub_idx:
        start_i = si if norm == "post" else si - 1        # pre-LN: the branch begins below its LayerNorm
        add_r = blocks[si + 1][1]
        sb = blocks[start_i][1]
        jy = sb[1] + sb[3] + gap * 0.4                      # in the gap just below the branch, inside the frame
        dk.elbow_connector(slide, [(mid, jy), (x_res, jy), (x_res, add_r[1] + add_r[3] / 2),
                                   (bx - 0.02, add_r[1] + add_r[3] / 2)], color=acc, width=1.4)
    # the repeated layer: a frame around the stack between input and output
    top_r, bot_r = blocks[-1][1], blocks[0][1]
    fy0 = top_r[1] - gap * 0.45
    fy1 = bot_r[1] + bot_r[3] + gap * 0.7
    fx0 = x_res - 0.14
    fx1 = bx + bw + 0.14
    dk.box(slide, fx0, fy0, fx1 - fx0, fy1 - fy0, fill=None, line=dk.tint(acc, 0.55), line_w=1.0, round=True)
    _lbl(dk, slide, x, (fy0 + fy1) / 2 - 0.2, fx0 - x - 0.08, 0.4, T["repeat"].format(n=n), size=16, bold=True,
         color=acc, align="right")
    # blocks over the lines
    # one soft colour per kind of part, as in the paper's figure: every attention alike, the feed-forward, and the
    # norms neutral because they are the routine part
    att, norm_c = dk.tint(acc, 0.5), dk.tint(dk.MUTE, 0.14)
    fills = {"mha": att, "masked": att, "cross": att, "ffn": dk.tint(dk.TEAL, 0.28),
             "addnorm": norm_c, "norm": norm_c, "add": norm_c}
    edge = {"ffn": dk.TEAL, "addnorm": dk.MUTE, "norm": dk.MUTE, "add": dk.MUTE}
    for role, r in blocks:
        _block(dk, slide, r, T[role], fill=fills[role], line=edge.get(role, acc),
               repeat=sum(1 for q, _ in blocks if T[q] == T[role]) > 1)
    for role, r in (rects[0], rects[-1]):
        _lbl(dk, slide, r[0], r[1], r[2], r[3], T[role], size=12, color=dk.MUTE)
    if kind == "decoder":                                 # K, V arrive from the encoder at the cross block
        cr = next(r for role, r in blocks if role == "cross")
        _lbl(dk, slide, fx1 + 0.3, cr[1] - 0.42, side_r - 0.3, 0.4, T["enc_kv"], size=12, color=dk.MUTE, align="left")
        dk.connector(slide, (fx1 + 0.75, cr[1] + cr[3] / 2), (cr[0] + cr[2] + 0.02, cr[1] + cr[3] / 2),
                     color=acc, width=1.4)
    return rects


def unrolled_network(slide, x, y, w, h, iterations=4, *, shared=True, labels=None, accent=None):
    """A model-based unrolled reconstruction network (e.g. MoDL, the variational network) as native
    shapes: x⁰ = A*y (the adjoint of the measured data) → K × [regulariser R → data consistency DC] → x^K, with the measured data y fed into
    EVERY data-consistency block — the point of the architecture, and what a plain CNN diagram lacks.

    More than three iterations draw the first two, an ellipsis and the last, numbered with the real
    indices. ``shared=True`` labels every regulariser with one parameter set θ (weights tied across
    iterations); ``shared=False`` numbers them θ₁…θ_K. Returns {"iterations": [(r_rect, dc_rect)…],
    "input": rect, "output": rect}."""
    dk = _dk()
    K = int(iterations)
    _need(K >= 1, "unrolled_network: iterations must be >= 1")
    T = _labels(labels, {"x0": "x⁰ = A*y", "xk": "x{K}", "reg": "R({theta})", "dc": "DC", "y": "measured data y",
                         "iter": "iteration {k}", "theta": "θ", "theta_k": "θ{sub}", "more": "…"})
    sub = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
    acc = accent if accent is not None else dk.BLUE
    sup = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
    reg_lbl = lambda s_: T["reg"].replace("{theta}", T["theta"] if shared else T["theta_k"].format(
        sub=str(s_).translate(sub)))
    x0_lbl, xk_lbl = T["x0"], T["xk"].replace("{K}", str(K).translate(sup))
    io_one = max(_fit_w(dk, x0_lbl, bold=False), _fit_w(dk, xk_lbl, bold=False)) + 0.16
    io_wrap = max(_fit_w(dk, t_, bold=False) for t_ in (x0_lbl + " " + xk_lbl).split()) + 0.16
    # the most iterations that fit with every block label on one line: all of them (K <= 3), else
    # 1, 2 … K, else 1 … K; at the comfortable spacing first, then a compact one for a portrait page
    # (tighter gaps, and x⁰ / x^K allowed to wrap at a space — their boxes are tall)
    options = ([list(range(1, K + 1))] if K <= 3 else []) + ([[1, 2, None, K]] if K > 3 else []) + \
              ([[1, None, K]] if K > 2 else [])
    fit = None
    for gap, inner, io_w, ell0 in ((0.3, 0.18, io_one, 0.45), (0.16, 0.1, io_wrap, 0.32)):
        for shown in options:
            n_it = sum(1 for s_ in shown if s_ is not None)
            ell_w = ell0 if None in shown else 0.0
            iw = (w - 2 * io_w - gap * (len(shown) + 1) - ell_w) / n_it
            need = max([_fit_w(dk, reg_lbl(s_)) for s_ in shown if s_ is not None] + [_fit_w(dk, T["dc"]), 0.55])
            if (iw - 3 * inner) / 2 >= need:
                fit = (gap, inner, io_w, shown, n_it, ell_w, iw)
                break
        if fit:
            break
    _need(fit is not None, "unrolled_network: the region ({:.1f} in wide) is too narrow to draw even iterations "
                           "1 … {} with readable labels".format(w, K))
    gap, inner, io_w, shown, n_it, ell_w, iw = fit
    # blocks no taller than 1.5 in (a portrait page would stretch them into posts), the whole drawing
    # centred in the region: 0.35 iteration label · frame (blocks + 0.75) · 0.15 · bus + its label
    bh = min(max(dk.measure_node("DC", "", 0.6), (h - 1.67) * 0.6), 1.5)
    y0 = y + max(0.0, (h - (0.35 + bh + 0.75 + 0.15 + 0.42)) / 2)
    top = y0 + 0.35
    bus_y = top + bh + 0.75 + 0.15                         # the data bus, its label set under it
    cy = top + (bh + 0.75) / 2
    bwid = (iw - 3 * inner) / 2
    x_in = (x, cy - bh / 2, io_w, bh)
    cur = x + io_w + gap
    its, frames, ell = [], [], None
    for s in shown:
        if s is None:
            ell = (cur, cy - 0.2, ell_w, 0.4)
            cur += ell_w + gap
            continue
        fr = (cur, top, iw, bus_y - 0.15 - top)
        r = (cur + inner, cy - bh / 2, bwid, bh)
        d = (cur + 2 * inner + bwid, cy - bh / 2, bwid, bh)
        frames.append((s, fr)); its.append((r, d))
        cur += iw + gap
    x_out = (cur, cy - bh / 2, io_w, bh)
    line_c = dk.MUTE
    # frames (bottom layer), then connectors, then blocks
    for s, fr in frames:
        dk.box(slide, *fr, fill=None, line=dk.tint(acc, 0.4), line_w=0.8, round=True)   # a frame, not a card
        _lbl(dk, slide, fr[0], fr[1] + 0.02, fr[2], 0.3, T["iter"].format(k=s), size=12, color=dk.MUTE)
    chain = [x_in]
    for j, (r, d) in enumerate(its):
        if ell is not None and j == 2:
            chain.append(ell)
        chain += [r, d]
    chain.append(x_out)
    for a, b in zip(chain, chain[1:]):
        dk.connector(slide, (a[0] + a[2] + 0.03, cy), (b[0] - 0.03, cy), color=line_c, width=1.4)
    # the data bus: y runs under every iteration and rises into each DC block
    bus_x0 = its[0][1][0] - 0.3
    bus_x1 = its[-1][1][0] + its[-1][1][2] / 2
    dk.connector(slide, (bus_x0, bus_y), (bus_x1, bus_y), color=acc, width=1.6, arrow=False)
    for r, d in its:
        dk.connector(slide, (d[0] + d[2] / 2, bus_y), (d[0] + d[2] / 2, d[1] + d[3] + 0.03), color=acc, width=1.4)
    _lbl(dk, slide, bus_x0, bus_y + 0.04, w - (bus_x0 - x), 0.3, T["y"], size=12, color=acc, align="left",
         anchor="top")
    for s, (r, d) in zip([s for s in shown if s is not None], its):
        _block(dk, slide, r, reg_lbl(s), fill=dk.tint(acc, 0.85), line=acc, repeat=shared)
        _block(dk, slide, d, T["dc"], fill=dk.tint(dk.TEAL, 0.3), line=dk.TEAL)
    _block(dk, slide, x_in, x0_lbl, fill=dk.tint(acc, 0.12), line=dk.MUTE, bold=False)
    _block(dk, slide, x_out, xk_lbl, fill=dk.tint(acc, 0.12), line=dk.MUTE, bold=False)
    if ell is not None:
        _lbl(dk, slide, *ell, T["more"], size=18, color=dk.MUTE, bold=True)
    return {"iterations": its, "input": x_in, "output": x_out}


# ── graphs ────────────────────────────────────────────────────────────────────────────────────────
def _norm_graph(nodes, edges):
    ids, label = [], {}
    for n in nodes:
        i, l = (n, str(n)) if not isinstance(n, (tuple, list)) else (n[0], str(n[1]))
        _need(i not in label, "graph: duplicate node id {!r}".format(i))
        ids.append(i); label[i] = l
    E = []
    for e in edges:
        _need(len(e) in (2, 3), "graph: an edge is (a, b) or (a, b, label)")
        a, b = e[0], e[1]
        _need(a in label and b in label, "graph: edge {!r} names an unknown node".format(e))
        _need(a != b, "graph: self-loop on {!r} is not drawn — say it in the caption".format(a))
        E.append((a, b, e[2] if len(e) == 3 else ""))
    return ids, label, E


def _layers(ids, E):
    """Longest-path layering of a directed graph; back edges of a DFS are reversed first, so a cycle
    still lays out (its back edge is drawn against the flow). Returns {id: layer}, reversed-edge set."""
    adj = {i: [] for i in ids}
    for a, b, _ in E:
        adj[a].append(b)
    state, rev = {}, set()
    def dfs(u):
        state[u] = 1
        for v in adj[u]:
            if state.get(v) == 1:
                rev.add((u, v))
            elif v not in state:
                dfs(v)
        state[u] = 2
    for i in ids:
        if i not in state:
            dfs(i)
    dag = [(b, a) if (a, b) in rev else (a, b) for a, b, _ in E]
    layer = {i: 0 for i in ids}
    for _ in range(len(ids)):
        changed = False
        for a, b in dag:
            if layer[b] < layer[a] + 1:
                layer[b] = layer[a] + 1; changed = True
        if not changed:
            break
    # a source feeding only a late node (an optimizer into a trainer) sits just before it, not at the
    # far start with an edge spanning the whole drawing
    has_in = {b for _, b in dag}
    for v in ids:
        succ = [layer[b] for a, b in dag if a == v]
        if v not in has_in and succ:
            layer[v] = min(succ) - 1
    return layer, dag, rev


def _order_layers(ids, layer, dag, sweeps=8):
    """Barycentre crossing reduction with a dummy node on every layer a long edge passes through.
    Returns (rows: list of lists of ids incl. dummies, paths: {(a, b): [ids along the edge]})."""
    nl = max(layer.values()) + 1
    rows = [[i for i in ids if layer[i] == k] for k in range(nl)]
    paths, up, down = {}, {}, {}
    for a, b in dag:
        chainv = [a]
        for k in range(layer[a] + 1, layer[b]):
            d = ("__dummy", a, b, k)
            rows[k].append(d); chainv.append(d)
        chainv.append(b)
        paths[(a, b)] = chainv
        for u, v in zip(chainv, chainv[1:]):
            down.setdefault(u, []).append(v); up.setdefault(v, []).append(u)
    for it in range(sweeps):
        rng = range(1, nl) if it % 2 == 0 else range(nl - 2, -1, -1)
        for k in rng:
            ref = rows[k - 1] if it % 2 == 0 else rows[k + 1]
            pos = {v: j for j, v in enumerate(ref)}
            nb = up if it % 2 == 0 else down
            def bary(v, k=k):
                ps = [pos[u] for u in nb.get(v, []) if u in pos]
                return sum(ps) / len(ps) if ps else rows[k].index(v)
            rows[k] = sorted(rows[k], key=bary)
    return rows, paths


def _is_dummy(v):
    return isinstance(v, tuple) and len(v) == 4 and v[0] == "__dummy"


def _assign_across(rows, paths, rounds=40):
    """Across-the-flow coordinates (in units) that keep each layer's order.

    Real nodes first: each is pulled to the mean of its REAL neighbours over one-layer edges, real
    nodes in a layer kept >= 1 unit apart (plus room for any long-edge waypoints between them) — so a
    chain comes out straight. Then each long edge's waypoints are placed on the straight line between
    its ends and pushed only outward, >= 0.75 from a real node and 0.5 from another waypoint, so the
    long edge bends around the chain instead of bending the chain."""
    real_nbr = {}
    for chain in paths.values():
        if len(chain) == 2:
            u, v = chain
            real_nbr.setdefault(u, []).append(v); real_nbr.setdefault(v, []).append(u)
    pos = {v: float(j - (len(r) - 1) / 2) for r in rows for j, v in enumerate(r)}
    reals = [[v for v in r if not _is_dummy(v)] for r in rows]
    gaps = []                                          # required distance between consecutive real nodes
    for r, rr in zip(rows, reals):
        g = []
        for a, b in zip(rr, rr[1:]):
            between = r.index(b) - r.index(a) - 1
            g.append(1.0 + 0.75 * between)
        gaps.append(g)
    for _ in range(rounds):
        for rr, g in zip(reals, gaps):
            if not rr:
                continue
            want = [sum(pos[u] for u in real_nbr[v]) / len(real_nbr[v]) if real_nbr.get(v) else pos[v] for v in rr]
            got = list(want)
            for j in range(1, len(rr)):
                got[j] = max(got[j], got[j - 1] + g[j - 1])
            shift = (sum(want) - sum(got)) / len(rr)
            got = [x_ + shift for x_ in got]
            for j in range(len(rr) - 2, -1, -1):
                got[j] = min(got[j], got[j + 1] - g[j])
            for v, x_ in zip(rr, got):
                pos[v] = x_
    layer_of = {v: k for k, r in enumerate(rows) for v in r}
    for chain in paths.values():
        if len(chain) > 2:
            a, b = chain[0], chain[-1]
            la, lb = layer_of[a], layer_of[b]
            for d in chain[1:-1]:
                t = (layer_of[d] - la) / (lb - la)
                pos[d] = pos[a] + t * (pos[b] - pos[a])
    def sep(u, v):
        return 0.5 if (_is_dummy(u) and _is_dummy(v)) else 0.75
    def push():
        for r in rows:
            for j in range(1, len(r)):                 # waypoints after a node move down/right only
                if _is_dummy(r[j]):
                    pos[r[j]] = max(pos[r[j]], pos[r[j - 1]] + sep(r[j - 1], r[j]))
            for j in range(len(r) - 2, -1, -1):        # waypoints before a node move up/left only
                if _is_dummy(r[j]):
                    pos[r[j]] = min(pos[r[j]], pos[r[j + 1]] - sep(r[j], r[j + 1]))
    straight = {d: pos[d] for chain in paths.values() for d in chain[1:-1]}
    push()
    for chain in paths.values():                       # one lane per long edge: no per-layer wiggle
        ds = chain[1:-1]
        if len(ds) > 1:
            moved = [pos[d] - straight[d] for d in ds]
            out = max(moved, key=abs)
            if abs(out) > 1e-9:
                lane = max(pos[d] for d in ds) if out > 0 else min(pos[d] for d in ds)
                for d in ds:
                    pos[d] = lane
    push()
    return pos


def _force(ids, E, seed=0, iters=300):
    """Fruchterman–Reingold layout in the unit square, seeded so the figure is reproducible."""
    np = _np()
    n = len(ids)
    rng = np.random.default_rng(seed)
    P = rng.uniform(0, 1, (n, 2))
    idx = {v: i for i, v in enumerate(ids)}
    A = np.zeros((n, n))
    for a, b, _ in E:
        A[idx[a], idx[b]] = A[idx[b], idx[a]] = 1
    k = math.sqrt(1.0 / n)
    t = 0.1
    for _ in range(iters):
        D = P[:, None, :] - P[None, :, :]
        dist = np.maximum(np.linalg.norm(D, axis=2), 1e-3)
        F = (k * k / dist ** 2)[..., None] * D - (A * dist / k)[..., None] * D
        disp = F.sum(axis=1)
        ln = np.maximum(np.linalg.norm(disp, axis=1), 1e-9)
        P += disp / ln[:, None] * np.minimum(ln, t)[:, None]
        t *= 0.985
    P -= P.min(axis=0)
    P /= np.maximum(P.max(axis=0), 1e-9)
    return {v: tuple(P[idx[v]]) for v in ids}


def _separate(C, ids, nw, nh, bounds, pad=0.4, iters=400):
    """Move box centres apart until no two boxes come within ``pad`` of each other, staying inside
    ``bounds`` = (x0, x1, y0, y1) for the centres. Pushes along the axis of least overlap."""
    from itertools import combinations
    x0, x1, y0, y1 = bounds
    P = {v: list(C[v]) for v in ids}
    for _ in range(iters):
        moved = False
        for a, b in combinations(ids, 2):
            dx, dy = P[b][0] - P[a][0], P[b][1] - P[a][1]
            ox, oy = nw + pad - abs(dx), nh + pad - abs(dy)
            if ox > 0 and oy > 0:
                moved = True
                if ox / nw < oy / nh:
                    sgn = 1 if dx >= 0 else -1
                    P[a][0] -= sgn * ox / 2; P[b][0] += sgn * ox / 2
                else:
                    sgn = 1 if dy >= 0 else -1
                    P[a][1] -= sgn * oy / 2; P[b][1] += sgn * oy / 2
        for v in ids:
            P[v][0] = min(max(P[v][0], x0), x1); P[v][1] = min(max(P[v][1], y0), y1)
        if not moved:
            break
    return {v: tuple(P[v]) for v in ids}


def graph(slide, x, y, w, h, nodes, edges, *, layout="layered", direction="LR", directed=True,
          highlight=(), node_w=None, seed=0, accent=None):
    """A graph / network as native shapes: nodes are real, editable node() boxes; every edge is docked
    on the box edges it joins.

    ``nodes`` = ids, or (id, label) pairs. ``edges`` = (a, b) or (a, b, label).
    ``layout`` = "layered" (a DAG/pipeline/dependency graph: longest-path layers, barycentre crossing
    reduction, and edges that skip a layer routed through it instead of across the boxes in between;
    a cycle is laid out by reversing one edge, which still points its true way) | "force" (seeded
    Fruchterman–Reingold, for a network with no flow) | "circular" (nodes on an ellipse).
    ``direction`` = "LR" | "TB" for layered. ``highlight`` = node ids and/or (a, b) edges to accent —
    one path or one hub, not half the graph. Returns {id: (x, y, w, h)}."""
    dk = _dk()
    _need(layout in ("layered", "force", "circular"), "graph: layout is 'layered', 'force' or 'circular'")
    _need(direction in ("LR", "TB"), "graph: direction is 'LR' or 'TB'")
    ids, label, E = _norm_graph(nodes, edges)
    _need(len(ids) >= 2, "graph: give at least two nodes")
    _need(len(ids) <= 30, "graph: more than 30 nodes cannot be read on a slide — cluster or cut")
    acc = accent if accent is not None else dk.BLUE
    hl_nodes = {v for v in highlight if not isinstance(v, (tuple, list))}
    hl_edges = {tuple(v) for v in highlight if isinstance(v, (tuple, list))}
    if not directed:
        hl_edges |= {(b, a) for a, b in hl_edges}
    pts, paths = {}, {}
    if layout == "layered":
        layer, dag, rev = _layers(ids, E)
        rows, paths = _order_layers(ids, layer, dag)
        nl = len(rows)
        cross = _assign_across(rows, paths)
        span = max(sum(1 for v in r if not _is_dummy(v)) for r in rows)
        nw = node_w or min(1.9, (w / (nl if direction == "LR" else span)) * 0.62)
        nh0 = max(dk.measure_node(label[v], "", nw) for v in ids)
        # across the flow, one unit is a fixed pitch (capped), not "whatever fills the region": a
        # near-straight chain must look straight, not be stretched into a zig-zag across the page
        lo, hi = min(cross.values()), max(cross.values())
        room = (h - nh0) if direction == "LR" else (w - nw)
        cap = (2.2 * nh0 + 0.25) if direction == "LR" else (1.25 * nw + 0.2)
        unit = min(cap, room / (hi - lo)) if hi > lo else 0.0
        mid = (lo + hi) / 2
        for k, row in enumerate(rows):
            for v in row:
                a = (k + 0.5) / nl
                c = 0.5 + (cross[v] - mid) * unit / room if room > 0 else 0.5
                pts[v] = (a, c) if direction == "LR" else (c, a)
    elif layout == "force":
        pts = _force(ids, E, seed=seed)
        nw = node_w or min(1.7, w / max(3.0, math.sqrt(len(ids)) * 1.6))
        pts = {v: (0.08 + 0.84 * p[0], 0.08 + 0.84 * p[1]) for v, p in pts.items()}
    else:
        n = len(ids)
        pts = {v: (0.5 + 0.42 * math.cos(2 * math.pi * i / n - math.pi / 2),
                   0.5 + 0.42 * math.sin(2 * math.pi * i / n - math.pi / 2)) for i, v in enumerate(ids)}
        nw = node_w or min(1.7, w * 0.8 / max(3, n) * 1.6)
    nh = max(dk.measure_node(label[v], "", nw) for v in ids)
    # map unit positions into the region so every box stays inside it
    def place(p):
        return (x + nw / 2 + p[0] * (w - nw), y + nh / 2 + p[1] * (h - nh))
    C = {v: place(p) for v, p in pts.items()}
    if layout == "force":                                 # FR sees points, not boxes: push boxes apart
        C = _separate(C, ids, nw, nh, (x + nw / 2, x + w - nw / 2, y + nh / 2, y + h - nh / 2))
    R = {v: (C[v][0] - nw / 2, C[v][1] - nh / 2, nw, nh) for v in ids}
    from itertools import combinations
    for a, b in combinations(ids, 2):
        ra, rb = R[a], R[b]
        ox = min(ra[0] + nw, rb[0] + nw) - max(ra[0], rb[0])
        oy = min(ra[1] + nh, rb[1] + nh) - max(ra[1], rb[1])
        _need(not (ox > -0.08 and oy > -0.08), "graph: nodes {!r} and {!r} touch or overlap — give the graph more "
              "room, a smaller node_w, or another layout".format(a, b))
    line_c = dk.MUTE
    edge_labels = []
    for a, b, lab in E:
        hot = (a, b) in hl_edges
        col, wd = (acc, 2.2) if hot else (line_c, 1.3)
        key = (a, b) if (a, b) in paths else ((b, a) if (b, a) in paths else None)
        via = [C[d] for d in paths[key][1:-1]] if key else []
        if key == (b, a):
            via = via[::-1]
        if via:
            p0 = dk.edge_point(R[a], via[0], inset=-0.03)
            p1 = dk.edge_point(R[b], via[-1], inset=-0.05)
            line = [p0] + via + [p1]
            dk.elbow_connector(slide, line, color=col, width=wd, arrow=directed)
        else:
            line = [dk.edge_point(R[a], C[b], inset=-0.04), dk.edge_point(R[b], C[a], inset=-0.04)]
            dk.connect_boxes(slide, R[a], R[b], color=col, width=wd, arrow=directed, gap=0.04)
        if lab:
            edge_labels.append((lab, line, col))
    for v in ids:
        rx, ry, rw, rh = R[v]
        dk.node(slide, rx, ry, rw, rh, label[v], hub=(v in hl_nodes), accent=acc,
                fill=None if v in hl_nodes else dk._th("card", dk.WHITE))   # the language's card, not white
    for lab, line, col in edge_labels:                    # beside the longest segment, never on the stroke
        # an axis-aligned segment takes a label cleanly beside it; a sloped one only if there is no other
        segs = range(len(line) - 1)
        def straight(j):
            (ax_, ay_), (bx_, by_) = line[j], line[j + 1]
            return abs(ax_ - bx_) < 1e-3 or abs(ay_ - by_) < 1e-3
        i = max(segs, key=lambda j: (straight(j), math.dist(line[j], line[j + 1])))
        (ax_, ay_), (bx_, by_) = line[i], line[i + 1]
        mx, my = (ax_ + bx_) / 2, (ay_ + by_) / 2
        horiz = abs(bx_ - ax_) >= abs(by_ - ay_)
        gx = sum(c[0] for c in C.values() if c) / len(C)   # the label goes on the side AWAY from the nodes
        gy = sum(c[1] for c in C.values() if c) / len(C)
        if horiz:
            if my <= gy:
                _lbl(dk, slide, mx - 0.9, my - 0.36, 1.8, 0.3, lab, size=12, color=dk.MUTE, anchor="bottom")
            else:
                _lbl(dk, slide, mx - 0.9, my + 0.06, 1.8, 0.3, lab, size=12, color=dk.MUTE, anchor="top")
        else:
            if mx >= gx:
                _lbl(dk, slide, mx + 0.08, my - 0.15, 1.6, 0.3, lab, size=12, color=dk.MUTE, align="left")
            else:
                _lbl(dk, slide, mx - 1.68, my - 0.15, 1.6, 0.3, lab, size=12, color=dk.MUTE, align="right")
    return R
