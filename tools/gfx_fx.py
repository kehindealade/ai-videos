"""Lightweight PIL blur/glow/glassmorphism, auto-wrap text, and 3D projection helpers for pycairo.

Designed for 2-core CPU-only VMs: gives Remotion-style polish (frosted glass cards, soft drop shadows,
neon glow, auto-wrapped text boxes with 48px QA floor, and shaded 3D meshes) inside pure Python pycairo.
"""
import math
import cairo
import numpy as np
from PIL import Image, ImageFilter


# ---------------------------------------------------------------------------
# 1. Surface <-> PIL conversion & Gaussian blur / glow / shadow / glass card
# ---------------------------------------------------------------------------

def _rrect_path(c, x, y, w, h, r):
    r = min(r, w / 2.0, h / 2.0)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def surface_to_pil(surf):
    """Convert a Cairo ARGB32 (premultiplied BGRA on little-endian) surface to straight RGBA PIL Image."""
    surf.flush()
    w, h = surf.get_width(), surf.get_height()
    arr = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((h, w, 4)).copy()
    # BGRA premultiplied -> RGBA straight
    rgba = arr[:, :, [2, 1, 0, 3]].astype(np.float32)
    alpha = rgba[:, :, 3:4]
    mask = alpha > 0
    rgba[:, :, :3] = np.where(mask, np.clip(rgba[:, :, :3] * (255.0 / np.maximum(alpha, 1.0)), 0, 255), 0)
    return Image.fromarray(rgba.astype(np.uint8), mode="RGBA")


def pil_to_surface(im):
    """Convert a PIL RGBA Image to a Cairo ARGB32 (premultiplied BGRA) ImageSurface."""
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    arr = np.asarray(im, dtype=np.float32)
    a = arr[:, :, 3] / 255.0
    bgra = np.empty_like(arr, dtype=np.uint8)
    bgra[:, :, 0] = np.clip(arr[:, :, 2] * a, 0, 255)
    bgra[:, :, 1] = np.clip(arr[:, :, 1] * a, 0, 255)
    bgra[:, :, 2] = np.clip(arr[:, :, 0] * a, 0, 255)
    bgra[:, :, 3] = np.clip(arr[:, :, 3], 0, 255)
    h, w, _ = bgra.shape
    surf = cairo.ImageSurface.create_for_data(
        bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4
    )
    return surf


