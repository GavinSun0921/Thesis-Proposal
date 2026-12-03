#!/usr/bin/env python3
"""Draw Figure 10 (research framework) as an editable, font-managed SVG/PDF.

Run from the repository root with:
  conda run -n main python latex/figures/scripts/draw_research_framework.py

Use --output-dir for a review draft.  The normal output is the figure's
chapter-scoped source directory; the PDF page size is intentionally set from
this SVG canvas rather than inherited from the previous version.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import figure_fonts  # noqa: E402

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)

W, H = 1880, 1120
NAVY = "#124F8A"
BLUE = "#2E70B2"
BLUE2 = "#4C91D2"
DARK = "#153B63"
TEXT = "#183B61"
MUTED = "#405F7D"
PALE = "#EEF6FD"
PALE2 = "#F8FBFF"
BORDER = "#A8C5E3"
LIGHT = "#DCEBFA"
ORANGE = "#E27B25"
RED = "#D9413A"
WHITE = "#FFFFFF"


def tag(name: str) -> str:
    return f"{{{SVG}}}{name}"


def el(parent, name: str, **attrs):
    node = ET.SubElement(parent, tag(name), {k.replace("_", "-"): str(v) for k, v in attrs.items() if v is not None})
    return node


def rect(parent, x, y, w, h, fill, stroke="none", sw=0.0, rx=0, **attrs):
    return el(parent, "rect", x=x, y=y, width=w, height=h, fill=fill,
              stroke=stroke, stroke_width=sw, rx=rx, **attrs)


def path(parent, d, stroke, sw=3.0, fill="none", dash=None, **attrs):
    node = el(parent, "path", d=d, fill=fill, stroke=stroke, stroke_width=sw,
              stroke_linecap="round", stroke_linejoin="round", **attrs)
    if dash:
        node.set("stroke-dasharray", dash)
    return node


def line(parent, x1, y1, x2, y2, stroke, sw=3.0, dash=None):
    node = el(parent, "line", x1=x1, y1=y1, x2=x2, y2=y2,
              stroke=stroke, stroke_width=sw, stroke_linecap="round")
    if dash:
        node.set("stroke-dasharray", dash)
    return node


def circle(parent, cx, cy, r, fill=WHITE, stroke=NAVY, sw=3.0):
    return el(parent, "circle", cx=cx, cy=cy, r=r, fill=fill, stroke=stroke, stroke_width=sw)


def polygon(parent, points, fill, stroke="none", sw=0.0):
    return el(parent, "polygon", points=" ".join(f"{x},{y}" for x, y in points),
              fill=fill, stroke=stroke, stroke_width=sw, stroke_linejoin="round")


def text(parent, x, y, value, size, fill=TEXT, anchor="start", heading=False,
         weight="400", letter_spacing=None):
    node = el(parent, "text", x=f"{x:.2f}", y=f"{y:.2f}", font_size=size,
              fill=fill, text_anchor=anchor, font_family="SimSun",
              font_weight=weight, data_heading="true" if heading else "false")
    if letter_spacing is not None:
        node.set("letter-spacing", str(letter_spacing))
    node.set("xml:space", "preserve")
    node.text = value
    return node


def formula(parent, center_x, baseline, latex, size, max_width=None, fill=TEXT):
    """Add Computer Modern math, shrinking only if needed to fit its box."""
    probe, width = figure_fonts.math_group(latex, x=center_x, y=baseline,
                                          font_size=size, fill=fill, anchor="middle")
    if max_width and width > max_width:
        size = max(15, size * max_width / width)
        probe, width = figure_fonts.math_group(latex, x=center_x, y=baseline,
                                              font_size=size, fill=fill, anchor="middle")
    parent.append(probe)
    return width


def arrow_right(parent, x1, x2, y, color=BLUE, sw=4.0):
    line(parent, x1, y, x2 - 12, y, color, sw)
    polygon(parent, [(x2, y), (x2 - 16, y - 9), (x2 - 16, y + 9)], color)


def arrow_down(parent, x, y1, y2, color=BLUE, sw=4.0):
    line(parent, x, y1, x, y2 - 12, color, sw)
    polygon(parent, [(x, y2), (x - 9, y2 - 16), (x + 9, y2 - 16)], color)


def cube(parent, x, y, size, fill, opacity=1.0):
    h = size * 0.58
    top = [(x, y), (x + size * 0.50, y - h * 0.30),
           (x + size, y), (x + size * 0.50, y + h * 0.30)]
    left = [(x, y), (x + size * 0.50, y + h * 0.30),
            (x + size * 0.50, y + h * 1.30), (x, y + h)]
    right = [(x + size * 0.50, y + h * 0.30), (x + size, y),
             (x + size, y + h), (x + size * 0.50, y + h * 1.30)]
    for pts, shade in ((left, fill), (right, BLUE), (top, BLUE2)):
        node = polygon(parent, pts, shade, stroke=WHITE, sw=1.2)
        node.set("opacity", str(opacity))


def point_cloud(parent, cx, cy, scale=1.0, color=BLUE):
    """Small, stylized point-cloud silhouette used only as a conceptual icon."""
    points = [(-30, 4), (-22, -16), (-16, 13), (-11, -5), (-4, 20), (1, -18),
              (8, -2), (13, 16), (19, -12), (27, 2), (31, 18), (-1, 2)]
    for i, (dx, dy) in enumerate(points):
        r = 2.8 if i % 4 else 3.5
        circle(parent, cx + dx * scale, cy + dy * scale, r * scale,
               fill=color if i % 3 else LIGHT, stroke="none", sw=0)


def add_defs(root):
    defs = el(root, "defs")
    grad = el(defs, "linearGradient", id="header-gradient", x1="0", y1="0", x2="1", y2="0")
    el(grad, "stop", offset="0%", stop_color="#15599A")
    el(grad, "stop", offset="100%", stop_color="#0C417C")
    grad = el(defs, "linearGradient", id="panel-gradient", x1="0", y1="0", x2="0", y2="1")
    el(grad, "stop", offset="0%", stop_color="#F9FCFF")
    el(grad, "stop", offset="100%", stop_color="#EAF4FD")
    grad = el(defs, "linearGradient", id="blue-gradient", x1="0", y1="0", x2="1", y2="1")
    el(grad, "stop", offset="0%", stop_color="#4B8BC8")
    el(grad, "stop", offset="100%", stop_color="#2467A8")
    grad = el(defs, "linearGradient", id="bar-gradient", x1="0", y1="0", x2="1", y2="0")
    el(grad, "stop", offset="0%", stop_color="#EEF6FD")
    el(grad, "stop", offset="100%", stop_color="#E4EFFA")


def draw_problem_card(root, *, x, title, problem_label, bullets, plot):
    y, w, h = 116, 900, 224
    rect(root, x, y, w, h, WHITE, BORDER, 2.2, 16)
    badge_x, badge_w = x + 22, 174
    rect(root, badge_x, y + 18, badge_w, 46, "url(#blue-gradient)", rx=12)
    badge_text_width = figure_fonts.text_width(problem_label, 30, "SimHei")
    if badge_text_width > badge_w - 24:
        raise ValueError(f"{problem_label!r} does not fit inside its badge")
    text(root, badge_x + badge_w / 2, y + 50, problem_label, 30, WHITE, "middle", heading=True)
    title_x = badge_x + badge_w + 18
    title_max_width = x + w - 24 - title_x
    title_width = figure_fonts.text_width(title, 30, "SimHei")
    if title_width > title_max_width:
        raise ValueError(f"{title!r} does not fit inside its scientific-question card")
    text(root, title_x, y + 51, title, 30, DARK, heading=True)
    if plot == "identifiability":
        bullet_x, plot_x = x + 36, x + 665
    else:
        bullet_x, plot_x = x + 36, x + 665
    for idx, value in enumerate(bullets):
        yy = y + 128 + idx * 40
        rect(root, bullet_x, yy - 18, 12, 12, BLUE, rx=2)
        text(root, bullet_x + 26, yy - 4, value, 30, TEXT)
    # Miniature schematic in each scientific-question card.
    if plot == "identifiability":
        rect(root, plot_x + 71, y + 79, 38, 103, "#E5F0FB", rx=4)
        path(root, f"M {plot_x+10},{y+172} C {plot_x+45},{y+133} {plot_x+71},{y+145} {plot_x+100},{y+119} S {plot_x+148},{y+91} {plot_x+205},{y+97}", BLUE, 4.4)
        path(root, f"M {plot_x+10},{y+172} C {plot_x+48},{y+149} {plot_x+70},{y+165} {plot_x+100},{y+157} S {plot_x+155},{y+177} {plot_x+205},{y+154}", ORANGE, 4, dash="9 8")
        for px, py in [(10, 172), (53, 140), (100, 120), (150, 103), (205, 97)]:
            circle(root, plot_x + px, y + py, 5.5, BLUE, WHITE, 1.5)
        for px, py in [(10, 172), (58, 151), (100, 157), (151, 167), (205, 154)]:
            circle(root, plot_x + px, y + py, 4.8, ORANGE, WHITE, 1.2)
        text(root, plot_x + 91, y + 198, "有限观测区间", 24, MUTED, "middle")
    else:
        path(root, f"M {plot_x+8},{y+168} C {plot_x+55},{y+157} {plot_x+100},{y+133} {plot_x+207},{y+92}", BLUE, 4.5)
        path(root, f"M {plot_x+8},{y+168} C {plot_x+57},{y+176} {plot_x+109},{y+169} {plot_x+207},{y+157}", ORANGE, 4, dash="9 8")
        circle(root, plot_x + 8, y + 168, 6, NAVY, WHITE, 1.5)
        circle(root, plot_x + 207, y + 92, 6, BLUE, WHITE, 1.5)
        circle(root, plot_x + 207, y + 157, 6, ORANGE, WHITE, 1.5)
        line(root, plot_x + 221, y + 97, plot_x + 221, y + 151, DARK, 2.5)
        polygon(root, [(plot_x + 221, y + 90), (plot_x + 215, y + 101), (plot_x + 227, y + 101)], DARK)
        polygon(root, [(plot_x + 221, y + 158), (plot_x + 215, y + 147), (plot_x + 227, y + 147)], DARK)
        text(root, plot_x + 110, y + 198, "预测差异随时间传播", 24, MUTED, "middle")


def draw_framework(root):
    x, y, w, h = 28, 365, 1824, 224
    rect(root, x, y, w, h, "url(#panel-gradient)", BORDER, 2.0, 18)
    text(root, W / 2, y + 37, "统一的连续动态场景表征与演化框架", 39, NAVY, "middle", heading=True)
    formula(root, W / 2, y + 76,
            r"\mathcal{S}(t)=(\mathcal{G}(t),\mathcal{C}(t),\mathcal{M}(t),\mathcal{Z}(t),\mathcal{E}(t))",
            31, max_width=1500, fill=DARK)

    boxes = [
        (90, 250, "#FFFFFF", BORDER, DARK, "历史表征 + 新增观测", r"\mathcal{S}_{k-1}+\mathbf{o}_k", 23),
        (390, 400, "url(#blue-gradient)", "none", WHITE, "连续动态表征更新", r"\mathcal{S}_k=\mathcal{U}(\mathcal{S}_{k-1},\mathbf{o}_k)", 21),
        (840, 475, "#FFFFFF", BORDER, DARK, "给定动作与交互历史", r"(\widehat{\mathcal{G}},\widehat{\mathcal{M}})=\mathcal{P}_T(\mathcal{S}_k,\mathbf{h}_k,\mathbf{a})", 21),
        (1365, 400, "url(#blue-gradient)", "none", WHITE, "未来几何与连续运动", r"(\widehat{\mathcal{G}},\widehat{\mathcal{M}})", 24),
    ]
    box_y, box_h = y + 96, 67
    for bx, bw, fill, stroke, ink, label, math, size in boxes:
        rect(root, bx, box_y, bw, box_h, fill, stroke, 1.8 if stroke != "none" else 0, 13)
        text(root, bx + bw / 2, box_y + 27, label, 27, ink, "middle", heading=True)
        formula(root, bx + bw / 2, box_y + 55, math, size,
                max_width=bw - 22, fill=ink)
    arrow_right(root, 344, 377, box_y + box_h / 2, BLUE, 3.5)
    arrow_right(root, 794, 827, box_y + box_h / 2, BLUE, 3.5)
    arrow_right(root, 1319, 1352, box_y + box_h / 2, BLUE, 3.5)

    # A compact, non-committal legend for the five jointly represented factors.
    legend = "几何 G   |   外观 C   |   连续运动 M   |   对象/部件归属 Z   |   结构约束关系 E"
    text(root, W / 2, y + 207, legend, 27, MUTED, "middle")


def draw_motion_icon(root, x, y):
    path(root, f"M{x+12},{y+48} C{x+68},{y+16} {x+102},{y+64} {x+155},{y+37} S{x+243},{y+4} {x+355},{y+27}",
         "#D8E9FA", 25)
    path(root, f"M{x+12},{y+48} C{x+68},{y+16} {x+102},{y+64} {x+155},{y+37} S{x+243},{y+4} {x+355},{y+27}",
         BLUE, 4.5)
    for dx, dy in [(12,48), (78,30), (155,37), (241,11), (355,27)]:
        circle(root, x + dx, y + dy, 5.7, BLUE, WHITE, 1.4)


def draw_correspondence_icon(root, x, y):
    left = [(x+54,y+28),(x+84,y+10),(x+108,y+41),(x+71,y+54)]
    right = [(x+319,y+23),(x+346,y+8),(x+372,y+38),(x+338,y+56)]
    for cx, cy in left:
        circle(root, cx, cy, 6.2, BLUE, WHITE, 1.2)
    for cx, cy in right:
        circle(root, cx, cy, 6.2, ORANGE, WHITE, 1.2)
    for a, b in zip(left[:3], right[:3]):
        path(root, f"M{a[0]},{a[1]} C{x+160},{a[1]-16} {x+215},{b[1]-12} {b[0]},{b[1]}",
             BLUE if a[1] != left[1][1] else ORANGE, 2.5, dash="7 7")
    text(root, x+79, y+75, "t", 26, DARK, "middle")
    text(root, x+345, y+75, "t+Δt", 26, DARK, "middle")


def draw_structure_icon(root, x, y):
    old = [(x+65,y+14),(x+34,y+55),(x+99,y+55),(x+132,y+14)]
    for a,b in [(0,1),(0,2),(1,2),(2,3)]:
        line(root, old[a][0], old[a][1], old[b][0], old[b][1], MUTED, 3)
    for px,py in old:
        circle(root, px, py, 7, "#D8E9FA", NAVY, 2.4)
    arrow_right(root, x+155, x+194, y+36, BLUE, 3)
    new = [(x+242,y+14),(x+213,y+55),(x+277,y+55),(x+310,y+14)]
    for a,b in [(0,1),(0,2),(2,3)]:
        line(root, new[a][0], new[a][1], new[b][0], new[b][1], MUTED, 3)
    line(root, new[1][0], new[1][1], new[2][0], new[2][1], BORDER, 2, dash="5 6")
    for px,py in new:
        circle(root, px, py, 7, "#D8E9FA", NAVY, 2.4)
    line(root, x+246, y+38, x+264, y+56, RED, 4)
    line(root, x+264, y+38, x+246, y+56, RED, 4)


def draw_prediction_icon(root, x, y):
    cube(root, x+25, y+30, 48, "#6AA1D9", .95)
    arrow_right(root, x+100, x+152, y+54, BLUE, 3.5)
    cube(root, x+174, y+38, 42, "#8BB9E5", .72)
    cube(root, x+248, y+25, 48, "#65A0DB", .8)
    cube(root, x+326, y+9, 55, "#3E83C5", .95)
    text(root, x+193, y+83, "t", 24, DARK, "middle")
    text(root, x+354, y+83, "t+τ", 24, DARK, "middle")


def draw_research_card(root, x, number, title, lines_, icon):
    y, w, h = 620, 444, 242
    rect(root, x, y, w, h, WHITE, BORDER, 2.0, 16)
    rect(root, x + 16, y + 17, 66, 43, "url(#blue-gradient)", rx=11)
    text(root, x + 49, y + 47, number, 27, WHITE, "middle", heading=True)
    text(root, x + 96, y + 48, title, 32, NAVY, heading=True)
    text(root, x + 22, y + 91, lines_[0], 30, TEXT)
    text(root, x + 22, y + 125, lines_[1], 30, TEXT)
    iy = y + 148
    if icon == "motion":
        draw_motion_icon(root, x + 32, iy)
    elif icon == "correspondence":
        draw_correspondence_icon(root, x + 8, iy)
    elif icon == "structure":
        draw_structure_icon(root, x + 8, iy)
    elif icon == "prediction":
        draw_prediction_icon(root, x + 24, iy)


def draw_evidence_card(root, x, title, subtitle, icon):
    y, w, h = 895, 592, 84
    rect(root, x, y, w, h, "url(#bar-gradient)", "none", 0, 16)
    ix, iy = x + 54, y + 42
    if icon == "theory":
        line(root, ix-17, iy+15, ix+18, iy+15, NAVY, 2.8)
        for dx, height in [(-12,17),(0,28),(12,39)]:
            rect(root, ix+dx-4, iy+15-height, 8, height, "none", BLUE, 2.5, 1.5)
    elif icon == "method":
        for dy in [-11, 0, 11]:
            path(root, f"M{ix-19},{iy+dy} l19,-10 l19,10 l-19,10 Z", BLUE, 2.7)
    else:
        path(root, f"M{ix-11},{iy-18} h22 l-4,10 v9 l13,19 q2,5 -5,5 h-30 q-7,0 -5,-5 l13,-19 v-9 Z",
             NAVY, 2.5)
        line(root, ix-12, iy+8, ix+12, iy+8, BLUE, 2.4)
    text(root, x + 104, y + 37, title, 32, NAVY, heading=True)
    text(root, x + 104, y + 67, subtitle, 26, TEXT)


def build_svg() -> ET.Element:
    root = ET.Element(tag("svg"), {
        "width": f"{W}px", "height": f"{H}px", "viewBox": f"0 0 {W} {H}",
        "version": "1.1", "data-figure": "ch02.research-framework",
        "data-font-policy": "SimSun / SimHei / Times New Roman / Computer Modern",
    })
    add_defs(root)
    rect(root, 0, 0, W, H, WHITE)

    # Overall title.
    rect(root, 28, 18, 1824, 78, "url(#header-gradient)", rx=15)
    text(root, W / 2, 72, "连续动态世界模型构建方法研究", 48, WHITE, "middle", heading=True)

    # The two scientific questions and their explicit links to the four studies.
    draw_problem_card(
        root, x=28,
        title="有限观测下连续运动与场景结构的可区分条件",
        problem_label="科学问题一",
        bullets=["采样、遮挡与观测可靠性影响估计", "不同运动与结构解释何时可区分？"],
        plot="identifiability",
    )
    draw_problem_card(
        root, x=952,
        title="动作响应预测的表征需求与误差传递机理",
        problem_label="科学问题二",
        bullets=["哪些动态表征信息支持动作响应预测？", "估计误差与约束误设如何随时间传递？"],
        plot="error",
    )
    arrow_down(root, W / 2, 343, 359, BLUE2, 4)

    # Unified representation and its update-to-prediction flow.
    draw_framework(root)
    arrow_down(root, W / 2, 592, 612, BLUE2, 4)

    # Four research contents, intentionally ordered in one row.
    cards = [
        (28, "01", "连续时间场景表征", ["恢复连续运动与动态几何", "刻画观测不足时的不确定性"], "motion"),
        (488, "02", "对象时空一致性", ["以连续运动约束跨时刻归属", "维护对象与部件身份一致性"], "correspondence"),
        (948, "03", "动态结构维护", ["识别结构变化并更新有效约束", "延续仍有效的历史信息"], "structure"),
        (1408, "04", "动作后果预测", ["结合动态表征与交互历史", "预测动作下未来几何与运动"], "prediction"),
    ]
    for x, number, title, desc, icon in cards:
        draw_research_card(root, x, number, title, desc, icon)
    arrow_down(root, W / 2, 865, 888, BLUE2, 4)

    # Research outputs and validation route.
    draw_evidence_card(root, 28, "理论分析", "可区分条件 · 误差传递 · 适用边界", "theory")
    draw_evidence_card(root, 644, "方法创新", "连续表征 · 归属维护 · 约束更新", "method")
    draw_evidence_card(root, 1260, "实验验证", "公开数据比较 · 机制消融 · 问题检验", "validation")
    arrow_down(root, W / 2, 982, 997, BLUE2, 4)

    rect(root, 28, 1004, 1824, 78, "url(#panel-gradient)", BLUE, 2.2, 16)
    text(root, W / 2, 1054, "形成可验证的连续动态世界模型构建方法", 43, NAVY, "middle", heading=True)

    # Convert ordinary text to the project's measured, explicit font runs.
    return figure_fonts.normalize_svg_fonts(
        root,
        heading_predicate=lambda node: node.get("data-heading") == "true",
        math_map=None,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        help="write draft SVG/PDF here instead of the chapter figure directory")
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[3]
    out_dir = args.output_dir or project_root / "latex/figures/chapters/ch02-content/research-framework"
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_path = out_dir / "diagram.svg"
    pdf_path = out_dir / "figure.pdf"
    root = build_svg()
    figure_fonts.save_svg(root, svg_path)
    figure_fonts.export_svg(svg_path, pdf_path, page_size=(W, H))
    print(f"SVG: {svg_path}")
    print(f"PDF: {pdf_path}")
    print(f"Canvas/page size: {W} x {H} (SVG units / PDF points)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
