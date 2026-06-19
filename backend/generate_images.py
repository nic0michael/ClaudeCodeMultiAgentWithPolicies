"""
Generate placeholder product images for the Damascus Dagger Shop.
Outputs 800x800 JPG files to frontend/src/assets/images/products/
Run from the backend/ directory: python generate_images.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math

OUT_DIR = Path("../frontend/src/assets/images/products")
OUT_DIR.mkdir(parents=True, exist_ok=True)

SIZE = (800, 800)

# (filename, label, category, bg_top, bg_bottom, accent)
PRODUCTS = [
    # Pocket Knives — warm amber/steel palette
    ("bowie-knife.jpg",       "Bowie Knife",       "Pocket Knife",  (40, 34, 24),  (80, 65, 40),   (200, 160, 80)),
    ("gurkha-kukri.jpg",      "Gurkha Kukri",      "Pocket Knife",  (30, 40, 24),  (60, 80, 40),   (180, 200, 100)),
    ("jack-knife.jpg",        "Jack Knife",        "Pocket Knife",  (28, 28, 40),  (55, 55, 80),   (160, 160, 220)),
    ("swiss-army-knife.jpg",  "Swiss Army Knife",  "Pocket Knife",  (80, 20, 20),  (140, 40, 40),  (220, 180, 180)),
    # Daggers — deep jewel tones
    ("bowie-dagger.jpg",      "Bowie Dagger",      "Dagger",        (20, 20, 50),  (40, 40, 100),  (120, 140, 220)),
    ("kris-dagger.jpg",       "Kris Dagger",       "Dagger",        (40, 15, 40),  (90, 30, 90),   (200, 120, 200)),
    ("push-dagger.jpg",       "Push Dagger",       "Dagger",        (15, 40, 40),  (30, 90, 90),   (100, 210, 210)),
    # Swords — dark slate/gold
    ("japanese-katana.jpg",   "Japanese Katana",   "Sword",         (20, 20, 20),  (50, 45, 30),   (220, 190, 80)),
    ("sabre.jpg",             "Sabre",             "Sword",         (25, 30, 20),  (55, 65, 35),   (170, 210, 100)),
    ("claymore.jpg",          "Claymore",          "Sword",         (30, 20, 20),  (70, 40, 30),   (220, 140, 80)),
]


def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def draw_blade_silhouette(draw, cx, cy, w, h, color, alpha=180):
    """Draw a simple elongated diamond / blade shape."""
    tip_y   = cy - h // 2
    base_y  = cy + h // 2
    left_x  = cx - w // 2
    right_x = cx + w // 2
    mid_y   = cy - h // 6
    pts = [
        (cx, tip_y),
        (right_x, mid_y),
        (cx + w // 8, base_y),
        (cx - w // 8, base_y),
        (left_x, mid_y),
    ]
    draw.polygon(pts, fill=color + (alpha,))


def draw_handle(draw, cx, top_y, width, height, color, alpha=200):
    """Draw a simple rectangular handle below the blade."""
    x0 = cx - width // 2
    x1 = cx + width // 2
    y0 = top_y
    y1 = top_y + height
    draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=color + (alpha,))
    # Wrap lines
    for i in range(4):
        yy = y0 + (i + 1) * height // 5
        draw.line([(x0 + 4, yy), (x1 - 4, yy)], fill=(0, 0, 0, 80), width=2)


def draw_crossguard(draw, cx, y, width, height, color, alpha=220):
    x0 = cx - width // 2
    x1 = cx + width // 2
    y0 = y - height // 2
    y1 = y + height // 2
    draw.rounded_rectangle([x0, y0, x1, y1], radius=4, fill=color + (alpha,))


def generate_image(filename, label, category, bg_top, bg_bottom, accent):
    # ---- background gradient ----
    img = Image.new("RGBA", SIZE, (0, 0, 0, 255))
    draw = ImageDraw.Draw(img)

    for y in range(SIZE[1]):
        t = y / SIZE[1]
        color = lerp_color(bg_top, bg_bottom, t)
        draw.line([(0, y), (SIZE[0], y)], fill=color + (255,))

    # ---- subtle radial vignette ----
    overlay = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay)
    cx, cy = SIZE[0] // 2, SIZE[1] // 2
    for r in range(min(SIZE) // 2, 0, -1):
        alpha = int(80 * (r / (min(SIZE) // 2)) ** 2)
        ov_draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0, alpha))
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)

    # ---- weapon silhouette ----
    blade_color = tuple(min(255, c + 60) for c in accent)

    if category == "Sword":
        # Long thin blade
        draw_blade_silhouette(draw, cx, cy - 80, 36, 500, blade_color, 200)
        draw_crossguard(draw, cx, cy + 170, 120, 16, accent, 230)
        draw_handle(draw, cx, cy + 178, 32, 130, (80, 55, 30), 220)
    elif category == "Dagger":
        draw_blade_silhouette(draw, cx, cy - 40, 50, 360, blade_color, 200)
        draw_crossguard(draw, cx, cy + 140, 90, 14, accent, 230)
        draw_handle(draw, cx, cy + 147, 36, 110, (70, 50, 30), 220)
    else:
        # Pocket knife / kukri — shorter, wider blade
        draw_blade_silhouette(draw, cx, cy - 20, 60, 280, blade_color, 200)
        draw_crossguard(draw, cx, cy + 120, 80, 12, accent, 230)
        draw_handle(draw, cx, cy + 126, 42, 90, (70, 50, 30), 220)

    # ---- sheen line on blade ----
    draw.line([(cx + 4, cy - 200), (cx + 8, cy + 100)],
              fill=(255, 255, 255, 60), width=3)

    # ---- decorative corner marks ----
    for ox, oy in [(30, 30), (SIZE[0]-30, 30), (30, SIZE[1]-30), (SIZE[0]-30, SIZE[1]-30)]:
        draw.ellipse([ox-4, oy-4, ox+4, oy+4], fill=accent + (120,))

    # ---- text ----
    try:
        font_title = ImageFont.truetype("arial.ttf", 44)
        font_sub   = ImageFont.truetype("arial.ttf", 26)
    except OSError:
        font_title = ImageFont.load_default()
        font_sub   = font_title

    # Category badge
    cat_text = category.upper()
    bbox = draw.textbbox((0, 0), cat_text, font=font_sub)
    tw = bbox[2] - bbox[0]
    draw.text(((SIZE[0] - tw) // 2, 38), cat_text, fill=accent + (200,), font=font_sub)

    # Divider line
    draw.line([(cx - 120, 78), (cx + 120, 78)], fill=accent + (120,), width=1)

    # Product name (may wrap)
    words = label.split()
    lines = []
    current = ""
    for w in words:
        test = (current + " " + w).strip()
        bbox = draw.textbbox((0, 0), test, font=font_title)
        if bbox[2] - bbox[0] > 680:
            lines.append(current)
            current = w
        else:
            current = test
    lines.append(current)

    name_y = SIZE[1] - 44 - (len(lines) * 56)
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font_title)
        tw = bbox[2] - bbox[0]
        # shadow
        draw.text(((SIZE[0] - tw) // 2 + 2, name_y + 2), line, fill=(0, 0, 0, 160), font=font_title)
        draw.text(((SIZE[0] - tw) // 2, name_y), line, fill=(255, 255, 255, 230), font=font_title)
        name_y += 56

    # ---- bottom accent bar ----
    draw.rectangle([(0, SIZE[1] - 8), (SIZE[0], SIZE[1])], fill=accent + (180,))

    # ---- convert to RGB and save as JPG ----
    final = img.convert("RGB")
    out_path = OUT_DIR / filename
    final.save(out_path, "JPEG", quality=88, optimize=True)
    print(f"  {out_path}")


if __name__ == "__main__":
    print(f"Writing images to {OUT_DIR.resolve()}")
    for args in PRODUCTS:
        generate_image(*args)
    print("Done.")
