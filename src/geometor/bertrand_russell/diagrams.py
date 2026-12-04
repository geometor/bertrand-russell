"""Calibrated Ink-to-Vector ``.euclid-graphic`` SVG reconstructions of all 9 figures in Russell (1897).

Each diagram is calibrated directly in pixel coordinates against the corresponding 300-DPI archival
crop ``resources/foundations_of_geometry/folios/<NNNN>.g1.png`` from the Cambridge University Press
1897 first edition (Harvard College Library witness, Internet Archive ``anessayonfounda01russgoog``),
following the canonical GEOMETOR 5-layer Explorer paint order (``graphics`` → ``highlights`` →
``elements`` → ``points`` → ``labels``), ``--geom-*`` theme tokens, 3-vertex midpoint ``<path>``
segments, and ``#geom-tick-1..3`` equality markers with zero inline ``<script>``.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from pathlib import Path

from geometor.bertrand_russell.concordance import get_repo_root

Point = tuple[float, float]


def _intersect(p1: Point, p2: Point, p3: Point, p4: Point) -> Point:
    """Compute exact intersection of lines ``(p1, p2)`` and ``(p3, p4)``."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-12:
        raise ValueError("Parallel lines do not intersect uniquely.")
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / denom
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / denom
    return (px, py)


def _mid_path(p1: Point, p2: Point) -> str:
    """Return a 3-vertex midpoint SVG path ``M x1 y1 L mx my L x2 y2`` for tick-marker support."""
    mx = (p1[0] + p2[0]) / 2.0
    my = (p1[1] + p2[1]) / 2.0
    return f"M {p1[0]:.2f} {p1[1]:.2f} L {mx:.2f} {my:.2f} L {p2[0]:.2f} {p2[1]:.2f}"


def _extend_line(p1: Point, p2: Point, ext_start: float = 0.0, ext_end: float = 0.0) -> tuple[Point, Point]:
    """Extend segment ``p1 -> p2`` backwards by ``ext_start`` and forwards by ``ext_end`` pixels."""
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    return (
        (p1[0] - ext_start * ux, p1[1] - ext_start * uy),
        (p2[0] + ext_end * ux, p2[1] + ext_end * uy),
    )