def _fast_blur(im, radius):
    """Downsample 2x before GaussianBlur when radius >= 10 for ~3x faster CPU rendering."""
    if radius >= 10 and im.width >= 32 and im.height >= 32:
        small = im.resize((max(1, im.width // 2), max(1, im.height // 2)), Image.BILINEAR)
        small = small.filter(ImageFilter.GaussianBlur(radius=radius / 2.0))
        return small.resize((im.width, im.height), Image.BILINEAR)
    return im.filter(ImageFilter.GaussianBlur(radius=radius))


def blur_surface(surf, radius=16):
    """Return a new Cairo surface blurred with PIL GaussianBlur."""
    im = _fast_blur(surface_to_pil(surf), radius)
    return pil_to_surface(im)


def draw_glow(ctx, draw_fn, bbox=None, radius=20, color=None, intensity=1.0, additive=False):
    """Draw a soft neon glow behind a shape defined by draw_fn(c).

    If bbox=(x, y, w, h) is given, only blurs that padded sub-region (5-10x faster than full-frame).
    If color=(r, g, b) is given, tints the blurred silhouette to that RGB color.
    """
    target = ctx.get_target()
    tw, th = target.get_width(), target.get_height()
    pad = int(math.ceil(radius * 2.5)) + 4
    if bbox is None:
        ox, oy, bw, bh = 0, 0, tw, th
    else:
        bx, by, w, h = bbox
        ox = max(0, int(math.floor(bx)) - pad)
        oy = max(0, int(math.floor(by)) - pad)
        x1 = min(tw, int(math.ceil(bx + w)) + pad)
        y1 = min(th, int(math.ceil(by + h)) + pad)
        bw, bh = max(1, x1 - ox), max(1, y1 - oy)

    tmp = cairo.ImageSurface(cairo.FORMAT_ARGB32, bw, bh)
    tc = cairo.Context(tmp)
    tc.translate(-ox, -oy)
    draw_fn(tc)

    im = surface_to_pil(tmp)
    if color is not None:
        arr = np.asarray(im, dtype=np.uint8).copy()
        arr[:, :, 0] = int(color[0] * 255)
        arr[:, :, 1] = int(color[1] * 255)
        arr[:, :, 2] = int(color[2] * 255)
        im = Image.fromarray(arr, mode="RGBA")
    blurred = pil_to_surface(_fast_blur(im, radius))

    ctx.save()
    if additive:
        ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.set_source_surface(blurred, ox, oy)
    ctx.paint_with_alpha(min(1.0, intensity))
    ctx.restore()


def draw_drop_shadow(ctx, draw_fn, bbox=None, dx=0, dy=14, radius=18, alpha=0.45):
    """Draw a soft dark drop shadow offset by (dx, dy) using draw_fn(c)."""
    ctx.save()
    ctx.translate(dx, dy)
    draw_glow(ctx, draw_fn, bbox=bbox, radius=radius, color=(0.0, 0.0, 0.0), intensity=alpha, additive=False)
    ctx.restore()


def draw_glass_card(
    ctx,
    backdrop_surf,
    x,
    y,
    w,
    h,
    r=28,
    blur_radius=18,
    tint=(1.0, 1.0, 1.0, 0.14),
    border=(1.0, 1.0, 1.0, 0.35),
    border_w=2.5,
    shadow=True,
):
    """Frosted glassmorphism card: blurs only the backdrop region behind (x, y, w, h)."""
    if shadow:
        draw_drop_shadow(
            ctx,
            lambda c: (_rrect_path(c, x, y, w, h, r), c.set_source_rgb(0, 0, 0), c.fill()),
            bbox=(x, y, w, h),
            dx=0,
            dy=14,
            radius=20,
            alpha=0.38,
        )

    backdrop_surf.flush()
    tw, th = backdrop_surf.get_width(), backdrop_surf.get_height()
    pad = int(math.ceil(blur_radius * 2)) + 2
    x0 = max(0, int(math.floor(x)) - pad)
    y0 = max(0, int(math.floor(y)) - pad)
    x1 = min(tw, int(math.ceil(x + w)) + pad)
    y1 = min(th, int(math.ceil(y + h)) + pad)

    full_arr = np.frombuffer(backdrop_surf.get_data(), dtype=np.uint8).reshape((th, tw, 4))
    crop = full_arr[y0:y1, x0:x1, [2, 1, 0, 3]].copy()
    blurred_crop = _fast_blur(Image.fromarray(crop, mode="RGBA"), blur_radius)
    blur_surf = pil_to_surface(blurred_crop)

    ctx.save()
    _rrect_path(ctx, x, y, w, h, r)
    ctx.clip()
    ctx.set_source_surface(blur_surf, x0, y0)
    ctx.paint()

    # Frosted tint + subtle top specular gradient
    g = cairo.LinearGradient(x, y, x, y + h)
    g.add_color_stop_rgba(0, tint[0], tint[1], tint[2], min(1.0, tint[3] + 0.10))
    g.add_color_stop_rgba(1, tint[0], tint[1], tint[2], max(0.0, tint[3] - 0.04))
    ctx.set_source(g)
    ctx.rectangle(x, y, w, h)
    ctx.fill()
    ctx.restore()

    if border and border_w > 0:
        ctx.save()
        _rrect_path(ctx, x, y, w, h, r)
        ctx.set_source_rgba(*border)
        ctx.set_line_width(border_w)
        ctx.stroke()
        ctx.restore()


# ---------------------------------------------------------------------------
# 2. Auto-wrap text & measured cards (enforcing 48px QA readability floor)
# ---------------------------------------------------------------------------

def _set_font(c, font, size, bold):
    c.select_font_face(
        font,
        cairo.FONT_SLANT_NORMAL,
        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL,
    )
    c.set_font_size(size)


def wrap_lines(ctx, text, max_w, size, font="Inter", bold=True):
    """Wrap text into lines that fit inside max_w pixels using Cairo text_extents."""
    _set_font(ctx, font, size, bold)
    out = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            out.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            cand = cur + " " + word
            if ctx.text_extents(cand).width <= max_w:
                cur = cand
            else:
                out.append(cur)
                cur = word
        out.append(cur)
    return out


def measure_wrapped(ctx, text, max_w, size, font="Inter", bold=True, line_height=1.22):
    """Return (lines, actual_max_width, total_height)."""
    lines = wrap_lines(ctx, text, max_w, size, font=font, bold=bold)
    _set_font(ctx, font, size, bold)
    w = max((ctx.text_extents(ln).width for ln in lines), default=0.0)
    h = size * (1.0 + max(0, len(lines) - 1) * line_height)
    return lines, w, h


def draw_wrapped_text(
    ctx,
    text,
    x,
    y,
    max_w,
    size,
    color,
    font="Inter",
    bold=True,
    align="c",
    valign="top",
    line_height=1.22,
    stroke=None,
    sw=10,
    a=1.0,
    max_lines=None,
    min_size=48,
):
    """Draw auto-wrapped text. Optionally shrinks down to min_size (default 48px) to fit max_lines.

    Returns (lines, final_size, width, height).
    """
    cur_size = size
    lines, w, h = measure_wrapped(ctx, text, max_w, cur_size, font=font, bold=bold, line_height=line_height)
    while max_lines and len(lines) > max_lines and cur_size > min_size:
        cur_size = max(min_size, cur_size - 2)
        lines, w, h = measure_wrapped(ctx, text, max_w, cur_size, font=font, bold=bold, line_height=line_height)

    _set_font(ctx, font, cur_size, bold)
    step = cur_size * line_height
    if valign == "middle":
        y0 = y - h / 2.0 + cur_size * 0.85
    elif valign == "bottom":
        y0 = y - h + cur_size * 0.85
    else:
        y0 = y + cur_size * 0.85

    for idx, ln in enumerate(lines):
        ex = ctx.text_extents(ln)
        if align == "c":
            lx = x - ex.width / 2.0 - ex.x_bearing
        elif align == "r":
            lx = x - ex.width - ex.x_bearing
        else:
            lx = x - ex.x_bearing
        ly = y0 + idx * step
        ctx.move_to(lx, ly)
        if stroke:
            ctx.text_path(ln)
            ctx.set_source_rgba(*stroke, a)
            ctx.set_line_width(sw)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke_preserve()
            ctx.set_source_rgba(*color, a)
            ctx.fill()
        else:
            ctx.set_source_rgba(*color, a)
            ctx.show_text(ln)
        ctx.new_path()
    return lines, cur_size, w, h


def draw_text_card(
    ctx,
    text,
    cx,
    cy,
    max_w,
    size,
    text_col=(1, 1, 1),
    bg_col=(0.06, 0.07, 0.11, 0.92),
    border_col=None,
    border_w=4,
    font="Inter",
    bold=True,
    pad_x=44,
    pad_y=30,
    r=26,
    line_height=1.22,
    shadow=True,
):
    """Auto-measured rounded card containing wrapped text, centered at (cx, cy)."""
    lines, tw, th = measure_wrapped(ctx, text, max_w - 2 * pad_x, size, font=font, bold=bold, line_height=line_height)
    cw = tw + 2 * pad_x
    ch = th + 2 * pad_y
    x0, y0 = cx - cw / 2.0, cy - ch / 2.0

    if shadow:
        draw_drop_shadow(
            ctx,
            lambda c: (_rrect_path(c, x0, y0, cw, ch, r), c.set_source_rgb(0, 0, 0), c.fill()),
            bbox=(x0, y0, cw, ch),
            dx=0,
            dy=12,
            radius=16,
            alpha=0.4,
        )

    _rrect_path(ctx, x0, y0, cw, ch, r)
    if len(bg_col) == 4:
        ctx.set_source_rgba(*bg_col)
    else:
        ctx.set_source_rgb(*bg_col)
    ctx.fill()

    if border_col:
        _rrect_path(ctx, x0, y0, cw, ch, r)
        if len(border_col) == 4:
            ctx.set_source_rgba(*border_col)
        else:
            ctx.set_source_rgb(*border_col)
        ctx.set_line_width(border_w)
        ctx.stroke()

    draw_wrapped_text(
        ctx,
        text,
        cx,
        cy,
        max_w - 2 * pad_x,
        size,
        text_col,
        font=font,
        bold=bold,
        align="c",
        valign="middle",
        line_height=line_height,
    )
    return (x0, y0, cw, ch)


# ---------------------------------------------------------------------------
# 3. Lightweight 3D projection & shaded polygon renderer (numpy + pycairo)
# ---------------------------------------------------------------------------

def rot_matrix(rx=0.0, ry=0.0, rz=0.0):
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    mx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], dtype=np.float64)
    my = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float64)
    mz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], dtype=np.float64)
    return mz @ my @ mx


