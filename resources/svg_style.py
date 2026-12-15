# -*- coding: utf-8 -*-
"""SVG 系列图样式提取与统一参考实现（可复跑、可复用）。

依赖：仅标准库（xml.etree.ElementTree / json / os / re / collections）。
这是给 Agent 的参考实现，示范「提取样式令牌 → 建立旧色→新色映射 → 统一应用」
的正确顺序；实际案例中应据 /input/case.json 与 task.md 的素材/样式要求调整。

核心约束：**只改视觉属性（fill/stroke/font），不改结构（节点/标签/拓扑/位置）**。
"""
from __future__ import annotations

import json
import os
import re
import xml.etree.ElementTree as ET

SVG_NS = "{http://www.w3.org/2000/svg}"


def _tag(name):
    return SVG_NS + name


# ---------------------------------------------------------------------------
# 1. 样式令牌提取（只读，不改结构）
# ---------------------------------------------------------------------------

def extract_style_tokens(svg_path):
    """从参考 SVG 提取颜色/字体/线宽令牌，返回字典与频次。"""
    tree = ET.parse(svg_path)
    root = tree.getroot()
    tokens = {"fills": {}, "strokes": {}, "fonts": {}, "stroke_widths": {}}
    for el in root.iter():
        style = el.get("style", "")
        fill = el.get("fill") or _parse_style(style, "fill")
        stroke = el.get("stroke") or _parse_style(style, "stroke")
        sw = el.get("stroke-width") or _parse_style(style, "stroke-width")
        ff = el.get("font-family") or _parse_style(style, "font-family")
        if fill and fill not in ("none", "inherit"):
            tokens["fills"][fill] = tokens["fills"].get(fill, 0) + 1
        if stroke and stroke not in ("none", "inherit"):
            tokens["strokes"][stroke] = tokens["strokes"].get(stroke, 0) + 1
        if ff:
            tokens["fonts"][ff] = tokens["fonts"].get(ff, 0) + 1
        if sw:
            tokens["stroke_widths"][sw] = tokens["stroke_widths"].get(sw, 0) + 1
    return tokens


def _parse_style(style, key):
    m = re.search(r"(?:^|;)\s*" + re.escape(key) + r"\s*:\s*([^;]+)", style)
    return m.group(1).strip() if m else None


# ---------------------------------------------------------------------------
# 2. 颜色映射（旧色 -> 统一样式色）
# ---------------------------------------------------------------------------

def build_color_map(tokens, style_config):
    """把提取到的旧颜色映射到 style_config 里的统一色板。

    映射策略：按频次降序，依次分配 primary/secondary/accent/text/gray；
    未知旧色保留原值（避免篡改内容），并记录。
    """
    palette = [style_config["colors"].get(k) for k in
               ("primary", "secondary", "accent", "text", "gray")]
    palette = [c for c in palette if c]
    ordered = sorted(tokens["fills"].items(), key=lambda kv: -kv[1])
    color_map = {}
    for i, (old, _cnt) in enumerate(ordered):
        color_map[old] = palette[i] if i < len(palette) else old
    return color_map


# ---------------------------------------------------------------------------
# 3. 样式统一应用（只改视觉，不改结构）
# ---------------------------------------------------------------------------