def _arrow_head_path(tip: Point, tail: Point, size: float = 16.0, half_angle_deg: float = 28.0) -> str:
    """Return an open chevron arrowhead path at ``tip`` pointing away from ``tail``."""
    dx, dy = tip[0] - tail[0], tip[1] - tail[1]
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return ""
    ux, uy = dx / length, dy / length
    rad = math.radians(half_angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    # Left and right wing vectors pointing backwards from tip
    lx = tip[0] - size * (ux * c - uy * s)
    ly = tip[1] - size * (uy * c + ux * s)
    rx = tip[0] - size * (ux * c + uy * s)
    ry = tip[1] - size * (uy * c - ux * s)
    return f"M {lx:.2f} {ly:.2f} L {tip[0]:.2f} {tip[1]:.2f} L {rx:.2f} {ry:.2f}"


def _euclid_svg_wrap(
    *,
    width: int,
    height: int,
    folio: str,
    title: str,
    stroke_w: float,
    font_size: float,
    point_r: float,
    graphics_layer: str = "",
    highlights_layer: str = "",
    elements_layer: str = "",
    points_layer: str = "",
    labels_layer: str = "",
    dash_array: str = "8, 6",
    dot_array: str = "4, 6",
) -> str:
    """Wrap the 5 canonical Explorer layers in the unified ``.euclid-graphic`` SVG contract."""
    tick_h = max(4.5, stroke_w * 2.4)
    tick_sep = max(2.2, stroke_w * 1.1)
    tick_vb = math.ceil(tick_h + 4)
    tick_sz = tick_vb * 2
    sub_fs = round(font_size * 0.72, 1)
    sw_aux = round(stroke_w * 0.88, 2)
    sw_tick = round(max(1.8, stroke_w * 0.8), 2)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" class="geometor-svg euclid-graphic" data-coord-space="pixel" data-graphic-id="{folio}.g1" data-folio="{folio}" data-graphic="g1" role="img" aria-label="{title}">
  <title>{title}</title>
  <style>
    :root {{
      --geom-fg: #18181b;
      --geom-bg: transparent;
      --geom-point-stroke: #ffffff;
      --geom-poly-fill: #000000;
      --geom-accent: #c88a1e;
      --geom-assert: #16a34a;
      --geom-coincide: #2563eb;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --geom-fg: #d6cfc5;
        --geom-bg: transparent;
        --geom-point-stroke: #1e1e20;
        --geom-poly-fill: #d6cfc5;
        --geom-accent: #e8b85a;
        --geom-assert: #5ec27e;
        --geom-coincide: #60a5fa;
      }}
    }}
    .euclid-graphic {{
      font-family: "Libertinus Serif", "STIX Two Text", "Fira Sans Condensed", Georgia, serif;
      background-color: var(--geom-bg);
    }}
    .geom-line, .geom-circle, .geom-ellipse, .geom-curve, .geom-arc {{
      stroke: var(--geom-fg);
      stroke-width: {stroke_w:.2f};
      stroke-linecap: round;
      stroke-linejoin: round;
      fill: none;
      transition: stroke 0.15s, stroke-width 0.15s;
    }}
    .geom-dashed, .geom-aux {{
      stroke: var(--geom-fg);
      stroke-width: {sw_aux:.2f};
      stroke-dasharray: {dash_array};
      stroke-linecap: round;
      stroke-linejoin: round;
      fill: none;
      transition: stroke 0.15s, stroke-width 0.15s;
    }}
    .geom-dotted, .geom-arc-dotted {{
      stroke: var(--geom-fg);
      stroke-width: {sw_aux:.2f};
      stroke-dasharray: {dot_array};
      stroke-linecap: round;
      stroke-linejoin: round;
      fill: none;
      transition: stroke 0.15s, stroke-width 0.15s;
    }}
    .geom-tick {{
      stroke: var(--geom-fg);
      stroke-width: {sw_aux:.2f};
      stroke-linecap: round;
      fill: none;
    }}
    .geom-tick-mark {{
      stroke: var(--geom-assert);
      stroke-width: {sw_tick:.2f};
      stroke-linecap: round;
      fill: none;
    }}
    .geom-polygon {{
      fill: var(--geom-poly-fill);
      fill-opacity: 0.04;
      stroke: none;
      transition: fill-opacity 0.15s, stroke 0.15s;
    }}
    .geom-point {{
      fill: var(--geom-fg);
      stroke: var(--geom-point-stroke);
      stroke-width: 1.5;
      transition: fill 0.15s, r 0.15s;
    }}
    .geom-label {{
      font-family: "Libertinus Serif", "STIX Two Text", Georgia, serif;
      font-size: {font_size:.1f}px;
      font-weight: 700;
      font-style: italic;
      fill: var(--geom-fg);
      user-select: none;
    }}
    .geom-label-roman {{
      font-family: "Libertinus Serif", "STIX Two Text", Georgia, serif;
      font-size: {font_size:.1f}px;
      font-weight: 700;
      font-style: normal;
      fill: var(--geom-fg);
      user-select: none;
    }}
    .geom-label-sub {{
      font-size: {sub_fs:.1f}px;
      font-style: italic;
    }}
    .geom-overlay {{
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.12s ease;
    }}
    [data-ref]:hover, .highlight, .geom-highlight-active {{
      opacity: 1 !important;
      stroke: var(--geom-accent) !important;
      cursor: pointer;
    }}
    text[data-ref]:hover, text.highlight, text.geom-highlight-active, text.geom-highlight-secondary, text.geom-highlight-active *, text.geom-highlight-secondary * {{
      opacity: 1 !important;
      fill: var(--geom-accent) !important;
      stroke: none !important;
    }}
    .geom-point:hover, .geom-point.highlight, circle.geom-point.geom-highlight-active {{
      opacity: 1 !important;
      fill: var(--geom-accent) !important;
      stroke: none !important;
    }}
    .geom-polygon:hover, .geom-polygon.highlight, polygon.geom-highlight-active {{
      opacity: 1 !important;
      fill-opacity: 0.22 !important;
      fill: var(--geom-accent) !important;
      stroke: var(--geom-accent) !important;
    }}
    .geom-assert-active {{
      opacity: 1 !important;
      stroke: var(--geom-assert) !important;
    }}
    text.geom-assert-active, text.geom-assert-secondary {{
      opacity: 1 !important;
      fill: var(--geom-assert) !important;
      stroke: none !important;
    }}
    circle.geom-point.geom-assert-active {{
      opacity: 1 !important;
      fill: var(--geom-assert) !important;
      stroke: none !important;
    }}
    path.geom-assert-active.geom-tick-1 {{ marker-mid: url(#geom-tick-1); }}
    path.geom-assert-active.geom-tick-2 {{ marker-mid: url(#geom-tick-2); }}
    path.geom-assert-active.geom-tick-3 {{ marker-mid: url(#geom-tick-3); }}
  </style>
  <defs>
    <marker id="geom-tick-1" viewBox="-{tick_vb} -{tick_vb} {tick_sz} {tick_sz}" refX="0" refY="0" markerWidth="{tick_sz}" markerHeight="{tick_sz}" markerUnits="userSpaceOnUse" orient="auto">
      <line x1="0" y1="-{tick_h:.1f}" x2="0" y2="{tick_h:.1f}" class="geom-tick-mark" />
    </marker>
    <marker id="geom-tick-2" viewBox="-{tick_vb} -{tick_vb} {tick_sz} {tick_sz}" refX="0" refY="0" markerWidth="{tick_sz}" markerHeight="{tick_sz}" markerUnits="userSpaceOnUse" orient="auto">
      <line x1="-{tick_sep:.1f}" y1="-{tick_h:.1f}" x2="-{tick_sep:.1f}" y2="{tick_h:.1f}" class="geom-tick-mark" />
      <line x1="{tick_sep:.1f}" y1="-{tick_h:.1f}" x2="{tick_sep:.1f}" y2="{tick_h:.1f}" class="geom-tick-mark" />
    </marker>
    <marker id="geom-tick-3" viewBox="-{tick_vb} -{tick_vb} {tick_sz} {tick_sz}" refX="0" refY="0" markerWidth="{tick_sz}" markerHeight="{tick_sz}" markerUnits="userSpaceOnUse" orient="auto">
      <line x1="-{tick_sep * 1.8:.1f}" y1="-{tick_h:.1f}" x2="-{tick_sep * 1.8:.1f}" y2="{tick_h:.1f}" class="geom-tick-mark" />
      <line x1="0" y1="-{tick_h:.1f}" x2="0" y2="{tick_h:.1f}" class="geom-tick-mark" />
      <line x1="{tick_sep * 1.8:.1f}" y1="-{tick_h:.1f}" x2="{tick_sep * 1.8:.1f}" y2="{tick_h:.1f}" class="geom-tick-mark" />
    </marker>
  </defs>
  <g data-layer="graphics" id="graphics">
{graphics_layer}  </g>
  <g data-layer="highlights" id="highlights" style="pointer-events: none;">
{highlights_layer}  </g>
  <g data-layer="elements" id="elements">
{elements_layer}  </g>
  <g data-layer="points" id="points">
{points_layer}  </g>
  <g data-layer="labels" id="labels">
{labels_layer}  </g>
</svg>
"""


def _seg(el_id: str, ref: str, p1: Point, p2: Point, cls: str = "geom-line") -> str:
    return f'    <path id="{el_id}" data-ref="{ref}" data-type="segment" class="{cls}" d="{_mid_path(p1, p2)}" />\n'


def _hl_seg(el_id: str, ref: str, p1: Point, p2: Point, cls: str = "geom-line") -> str:
    return f'    <path id="{el_id}" data-ref="{ref}" class="{cls} geom-overlay" d="{_mid_path(p1, p2)}" />\n'


def _pt(el_id: str, ref: str, p: Point, r: float) -> str:
    return f'    <circle id="{el_id}" data-ref="{ref}" data-type="point" cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r:.2f}" class="geom-point" />\n'


def _lbl(
    el_id: str,
    ref: str,
    x: float,
    y: float,
    text: str,
    *,
    cls: str = "geom-label",
    anchor: str = "middle",
) -> str:
    return f'    <text id="{el_id}" data-ref="{ref}" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" class="{cls}">{text}</text>\n'


def _fig_01_p021() -> str:
    """Folio 0045 (p. 21, § 22): Pencil of 5 geodesic direction arrows from a common point."""
    origin = (18.5, 93.0)
    rays = [
        ("R1", "/ O R1 /", (436.0, 31.5), "d′x<tspan dy=\"6\" class=\"geom-label-sub\">i</tspan>", (446.0, 40.0)),
        ("R2", "/ O R2 /", (365.0, 99.0), "", (0.0, 0.0)),
        (
            "R3",
            "/ O R3 /",
            (242.0, 214.0),
            "λ′d′x<tspan dy=\"6\" class=\"geom-label-sub\">i</tspan><tspan dy=\"-6\"> + λ″d″x</tspan><tspan dy=\"6\" class=\"geom-label-sub\">i</tspan>",
            (248.0, 229.0),
        ),
        ("R4", "/ O R4 /", (201.0, 271.0), "", (0.0, 0.0)),
        ("R5", "/ O R5 /", (127.0, 315.0), "d″x<tspan dy=\"6\" class=\"geom-label-sub\">i</tspan>", (138.0, 318.0)),
    ]
    graphics = ""
    highlights = ""
    elements = ""
    labels = ""
    for rid, ref, tip, label_svg, (lx, ly) in rays:
        graphics += _seg(f"el-ray-{rid}", ref, origin, tip, "geom-line")
        highlights += _hl_seg(f"hl-ray-{rid}", ref, origin, tip, "geom-line")
        arr_d = _arrow_head_path(tip, origin, size=24.0, half_angle_deg=26.0)
        elements += f'    <path id="el-arr-{rid}" data-ref="{ref}" class="geom-line" d="{arr_d}" />\n'
        highlights += f'    <path id="hl-arr-{rid}" data-ref="{ref}" class="geom-line geom-overlay" d="{arr_d}" />\n'
        if label_svg:
            labels += _lbl(f"lbl-{rid}", ref, lx, ly, label_svg, anchor="start")
    points = _pt("el-pt-O", "O", origin, 4.0)
    return _euclid_svg_wrap(
        width=513,
        height=347,
        folio="0045",
        title="Singly infinite pencil of geodesics dx_i = lambda' d'x_i + lambda'' d''x_i (p. 21, § 22)",
        stroke_w=4.5,
        font_size=28.0,
        point_r=4.0,
        graphics_layer=graphics,
        highlights_layer=highlights,
        elements_layer=elements,
        points_layer=points,
        labels_layer=labels,
    )


def _fig_02_p041() -> str:
    """Folio 0065 (p. 41, § 40): Two stacked oriented ovals illustrating reversal on the elliptic plane."""
    # Top oval: clockwise arrow near top-left; Bottom oval: counterclockwise arrow near top-left
    cx1, cy1, rx1, ry1 = 109.5, 65.5, 88.5, 45.5
    cx2, cy2, rx2, ry2 = 106.5, 173.5, 88.0, 45.5
    # Arrowhead on top oval near angle ~238 deg (top-left), pointing clockwise (toward +x, -y)
    t1 = math.radians(238.0)
    tip1 = (cx1 + rx1 * math.cos(t1), cy1 + ry1 * math.sin(t1))
    tail1 = (tip1[0] - (-rx1 * math.sin(t1)) * 0.2, tip1[1] - (ry1 * math.cos(t1)) * 0.2)
    arr1 = _arrow_head_path(tip1, tail1, size=18.0, half_angle_deg=28.0)

    # Bottom oval near angle ~226 deg (top-left), pointing counterclockwise (opposite tangent)
    t2 = math.radians(226.0)
    tip2 = (cx2 + rx2 * math.cos(t2), cy2 + ry2 * math.sin(t2))
    tail2 = (tip2[0] + (-rx2 * math.sin(t2)) * 0.2, tip2[1] + (ry2 * math.cos(t2)) * 0.2)
    arr2 = _arrow_head_path(tip2, tail2, size=18.0, half_angle_deg=28.0)

    elements = (
        f'    <ellipse id="el-oval-1" data-ref="( C1 )" data-type="circle" cx="{cx1:.1f}" cy="{cy1:.1f}" rx="{rx1:.1f}" ry="{ry1:.1f}" class="geom-ellipse" />\n'
        f'    <path id="el-arr-1" data-ref="( C1 )" class="geom-line" d="{arr1}" />\n'
        f'    <ellipse id="el-oval-2" data-ref="( C2 )" data-type="circle" cx="{cx2:.1f}" cy="{cy2:.1f}" rx="{rx2:.1f}" ry="{ry2:.1f}" class="geom-ellipse" />\n'
        f'    <path id="el-arr-2" data-ref="( C2 )" class="geom-line" d="{arr2}" />\n'
    )
    highlights = (
        f'    <ellipse id="hl-oval-1" data-ref="( C1 )" cx="{cx1:.1f}" cy="{cy1:.1f}" rx="{rx1:.1f}" ry="{ry1:.1f}" class="geom-ellipse geom-overlay" />\n'
        f'    <path id="hl-arr-1" data-ref="( C1 )" class="geom-line geom-overlay" d="{arr1}" />\n'
        f'    <ellipse id="hl-oval-2" data-ref="( C2 )" cx="{cx2:.1f}" cy="{cy2:.1f}" rx="{rx2:.1f}" ry="{ry2:.1f}" class="geom-ellipse geom-overlay" />\n'
        f'    <path id="hl-arr-2" data-ref="( C2 )" class="geom-line geom-overlay" d="{arr2}" />\n'
    )
    return _euclid_svg_wrap(
        width=264,
        height=247,
        folio="0065",
        title="Small oriented circle before and after moving once round the elliptic plane (p. 41, § 40)",
        stroke_w=4.8,
        font_size=22.0,
        point_r=3.5,
        highlights_layer=highlights,
        elements_layer=elements,
    )


def _fig_03_p099() -> str:
    """Folio 0123 (p. 99, § 91): Lotze's definition of parallel straight lines aα and bβ."""
    a = (244.5, 46.5)
    alpha = (568.5, 46.5)
    b = (138.0, 343.0)
    beta = (468.5, 343.0)
    top_l, top_r = (58.0, 46.5), (733.0, 46.5)
    bot_l, bot_r = (16.0, 343.0), (752.0, 343.0)

    graphics = (
        f'    <polygon id="el-para" data-ref="&lt; a alpha beta b &gt;" data-type="polygon" points="{a[0]:.1f},{a[1]:.1f} {alpha[0]:.1f},{alpha[1]:.1f} {beta[0]:.1f},{beta[1]:.1f} {b[0]:.1f},{b[1]:.1f}" class="geom-polygon" />\n'
        + _seg("el-seg-aa", "/ a alpha /", a, alpha)
        + _seg("el-seg-bb", "/ b beta /", b, beta)
        + _seg("el-seg-ab", "/ a b /", a, b)
        + _seg("el-seg-albe", "/ alpha beta /", alpha, beta)
    )
    elements = (
        _seg("el-line-top", "[ a alpha ]", top_l, top_r)
        + _seg("el-line-bot", "[ b beta ]", bot_l, bot_r)
    )
    highlights = (
        f'    <polygon id="hl-para" data-ref="&lt; a alpha beta b &gt;" points="{a[0]:.1f},{a[1]:.1f} {alpha[0]:.1f},{alpha[1]:.1f} {beta[0]:.1f},{beta[1]:.1f} {b[0]:.1f},{b[1]:.1f}" class="geom-polygon geom-overlay" />\n'
        + _hl_seg("hl-line-top", "[ a alpha ]", top_l, top_r)
        + _hl_seg("hl-line-bot", "[ b beta ]", bot_l, bot_r)
        + _hl_seg("hl-seg-aa", "/ a alpha /", a, alpha)
        + _hl_seg("hl-seg-bb", "/ b beta /", b, beta)
        + _hl_seg("hl-seg-ab", "/ a b /", a, b)
        + _hl_seg("hl-seg-albe", "/ alpha beta /", alpha, beta)
    )
    points = (
        _pt("el-pt-a", "a", a, 4.5)
        + _pt("el-pt-alpha", "alpha", alpha, 4.5)
        + _pt("el-pt-b", "b", b, 4.5)
        + _pt("el-pt-beta", "beta", beta, 4.5)
    )
    labels = (
        _lbl("lbl-a", "a", a[0] + 6, a[1] - 12, "a")
        + _lbl("lbl-alpha", "alpha", alpha[0] + 8, alpha[1] - 12, "α")
        + _lbl("lbl-b", "b", b[0] - 4, b[1] + 32, "b")
        + _lbl("lbl-beta", "beta", beta[0] - 8, beta[1] + 32, "β")
    )
    return _euclid_svg_wrap(
        width=788,
        height=394,
        folio="0123",
        title="Lotze's definition of parallel straight lines aα and bβ (p. 99, § 91)",
        stroke_w=5.0,
        font_size=30.0,
        point_r=4.5,
        graphics_layer=graphics,
        highlights_layer=highlights,
        elements_layer=elements,
        points_layer=points,
        labels_layer=labels,
    )


def _fig_04_p101() -> str:
    """Folio 0125 (p. 101, § 93): Lotze's Sphereland globe with poles N, S, equator EW, meridian NBS."""
    cx, cy, r = 195.5, 189.0, 148.5
    n_pt = (cx + 2.0, cy - r)
    s_pt = (cx - 2.0, cy + r)
    w_pt = (cx - r, cy)
    e_pt = (cx + r, cy)
    # Front equator arc curving downward through (cx, cy + 44.5)
    eq_d = f"M {w_pt[0]:.1f} {w_pt[1]:.1f} A {r:.1f} 48.0 0 0 0 {e_pt[0]:.1f} {e_pt[1]:.1f}"
    # Front solid meridian NBS curving left to x=149 at mid-y
    mer_front_d = f"M {n_pt[0]:.1f} {n_pt[1]:.1f} A 48.0 {r:.1f} 0 0 0 {s_pt[0]:.1f} {s_pt[1]:.1f}"
    # Back dotted meridian curving right to x=243 at mid-y
    mer_back_d = f"M {n_pt[0]:.1f} {n_pt[1]:.1f} A 46.0 {r:.1f} 0 0 1 {s_pt[0]:.1f} {s_pt[1]:.1f}"

    # Points a and B along front meridian (x = cx - 48*sin(u), y = cy - r*cos(u))
    # u=0 at N, u=pi at S
    def front_mer(u: float) -> Point:
        return (cx - 48.0 * math.sin(u), cy - r * math.cos(u))

    def back_mer(u: float) -> Point:
        return (cx + 46.0 * math.sin(u), cy - r * math.cos(u))

    pt_a = front_mer(0.68)
    pt_b = front_mer(1.38)
    # Two downward arrows on front meridian (u=1.60, u=2.35) and two upward arrows on back meridian (u=1.55, u=2.30)
    arr_f1 = _arrow_head_path(front_mer(1.66), front_mer(1.45), size=16.0, half_angle_deg=28.0)
    arr_f2 = _arrow_head_path(front_mer(2.38), front_mer(2.15), size=16.0, half_angle_deg=28.0)
    arr_b1 = _arrow_head_path(back_mer(1.48), back_mer(1.70), size=16.0, half_angle_deg=28.0)
    arr_b2 = _arrow_head_path(back_mer(2.18), back_mer(2.40), size=16.0, half_angle_deg=28.0)

    elements = (
        f'    <circle id="el-sphere" data-ref="( N S )" data-aliases="( E W )" data-type="circle" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" class="geom-circle" />\n'
        f'    <path id="el-equator" data-ref="/ E W /" data-aliases="EW" class="geom-arc" d="{eq_d}" />\n'
        f'    <path id="el-mer-front" data-ref="/ N B S /" data-aliases="NBS" class="geom-arc" d="{mer_front_d}" />\n'
        f'    <path id="el-mer-back" data-ref="/ N S /" class="geom-arc-dotted" d="{mer_back_d}" />\n'
        f'    <path id="el-arr-f1" data-ref="/ N B S /" class="geom-line" d="{arr_f1}" />\n'
        f'    <path id="el-arr-f2" data-ref="/ N B S /" class="geom-line" d="{arr_f2}" />\n'
        f'    <path id="el-arr-b1" data-ref="/ N S /" class="geom-line" d="{arr_b1}" />\n'
        f'    <path id="el-arr-b2" data-ref="/ N S /" class="geom-line" d="{arr_b2}" />\n'
    )
    highlights = (
        f'    <circle id="hl-sphere" data-ref="( N S )" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" class="geom-circle geom-overlay" />\n'
        f'    <path id="hl-equator" data-ref="/ E W /" class="geom-arc geom-overlay" d="{eq_d}" />\n'
        f'    <path id="hl-mer-front" data-ref="/ N B S /" class="geom-arc geom-overlay" d="{mer_front_d}" />\n'
    )
    points = (
        _pt("el-pt-N", "N", n_pt, 4.0)
        + _pt("el-pt-S", "S", s_pt, 4.0)
        + _pt("el-pt-W", "W", w_pt, 4.0)
        + _pt("el-pt-E", "E", e_pt, 4.0)
        + _pt("el-pt-a", "a", pt_a, 4.2)
        + _pt("el-pt-B", "B", pt_b, 4.2)
    )
    labels = (
        _lbl("lbl-N", "N", n_pt[0] + 4, n_pt[1] - 10, "N", cls="geom-label-roman")
        + _lbl("lbl-S", "S", s_pt[0] - 2, s_pt[1] + 28, "S", cls="geom-label-roman")
        + _lbl("lbl-W", "W", w_pt[0] - 22, w_pt[1] + 6, "W", cls="geom-label-roman")
        + _lbl("lbl-E", "E", e_pt[0] + 18, e_pt[1] + 8, "E", cls="geom-label-roman")
        + _lbl("lbl-a", "a", pt_a[0] - 18, pt_a[1] + 8, "a")
        + _lbl("lbl-B", "B", pt_b[0] - 18, pt_b[1] + 8, "B", cls="geom-label-roman")
    )
    return _euclid_svg_wrap(
        width=384,
        height=383,
        folio="0125",
        title="Lotze's Sphereland globe with poles N, S, equator EW, and meridian NBS (p. 101, § 93)",
        stroke_w=4.4,
        font_size=24.0,
        point_r=4.0,
        highlights_layer=highlights,
        elements_layer=elements,
        points_layer=points,
        labels_layer=labels,
        dot_array="5, 7",
    )


def _fig_05_p106() -> str:
    """Folio 0130 (p. 106, § 95): Lotze's perpendicular OY to x-axis OX via equidistant points ±mx."""
    o = (352.0, 420.0)
    ox_l, ox_r = (16.0, 420.0), (813.0, 420.0)
    y_top = (352.0, 38.0)
    y_pt = (352.0, 102.0)
    mx_neg = (236.5, 420.0)
    mx_pos = (463.0, 420.0)

    arr_l = _arrow_head_path(mx_neg, y_pt, size=18.0, half_angle_deg=26.0)
    arr_r = _arrow_head_path(mx_pos, y_pt, size=18.0, half_angle_deg=26.0)

    graphics = (
        f'    <polygon id="el-tri" data-ref="&lt; y M1 M2 &gt;" data-type="polygon" points="{y_pt[0]:.1f},{y_pt[1]:.1f} {mx_neg[0]:.1f},{mx_neg[1]:.1f} {mx_pos[0]:.1f},{mx_pos[1]:.1f}" class="geom-polygon" />\n'
        + _seg("el-seg-ym1", "/ y M1 /", y_pt, mx_neg)
        + _seg("el-seg-ym2", "/ y M2 /", y_pt, mx_pos)
        + _seg("el-seg-oy", "/ O Y /", o, y_top)
        + _seg("el-seg-ox", "/ O X /", o, ox_r)
    )
    elements = (
        _seg("el-line-ox", "[ O X ]", ox_l, ox_r)
        + f'    <path id="el-arr-l" data-ref="/ y M1 /" class="geom-line" d="{arr_l}" />\n'
        + f'    <path id="el-arr-r" data-ref="/ y M2 /" class="geom-line" d="{arr_r}" />\n'
    )
    highlights = (
        _hl_seg("hl-line-ox", "[ O X ]", ox_l, ox_r)
        + _hl_seg("hl-seg-ox", "/ O X /", o, ox_r)
        + _hl_seg("hl-seg-oy", "/ O Y /", o, y_top)
        + _hl_seg("hl-seg-ym1", "/ y M1 /", y_pt, mx_neg)
        + _hl_seg("hl-seg-ym2", "/ y M2 /", y_pt, mx_pos)
    )
    points = (
        _pt("el-pt-O", "O", o, 4.5)
        + _pt("el-pt-y", "y", y_pt, 4.5)
        + _pt("el-pt-M1", "M1", mx_neg, 4.5)
        + _pt("el-pt-M2", "M2", mx_pos, 4.5)
    )
    labels = (
        _lbl("lbl-O", "O", o[0], o[1] + 32, "O", cls="geom-label-roman")
        + _lbl("lbl-X", "X", ox_r[0] - 8, ox_r[1] + 32, "X", cls="geom-label-roman")
        + _lbl("lbl-Y", "Y", y_top[0], y_top[1] - 10, "Y", cls="geom-label-roman")
        + _lbl("lbl-y", "y", y_pt[0] - 18, y_pt[1] + 8, "y")
        + _lbl("lbl-M1", "M1", mx_neg[0], mx_neg[1] + 32, "−mx")
        + _lbl("lbl-M2", "M2", mx_pos[0], mx_pos[1] + 32, "+mx")
    )
    return _euclid_svg_wrap(
        width=832,
        height=469,
        folio="0130",
        title="Lotze's perpendicular OY to x-axis OX via equidistant points −mx and +mx (p. 106, § 95)",
        stroke_w=5.0,
        font_size=28.0,
        point_r=4.5,
        graphics_layer=graphics,
        highlights_layer=highlights,
        elements_layer=elements,
        points_layer=points,
        labels_layer=labels,
    )


def _fig_06_p123() -> str:
    """Folio 0147 (p. 123, § 111): Central projection of collinear points from O preserving anharmonic ratio."""
    # Exact concurrency at O=(325.1, 50.1), 4 rays & 3 transversals fitted to 0147.g1.png
    o = (325.1, 50.1)
    ray_ends = [
        (67.0, 468.5),    # ray through a, a', a''
        (225.5, 497.5),   # ray through b, b', b''
        (504.0, 555.5),   # ray through c, c', c''
        (776.5, 466.0),   # ray through d, d', d''
    ]
    # 3 transversals matching Hough lines L3, L1, L0
    t1_l, t1_r = (69.0, 257.1), (643.6, 81.4)
    t2_l, t2_r = (33.0, 310.6), (772.0, 265.4)
    t3_l, t3_r = (20.1, 366.1), (780.7, 432.7)

    pts1 = [_intersect(o, r, t1_l, t1_r) for r in ray_ends]
    pts2 = [_intersect(o, r, t2_l, t2_r) for r in ray_ends]
    pts3 = [_intersect(o, r, t3_l, t3_r) for r in ray_ends]

    elements = ""
    highlights = ""
    ray_ids = ["a", "b", "c", "d"]
    for rid, rend in zip(ray_ids, ray_ends, strict=True):
        elements += _seg(f"el-ray-O{rid}", f"[ O {rid} ]", o, rend)
        highlights += _hl_seg(f"hl-ray-O{rid}", f"[ O {rid} ]", o, rend)

    trans_specs = [
        ("t1", "[ a d ]", t1_l, t1_r),
        ("t2", "[ a1 d1 ]", t2_l, t2_r),
        ("t3", "[ a2 d2 ]", t3_l, t3_r),
    ]
    for tid, ref, p1, p2 in trans_specs:
        elements += _seg(f"el-{tid}", ref, p1, p2)
        highlights += _hl_seg(f"hl-{tid}", ref, p1, p2)

    points = _pt("el-pt-O", "O", o, 4.8)
    labels = _lbl("lbl-O", "O", o[0] + 2, o[1] - 16, "O", cls="geom-label-roman")

    row_defs = [
        (pts1, ("a", "b", "c", "d"), ("a", "b", "c", "d"), (-14, -10, 14, 12), (-10, -10, -12, -12)),
        (pts2, ("a1", "b1", "c1", "d1"), ("a′", "b′", "c′", "d′"), (-14, -14, 16, 16), (-10, -12, -12, -12)),
        (pts3, ("a2", "b2", "c2", "d2"), ("a″", "b″", "c″", "d″"), (-18, -16, 20, 16), (-12, -12, -12, -14)),
    ]
    for pts, refs, glyphs, dxs, dys in row_defs:
        for pt, ref, gl, dx, dy in zip(pts, refs, glyphs, dxs, dys, strict=True):
            points += _pt(f"el-pt-{ref}", ref, pt, 4.2)
            labels += _lbl(f"lbl-{ref}", ref, pt[0] + dx, pt[1] + dy, gl)

    return _euclid_svg_wrap(
        width=802,
        height=593,
        folio="0147",
        title="Central projection of collinear ranges abcd, a′b′c′d′, a″b″c″d″ from O (p. 123, § 111)",
        stroke_w=5.0,
        font_size=28.0,
        point_r=4.5,
        highlights_layer=highlights,
        elements_layer=elements,
        points_layer=points,
        labels_layer=labels,
    )


def _fig_07_p124() -> str:
    """Folio 0148 (p. 124, § 113): Collinear harmonic range a, b, c, d with tick marks."""
    y = 55.0
    pts = [
        ("a", (25.5, y)),
        ("b", (340.0, y)),
        ("c", (503.5, y)),
        ("d", (917.0, y)),
    ]
    a, b, c, d = (p for _, p in pts)
    graphics = (
        _seg("el-seg-ab", "/ a b /", a, b)
        + _seg("el-seg-bc", "/ b c /", b, c)
        + _seg("el-seg-cd", "/ c d /", c, d)
        + _seg("el-seg-ac", "/ a c /", a, c)
        + _seg("el-seg-ad", "/ a d /", a, d)
    )
    elements = _seg("el-line-ad", "[ a d ]", a, d)
    for nm, (px, py) in pts:
        elements += f'    <path id="el-tick-{nm}" data-ref="{nm}" class="geom-tick" d="M {px:.1f} {py - 9:.1f} L {px:.1f} {py + 10:.1f}" />\n'
    highlights = (
        _hl_seg("hl-seg-ab", "/ a b /", a, b)
        + _hl_seg("hl-seg-bc", "/ b c /", b, c)
        + _hl_seg("hl-seg-cd", "/ c d /", c, d)
        + _hl_seg("hl-seg-ac", "/ a c /", a, c)
        + _hl_seg("hl-seg-ad", "/ a d /", a, d)
    )
    points = "".join(_pt(f"el-pt-{nm}", nm, pt, 4.0) for nm, pt in pts)
    labels = "".join(_lbl(f"lbl-{nm}", nm, pt[0], pt[1] - 18, nm) for nm, pt in pts)
    return _euclid_svg_wrap(
        width=944,
        height=100,
        folio="0148",
        title="Harmonic range of four collinear points a, b, c, d (p. 124, § 113)",
        stroke_w=5.0,
        font_size=28.0,
        point_r=4.0,
        graphics_layer=graphics,
        highlights_layer=highlights,
        elements_layer=elements,
        points_layer=points,
        labels_layer=labels,
    )


def _fig_08_p125() -> str:
    """Folio 0149 (p. 125, § 113): Von Staudt's Complete Quadrilateral Construction (100% projective)."""
    # Anchor points from 1897 woodcut; Q, R, C, S, T derived by exact projective incidence!
    a = (19.2, 426.0)
    b = (473.0, 426.0)
    d = (1047.4, 426.0)
    o = (770.6, 45.0)
    p = (889.7, 209.0)

    q = _intersect(a, p, o, b)
    r = _intersect(d, q, b, p)
    c = _intersect(o, r, a, d)
    t = _intersect(d, q, o, a)
    s = _intersect(a, r, o, d)

    solid_segs = [
        ("AD", "/ A D /", a, d),
        ("OB", "/ O B /", o, b),
        ("OD", "/ O D /", o, d),
        ("AP", "/ A P /", a, p),
        ("DQ", "/ D Q /", d, q),
        ("BP", "/ B P /", b, p),
        ("OC", "/ O C /", o, c),
    ]
    dotted_segs = [
        ("OA", "/ O A /", o, a),
        ("QT", "/ Q T /", q, t),
        ("AS", "/ A S /", a, s),
    ]

    graphics = (
        f'    <polygon id="el-quad" data-ref="&lt; O P R Q &gt;" data-type="polygon" points="{o[0]:.1f},{o[1]:.1f} {p[0]:.1f},{p[1]:.1f} {r[0]:.1f},{r[1]:.1f} {q[0]:.1f},{q[1]:.1f}" class="geom-polygon" />\n'
        + _seg("el-seg-AB", "/ A B /", a, b)
        + _seg("el-seg-BC", "/ B C /", b, c)
        + _seg("el-seg-CD", "/ C D /", c, d)
    )
    elements = ""
    highlights = (
        f'    <polygon id="hl-quad" data-ref="&lt; O P R Q &gt;" points="{o[0]:.1f},{o[1]:.1f} {p[0]:.1f},{p[1]:.1f} {r[0]:.1f},{r[1]:.1f} {q[0]:.1f},{q[1]:.1f}" class="geom-polygon geom-overlay" />\n'
        + _hl_seg("hl-seg-AB", "/ A B /", a, b)
        + _hl_seg("hl-seg-BC", "/ B C /", b, c)
        + _hl_seg("hl-seg-CD", "/ C D /", c, d)
        + _hl_seg("hl-seg-DRQ", "/ D T /", d, t)
    )
    for sid, ref, p1, p2 in solid_segs:
        elements += _seg(f"el-seg-{sid}", ref, p1, p2, "geom-line")
        highlights += _hl_seg(f"hl-seg-{sid}", ref, p1, p2, "geom-line")
    for sid, ref, p1, p2 in dotted_segs:
        elements += _seg(f"el-seg-{sid}", ref, p1, p2, "geom-dotted")
        highlights += _hl_seg(f"hl-seg-{sid}", ref, p1, p2, "geom-dotted")

    pts_spec = [
        ("A", a, (4, 30)),
        ("B", b, (-10, 30)),
        ("C", c, (-6, 30)),
        ("D", d, (4, 30)),
        ("O", o, (6, -12)),
        ("P", p, (20, 6)),
        ("Q", q, (-14, -14)),
        ("R", r, (14, 24)),
        ("S", s, (22, 6)),
        ("T", t, (-6, -16)),
    ]
    points = ""
    labels = ""
    for nm, pt, (dx, dy) in pts_spec:
        points += _pt(f"el-pt-{nm}", nm, pt, 4.8)
        labels += _lbl(f"lbl-{nm}", nm, pt[0] + dx, pt[1] + dy, nm, cls="geom-label-roman")

    return _euclid_svg_wrap(
        width=1137,
        height=471,
        folio="0149",
        title="Von Staudt's Complete Quadrilateral Construction of harmonic fourth C to A with respect to B, D (p. 125, § 113)",
        stroke_w=4.8,
        font_size=28.0,
        point_r=4.8,
        graphics_layer=graphics,
        highlights_layer=highlights,
        elements_layer=elements,
        points_layer=points,
        labels_layer=labels,
        dot_array="5, 7",
    )


def _fig_09_p145() -> str:
    """Folio 0169 (p. 145, § 138 n. 144): Projective construction of the plane from triad O, P, Q."""
    # Exact concurrency at O=(655.7, 41.0), 2 solid rays, 2 dotted rays, 2 transversals PQ and pq
    o = (655.7, 41.0)
    # Transversal 1 (PQ): nearly horizontal L4 (deg=91.0, rho=320.0)
    t1_l, t1_r = (136.0, 322.4), (885.0, 335.5)
    # Transversal 2 (pq): sloping down-right L1 (deg=105.5, rho=548.0)
    t2_l, t2_r = (21.6, 574.7), (923.9, 824.9)

    # 4 ray direction endpoints matching L0, L3, L5, L2
    r_p_end = (36.8, 705.4)
    r_p1_end = (220.1, 752.7)
    r_q1_end = (571.4, 839.7)
    r_q_end = (749.6, 932.9)

    p_cap = _intersect(o, r_p_end, t1_l, t1_r)
    p1_cap = _intersect(o, r_p1_end, t1_l, t1_r)
    q1_cap = _intersect(o, r_q1_end, t1_l, t1_r)
    q_cap = _intersect(o, r_q_end, t1_l, t1_r)

    p_sm = _intersect(o, r_p_end, t2_l, t2_r)
    p1_sm = _intersect(o, r_p1_end, t2_l, t2_r)
    q1_sm = _intersect(o, r_q1_end, t2_l, t2_r)
    q_sm = _intersect(o, r_q_end, t2_l, t2_r)

    graphics = (
        f'    <polygon id="el-tri-OPQ" data-ref="&lt; O P Q &gt;" data-type="polygon" points="{o[0]:.1f},{o[1]:.1f} {p_cap[0]:.1f},{p_cap[1]:.1f} {q_cap[0]:.1f},{q_cap[1]:.1f}" class="geom-polygon" />\n'
        + _seg("el-seg-PQ", "/ P Q /", p_cap, q_cap)
        + _seg("el-seg-pq", "/ p q /", p_sm, q_sm)
    )
    elements = (
        _seg("el-ray-OP", "[ O P ]", o, r_p_end, "geom-line")
        + _seg("el-ray-OQ", "[ O Q ]", o, r_q_end, "geom-line")
        + _seg("el-ray-OP1", "[ O P1 ]", o, r_p1_end, "geom-dotted")
        + _seg("el-ray-OQ1", "[ O Q1 ]", o, r_q1_end, "geom-dotted")
        + _seg("el-line-PQ", "[ P Q ]", t1_l, t1_r, "geom-line")
        + _seg("el-line-pq", "[ p q ]", t2_l, t2_r, "geom-line")
    )
    highlights = (
        f'    <polygon id="hl-tri-OPQ" data-ref="&lt; O P Q &gt;" points="{o[0]:.1f},{o[1]:.1f} {p_cap[0]:.1f},{p_cap[1]:.1f} {q_cap[0]:.1f},{q_cap[1]:.1f}" class="geom-polygon geom-overlay" />\n'
        + _hl_seg("hl-ray-OP", "[ O P ]", o, r_p_end, "geom-line")
        + _hl_seg("hl-ray-OQ", "[ O Q ]", o, r_q_end, "geom-line")
        + _hl_seg("hl-ray-OP1", "[ O P1 ]", o, r_p1_end, "geom-dotted")
        + _hl_seg("hl-ray-OQ1", "[ O Q1 ]", o, r_q1_end, "geom-dotted")
        + _hl_seg("hl-line-PQ", "[ P Q ]", t1_l, t1_r, "geom-line")
        + _hl_seg("hl-line-pq", "[ p q ]", t2_l, t2_r, "geom-line")
        + _hl_seg("hl-seg-PQ", "/ P Q /", p_cap, q_cap, "geom-line")
        + _hl_seg("hl-seg-pq", "/ p q /", p_sm, q_sm, "geom-line")
    )
    pts_spec = [
        ("O", o, "O", (6, -12), "geom-label-roman"),
        ("P", p_cap, "P", (-16, -14), "geom-label-roman"),
        ("P1", p1_cap, "P′", (-14, -14), "geom-label-roman"),
        ("Q1", q1_cap, "Q′", (-20, -14), "geom-label-roman"),
        ("Q", q_cap, "Q", (22, -12), "geom-label-roman"),
        ("p", p_sm, "p", (10, 32), "geom-label"),
        ("p1", p1_sm, "p′", (16, 32), "geom-label"),
        ("q1", q1_sm, "q′", (-18, 32), "geom-label"),
        ("q", q_sm, "q", (22, 32), "geom-label"),
    ]
    points = ""
    labels = ""
    for ref, pt, gl, (dx, dy), cls in pts_spec:
        points += _pt(f"el-pt-{ref}", ref, pt, 5.2)
        labels += _lbl(f"lbl-{ref}", ref, pt[0] + dx, pt[1] + dy, gl, cls=cls)

    return _euclid_svg_wrap(
        width=989,
        height=955,
        folio="0169",
        title="Projective construction of the plane from triad O, P, Q via p, q and P′, Q′ (p. 145, § 138 n. 144)",
        stroke_w=5.5,
        font_size=34.0,
        point_r=5.2,
        graphics_layer=graphics,
        highlights_layer=highlights,
        elements_layer=elements,
        points_layer=points,
        labels_layer=labels,
        dot_array="6, 9",
    )


DIAGRAM_SPECS: dict[str, tuple[str, Callable[[], str]]] = {
    "imagep021.jpg": ("efg-fig-01-p021.svg", _fig_01_p021),
    "imagep041.jpg": ("efg-fig-02-p041.svg", _fig_02_p041),
    "imagep099.jpg": ("efg-fig-03-p099.svg", _fig_03_p099),
    "imagep101.jpg": ("efg-fig-04-p101.svg", _fig_04_p101),
    "imagep106.jpg": ("efg-fig-05-p106.svg", _fig_05_p106),
    "imagep123.jpg": ("efg-fig-06-p123.svg", _fig_06_p123),
    "imagep124.jpg": ("efg-fig-07-p124.svg", _fig_07_p124),
    "imagep125.jpg": ("efg-fig-08-p125.svg", _fig_08_p125),
    "imagep145.jpg": ("efg-fig-09-p145.svg", _fig_09_p145),
}

FOLIO_DIAGRAM_SPECS: dict[str, tuple[str, str, Callable[[], str]]] = {
    "0045": ("0045.g1.svg", "efg-fig-01-p021.svg", _fig_01_p021),
    "0065": ("0065.g1.svg", "efg-fig-02-p041.svg", _fig_02_p041),
    "0123": ("0123.g1.svg", "efg-fig-03-p099.svg", _fig_03_p099),
    "0125": ("0125.g1.svg", "efg-fig-04-p101.svg", _fig_04_p101),
    "0130": ("0130.g1.svg", "efg-fig-05-p106.svg", _fig_05_p106),
    "0147": ("0147.g1.svg", "efg-fig-06-p123.svg", _fig_06_p123),
    "0148": ("0148.g1.svg", "efg-fig-07-p124.svg", _fig_07_p124),
    "0149": ("0149.g1.svg", "efg-fig-08-p125.svg", _fig_08_p125),
    "0169": ("0169.g1.svg", "efg-fig-09-p145.svg", _fig_09_p145),
}


def write_folio_svgs(folios_dir: Path | None = None) -> list[Path]:
    """Write all 9 calibrated ``.euclid-graphic`` SVGs as ``<NNNN>.g1.svg`` under ``folios/``."""
    target_dir = folios_dir or (
        get_repo_root() / "resources" / "foundations_of_geometry" / "folios"
    )
    target_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for folio_svg, _static_svg, builder_fn in FOLIO_DIAGRAM_SPECS.values():
        svg_path = target_dir / folio_svg
        svg_path.write_text(builder_fn(), encoding="utf-8")
        written.append(svg_path)
    return written


def generate_all_diagrams(output_dir: Path | None = None) -> list[Path]:
    """Generate all 9 calibrated ``.euclid-graphic`` SVG diagrams into ``docsrc/_static/diagrams/``."""
    target_dir = output_dir or (get_repo_root() / "docsrc" / "_static" / "diagrams")
    target_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for svg_name, builder_fn in DIAGRAM_SPECS.values():
        svg_path = target_dir / svg_name
        svg_path.write_text(builder_fn(), encoding="utf-8")
        written.append(svg_path)
    return written
