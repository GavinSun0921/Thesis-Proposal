#!/usr/bin/env python3
"""Draw the Chapter 3 overall technical route as a vector figure.

Run from the repository root with:
  conda run -n main python latex/figures/scripts/draw_overall_technical_route.py

Use --output-dir to create a review draft without replacing the chapter asset.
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

W, H = 1880, 1020
NAVY = "#124F8A"
BLUE = "#2E70B2"
BLUE2 = "#4C91D2"
DARK = "#153B63"
TEXT = "#183B61"
MUTED = "#456681"
PALE = "#EEF6FD"
PALE2 = "#F8FBFF"
BORDER = "#A8C5E3"
LIGHT = "#DCEBFA"
ORANGE = "#E27B25"
ORANGE_PALE = "#FFF5E8"
GREEN = "#4E8D70"
GREEN_PALE = "#EEF7F1"
WHITE = "#FFFFFF"


def tag(name: str) -> str:
    return f"{{{SVG}}}{name}"


def el(parent, name: str, **attrs):
    node = ET.SubElement(parent, tag(name), {
        k.replace("_", "-"): str(v) for k, v in attrs.items() if v is not None
    })
    return node


def rect(parent, x, y, w, h, fill, stroke="none", sw=0.0, rx=0.0, **attrs):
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


def circle(parent, cx, cy, r, fill=WHITE, stroke=NAVY, sw=2.0):
    return el(parent, "circle", cx=cx, cy=cy, r=r, fill=fill,
              stroke=stroke, stroke_width=sw)


def polygon(parent, points, fill, stroke="none", sw=0.0, opacity=None):
    node = el(parent, "polygon",
              points=" ".join(f"{x:.2f},{y:.2f}" for x, y in points),
              fill=fill, stroke=stroke, stroke_width=sw, stroke_linejoin="round")
    if opacity is not None:
        node.set("opacity", str(opacity))
    return node


def text(parent, x, y, value, size, fill=TEXT, anchor="start", heading=False,
         weight="400", max_width=None, min_size=20):
    if max_width is not None:
        family = "SimHei" if heading else "SimSun"
        measured = figure_fonts.text_width(value, size, family)
        if measured > max_width:
            size *= max_width / measured * 0.98
        if size < min_size:
            raise ValueError(f"Text cannot fit without becoming too small: {value!r}")
    node = el(parent, "text", x=f"{x:.2f}", y=f"{y:.2f}", font_size=f"{size:.2f}",
              fill=fill, text_anchor=anchor, font_family="SimSun", font_weight=weight,
              data_heading="true" if heading else "false")
    node.set("xml:space", "preserve")
    node.text = value
    return node


def formula(parent, center_x, baseline, latex, size, max_width=None, fill=TEXT):
    """Add Computer Modern math, shrinking only as far as required to fit."""
    group, width = figure_fonts.math_group(latex, x=center_x, y=baseline,
                                          font_size=size, fill=fill, anchor="middle")
    if max_width and width > max_width:
        size = max(16, size * max_width / width)
        group, width = figure_fonts.math_group(latex, x=center_x, y=baseline,
                                              font_size=size, fill=fill, anchor="middle")
    parent.append(group)
    return width


def arrow_right(parent, x1, x2, y, color=BLUE, sw=3.5):
    line(parent, x1, y, x2 - 10, y, color, sw)
    polygon(parent, [(x2, y), (x2 - 12, y - 7), (x2 - 12, y + 7)], color)


def arrow_down(parent, x, y1, y2, color=BLUE, sw=3.5):
    line(parent, x, y1, x, y2 - 10, color, sw)
    polygon(parent, [(x, y2), (x - 7, y2 - 12), (x + 7, y2 - 12)], color)


def arrow_up(parent, x, y1, y2, color=ORANGE, sw=3.0):
    line(parent, x, y1, x, y2 + 10, color, sw)
    polygon(parent, [(x, y2), (x - 7, y2 + 12), (x + 7, y2 + 12)], color)


def cube(parent, x, y, size, fill="#5B96D0", opacity=1.0):
    h = size * 0.58
    pts_top = [(x, y), (x + size * .5, y - h * .30),
               (x + size, y), (x + size * .5, y + h * .30)]
    pts_left = [(x, y), (x + size * .5, y + h * .30),
                (x + size * .5, y + h * 1.30), (x, y + h)]
    pts_right = [(x + size * .5, y + h * .30), (x + size, y),
                 (x + size, y + h), (x + size * .5, y + h * 1.30)]
    polygon(parent, pts_left, fill, WHITE, 1.0, opacity)
    polygon(parent, pts_right, BLUE, WHITE, 1.0, opacity)
    polygon(parent, pts_top, BLUE2, WHITE, 1.0, opacity)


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
    grad = el(defs, "linearGradient", id="green-gradient", x1="0", y1="0", x2="1", y2="1")
    el(grad, "stop", offset="0%", stop_color="#F2F8F4")
    el(grad, "stop", offset="100%", stop_color="#EAF4ED")
    grad = el(defs, "linearGradient", id="orange-gradient", x1="0", y1="0", x2="1", y2="1")
    el(grad, "stop", offset="0%", stop_color="#FFF9F0")
    el(grad, "stop", offset="100%", stop_color="#FAF0E1")


def draw_observation_frame(root, x, y, index):
    rect(root, x, y, 66, 88, "#F3F8FC", BORDER, 1.5, 5)
    polygon(root, [(x + 7, y + 56), (x + 32, y + 41),
                   (x + 59, y + 56), (x + 33, y + 68)], "#D8E7F4")
    cube_x = x + [17, 27, 35][index]
    cube_y = y + [43, 36, 31][index]
    cube(root, cube_x, cube_y, 17, ["#74A9D8", "#5D9BD1", "#4788C3"][index], .95)
    path(root, f"M{x+10},{y+29} Q{x+30},{y+16} {x+51},{y+28}",
         "#6B94B8", 2.0, dash="4 4")
    circle(root, x + 11, y + 29, 2.4, BLUE, WHITE, .6)
    circle(root, x + 51, y + 28, 2.4, BLUE, WHITE, .6)


def draw_layer_stack(root, cx, top_y):
    layer_specs = [
        (0, "#D7E9FA"),
        (41, "#E3F0FC"),
        (82, "#D6E8F8"),
        (123, "#E6F1FB"),
    ]
    for idx, (offset, fill) in enumerate(layer_specs):
        y = top_y + offset
        points = [(cx - 126, y + 16), (cx, y), (cx + 126, y + 16), (cx, y + 40)]
        polygon(root, points, fill, "#77A7D1", 1.6, .92)
        if idx == 0:  # geometry / appearance samples
            for dx, dy in [(-73, 16), (-38, 20), (3, 13), (43, 20), (75, 15)]:
                circle(root, cx + dx, y + dy, 3.2, BLUE, WHITE, .7)
            line(root, cx - 60, y + 17, cx + 65, y + 17, "#91B7D8", 1.0)
        elif idx == 1:  # motion
            path(root, f"M{cx-80},{y+21} C{cx-38},{y+5} {cx-4},{y+32} {cx+37},{y+13} S{cx+67},{y+15} {cx+84},{y+17}",
                 BLUE, 2.7)
            for dx, dy in [(-80,21), (-28,17), (25,19), (84,17)]:
                circle(root, cx + dx, y + dy, 3.7, BLUE, WHITE, .8)
        elif idx == 2:  # object association
            for dx, dy, col in [(-62,18,BLUE), (-43,24,BLUE), (37,15,ORANGE), (57,22,ORANGE)]:
                circle(root, cx + dx, y + dy, 4.0, col, WHITE, .8)
            path(root, f"M{cx-38},{y+21} C{cx-2},{y+6} {cx+4},{y+7} {cx+34},{y+17}",
                 "#648CAF", 1.8, dash="5 4")
        else:  # structural constraints
            nodes = [(cx-56,y+22),(cx-21,y+10),(cx+18,y+28),(cx+56,y+14)]
            for a,b in [(0,1),(1,2),(1,3)]:
                line(root, nodes[a][0], nodes[a][1], nodes[b][0], nodes[b][1], MUTED, 1.8)
            for px,py in nodes:
                circle(root, px, py, 4.3, "#B9D5EC", NAVY, 1.1)


def draw_network_icon(root, cx, cy):
    nodes = [(cx - 57, cy + 4), (cx - 24, cy - 19), (cx - 20, cy + 26),
             (cx + 25, cy - 18), (cx + 29, cy + 24), (cx + 60, cy + 2)]
    links = [(0,1),(0,2),(1,2),(1,3),(2,4),(3,4),(3,5),(4,5)]
    for a,b in links:
        line(root, nodes[a][0], nodes[a][1], nodes[b][0], nodes[b][1], "#6E91B1", 2.1)
    for i,(px,py) in enumerate(nodes):
        circle(root, px, py, 7.0, ORANGE if i in (2,5) else "#78A6CD", WHITE, 1.4)
    arrow_right(root, cx + 73, cx + 103, cy + 2, BLUE, 2.5)


def draw_prediction_frame(root, x, y, label, cube_dx, cube_dy, cube_size):
    rect(root, x, y, 132, 214, "#F6FAFE", "#B8D0E7", 1.5, 8)
    polygon(root, [(x+12,y+137),(x+64,y+112),(x+120,y+137),(x+65,y+158)], "#E2EEF8", "#B7CEE3", 1.0)
    path(root, f"M{x+26},{y+123} Q{x+65},{y+91} {x+106},{y+124}", "#8CB2D3", 2.0, dash="5 5")
    cube(root, x + cube_dx, y + cube_dy, cube_size, "#5A96CE", .94)
    formula(root, x + 66, y + 190, label, 24, max_width=124, fill=DARK)


def draw_timeline(root):
    # Section headers follow Figure 10's blue-card hierarchy.
    rect(root, 28, 110, 1044, 46, "#E8F2FC", "#C1D8ED", 1.2, 12)
    rect(root, 1090, 110, 762, 46, "#E8F2FC", "#C1D8ED", 1.2, 12)
    text(root, 550, 141, "观测驱动的环境表征与状态维护", 32, NAVY, "middle", heading=True,
         max_width=1004)
    text(root, 1471, 141, "动作条件下的未来演化预测", 32, NAVY, "middle", heading=True,
         max_width=722)

    text(root, 340, 189, "历史观测窗口", 27, MUTED, "middle", heading=True)
    rect(root, 770, 164, 208, 40, WHITE, "#B7CDE2", 1.4, 11)
    text(root, 846, 190, "当前时刻", 22, NAVY, "middle", heading=True)
    formula(root, 923, 190, r"t_0=t_k", 22, max_width=72, fill=NAVY)
    text(root, 1597, 189, "未来预测窗口", 27, MUTED, "middle", heading=True)
    line(root, 56, 222, 1818, 222, "#8CAAC7", 2.2)
    polygon(root, [(1827,222),(1812,214),(1812,230)], BLUE)
    circle(root, 874, 222, 7.5, BLUE, WHITE, 1.5)
    line(root, 874, 230, 874, 245, "#8CB3D5", 2.0, dash="4 5")


def draw_input_card(root):
    x, y, w, h = 28, 245, 250, 446
    rect(root, x, y, w, h, WHITE, BORDER, 2.0, 16)
    text(root, x + w/2, y + 34, "时序视觉观测", 31, NAVY, "middle", heading=True,
         max_width=w-24)
    for i, fx in enumerate([x+17, x+92, x+167]):
        draw_observation_frame(root, fx, y+56, i)
    text(root, x + w/2, y + 178, "图像 · 几何 · 轨迹", 24, MUTED, "middle",
         max_width=w-24)
    text(root, x + w/2, y + 213, "新增观测", 27, BLUE, "middle", heading=True,
         max_width=w-24)
    formula(root, x + w/2, y + 244, r"\mathcal{D}_k", 27, max_width=w-30, fill=DARK)

    rect(root, x+14, y+262, w-28, 142, "url(#panel-gradient)", "#BDD3E7", 1.4, 12)
    text(root, x + w/2, y + 293, "历史世界表征", 27, NAVY, "middle", heading=True,
         max_width=w-48)
    formula(root, x + w/2, y + 333, r"\mathcal{R}_{k-1}", 31, max_width=w-45, fill=DARK)
    text(root, x + w/2, y + 377, "前一窗口的估计", 24, MUTED, "middle",
         max_width=w-42)
    text(root, x + w/2, y + 431, "共同输入状态更新", 23, MUTED, "middle",
         max_width=w-30)


def draw_update_card(root):
    x, y, w, h = 296, 245, 380, 446
    rect(root, x, y, w, h, WHITE, BORDER, 2.0, 16)
    text(root, x + w/2, y + 34, "世界表征更新", 32, NAVY, "middle", heading=True,
         max_width=w-28)
    studies = ["连续运动恢复", "对象时空关联", "结构约束更新"]
    for idx, title in enumerate(studies):
        sy = y + 57 + idx*70
        rect(root, x+14, sy, w-28, 58, "#F8FBFE", "#B5CDE4", 1.4, 10)
        rect(root, x+25, sy+9, 66, 40, "url(#blue-gradient)", rx=10)
        text(root, x+58, sy+36, f"0{idx+1}", 26, WHITE, "middle", heading=True)
        text(root, x+105, sy+36, title, 28, TEXT, heading=True,
             max_width=w-132)

    rect(root, x+14, y+276, w-28, 154, "#F1F7FC", "#C6D9EA", 1.2, 12)
    text(root, x + w/2, y + 308, "融合新增观测与可用交互信息", 24, NAVY, "middle", heading=True,
         max_width=w-48)
    formula(root, x + w/2, y + 354,
            r"\mathcal{R}_k=\mathcal{U}(\mathcal{R}_{k-1},\mathcal{D}_k,\mathbf{h}_k^{\mathrm{obs}})",
            25, max_width=w-50, fill=DARK)
    text(root, x + w/2, y + 399, "按观测持续修正表征", 23, MUTED, "middle",
         max_width=w-48)


def draw_representation_card(root):
    x, y, w, h = 694, 245, 360, 446
    rect(root, x, y, w, h, "url(#panel-gradient)", "#83AED4", 2.3, 16)
    text(root, x + w/2, y + 34, "连续动态世界表征", 32, NAVY, "middle", heading=True,
         max_width=w-24)
    formula(root, x + w/2, y + 72, r"\mathcal{R}_k(t_0)", 32, max_width=w-45, fill=DARK)
    draw_layer_stack(root, x + w/2, y + 97)
    text(root, x + w/2, y + 297, "几何 G · 外观 C · 连续运动 M", 24, TEXT, "middle",
         max_width=w-24)
    text(root, x + w/2, y + 329, "对象归属 Z · 结构约束 E", 24, TEXT, "middle",
         max_width=w-24)
    text(root, x + w/2, y + 382, "历史区间内可连续查询", 24, BLUE, "middle", heading=True,
         max_width=w-28)


def draw_prediction_card(root):
    x, y, w, h = 1072, 245, 260, 446
    rect(root, x, y, w, h, WHITE, BORDER, 2.0, 16)

    rect(root, x+16, y+14, w-32, 126, "url(#orange-gradient)", "#E3B274", 1.5, 12)
    text(root, x + w/2, y + 43, "预测条件", 28, "#80511C", "middle", heading=True,
         max_width=w-50)
    text(root, x+30, y+77, "交互历史", 23, TEXT, max_width=90)
    formula(root, x+181, y+77, r"\mathbf{r}_{t_0}", 24, max_width=92, fill=DARK)
    text(root, x+30, y+113, "未来动作", 23, TEXT, max_width=90)
    formula(root, x+181, y+113, r"a_{[t_0,t_0+T]}", 21, max_width=104, fill=DARK)

    rect(root, x+16, y+158, w-32, 270, "#F6F9FD", "#AFC6DE", 1.6, 13)
    rect(root, x+29, y+173, 58, 38, "url(#blue-gradient)", rx=9)
    text(root, x+58, y+199, "04", 25, WHITE, "middle", heading=True)
    text(root, x+99, y+200, "动作后果预测", 27, NAVY, heading=True,
         max_width=w-124)
    draw_network_icon(root, x + w/2, y + 256)
    text(root, x + w/2, y + 312, "学习式状态演化", 24, TEXT, "middle", heading=True,
         max_width=w-48)
    formula(root, x + w/2, y + 353, r"\mathcal{R}^{+}(t_0)", 25,
            max_width=w-46, fill=DARK)
    text(root, x + w/2, y + 393, "当前表征 + 响应特征", 22, MUTED, "middle",
         max_width=w-45)


def draw_output_card(root):
    x, y, w, h = 1350, 245, 502, 446
    rect(root, x, y, w, h, WHITE, BORDER, 2.0, 16)
    text(root, x + w/2, y + 34, "预测未来几何与运动", 33, NAVY, "middle", heading=True,
         max_width=w-30)
    text(root, x + w/2, y + 66, "给定动作条件 · 连续时间演化", 25, MUTED, "middle",
         max_width=w-36)
    frames = [
        (x+22, r"t_0+\tau_1", 33, 112, 39),
        (x+185, r"t_0+\tau_2", 49, 91, 42),
        (x+348, r"t_0+T", 69, 70, 45),
    ]
    for fx, label, dx, dy, size in frames:
        draw_prediction_frame(root, fx, y+86, label, dx, dy, size)
    arrow_right(root, x+157, x+180, y+195, BLUE, 2.7)
    arrow_right(root, x+320, x+343, y+195, BLUE, 2.7)
    formula(root, x + w/2, y + 341,
            r"(\widehat{\mathcal{G}}(t_0+\tau),\widehat{\mathcal{M}}(t_0+\tau))", 28,
            max_width=w-44, fill=DARK)
    formula(root, x + w/2, y + 391, r"0\leq\tau\leq T", 23,
            max_width=w-60, fill=MUTED)


def draw_footer(root):
    # Observation feedback and training/evaluation remain distinct.
    left_x, right_x, y, h = 28, 1096, 730, 134
    rect(root, left_x, y, 1048, h, "url(#green-gradient)", "#A8CBB5", 1.6, 16)
    rect(root, right_x, y, 756, h, "url(#orange-gradient)", "#E4C392", 1.6, 16)

    # Simple circular update icon.
    path(root, f"M{left_x+58},{y+43} A22,22 0 1 1 {left_x+78},{y+67}", GREEN, 3.3)
    polygon(root, [(left_x+78,y+67),(left_x+68,y+64),(left_x+76,y+57)], GREEN)
    circle(root, left_x+59, y+43, 3.2, GREEN, WHITE, 1.0)
    text(root, left_x+112, y+47, "观测反馈与状态持续更新", 31, "#316B50", heading=True,
         max_width=904)
    text(root, left_x+112, y+91,
         "新增观测 + 可用执行反馈 → 更新下一窗口的世界表征", 26, TEXT,
         max_width=904)

    # Training/evaluation icon: bars.
    base_x, base_y = right_x+56, y+91
    line(root, base_x-18, base_y, base_x+21, base_y, "#946A2C", 2.5)
    for dx, top in [(-11, 18), (0, 31), (11, 44)]:
        rect(root, base_x+dx-4, base_y-top, 8, top, "none", ORANGE, 2.3, 1.5)
    text(root, right_x+102, y+47, "训练监督与独立评价", 30, "#80551F", heading=True,
         max_width=right_x+756-(right_x+122))
    text(root, right_x+102, y+91,
         "训练用后续观测监督预测；独立测试序列用于评价", 24, TEXT,
         max_width=right_x+756-(right_x+122))

    # The state loop returns new evidence to the previous-state input.
    path(root, f"M{left_x},{y+86} H16 V549 H42", GREEN, 3.2, dash="9 7")
    polygon(root, [(50,549),(39,542),(39,556)], GREEN)

    # Training supervision feeds the predictor, unlike online state feedback.
    path(root, f"M{right_x+126},{y} V699", ORANGE, 2.8, dash="7 6")
    polygon(root, [(right_x+126,691),(right_x+119,703),(right_x+133,703)], ORANGE)

    # The maintained representation and prediction route lead to the overall result.
    arrow_down(root, W/2, y+h+4, 897, BLUE2, 4.0)
    rect(root, 28, 907, 1824, 78, "url(#panel-gradient)", BLUE, 2.2, 16)
    text(root, W/2, 956,
         "持续维护可连续查询的动态场景表征，并预测给定动作下未来几何与运动",
         38, NAVY, "middle", heading=True, max_width=1760)


def build_svg() -> ET.Element:
    root = ET.Element(tag("svg"), {
        "width": f"{W}px", "height": f"{H}px", "viewBox": f"0 0 {W} {H}",
        "version": "1.1", "data-figure": "ch03.overall-technical-route",
        "data-font-policy": "SimSun / SimHei / Times New Roman / Computer Modern",
    })
    add_defs(root)
    rect(root, 0, 0, W, H, WHITE)

    # Figure 10's dark title strip, light-blue section bands and rounded cards.
    rect(root, 28, 18, 1824, 78, "url(#header-gradient)", rx=15)
    text(root, W/2, 72, "连续动态场景表征与动作条件预测技术路线", 46,
         WHITE, "middle", heading=True, max_width=1760)
    draw_timeline(root)

    # Main flow: observations and prior representation → three updates → current state.
    draw_input_card(root)
    draw_update_card(root)
    draw_representation_card(root)
    draw_prediction_card(root)
    draw_output_card(root)

    # Connect the five stages without crossing card text.
    arrow_right(root, 280, 293, 467, BLUE, 3.5)
    arrow_right(root, 678, 691, 467, BLUE, 3.5)
    arrow_right(root, 1056, 1069, 467, BLUE, 3.5)
    arrow_right(root, 1334, 1347, 467, BLUE, 3.5)
    arrow_down(root, 1202, 385, 399, ORANGE, 3.0)

    # Feedback loops and the final route result.
    arrow_down(root, 874, 693, 724, GREEN, 3.5)
    draw_footer(root)

    # Font-managed text plus manually outlined Computer Modern equations.
    return figure_fonts.normalize_svg_fonts(
        root,
        heading_predicate=lambda node: node.get("data-heading") == "true",
        math_map=None,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        help="write a draft SVG/PDF here instead of the chapter figure directory")
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[3]
    output_dir = args.output_dir or project_root / "latex/figures/chapters/ch03-plan/overall-technical-route"
    output_dir.mkdir(parents=True, exist_ok=True)
    svg_path = output_dir / "diagram.svg"
    pdf_path = output_dir / "figure.pdf"
    root = build_svg()
    figure_fonts.save_svg(root, svg_path)
    figure_fonts.export_svg(svg_path, pdf_path, page_size=(W, H))
    print(f"SVG: {svg_path}")
    print(f"PDF: {pdf_path}")
    print(f"Canvas/page size: {W} x {H} (SVG units / PDF points)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
