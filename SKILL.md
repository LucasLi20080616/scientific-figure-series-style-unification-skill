---
name: scientific-figure-series-style-unification
description: "科研绘图·系列图素材与风格统一 Skill：把一套科研插图（SVG 图稿）的对象画法、图标、配色、字体、线宽统一到同一套视觉规则，并在新增/替换图稿时沿用已确认的素材映射与样式配置。核心：先解析输入（图稿清单/对象说明/可用素材/参考样式）→ 盘点素材并建立 object→asset 映射 → 提取并定义统一样式配置 → 逐图应用样式（只改视觉、不改科学内容）→ 输出可编辑 SVG + PNG 预览 → 落盘可复用映射与配置 → 写 result.json。红线：保留每张图的科学内容、布局朝向、节点数量与标签、连接拓扑不被篡改；素材对应关系与样式配置单一来源、可复用。"
---

# 科研绘图·系列图素材与风格统一 Skill

## 1. 何时使用（适用条件）

当输入同时满足以下特征时使用本 Skill：

- 输入是一组**科研图稿**（通常为可编辑的 SVG 矢量图，或待增补/替换的图稿），配**对象说明、可用素材、参考图或明确的样式要求**（由 `/input/case.json` 与 `task.md` 组织提供）；
- 任务要求让**同一系列的多张图稿**在对象画法、图标、配色、字体、线宽上保持统一；
- 需要**保留每张图原有的科学内容**（节点数量、布局朝向、标签文字、连接拓扑、分区顺序），只统一视觉风格；
- 需要产出**可复用的素材映射（object→asset）与样式配置**，供新增/替换图稿时继续沿用。

**不适用**：从零创作全新科学内容、统计图表生成（已有专门 Skill）、"顶刊风格"或"去 AI 味"的美化（非本课题唯一评判）。本 Skill 专注**一致性与规则复用**，不自行发明科学内容。

## 2. 核心原则（红线，逐条不可违反）

1. **先解析输入，再动手。** 先完整读 `task.md` 与 `/input/case.json`，锁定 `case_id`、`output_contract` 的**全部字段**、图稿清单、每个对象的科学含义、可用素材及数量、参考样式规则。**不凭图名臆断**。
2. **科学内容为最高优先，只改视觉。** 统一的是对象画法、图标、配色、字体、线宽、留白；**不得**改标签文字、节点数量、布局朝向、连接拓扑、分区顺序。任何一步若需改动内容，必须显式说明原因。
3. **素材映射显式、可复用。** object → asset/icon 的对应关系写入 `asset_mapping.json`；每类对象用哪个素材、数量多少，逐项核对并记录。新增/替换图稿沿用同一映射。
4. **样式配置单一来源。** colors / fonts / stroke / icon-style 写入 `style_config.yaml`；所有图从同一配置取样式，**禁止**逐图各定一套。
5. **先提取，再统一。** 从参考图稿/样式要求中提取既有样式令牌（颜色、字体、线宽、图标画法），建立"旧样式→统一样式"的映射；不凭空发明样式。
6. **可编辑矢量 + 预览。** 每张图输出可编辑 **SVG**（权威产物）+ **PNG 预览**；SVG 文本可被他人读取、再编辑。
7. **配置与映射独立于单张图。** `style_config.yaml` 与 `asset_mapping.json` 是独立产物，新增/替换图稿时直接复用，不重写规则。
8. **逐图核对一致性。** 每张图应用样式后，自检：节点数、标签、拓扑、布局朝向是否与源一致；颜色/字体/线宽是否与 style_config 一致。
9. **如实说明状态与限制。** 某素材缺失、某样式无法确认、某图无法渲染时，显式说明，不捏造生成状态；`status=partial` 时列明局限。
10. **交付 result.json。** 含 `case_id` + `output_contract` 全部字段 + `status`/`sources`/`uncertainty`/`change_records`。

## 3. 执行流程（按顺序执行）

### S0 读取输入，锁定边界

- 读 `/input/task.md` 与 `/input/case.json`：`case_id`、`output_contract` 全部字段、图稿清单、对象清单（科学含义）、可用素材清单（名称+数量）、参考图或样式要求。
- 明确"要统一哪些图、每个对象用哪个素材、参考样式是什么"。

### S1 素材盘点与映射

- 列出所有对象与所有可用素材，建立 `object → asset` 对应关系（含数量），写入 `asset_mapping.json`。
- 核对：案例指定的对象数量、素材数量、对应关系是否逐项落实；不一致处显式记录。

### S2 样式提取与定义

- 从参考图稿/样式要求提取样式令牌：颜色（fill/stroke）、字体（family/字号）、线宽、图标画法、留白。
- 写入 `style_config.yaml`：统一色板、字体、线宽、图标风格、面板编号规则。这是**唯一**样式来源。

### S3 逐图统一（保留内容）

- 对每张图稿：
  1. 读取 SVG 文本，记录节点数、标签文字、连接拓扑、布局朝向（作为"内容基线"）。
  2. 按 `asset_mapping` 把对象替换/对齐到确认素材（保持位置与数量）。
  3. 按 `style_config` 统一颜色、字体、线宽、图标风格。
  4. 输出统一后的 SVG。
- **不改变**：节点数、标签文字、拓扑、布局朝向。视觉属性之外的任何改动都要记录到 `change_records`。

### S4 预览渲染

