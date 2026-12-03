#!/usr/bin/env python3
"""Compose the AgentQuest entry image (1024x1024 PNG, <=1 MiB).

Layout (judge criteria order: legibility first, then the line, then framing):
  - Top ~68%: the real AgentQuest profile screenshot, full width, thin border.
  - Middle row: three honest enlargements cropped from that same screenshot
    (badge / streak / wallet address), each labelled, so all three read at
    a glance even when the native screenshot type is small.
  - Bottom band: the first-check-in line (<=200 chars) in large bold type.

Modes:
  python3 render.py            -> needs profile.png next to this file;
                                  writes entry.png (the real entry).
  python3 render.py --template -> writes template.png, a clearly watermarked
                                  layout placeholder (NOT an entry).

Crop regions for the enlargements are fractions of the screenshot
(x0, y0, x1, y1); tune them to the real screenshot before the final render.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SIZE = 1024
MAX_BYTES = 1_048_576
BG = (13, 17, 23)
PANEL = (22, 27, 34)
INK = (240, 246, 252)
MUTED = (139, 148, 158)
ACCENT = (240, 185, 11)  # BNB gold
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# (label, crop fractions of the screenshot) — tune to the real screenshot.
INSETS = [
    ("BADGE HELD", (0.04, 0.30, 0.36, 0.52)),
    ("CHECK-IN STREAK", (0.36, 0.30, 0.66, 0.52)),
    ("WALLET ADDRESS", (0.04, 0.06, 0.66, 0.20)),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_line_band(img, line):
    d = ImageDraw.Draw(img)
    band_y = 872
    d.rectangle([0, band_y, SIZE, SIZE], fill=(8, 10, 13))
    d.rectangle([0, band_y, SIZE, band_y + 3], fill=ACCENT)
    size = 46
    while size > 24:
        fnt = font(BOLD, size)
        lines = wrap(d, line, fnt, SIZE - 80)
        if len(lines) <= 2:
            break
        size -= 2
    fnt = font(BOLD, size)
    lines = wrap(d, line, fnt, SIZE - 80)
    total_h = len(lines) * (size + 8)
    y = band_y + (SIZE - band_y - total_h) // 2 - 6
    for ln in lines:
        w = d.textlength(ln, font=fnt)
        d.text(((SIZE - w) / 2, y), ln, font=fnt, fill=INK)
        y += size + 8


def paste_fit(img, src, box):
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    scale = min(bw / src.width, bh / src.height)
    nw, nh = max(1, int(src.width * scale)), max(1, int(src.height * scale))
    resized = src.resize((nw, nh), Image.LANCZOS)
    img.paste(resized, (x0 + (bw - nw) // 2, y0 + (bh - nh) // 2))


def compose(shot, line):
    img = Image.new("RGB", (SIZE, SIZE), BG)
    d = ImageDraw.Draw(img)
    # Screenshot: the subject, full width.
    paste_fit(img, shot, (16, 16, SIZE - 16, 688))
    d.rectangle([16, 16, SIZE - 16, 688], outline=(48, 54, 61), width=2)
    # Enlargement insets cropped from the same screenshot.
    d.text((16, 700), "ENLARGED FROM THE SCREENSHOT ABOVE", font=font(BOLD, 20), fill=MUTED)
    chip_w = (SIZE - 32 - 16) // 3
    for i, (label, frac) in enumerate(INSETS):
        cx = 16 + i * (chip_w + 8)
        box = (cx, 730, cx + chip_w, 856)
        d.rectangle(box, fill=PANEL, outline=(48, 54, 61), width=1)
        fx0, fy0, fx1, fy1 = frac
        crop = shot.crop((int(fx0 * shot.width), int(fy0 * shot.height),
                          int(fx1 * shot.width), int(fy1 * shot.height)))
        paste_fit(img, crop, (box[0] + 6, box[1] + 30, box[2] - 6, box[3] - 6))
        d.text((box[0] + 8, box[1] + 6), label, font=font(BOLD, 17), fill=ACCENT)
    draw_line_band(img, line)
    return img


def placeholder_shot():
    img = Image.new("RGB", (1280, 860), (18, 22, 29))
    d = ImageDraw.Draw(img)
    d.text((40, 30), "AgentQuest profile (PLACEHOLDER)", font=font(BOLD, 40), fill=MUTED)
    d.text((40, 90), "Wallet: 0x0000...PLACEHOLDER...0000", font=font(MONO, 30), fill=MUTED)
    d.ellipse([60, 300, 300, 540], outline=ACCENT, width=6)
    d.text((110, 400), "BADGE", font=font(BOLD, 36), fill=MUTED)
    d.text((420, 360), "Streak: -", font=font(BOLD, 44), fill=MUTED)
    d.text((420, 430), "Total check-ins: -", font=font(REG, 32), fill=MUTED)
    return img


def watermark(img):
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    fnt = font(BOLD, 64)
    text = "TEMPLATE - NOT AN ENTRY"
    w = d.textlength(text, font=fnt)
    d.text(((SIZE - w) / 2, SIZE // 2 - 40), text, font=fnt, fill=(255, 90, 90, 200))
    text2 = "real screenshot pending"
    fnt2 = font(BOLD, 34)
    w2 = d.textlength(text2, font=fnt2)
    d.text(((SIZE - w2) / 2, SIZE // 2 + 40), text2, font=fnt2, fill=(255, 90, 90, 200))
    return Image.alpha_composite(img.convert("RGBA"), over).convert("RGB")


def save(img, path):
    img.save(path, "PNG", optimize=True)
    size = path.stat().st_size
    if size > MAX_BYTES:  # fall back to JPEG bytes at the same path is wrong; shrink palette instead
        img.convert("P", palette=Image.ADAPTIVE, colors=256).save(path, "PNG", optimize=True)
        size = path.stat().st_size
    print(f"wrote {path} ({img.width}x{img.height}, {size} bytes)")
    if size > MAX_BYTES:
        sys.exit("entry exceeds the 1 MiB gate cap")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", action="store_true")
    args = ap.parse_args()
    line = (HERE / "line.txt").read_text().strip()
    if len(line) > 200:
        sys.exit(f"line is {len(line)} chars, over the 200-char cap")
    if args.template:
        img = watermark(compose(placeholder_shot(), line))
        save(img, HERE / "template.png")
        return
    shot_path = HERE / "profile.png"
    if not shot_path.exists():
        sys.exit("profile.png missing: drop the real AgentQuest screenshot here first "
                 "(or run with --template for the layout placeholder)")
    shot = Image.open(shot_path).convert("RGB")
    save(compose(shot, line), HERE / "entry.png")


if __name__ == "__main__":
    main()
