#!/usr/bin/env python3
"""Draw Figure 15: action-conditioned consequences from continuous scene state."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from figure_fonts import SVG, tag, font_runs, text_width, math_group, save_svg, export_svg

W, H = 2160, 1140
NAVY = "#1B527C"
INK = "#17466B"
BLUE = "#2E7EAF"
MID = "#6A8DA8"
BORDER = "#94B7D2"
PALE = "#EEF4F8"
PALE2 = "#E3EDF4"
ORANGE = "#C67A2F"
PALE_ORANGE = "#FBF1E4"
GREEN = "#34815F"
PALE_GREEN = "#E9F3EC"
WHITE = "#FFFFFF"

ET.register_namespace("", SVG)
root = ET.Element(tag("svg"), {
    "width": f"{W}px", "height": f"{H}px", "viewBox": f"0 0 {W} {H}",
    "version": "1.1", "data-figure": "ch03.action-response-route",
    "data-font-policy": "SimSun / SimHei / Times New Roman / Computer Modern",
})
ET.SubElement(root, tag("title")).text = "基于连续动态表征的动作后果预测"


def add(parent, name, **attrs):
    return ET.SubElement(parent, tag(name), {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def rect(parent, x, y, w, h, fill=WHITE, stroke=BORDER, sw: float = 2, r: float = 8):
    return add(parent, "rect", x=x, y=y, width=w, height=h, fill=fill,
               stroke=stroke, stroke_width=sw, rx=r)


def line(parent, x1, y1, x2, y2, color=INK, sw: float = 3, dash=None, arrow=False, role=None):
    group = parent
    if role:
        group = add(parent, "g", data_route_link=role)
    attrs = {"x1": x1, "y1": y1, "x2": x2, "y2": y2,
             "stroke": color, "stroke_width": sw, "stroke_linecap": "round"}
    if dash:
        attrs["stroke_dasharray"] = dash
    add(group, "line", **attrs)
    if arrow:
        # Arrowheads used in this figure are horizontal or vertical.
        if abs(x2-x1) >= abs(y2-y1):
            if x2 >= x1:
                pts = f"{x2},{y2} {x2-12},{y2-7} {x2-12},{y2+7}"
            else:
                pts = f"{x2},{y2} {x2+12},{y2-7} {x2+12},{y2+7}"
        else:
            if y2 >= y1:
                pts = f"{x2},{y2} {x2-7},{y2-12} {x2+7},{y2-12}"
            else:
                pts = f"{x2},{y2} {x2-7},{y2+12} {x2+7},{y2+12}"
        add(group, "polygon", points=pts, fill=color, stroke=color, stroke_width=1)
    return group


def poly(parent, points, fill="none", stroke=INK, sw=3, dash=None):
    attrs = {"points": " ".join(f"{x},{y}" for x, y in points),
             "fill": fill, "stroke": stroke, "stroke_width": sw,
             "stroke_linejoin": "round", "stroke_linecap": "round"}
    if dash:
        attrs["stroke_dasharray"] = dash
    return add(parent, "polygon", **attrs)


def circle(parent, cx, cy, r, fill=BLUE, stroke=WHITE, sw: float = 2):
    return add(parent, "circle", cx=cx, cy=cy, r=r, fill=fill, stroke=stroke, stroke_width=sw)


def label(parent, role, description, size, color, font_role=None):
    font_role = font_role or ("heading" if role in {"heading", "band-label"} else "body")
    return add(parent, "g", data_route_role=role, data_figure_label="true",
               aria_label=description, data_text_anchor="start",
               data_font_role=font_role, font_size=size, fill=color,
               font_family="SimSun")


def text_line(group, value, x, y, *, anchor="start", size=None, color=None,
              heading=False, scale=1.0):
    size = size or float(group.get("font-size", 44))
    color = color or group.get("fill", INK)
    runs = list(font_runs(value, heading=heading))
    widths = [text_width(chunk, size, family) for chunk, family in runs]
    total = sum(widths)
    cursor = x - (total/2 if anchor == "middle" else total if anchor == "end" else 0)
    target = group
    if scale != 1:
        target = add(group, "g", transform=f"translate({x} {y}) scale({scale}) translate({-x} {-y})")
    for (chunk, family), width in zip(runs, widths):
        t = add(target, "text", x=f"{cursor:.3f}", y=f"{y:.3f}",
                font_family=family, font_size=size, font_weight="400",
                font_style="normal", text_anchor="start", fill=color)
        t.text = chunk
        cursor += width


def fit_scale(value, size, max_width, *, heading=False):
    width = sum(text_width(chunk, size, family) for chunk, family in font_runs(value, heading=heading))
    return min(1.0, max_width / max(width, 1.0))


def formula(group, latex, x, y, max_width, size=28, color=INK):
    g, width = math_group(latex, x=x, y=y, font_size=size, fill=color, anchor="middle")
    if width > max_width:
        g, _ = math_group(latex, x=x, y=y,
                          font_size=max(16, size * max_width / width * .96),
                          fill=color, anchor="middle")
    group.append(g)


def panel(x, title, number, kind="process"):
    node = add(root, "g", data_route_node=kind, aria_label=title)
    rect(node, x, 102, 514, 710, WHITE, BORDER, 2.5, 13)
    add(node, "path", d=f"M {x+13} 103 H {x+501} Q {x+512} 103 {x+512} 115 V 164 H {x+2} V 115 Q {x+2} 103 {x+13} 103 Z",
        fill=NAVY, stroke="none")
    circle(node, x+44, 134, 23, WHITE, WHITE, 1)
    heading = label(node, "heading", f"{number} {title}", 50, WHITE, "heading")
    text_line(heading, str(number), x+44, 151, anchor="middle", size=50, color=NAVY, heading=True)
    title_scale = fit_scale(title, 50, 398, heading=True)
    text_line(heading, title, x+88, 151, anchor="start", size=50, color=WHITE,
              heading=True, scale=title_scale)
    return node


# Title strip.
rect(root, 20, 14, 2120, 72, NAVY, NAVY, 1, 12)
title = label(root, "heading", "基于连续动态表征的动作后果预测", 50, WHITE, "heading")
text_line(title, "基于连续动态表征的动作后果预测", 1080, 65,
          anchor="middle", size=50, color=WHITE, heading=True)

xs = [22, 556, 1090, 1624]
p1 = panel(xs[0], "预测性世界状态编码", 1, "input")
p2 = panel(xs[1], "动作对齐与分类消息传播", 2, "process")
p3 = panel(xs[2], "连续时间动力学演化", 3, "process")
p4 = panel(xs[3], "未来几何与运动预测", 4, "result")

# Panel 1 — predictive state from causal history only.
rect(p1, xs[0]+16, 178, 482, 226, PALE, BORDER, 2, 8)
rect(p1, xs[0]+16, 414, 482, 382, PALE, BORDER, 2, 8)
b1a = label(p1, "body", "当前连续动态场景表征及其组成", 44, INK)
text_line(b1a, "当前连续动态场景表征", xs[0]+257, 211, anchor="middle", scale=.88)
formula(b1a, r"\mathcal R_k(t_0)=(\mathcal G_k,\mathcal C_k,\mathcal M_k,\mathcal Z_k,\mathcal E_k)(t_0)", xs[0]+257, 250, 458, 28)
chips = [
    (xs[0]+27, 272, 218, 38, "位置 · 速度"),
    (xs[0]+263, 272, 218, 38, "几何 · 外观"),
    (xs[0]+27, 316, 218, 38, "运动不确定性"),
    (xs[0]+263, 316, 218, 38, "对象 / 部件归属"),
    (xs[0]+27, 360, 454, 36, "当前有效结构关系"),
]
for cx, cy, cw, ch, txt in chips:
    rect(p1, cx, cy, cw, ch, WHITE, BORDER, 1.7, 5)
    text_line(b1a, txt, cx+cw/2, cy+27, anchor="middle", scale=.74)

b1b = label(p1, "body", "历史观测与已执行动作编码为响应相关特征", 44, INK)
text_line(b1b, "截至起点的交互历史", xs[0]+257, 446, anchor="middle", scale=.88)
# Historical observations (blue) and executed actions (orange).
for i in range(8):
    col = BLUE if i < 6 else ORANGE
    rect(p1, xs[0]+57+i*43, 468, 31, 21, col, col, 1, 4)
text_line(b1b, "历史观测与已执行动作", xs[0]+257, 521, anchor="middle", scale=.78)
rect(p1, xs[0]+48, 537, 418, 76, WHITE, BORDER, 2, 7)
text_line(b1b, "历史时序 Transformer", xs[0]+257, 570, anchor="middle", scale=fit_scale("历史时序 Transformer", 44, 395))
text_line(b1b, "Temporal Self-Attention + FFN", xs[0]+257, 600, anchor="middle", scale=fit_scale("Temporal Self-Attention + FFN", 44, 395))
line(p1, xs[0]+257, 614, xs[0]+257, 630, INK, 3, arrow=True, role="flow")
formula(b1b, r"\mathbf r_{t_0}", xs[0]+257, 666, 160, 32)
text_line(b1b, "历史潜特征用于节点响应条件", xs[0]+257, 688, anchor="middle", scale=.70)
formula(b1b, r"\mathbf s_i(t_0)=(\mathbf x_i,\mathbf v_i,\mathbf r_i)", xs[0]+257, 715, 430, 29)
text_line(b1b, "位置与速度初始化；保留结构信息", xs[0]+257, 762, anchor="middle", scale=.72)

# Panel 2 — action alignment and typed graph messages.
rect(p2, xs[1]+16, 178, 482, 126, PALE_ORANGE, "#DDB47D", 2, 8)
rect(p2, xs[1]+16, 313, 482, 235, PALE, BORDER, 2, 8)
rect(p2, xs[1]+16, 557, 482, 239, PALE, BORDER, 2, 8)
b2a = label(p2, "body", "给定未来动作及其空间对齐", 44, ORANGE)
text_line(b2a, "给定未来动作（不读取未来观测）", xs[1]+257, 207, anchor="middle", scale=fit_scale("给定未来动作（不读取未来观测）", 44, 448), color=ORANGE)
formula(b2a, r"\mathbf a_{[t_0,t_0+T]}", xs[1]+105, 257, 130, 26, ORANGE)
rect(p2, xs[1]+174, 224, 170, 43, WHITE, "#DDB47D", 2, 7)
text_line(b2a, "动作编码器", xs[1]+259, 253, anchor="middle", scale=.78, color=ORANGE)
line(p2, xs[1]+139, 246, xs[1]+168, 246, ORANGE, 3, arrow=True, role="flow")
line(p2, xs[1]+348, 246, xs[1]+379, 246, ORANGE, 3, arrow=True, role="flow")
formula(b2a, r"\mathbf a_i(t)", xs[1]+430, 257, 100, 26, ORANGE)
text_line(b2a, "末端位姿 / 夹爪状态 / 机器人点流 → 空间对齐",
          xs[1]+257, 291, anchor="middle", scale=fit_scale("末端位姿 / 夹爪状态 / 机器人点流 → 空间对齐", 44, 448), color=ORANGE)

b2b = b2a
text_line(b2b, "分类消息传递网络", xs[1]+257, 341, anchor="middle", scale=.85, color=INK)
# Schematic relation graph.
line(p2, xs[1]+45, 404, xs[1]+102, 382, GREEN, 4, role="evidence")
line(p2, xs[1]+45, 404, xs[1]+83, 453, GREEN, 4, role="evidence")
line(p2, xs[1]+102, 382, xs[1]+146, 420, GREEN, 4, role="evidence")
line(p2, xs[1]+83, 453, xs[1]+146, 420, ORANGE, 4, dash="8 7", role="evidence")
for nx, ny in [(xs[1]+45,404),(xs[1]+102,382),(xs[1]+83,453),(xs[1]+146,420)]:
    circle(p2, nx, ny, 12, "#A9D0E5", BLUE, 2)
# Typed message MLPs.
mlps = [(355,"固定连接 MLP",GREEN),(403,"受限装配运动 MLP",GREEN),(451,"接触消息 MLP",ORANGE)]
for yy, txt, col in mlps:
    rect(p2, xs[1]+177, yy, 221, 39, PALE_GREEN if col == GREEN else PALE_ORANGE,
         "#A4CBB2" if col == GREEN else "#DDB47D", 2, 6)
    text_line(b2b, txt, xs[1]+287, yy+27, anchor="middle", scale=.60 if txt.startswith("受限") else .72, color=col)
    line(p2, xs[1]+399, yy+20, xs[1]+418, 424, col, 2.5, arrow=False, role="flow")
rect(p2, xs[1]+419, 397, 69, 57, WHITE, BORDER, 2, 6)
text_line(b2b, "加权聚合", xs[1]+453, 420, anchor="middle", scale=.58, color=INK)
text_line(b2b, "Σ", xs[1]+453, 446, anchor="middle", scale=.82, color=INK)
line(p2, xs[1]+151, 521, xs[1]+197, 521, GREEN, 3)
text_line(b2b, "有效结构边", xs[1]+252, 535, anchor="middle", scale=.62, color=GREEN)
line(p2, xs[1]+308, 521, xs[1]+354, 521, ORANGE, 3, dash="8 7")
text_line(b2b, "临时接触边", xs[1]+418, 535, anchor="middle", scale=.62, color=ORANGE)

b2c = b2a
formula(b2c, r"\mathbf m_i(t)=\sum_{j\in\mathcal N(i),\,r\in\mathcal Q_{\mathrm{eff}}}w_{ij}^{(r)}\psi_r(\mathbf s_i,\mathbf s_j,\mathbf e_{ij})", xs[1]+257, 613, 455, 25)
formula(b2c, r"+\mathbf m_i^{\mathrm{contact}}(t)", xs[1]+257, 653, 455, 28)
text_line(b2c, "有效关系来自研究三；无有效连接时不传递结构消息", xs[1]+257, 713, anchor="middle", scale=.67, color=INK)
text_line(b2c, "临时接触消息随预测几何更新", xs[1]+257, 758, anchor="middle", scale=.78, color=INK)

# Panel 3 — continuous-time dynamics and short-horizon assumptions.
rect(p3, xs[2]+16, 178, 482, 164, PALE, BORDER, 2, 8)
rect(p3, xs[2]+16, 351, 482, 226, PALE, BORDER, 2, 8)
rect(p3, xs[2]+16, 589, 482, 207, PALE_ORANGE, "#DDB47D", 2, 8)
b3a = label(p3, "body", "动作和消息条件下的状态变化率预测", 44, INK)
text_line(b3a, "状态变化率预测", xs[2]+257, 209, anchor="middle", scale=.88)
for xx, ww, latex in [(xs[2]+28,94,r"\mathbf s_i"),(xs[2]+132,94,r"\mathbf m_i"),(xs[2]+236,119,r"\mathbf a_i(t)")]:
    rect(p3, xx, 232, ww, 45, WHITE, BORDER, 1.7, 5)
    formula(b3a, latex, xx+ww/2, 263, ww-8, 23)
line(p3, xs[2]+357, 254, xs[2]+372, 254, INK, 2.5, arrow=True, role="flow")
rect(p3, xs[2]+377, 232, 65, 45, PALE2, BORDER, 1.7, 5)
text_line(b3a, "MLP", xs[2]+409, 262, anchor="middle", scale=.72)
line(p3, xs[2]+444, 254, xs[2]+455, 254, INK, 2.5, arrow=True, role="flow")
formula(b3a, r"\dot{\mathbf x}_i=\mathbf v_i,\quad \dot{\mathbf v}_i=f_\theta(\mathbf s_i,\mathbf m_i,\mathbf a_i(t))",
        xs[2]+257, 321, 466, 24)

b3b = b3a
text_line(b3b, "可微数值积分", xs[2]+257, 384, anchor="middle", scale=.88)
text_line(b3b, "起点状态 → 多步演化 → 连续时间查询", xs[2]+257, 423, anchor="middle", scale=fit_scale("起点状态 → 多步演化 → 连续时间查询", 44, 452))
# Evolving node state sequence.
pts = [(xs[2]+66,478),(xs[2]+244,466),(xs[2]+425,449)]
for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
    line(p3, x1+30, y1, x2-30, y2, INK, 4, arrow=True, role="flow")
for k,(cx,cy) in enumerate(pts):
    line(p3, cx-30, cy+24, cx, cy-5, GREEN, 4, role="evidence")
    line(p3, cx, cy-5, cx+30, cy+17, GREEN, 4, role="evidence")
    circle(p3, cx-30, cy+24, 9, "#A9D0E5", BLUE, 2)
    circle(p3, cx, cy-5, 9, "#A9D0E5", BLUE, 2)
    circle(p3, cx+30, cy+17, 9, ORANGE if k else "#A9D0E5", ORANGE if k else BLUE, 2)
    tl = [r"t_0",r"t_0+\tau_1",r"t_0+\tau_2"][k]
    formula(b3b, tl, cx, 532, 125, 24)
line(p3, xs[2]+67, 552, xs[2]+425, 552, ORANGE, 2.5, dash="8 6", arrow=True, role="evidence")
text_line(b3b, "预测几何 → 更新临时接触消息", xs[2]+257, 572, anchor="middle", scale=fit_scale("预测几何 → 更新临时接触消息", 44, 452), color=ORANGE)

b3c = b3a
text_line(b3c, "短时演化条件", xs[2]+257, 626, anchor="middle", scale=.88, color=ORANGE)
text_line(b3c, "持续结构关系在单次预测内保持有效", xs[2]+257, 677, anchor="middle", scale=fit_scale("持续结构关系在单次预测内保持有效", 44, 452), color=INK)
text_line(b3c, "历史响应特征作为固定条件", xs[2]+257, 726, anchor="middle", scale=fit_scale("历史响应特征作为固定条件", 44, 452), color=INK)
text_line(b3c, "起点位置与速度由当前表征初始化", xs[2]+257, 775, anchor="middle", scale=fit_scale("起点位置与速度由当前表征初始化", 44, 452), color=INK)

# Panel 4 — geometry mapping and continuous queries.
rect(p4, xs[3]+16, 178, 482, 347, PALE, BORDER, 2, 8)
rect(p4, xs[3]+16, 539, 482, 257, PALE2, BORDER, 2, 8)
b4a = label(p4, "body", "连续运动驱动的局部几何映射与未来状态", 44, INK)
text_line(b4a, "连续运动驱动局部几何映射", xs[3]+257, 211, anchor="middle", scale=fit_scale("连续运动驱动局部几何映射", 44, 452))
text_line(b4a, "同一场景的未来几何状态（示意）", xs[3]+257, 246, anchor="middle", scale=fit_scale("同一场景的未来几何状态（示意）", 44, 452), color=MID)
centers = [xs[3]+94, xs[3]+257, xs[3]+420]
for k,cx in enumerate(centers):
    # Local surface patch under a predicted curve.
    poly(p4, [(cx-62,344),(cx-9,321),(cx+65,340),(cx+11,365)], "#E3EDF4", "#B2CBDB", 2)
    heights = [(-2,10,14,4),(16,-10,24,10),(32,-34,24,20)][k]
    ybase = 320
    path = f"M {cx-56} {ybase+heights[0]} Q {cx-16} {ybase+heights[1]} {cx+2} {ybase+heights[2]} T {cx+57} {ybase+heights[3]}"
    add(p4, "path", d=path, fill="none", stroke=BLUE, stroke_width=5,
        stroke_linecap="round", stroke_linejoin="round")
    for dx,dy in [(-56,heights[0]),(-20,heights[1]+3),(2,heights[2]),(31,(heights[2]+heights[3])/2),(57,heights[3])]:
        circle(p4, cx+dx, ybase+dy, 5.5, BLUE, WHITE, 1.5)
    tm = [r"t_0",r"t_0+\tau",r"t_0+T"][k]
    formula(b4a, tm, cx, 414, 110, 25)
for cx in centers[:2]:
    line(p4, cx+69, 326, cx+91, 326, INK, 3, arrow=True, role="flow")
line(p4, centers[0], 270, centers[0], 296, ORANGE, 3, arrow=True, role="flow")
text_line(b4a, "外部动作", centers[0], 275, anchor="middle", scale=.66, color=ORANGE)
formula(b4a, r"(\widehat{\mathcal G}(t_0+\tau),\widehat{\mathcal M}(t_0+\tau)),\quad 0\leq\tau\leq T",
        xs[3]+257, 484, 456, 26)

b4b = label(p4, "body", "未来几何运动输出及任意时刻查询", 44, INK)
text_line(b4b, "输出与连续查询", xs[3]+257, 578, anchor="middle", scale=.88)
# Small trajectory chart.
line(p4, xs[3]+43, 748, xs[3]+237, 748, MID, 2.5, arrow=True)
line(p4, xs[3]+43, 748, xs[3]+43, 624, MID, 2.5, arrow=True)
add(p4, "path", d=f"M {xs[3]+44} 742 C {xs[3]+95} 731 {xs[3]+134} 690 {xs[3]+229} 635",
    fill="none", stroke=BLUE, stroke_width=4, stroke_linecap="round")
add(p4, "path", d=f"M {xs[3]+44} 742 C {xs[3]+103} 724 {xs[3]+159} 694 {xs[3]+229} 672",
    fill="none", stroke="#64A58F", stroke_width=4, stroke_linecap="round")
for cx,cy in [(xs[3]+44,742),(xs[3]+100,718),(xs[3]+157,682),(xs[3]+229,635)]:
    circle(p4, cx, cy, 4.5, BLUE, BLUE, 1)
text_line(b4b, "未来三维几何", xs[3]+362, 639, anchor="middle", scale=fit_scale("未来三维几何", 44, 202))
text_line(b4b, "连续位置与速度", xs[3]+362, 687, anchor="middle", scale=fit_scale("连续位置与速度", 44, 202))
text_line(b4b, "任意预测时刻查询", xs[3]+362, 735, anchor="middle", scale=fit_scale("任意预测时刻查询", 44, 202))
text_line(b4b, "不同节点的预测轨迹", xs[3]+141, 780, anchor="middle", scale=.68, color=MID)

# Training/update band (out) and independent evaluation band (check).
band1 = add(root, "g", data_route_band="out")
rect(band1, 22, 827, 2116, 151, PALE_GREEN, "#A6CDB2", 2, 10)
rect(band1, 23, 828, 286, 149, GREEN, GREEN, 1, 9)
band1_label = label(band1, "band-label", "训练与优化；跨窗口状态更新", 46, WHITE, "heading")
text_line(band1_label, "训练与优化", 166, 886, anchor="middle", size=46, color=WHITE, heading=True)
text_line(band1_label, "跨窗口状态更新", 166, 944, anchor="middle", size=46, color=WHITE, heading=True,
          scale=fit_scale("跨窗口状态更新", 46, 270, heading=True))
band1_text = label(band1, "band-text", "仅训练序列后续观测用于监督；新观测与已执行反馈用于跨窗口状态更新", 44, GREEN)
text_line(band1_text, "训练：仅用训练序列后续观测监督，多步轨迹、可见区域投影/深度及适用结构一致性",
          335, 872, anchor="start", scale=fit_scale("训练：仅用训练序列后续观测监督，多步轨迹、可见区域投影/深度及适用结构一致性", 44, 1772))
line(band1, 329, 901, 2127, 901, "#B8D3BF", 1.5)
text_line(band1_text, "更新：当前世界表征与交互历史 + 已执行反馈/新增观测 → 修正状态并重新发起预测",
          335, 952, anchor="start", scale=fit_scale("更新：当前世界表征与交互历史 + 已执行反馈/新增观测 → 修正状态并重新发起预测", 44, 1772))

band2 = add(root, "g", data_route_band="check")
rect(band2, 22, 990, 2116, 138, PALE, BORDER, 2, 10)
rect(band2, 23, 991, 286, 136, "#DCE9F1", BORDER, 1, 9)
band2_label = label(band2, "band-label", "独立实验检验", 46, INK, "heading")
text_line(band2_label, "独立实验", 166, 1048, anchor="middle", size=46, color=INK, heading=True,
          scale=fit_scale("独立实验", 46, 260, heading=True))
text_line(band2_label, "检验", 166, 1098, anchor="middle", size=46, color=INK, heading=True,
          scale=fit_scale("检验", 46, 260, heading=True))
band2_text = label(band2, "band-text", "实验数据、方法验证与科学问题检验", 44, INK)
col_x = [327, 930, 1533]
col_w = 592
for xx in [920, 1523]:
    line(band2, xx, 1003, xx, 1116, BORDER, 1.5)
for xx, head, body in [
    (col_x[0], "实验数据", "DROID · PointWorld-DROID · PhysTwin"),
    (col_x[1], "方法验证", "未来轨迹与几何误差 · 表征消融"),
    (col_x[2], "科学问题检验", "状态扰动 · 时间误差传递 · 部件响应范围"),
]:
    text_line(band2_text, head, xx+col_w/2, 1039, anchor="middle", scale=fit_scale(head, 44, col_w-28), color=GREEN)
    text_line(band2_text, body, xx+col_w/2, 1088, anchor="middle",
              scale=fit_scale(body, 44, col_w-28), color=INK)

# Keep all labels above diagram strokes and card fills after grouped construction.
for container in root.iter():
    if container.get("data-route-node") or container.get("data-route-band"):
        overlays = [child for child in list(container) if child.get("data-figure-label") == "true"]
        for overlay in overlays:
            container.remove(overlay)
            container.append(overlay)

# Write the editable vector source and a PDF matching the established page size.
figure_dir = HERE.parent / "chapters" / "ch03-plan" / "action-response-route"
figure_dir.mkdir(parents=True, exist_ok=True)
source = figure_dir / "diagram.svg"
target = figure_dir / "figure.pdf"
save_svg(root, source)
export_svg(source, target, page_size=(1620.0, 855.0))
print(f"Wrote {source}")
print(f"Wrote {target}")
