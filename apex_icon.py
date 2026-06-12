"""
Apex Game Engine — Icon Generator
Generates a bold, geometric 'A' logo as apex.ico with gradient fill and glow effect.
"""

import os
from PIL import Image, ImageDraw, ImageFilter


def _create_a_polygon():
    """
    Define the outer and inner polygons for a bold geometric 'A'.
    Canvas is 256x256. The A fills ~70% of the canvas (roughly 180px tall).
    """
    # --- Outer shape of the 'A' ---
    # The A is centred at x=128. Top vertex at y=28, base at y=228 (200px tall).
    # Leg width at the base ≈ 25px on each side.
    top_x, top_y = 128, 28
    base_y = 228

    # Left outer leg
    left_outer_bottom = (38, base_y)
    left_inner_bottom = (63, base_y)

    # Right outer leg
    right_outer_bottom = (218, base_y)
    right_inner_bottom = (193, base_y)

    # Crossbar position — 40% from the bottom of the A body
    crossbar_bottom_y = base_y - int(0.40 * (base_y - top_y))  # ≈ 148
    crossbar_top_y = crossbar_bottom_y - 18  # 18px thick crossbar

    # Helper: x position on the left/right outer & inner edges at a given y
    def _lerp(y, y0, x0, y1, x1):
        t = (y - y0) / (y1 - y0) if y1 != y0 else 0
        return x0 + t * (x1 - x0)

    lo_x_ct = _lerp(crossbar_top_y, top_y, top_x, base_y, left_outer_bottom[0])
    li_x_ct = _lerp(crossbar_top_y, top_y, top_x, base_y, left_inner_bottom[0])
    lo_x_cb = _lerp(crossbar_bottom_y, top_y, top_x, base_y, left_outer_bottom[0])
    li_x_cb = _lerp(crossbar_bottom_y, top_y, top_x, base_y, left_inner_bottom[0])

    ro_x_ct = _lerp(crossbar_top_y, top_y, top_x, base_y, right_outer_bottom[0])
    ri_x_ct = _lerp(crossbar_top_y, top_y, top_x, base_y, right_inner_bottom[0])
    ro_x_cb = _lerp(crossbar_bottom_y, top_y, top_x, base_y, right_outer_bottom[0])
    ri_x_cb = _lerp(crossbar_bottom_y, top_y, top_x, base_y, right_inner_bottom[0])

    # Outer polygon — traces the full silhouette of the A (clockwise)
    outer = [
        (top_x, top_y),                    # apex
        right_outer_bottom,                 # right leg outer bottom
        right_inner_bottom,                 # right leg inner bottom
        (ri_x_ct, crossbar_top_y),          # right inner at crossbar top
        (li_x_ct, crossbar_top_y),          # left inner at crossbar top
        left_inner_bottom,                  # left leg inner bottom
        left_outer_bottom,                  # left leg outer bottom
    ]

    # Inner cutout — the triangular hole above the crossbar
    inner_hole = [
        (top_x, top_y + 44),               # small triangle top (inside the A peak)
        (ri_x_cb - 4, crossbar_bottom_y),   # right side at crossbar bottom
        (li_x_cb + 4, crossbar_bottom_y),   # left side at crossbar bottom
    ]

    return outer, inner_hole


def _apply_gradient(img, polygon_outer, color_top, color_bottom):
    """
    Fill *polygon_outer* on *img* with a vertical linear gradient
    from color_top to color_bottom.
    """
    w, h = img.size

    # 1. Create a full-canvas vertical gradient
    gradient = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(h):
        t = y / (h - 1)
        r = int(color_top[0] + t * (color_bottom[0] - color_top[0]))
        g = int(color_top[1] + t * (color_bottom[1] - color_top[1]))
        b = int(color_top[2] + t * (color_bottom[2] - color_top[2]))
        for x in range(w):
            gradient.putpixel((x, y), (r, g, b, 255))

    # 2. Create a mask from the polygon
    mask = Image.new("L", (w, h), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.polygon(polygon_outer, fill=255)

    # 3. Apply mask to gradient
    gradient.putalpha(mask)
    img.paste(gradient, (0, 0), gradient)


def generate_icon(output_path="apex.ico"):
    """
    Generate the Apex engine icon and save it as an ICO file.

    Parameters
    ----------
    output_path : str
        Destination path for the .ico file (default: ``apex.ico``).
    """
    size = 256
    bg_color = (13, 17, 23, 255)          # #0D1117
    glow_color = (0, 191, 255, 80)        # semi-transparent electric blue
    gradient_top = (0, 191, 255)           # #00BFFF — electric blue
    gradient_bottom = (123, 47, 190)       # #7B2FBE — violet

    outer, inner_hole = _create_a_polygon()

    # --- Background ---
    img = Image.new("RGBA", (size, size), bg_color)

    # --- Glow layer (slightly enlarged A, blurred) ---
    glow_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow_layer)

    # Enlarge the outer polygon slightly for the glow
    cx, cy = 128, 128
    scale = 1.06
    glow_poly = [
        (cx + (x - cx) * scale, cy + (y - cy) * scale) for x, y in outer
    ]
    glow_draw.polygon(glow_poly, fill=glow_color)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=6))

    # Composite glow under main graphic
    img = Image.alpha_composite(img, glow_layer)

    # --- Main A with gradient ---
    _apply_gradient(img, outer, gradient_top, gradient_bottom)

    # --- Cut out the inner triangle (the hole in the A) ---
    cutout = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cutout_draw = ImageDraw.Draw(cutout)
    cutout_draw.polygon(inner_hole, fill=bg_color)
    img = Image.alpha_composite(img, cutout)

    # --- Save as ICO with multiple sizes ---
    img.save(
        output_path,
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48), (256, 256)],
    )
    print(f"[Apex] Icon saved -> {os.path.abspath(output_path)}")


def generate_icon_if_needed(output_path="apex.ico"):
    """Generate the icon only if it does not already exist."""
    if not os.path.exists(output_path):
        generate_icon(output_path)
    else:
        print(f"[Apex] Icon already exists -> {os.path.abspath(output_path)}")


if __name__ == "__main__":
    generate_icon()
