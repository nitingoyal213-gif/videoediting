"""
Generates a realistic-looking 4-second cinematic video:
- Blurred bokeh background with warm golden-hour tones
- Slowly drifting light particles (dust/pollen effect)
- Subtle camera shake
- Film grain overlay
- Lens vignette
Output: realistic_video.mp4
"""

import numpy as np
from PIL import Image, ImageFilter, ImageDraw
import subprocess, os, struct, zlib, shutil, math, random

W, H = 1080, 1920
FPS = 30
DURATION = 4  # seconds
TOTAL_FRAMES = FPS * DURATION
FRAMES_DIR = "/tmp/claude-0/-home-user-videoediting/0e83b6eb-acfa-5732-a8cb-cbeb88ef0776/scratchpad/frames"
OUT = "/home/user/videoediting/realistic_video.mp4"

os.makedirs(FRAMES_DIR, exist_ok=True)

rng = np.random.default_rng(42)

# ── Bokeh layer: blurred warm gradient background ──────────────────────────
def make_bokeh_bg(t):
    """Warm golden-hour background with slow color shift."""
    img = np.zeros((H, W, 3), dtype=np.float32)

    # Sky gradient: deep orange → warm yellow → cream
    for y in range(H):
        frac = y / H
        r = 255 * (0.95 - frac * 0.3)
        g = 255 * (0.65 - frac * 0.25)
        b = 255 * (0.15 + frac * 0.05)
        img[y, :, 0] = np.clip(r, 0, 255)
        img[y, :, 1] = np.clip(g, 0, 255)
        img[y, :, 2] = np.clip(b, 0, 255)

    # Slow animated light leak blob
    cx = int(W * (0.3 + 0.1 * math.sin(t * 0.8)))
    cy = int(H * 0.25)
    ys, xs = np.ogrid[:H, :W]
    dist = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    glow = np.exp(-dist ** 2 / (2 * (W * 0.35) ** 2)) * 80
    img[:, :, 0] = np.clip(img[:, :, 0] + glow, 0, 255)
    img[:, :, 1] = np.clip(img[:, :, 1] + glow * 0.6, 0, 255)

    return img.astype(np.uint8)


# ── Bokeh circles ──────────────────────────────────────────────────────────
class BokehCircle:
    def __init__(self):
        self.x = rng.uniform(0, W)
        self.y = rng.uniform(0, H)
        self.r = rng.uniform(30, 120)
        self.speed_y = rng.uniform(-8, -2)
        self.speed_x = rng.uniform(-1, 1)
        hue_shift = rng.uniform(0, 1)
        if hue_shift < 0.5:
            self.color = (
                int(rng.uniform(230, 255)),
                int(rng.uniform(140, 180)),
                int(rng.uniform(30, 80)),
            )
        else:
            self.color = (
                int(rng.uniform(255, 255)),
                int(rng.uniform(200, 240)),
                int(rng.uniform(100, 150)),
            )
        self.alpha = rng.uniform(0.05, 0.25)

    def draw(self, img_arr, t):
        x = int(self.x + self.speed_x * t * FPS)
        y = int(self.y + self.speed_y * t * FPS)
        if y + self.r < 0:
            return
        r = int(self.r)
        y0 = max(0, y - r)
        y1 = min(H, y + r)
        x0 = max(0, x - r)
        x1 = min(W, x + r)
        ys, xs = np.ogrid[y0:y1, x0:x1]
        dist = np.sqrt((xs - x) ** 2 + (ys - y) ** 2)
        mask = dist <= r
        # soft edge
        edge = np.clip(1 - (dist - r * 0.7) / (r * 0.3), 0, 1)
        alpha = self.alpha * edge
        for c, col in enumerate(self.color):
            img_arr[y0:y1, x0:x1, c] = np.where(
                mask,
                np.clip(img_arr[y0:y1, x0:x1, c] * (1 - alpha) + col * alpha, 0, 255),
                img_arr[y0:y1, x0:x1, c],
            )