class Camera3D:
    """Simple pinhole perspective camera looking from +Z toward the origin."""

    def __init__(self, cx=540.0, cy=960.0, fov_px=950.0, dist=5.5):
        self.cx = cx
        self.cy = cy
        self.fov_px = fov_px
        self.dist = dist

    def project(self, pts):
        """Project (N, 3) points -> (N, 2) screen coords and (N,) depths (larger = closer to camera)."""
        z = self.dist - pts[:, 2]
        z_safe = np.maximum(z, 0.05)
        sx = self.cx + (pts[:, 0] * self.fov_px) / z_safe
        sy = self.cy - (pts[:, 1] * self.fov_px) / z_safe
        return np.stack([sx, sy], axis=1), z


class Mesh3D:
    """Polyhedral mesh with (V, 3) vertices, list of face index tuples (CCW outward), and per-face RGB."""

    def __init__(self, verts, faces, colors):
        self.verts = np.asarray(verts, dtype=np.float64)
        self.faces = [tuple(f) for f in faces]
        if isinstance(colors, tuple) and len(colors) == 3 and isinstance(colors[0], (int, float)):
            self.colors = [colors] * len(self.faces)
        else:
            self.colors = list(colors)

    def transformed(self, rx=0.0, ry=0.0, rz=0.0, pos=(0.0, 0.0, 0.0), scale=1.0):
        r = rot_matrix(rx, ry, rz)
        if isinstance(scale, (int, float)):
            v = self.verts * scale
        else:
            v = self.verts * np.asarray(scale, dtype=np.float64)
        v = (v @ r.T) + np.asarray(pos, dtype=np.float64)
        return Mesh3D(v, self.faces, self.colors)