def apply_style(svg_path, out_path, color_map, style_config):
    """把统一颜色/字体/线宽应用到 SVG，保留节点/标签/拓扑/位置不变。

    返回改动计数（只统计视觉属性改动）。
    """
    tree = ET.parse(svg_path)
    root = tree.getroot()
    font = style_config["font"]["family"]
    stroke_width = str(style_config["stroke"]["width"])
    changed = {"fill": 0, "stroke": 0, "font": 0, "stroke_width": 0}

    for el in root.iter():
        if not isinstance(el.tag, str):
            continue
        # fill
        if el.get("fill") and el.get("fill") in color_map:
            el.set("fill", color_map[el.get("fill")])
            changed["fill"] += 1
        # stroke
        if el.get("stroke") and el.get("stroke") in color_map:
            el.set("stroke", color_map[el.get("stroke")])
            changed["stroke"] += 1
        # font-family
        if el.get("font-family"):
            el.set("font-family", font)
            changed["font"] += 1
        # stroke-width（仅对"线"类元素，避免改节点内部细线）
        if el.tag in (_tag("path"), _tag("line"), _tag("polyline"), _tag("polygon")):
            if el.get("stroke-width"):
                el.set("stroke-width", stroke_width)
                changed["stroke_width"] += 1

    tree.write(out_path, encoding="utf-8", xml_declaration=True)
    return changed


# ---------------------------------------------------------------------------
# 4. 内容基线核对（保证节点数/标签/拓扑未被篡改）
# ---------------------------------------------------------------------------

def content_baseline(svg_path):
    """统计节点（有 id/class 的元素）、文本标签、连接边，用于一致性核对。"""
    tree = ET.parse(svg_path)
    root = tree.getroot()
    nodes = set()
    texts = []
    edges = 0
    for el in root.iter():
        if el.get("id"):
            nodes.add(el.get("id"))
        if el.tag == _tag("text") and el.text and el.text.strip():
            texts.append(el.text.strip())
        if el.tag in (_tag("path"), _tag("line"), _tag("polyline")) and el.get("stroke"):
            edges += 1
    return {"nodes": len(nodes), "texts": texts, "edges": edges}


# ---------------------------------------------------------------------------
# 5. 主流程
# ---------------------------------------------------------------------------

def unify_series(figures, style_config, asset_mapping, out_dir):
    """对系列图统一样式：提取参考样式 → 建颜色映射 → 逐图应用 → 出基线报告。"""
    os.makedirs(out_dir, exist_ok=True)
    # 用第一张图作为样式提取来源（实际案例可指定参考图）
    ref_tokens = extract_style_tokens(figures[0])
    color_map = build_color_map(ref_tokens, style_config)

    results = []
    for fig in figures:
        base = os.path.splitext(os.path.basename(fig))[0]
        out = os.path.join(out_dir, base + "_unified.svg")
        changed = apply_style(fig, out, color_map, style_config)
        baseline_before = content_baseline(fig)
        baseline_after = content_baseline(out)
        results.append({
            "figure": base, "out": out, "changed": changed,
            "nodes_before": baseline_before["nodes"],
            "nodes_after": baseline_after["nodes"],
            "texts_unchanged": baseline_before["texts"] == baseline_after["texts"],
            "edges_before": baseline_before["edges"],
            "edges_after": baseline_after["edges"],
        })
    return {"color_map": color_map, "results": results}


if __name__ == "__main__":
    # 自测：构造示意 SVG 跑一遍（非正式案例结果）
    demo_svg = """<svg xmlns="http://www.w3.org/2000/svg">
      <rect id="a" x="10" y="10" width="40" height="40" fill="#ff0000" stroke="#000000" stroke-width="2"/>
      <text id="t" x="10" y="70" font-family="Times">A</text>
      <path id="e" d="M10 10 L60 60" stroke="#000000" stroke-width="2"/>
    </svg>"""
    os.makedirs("/tmp/svgtest", exist_ok=True)
    with open("/tmp/svgtest/fig1.svg", "w", encoding="utf-8") as f:
        f.write(demo_svg)
    style = {
        "colors": {"primary": "#0072B2", "secondary": "#D55E00",
                   "accent": "#009E73", "text": "#000000", "gray": "#999999"},
        "font": {"family": "Arial"},
        "stroke": {"width": "1.0"},
    }
    res = unify_series(["/tmp/svgtest/fig1.svg"], style, {}, "/tmp/svgtest/out")
    print(json.dumps(res, ensure_ascii=False, indent=2))
