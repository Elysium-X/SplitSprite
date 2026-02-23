import os
import sys
from collections import deque
from PIL import Image

from config import TRANSPARENT_CONFIG


CONFIG = TRANSPARENT_CONFIG


def is_bg(pixel, ref, tol):
    return (
        abs(pixel[0] - ref[0]) <= tol
        and abs(pixel[1] - ref[1]) <= tol
        and abs(pixel[2] - ref[2]) <= tol
    )


def sample_border_reference_color(sprite):
    width, height = sprite.size
    px = sprite.load()
    border_pixels = []

    for x in range(width):
        border_pixels.append(px[x, 0][:3])
        border_pixels.append(px[x, height - 1][:3])
    for y in range(1, height - 1):
        border_pixels.append(px[0, y][:3])
        border_pixels.append(px[width - 1, y][:3])

    if not border_pixels:
        return (0, 0, 0)

    r = sum(p[0] for p in border_pixels) // len(border_pixels)
    g = sum(p[1] for p in border_pixels) // len(border_pixels)
    b = sum(p[2] for p in border_pixels) // len(border_pixels)
    return (r, g, b)


def build_connected_bg_mask(sprite, ref_color, tol):
    # Mark only background-like pixels connected to cell borders.
    width, height = sprite.size
    px = sprite.load()
    bg = [[False for _ in range(width)] for _ in range(height)]
    q = deque()

    def try_add(x, y):
        if not bg[y][x] and is_bg(px[x, y][:3], ref_color[:3], tol):
            bg[y][x] = True
            q.append((x, y))

    for x in range(width):
        try_add(x, 0)
        try_add(x, height - 1)
    for y in range(height):
        try_add(0, y)
        try_add(width - 1, y)

    while q:
        x, y = q.popleft()
        if x > 0:
            try_add(x - 1, y)
        if x < width - 1:
            try_add(x + 1, y)
        if y > 0:
            try_add(x, y - 1)
        if y < height - 1:
            try_add(x, y + 1)
    return bg


def content_bbox_from_bg_mask(bg_mask, padding, min_content_pixels):
    height = len(bg_mask)
    width = len(bg_mask[0])
    min_x = width
    min_y = height
    max_x = -1
    max_y = -1
    content_pixels = 0

    for y in range(height):
        for x in range(width):
            if not bg_mask[y][x]:
                content_pixels += 1
                if x < min_x:
                    min_x = x
                if y < min_y:
                    min_y = y
                if x > max_x:
                    max_x = x
                if y > max_y:
                    max_y = y

    if max_x == -1 or content_pixels < min_content_pixels:
        return None

    return (
        max(0, min_x - padding),
        max(0, min_y - padding),
        min(width, max_x + 1 + padding),
        min(height, max_y + 1 + padding),
    )


def content_anchor_from_alpha(sprite, mode):
    alpha = sprite.split()[3]
    bbox = alpha.getbbox()
    if not bbox:
        return None

    if mode == "bbox":
        l, t, r, b = bbox
        return ((l + r - 1) / 2.0, (t + b - 1) / 2.0)

    # centroid mode (default): visual center of opaque pixels.
    px = alpha.load()
    width, height = alpha.size
    sum_x = 0
    sum_y = 0
    total = 0
    for y in range(height):
        for x in range(width):
            w = px[x, y]
            if w:
                sum_x += x * w
                sum_y += y * w
                total += w
    if total == 0:
        l, t, r, b = bbox
        return ((l + r - 1) / 2.0, (t + b - 1) / 2.0)
    return (sum_x / total, sum_y / total)