- 每张统一后的 SVG 渲染 PNG 预览（矢量优先；预览用于核对，不是权威产物）。
- 若运行环境无 SVG→PNG 渲染器，如实说明，交付 SVG 并在 `uncertainty` 注明"PNG 未渲染"。

### S5 复用配置落盘

- `style_config.yaml` 与 `asset_mapping.json` 独立落盘，作为新增/替换图稿时复用的单一来源。

### S6 写 result.json

- `/app/output/result.json`：含 `case_id` + `output_contract` 全部字段 + `status`（success/partial/failed）+ `sources` + `uncertainty` + `change_records`。
- 同目录保留：统一后的 SVG、PNG 预览、样式配置、素材映射、内容基线核对记录。

## 4. 素材映射与样式配置规范

### 4.1 asset_mapping（object → asset）

```json
{
  "objects": [
    {"object_id": "cell", "science_meaning": "细胞", "asset": "assets/cell.svg", "count": 12},
    {"object_id": "nucleus", "science_meaning": "细胞核", "asset": "assets/nucleus.svg", "count": 12}
  ]
}
```

- `object_id` 稳定、可追溯；`asset` 指向实际素材；`count` 与图稿中该对象出现次数一致。
- 新增/替换图稿时，沿用同一 `object_id → asset` 映射。

### 4.2 style_config（统一视觉规则）

```yaml
colors:
  primary: "#0072B2"
  secondary: "#D55E00"
  accent: "#009E73"
  text: "#000000"
  background: "#FFFFFF"
font:
  family: "Arial"
  size_min: 8
  title_size: 11
stroke:
  width: 1.0
  node_outline: 0.75
icons:
  style: "flat"        # flat / line / filled
  corner_radius: 2
panels:
  label_format: "(a)"  # 面板编号格式
```

- 所有图从这份配置取色/字体/线宽；色板用色盲友好 + 灰度可辨方案。

## 5. 一致性自检清单（逐图）

- [ ] 节点数量与源图一致（不多不少）。
- [ ] 标签文字与源图一致（未篡改科学内容）。
- [ ] 连接拓扑与源图一致（边/箭头/层级未变）。
- [ ] 布局朝向与源图一致（上下左右/分区顺序未变）。
- [ ] object→asset 映射与 asset_mapping 一致，数量正确。
- [ ] 颜色/字体/线宽与 style_config 一致。
- [ ] 输出为可编辑 SVG + PNG 预览。
- [ ] 新增/替换图稿沿用了同一 style_config 与 asset_mapping。

## 6. 异常处理（稳健性）

| 情形 | 处置 |
|---|---|
| 某素材缺失 | 显式标记 `ASSET_MISSING`，用占位并说明，不静默替换 |
| 某样式无法确认 | 标记 `STYLE_UNKNOWN`，从参考图推断并记录依据 |
| 图稿无法解析（非 SVG/损坏） | 显式报错，说明该图可处理范围，`status=partial` |
| 无 SVG→PNG 渲染器 | 交付 SVG，`uncertainty` 注明 PNG 未渲染 |
| 对象数量与要求不符 | 记录差异，说明原因，不强行增删 |
| 权限/连接失败 | 显式报错，保留已有产物，说明局限 |
| 布局朝向被要求保持但冲突 | 优先保持内容，记录冲突与选择依据 |

## 7. 输出结构约定

```text
/app/output/
├── result.json              # case_id + output_contract 全部字段 + status/sources/uncertainty/change_records
├── figures/                 # 统一后的可编辑 SVG + PNG 预览（每张）
├── asset_mapping.json       # object→asset 映射（可复用）
├── style_config.yaml        # 统一样式配置（可复用）
├── content_baseline.md      # 每张图的节点数/标签/拓扑/朝向基线（一致性核对）
└── change_records.md        # 视觉之外的所有改动说明
```

## 8. 针对本课题固定案例的要点

本课题测试案例（case-0101 ~ case-0104）由平台运行时提供，输入含图稿、对象说明、可用素材、参考图/样式要求；图稿数量、替换内容、对象数量、样式规则随案例变化。注意：

1. **以 /input 实际文件为准**：读实际图稿与说明，不依据文件名臆断；参考图是样式来源，不是"照着重画"。
2. **先建映射与样式，再逐图统一**：`asset_mapping` 与 `style_config` 先落盘，再应用到每张图，保证全系列同源。
3. **内容保真优先**：节点数、标签、拓扑、朝向不可变；统一只动视觉属性。
4. **可复用是验收点**：新增/替换图稿时，直接沿用已确认的映射与配置，不重新发明。
5. **无金标准对照图**：正确性依据是输入的对象说明、素材清单、样式要求 + 源图内容；不假设存在隐藏 gold 图，不猜"应该长什么样"。

## 9. 交付前自检清单

- [ ] case_id 与 output_contract 全部字段已锁定并填满 result.json。
- [ ] asset_mapping 覆盖全部对象，数量与图稿一致。
- [ ] style_config 单一来源，全部图同源取样式。
- [ ] 每张图内容基线（节点/标签/拓扑/朝向）已记录并核对未变。
- [ ] 输出为可编辑 SVG + PNG 预览（无渲染器则如实说明）。
- [ ] 新增/替换图稿沿用同一映射与配置。
- [ ] result.json 含 status/sources/uncertainty/change_records，真实。
- [ ] 缺失/无法确认/失败项全部显式说明，未掩盖。

## 10. 最小调用示例（示意，非正式案例结果）

见本目录 `resources/example.md`（其中输出为**示意示例**，用于说明接口与流程，不冒充任何正式案例结果）。
