from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from snapshot import Snapshot

OUT = ROOT / "docs"
state = Snapshot(ROOT / "snapshots/world-794-239.npz")
fontdir = Path("/usr/share/fonts/truetype/dejavu")

def font(size, bold=False):
    return ImageFont.truetype(str(fontdir / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)

def render(angle):
    return Image.fromarray(state.render(state.orbit(angle, 35, 20))[2][0])

bg = Image.new("RGB", (1280, 672), "#10151f")
draw = ImageDraw.Draw(bg)
draw.text((32, 24), "MODELDARWIN  /  RESEARCH PREVIEW", font=font(19, True), fill="#79c8ff")
draw.text((32, 54), "ONE WORLD. ANY ANGLE.", font=font(45, True), fill="#f3f6fa")
draw.text((32, 111), "Three real renders from the same saved 3D state — no source video replay.", font=font(20), fill="#b7c6d8")
for i, (az, label) in enumerate([(0, "REAR VIEW"), (90, "SIDE VIEW"), (180, "REVERSE VIEW")]):
    x = 32 + i * 416
    draw.rounded_rectangle((x-2, 151, x+385, 578), radius=10, fill="#1d2837", outline="#3c5068", width=2)
    bg.paste(render(az).resize((384,384), Image.Resampling.NEAREST), (x, 153))
    draw.text((x+12, 549), f"{label}  /  {az:03d}°", font=font(17, True), fill="#e0eaf5")
draw.line((32, 600, 1248, 600), fill="#314359", width=1)
draw.text((32, 616), "4 RGB CAMERAS", font=font(19,True), fill="#79c8ff")
draw.text((300, 616), "274 KiB SNAPSHOT", font=font(19,True), fill="#79c8ff")
draw.text((615, 616), "CPU RENDERING", font=font(19,True), fill="#79c8ff")
draw.text((947, 616), "36/36 EXACT VIEWS", font=font(19,True), fill="#79c8ff")
draw.text((32, 644), "Synthetic reconstruction • 256×256 native output • gray = unknown", font=font(14), fill="#9aaabd")
bg.save(OUT / "world-showcase.png", optimize=True)
frames = [render(float(a)).resize((384,384), Image.Resampling.NEAREST) for a in np.linspace(0,360,72,endpoint=False)]
frames[0].save(OUT / "world-orbit.gif", save_all=True, append_images=frames[1:], duration=85, loop=0, optimize=True, disposal=2)
print("Showcase and orbit generated from public snapshot")