def center_fit_transparent(sprite, size, anchor, center_mode, manual_offset=(0, 0)):
    target_w, target_h = size
    sprite_w, sprite_h = sprite.size
    if sprite_w == 0 or sprite_h == 0:
        return Image.new("RGBA", size, (0, 0, 0, 0))

    scale = min(target_w / sprite_w, target_h / sprite_h)
    new_w = max(1, int(sprite_w * scale))
    new_h = max(1, int(sprite_h * scale))
    resized = sprite.resize((new_w, new_h), resample=Image.NEAREST)

    if anchor == "bottom":
        paste_x = (target_w - new_w) // 2
        paste_y = target_h - new_h
    else:
        content_anchor = content_anchor_from_alpha(resized, center_mode)
        if content_anchor:
            target_center_x = (target_w - 1) / 2.0
            target_center_y = (target_h - 1) / 2.0
            paste_x = int(round(target_center_x - content_anchor[0]))
            paste_y = int(round(target_center_y - content_anchor[1]))
        else:
            paste_x = (target_w - new_w) // 2
            paste_y = (target_h - new_h) // 2

    paste_x += manual_offset[0]
    paste_y += manual_offset[1]

    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.paste(resized, (paste_x, paste_y), resized)
    return canvas


def get_cell_box(row, col, img_width, img_height, config):
    adv = config["advanced_grid"]
    if adv["enabled"]:
        cw = adv["cell_width"]
        ch = adv["cell_height"]
        if not cw or not ch:
            raise ValueError("advanced_grid enabled, but cell_width/cell_height are not set")

        left = adv["start_x"] + col * (cw + adv["gap_x"])
        upper = adv["start_y"] + row * (ch + adv["gap_y"])
        right = left + cw
        lower = upper + ch
    else:
        cw = img_width // config["cols"]
        ch = img_height // config["rows"]
        left = col * cw
        upper = row * ch
        right = left + cw
        lower = upper + ch

    left = max(0, min(img_width, left))
    upper = max(0, min(img_height, upper))
    right = max(0, min(img_width, right))
    lower = max(0, min(img_height, lower))

    if right <= left or lower <= upper:
        return None
    return (left, upper, right, lower)


def slice_and_transparent(image_name, target_size=None, config=None):
    cfg = config or CONFIG
    out_size = target_size or cfg["target_size"]

    current_folder = os.path.dirname(os.path.abspath(__file__))
    image_path = os.path.join(current_folder, image_name)
    output_folder = os.path.join(current_folder, cfg["output_folder"])

    if not os.path.exists(image_path):
        print(f"Error: Could not find '{image_name}'")
        print(f"Make sure the image is inside: {current_folder}")
        return

    img = Image.open(image_path).convert("RGBA")
    img_width, img_height = img.size
    print(f"Found image: {img_width}x{img_height}")

    os.makedirs(output_folder, exist_ok=True)

    tol = cfg["auto"]["background_tolerance"]
    padding = cfg["auto"]["crop_padding"]
    min_content = cfg["auto"]["min_content_pixels"]
    anchor = cfg["auto"]["anchor"]
    center_mode = cfg["auto"]["center_mode"]
    adj_cfg = cfg["advanced_adjustments"]
    use_adjust = adj_cfg["enabled"]
    per_icon_offset = adj_cfg["per_icon_offset"]

    count = 0
    for r in range(cfg["rows"]):
        for c in range(cfg["cols"]):
            box = get_cell_box(r, c, img_width, img_height, cfg)
            if not box:
                continue

            sprite = img.crop(box)
            ref_color = sample_border_reference_color(sprite)
            bg_mask = build_connected_bg_mask(sprite, ref_color, tol=tol)

            px = sprite.load()
            sprite_w, sprite_h = sprite.size
            for y in range(sprite_h):
                for x in range(sprite_w):
                    if bg_mask[y][x]:
                        px[x, y] = (0, 0, 0, 0)

            bbox = content_bbox_from_bg_mask(bg_mask, padding=padding, min_content_pixels=min_content)
            if bbox:
                content = sprite.crop(bbox)
            else:
                content = Image.new("RGBA", out_size, (0, 0, 0, 0))

            count += 1
            manual_offset = per_icon_offset.get(count, (0, 0)) if use_adjust else (0, 0)
            result = center_fit_transparent(
                content,
                out_size,
                anchor,
                center_mode=center_mode,
                manual_offset=manual_offset,
            )
            result.save(os.path.join(output_folder, f"icon_{count:02d}.png"))

    print(f"Done. Icons saved in: {output_folder}")


if __name__ == "__main__":
    image_name = sys.argv[1] if len(sys.argv) >= 2 else CONFIG["default_input"]
    slice_and_transparent(image_name)
