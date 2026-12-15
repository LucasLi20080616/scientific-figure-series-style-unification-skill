# 最小调用示例（示意，非正式案例结果）

> 以下输入/输出均为**示意示例**，仅用于说明本 Skill 的接口与完整使用流程，不冒充任何正式案例结果。

## 输入

`/input/case.json`（节选）：

```json
{
  "case_id": "demo-000",
  "task": "统一三张细胞示意图的配色与字体，替换图标为指定素材，保留节点与标签",
  "output_contract": {
    "figures": "统一后的图稿路径",
    "asset_mapping": "素材对应关系",
    "style_config": "样式配置",
    "report": "一致性核对说明"
  }
}
```

`/input/task.md`：给三张 SVG 图稿（fig_a/fig_b/fig_c）、对象说明（细胞/细胞核/膜）、可用素材（assets/*.svg）、参考样式（主色蓝、字体 Arial、线宽 1pt）；要求统一后保留每张图的节点数量、标签文字、连接拓扑与布局朝向。

## 调用流程

1. S0 读 case.json/task.md，锁定 case_id 与 output_contract 字段。
2. S1 建立 object→asset 映射（cell→assets/cell.svg 等，数量核对），写 asset_mapping.json。
3. S2 从参考图提取样式令牌，写 style_config.yaml（primary=#0072B2、font=Arial、stroke=1.0）。
4. S3 逐图应用样式（只改 fill/stroke/font/stroke-width），保留节点/标签/拓扑/朝向。
5. S4 渲染 PNG 预览（有渲染器时）。
6. S5 落盘 asset_mapping.json + style_config.yaml。
7. S6 写 result.json（case_id + 全部字段 + status/sources/uncertainty/change_records）。

## 示意输出

`/app/output/result.json`（节选，示意）：

```json
{
  "case_id": "demo-000",
  "status": "success",
  "figures": "figures/fig_a_unified.svg, figures/fig_b_unified.svg, figures/fig_c_unified.svg",
  "asset_mapping": "asset_mapping.json",
  "style_config": "style_config.yaml",
  "report": "content_baseline.md",
  "sources": ["fig_a.svg", "fig_b.svg", "fig_c.svg", "assets/"],
  "uncertainty": "PNG 预览依赖渲染器，如不可用则仅交付 SVG",
  "change_records": []
}
```

## 说明

- 本示例输出为示意，不冒充任何正式案例结果；正式结果由平台固定案例运行时按相同流程产生。
- 依赖仅标准库，参考脚本见 `resources/svg_style.py`，样式模板见 `resources/style_config.template.yaml`，映射模板见 `resources/asset_mapping.template.json`。