bokeh_circles = [BokehCircle() for _ in range(40)]


# ── Dust particles ─────────────────────────────────────────────────────────
class Particle:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = rng.uniform(0, W)
        self.y = rng.uniform(0, H)
        self.size = rng.uniform(1, 4)
        self.speed = rng.uniform(0.3, 1.2)
        self.drift = rng.uniform(-0.3, 0.3)
        self.brightness = rng.uniform(180, 255)

    def draw(self, img_arr, t):
        x = int(self.x + self.drift * t * FPS)
        y = int(self.y - self.speed * t * FPS) % H
        s = max(1, int(self.size))
        y0, y1 = max(0, y - s), min(H, y + s + 1)
        x0, x1 = max(0, x - s), min(W, x + s + 1)
        alpha = 0.6
        for c in range(3):
            img_arr[y0:y1, x0:x1, c] = np.clip(
                img_arr[y0:y1, x0:x1, c] * (1 - alpha) + self.brightness * alpha, 0, 255
            )


particles = [Particle() for _ in range(120)]


# ── Film grain ─────────────────────────────────────────────────────────────
def add_grain(img_arr, strength=18):
    grain = rng.normal(0, strength, img_arr.shape).astype(np.float32)
    return np.clip(img_arr.astype(np.float32) + grain, 0, 255).astype(np.uint8)


# ── Vignette ───────────────────────────────────────────────────────────────
_ys, _xs = np.ogrid[:H, :W]
_cx, _cy = W / 2, H / 2
_vignette = np.clip(1 - 1.4 * np.sqrt(((_xs - _cx) / _cx) ** 2 + ((_ys - _cy) / _cy) ** 2), 0, 1)
_vignette = _vignette[:, :, np.newaxis]  # (H, W, 1)


# ── Camera shake ──────────────────────────────────────────────────────────
shake_x = [int(rng.uniform(-3, 3)) for _ in range(TOTAL_FRAMES)]
shake_y = [int(rng.uniform(-2, 2)) for _ in range(TOTAL_FRAMES)]


# ── Render frames ──────────────────────────────────────────────────────────
print(f"Rendering {TOTAL_FRAMES} frames...")
for frame_i in range(TOTAL_FRAMES):
    t = frame_i / FPS

    img = make_bokeh_bg(t).astype(np.float32)

    for bc in bokeh_circles:
        bc.draw(img, t)

    for p in particles:
        p.draw(img, t)

    # vignette
    img = (img * _vignette).astype(np.uint8)

    # grain
    img = add_grain(img)

    # camera shake (roll by shifting array)
    sx, sy = shake_x[frame_i], shake_y[frame_i]
    if sx or sy:
        img = np.roll(img, sy, axis=0)
        img = np.roll(img, sx, axis=1)

    pil = Image.fromarray(img, "RGB")
    pil.save(os.path.join(FRAMES_DIR, f"frame_{frame_i:04d}.png"))

    if frame_i % 30 == 0:
        print(f"  frame {frame_i}/{TOTAL_FRAMES}")

import imageio
FFMPEG_BIN = imageio.plugins.ffmpeg.get_exe()

print("Encoding video with ffmpeg...")
cmd = [
    FFMPEG_BIN, "-y",
    "-framerate", str(FPS),
    "-i", os.path.join(FRAMES_DIR, "frame_%04d.png"),
    "-c:v", "libx264",
    "-preset", "slow",
    "-crf", "18",
    "-pix_fmt", "yuv420p",
    "-vf", "eq=saturation=1.3:brightness=0.02:contrast=1.1",
    OUT,
]
result = subprocess.run(cmd, capture_output=True, text=True)
if result.returncode != 0:
    print("ffmpeg error:", result.stderr)
else:
    size_mb = os.path.getsize(OUT) / 1024 / 1024
    print(f"Done! {OUT} ({size_mb:.1f} MB)")

shutil.rmtree(FRAMES_DIR, ignore_errors=True)