def make_box(w=1.0, h=1.0, d=1.0, color=(0.25, 0.55, 0.95)):
    """Axis-aligned 3D box centered at origin (great for phones, cards, 3D bars, receipts)."""
    hw, hh, hd = w / 2.0, h / 2.0, d / 2.0
    verts = [
        (-hw, -hh, hd), (hw, -hh, hd), (hw, hh, hd), (-hw, hh, hd),     # front (+z)
        (-hw, -hh, -hd), (hw, -hh, -hd), (hw, hh, -hd), (-hw, hh, -hd), # back (-z)
    ]
    faces = [
        (0, 1, 2, 3),  # front
        (5, 4, 7, 6),  # back
        (4, 0, 3, 7),  # left
        (1, 5, 6, 2),  # right
        (3, 2, 6, 7),  # top
        (4, 5, 1, 0),  # bottom
    ]
    return Mesh3D(verts, faces, color)


def make_cylinder(radius=0.6, height=0.2, segs=24, color=(0.98, 0.78, 0.18)):
    """3D cylinder along Y axis centered at origin (great for coins, mugs, batteries)."""
    hh = height / 2.0
    verts = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        verts.append((radius * math.cos(a), hh, radius * math.sin(a)))
    for i in range(segs):
        a = 2 * math.pi * i / segs
        verts.append((radius * math.cos(a), -hh, radius * math.sin(a)))
    faces = []
    # Top cap (CCW looking from +Y -> reverse angle order)
    faces.append(tuple(range(segs - 1, -1, -1)))
    # Bottom cap
    faces.append(tuple(range(segs, 2 * segs)))
    # Side quads
    for i in range(segs):
        j = (i + 1) % segs
        faces.append((i, j, segs + j, segs + i))
    return Mesh3D(verts, faces, color)


def render_meshes(
    ctx,
    meshes,
    cam,
    light_dir=(-0.4, 0.7, 0.6),
    ambient=0.32,
    specular=0.22,
    outline=None,
    outline_w=1.5,
):
    """Depth-sort and render one or more Mesh3D objects with diffuse + specular shading."""
    ld = np.asarray(light_dir, dtype=np.float64)
    ld = ld / (np.linalg.norm(ld) + 1e-9)
    view_dir = np.array([0.0, 0.0, 1.0])
    half_vec = ld + view_dir
    half_vec = half_vec / (np.linalg.norm(half_vec) + 1e-9)

    draw_list = []
    for mesh in meshes:
        v = mesh.verts
        scr, depths = cam.project(v)
        for fi, face in enumerate(mesh.faces):
            p0, p1, p2 = v[face[0]], v[face[1]], v[face[2]]
            normal = np.cross(p1 - p0, p2 - p0)
            nlen = np.linalg.norm(normal)
            if nlen < 1e-9:
                continue
            normal /= nlen
            # Backface cull in view space (camera at (0, 0, cam.dist))
            centroid = v[list(face)].mean(axis=0)
            to_cam = np.array([0.0, 0.0, cam.dist]) - centroid
            if np.dot(normal, to_cam) <= 0:
                continue

            diff = max(0.0, float(np.dot(normal, ld)))
            spec = max(0.0, float(np.dot(normal, half_vec))) ** 18 * specular
            shade = ambient + (1.0 - ambient) * diff
            base = mesh.colors[fi]
            col = (
                min(1.0, base[0] * shade + spec),
                min(1.0, base[1] * shade + spec),
                min(1.0, base[2] * shade + spec),
            )
            avg_depth = float(depths[list(face)].mean())
            poly = [scr[idx] for idx in face]
            draw_list.append((avg_depth, poly, col))

    # Painter's algorithm: farthest depth first
    draw_list.sort(key=lambda item: item[0], reverse=True)
    ctx.save()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for _, poly, col in draw_list:
        ctx.move_to(poly[0][0], poly[0][1])
        for px, py in poly[1:]:
            ctx.line_to(px, py)
        ctx.close_path()
        ctx.set_source_rgb(*col)
        if outline is not None:
            ctx.fill_preserve()
            ctx.set_source_rgba(*outline)
            ctx.set_line_width(outline_w)
            ctx.stroke()
        else:
            ctx.fill()
    ctx.restore()
