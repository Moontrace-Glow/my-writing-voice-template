# 我的文风（模板）/ My Writing Voice (Template)

空白文风模板：先按题库校准出属于你自己的文风规则卡，再用它起草、改稿与评审，并随每轮改稿自我校准。

A blank writing-voice template: calibrate your own style card through the questionnaire, then draft, revise and review academic prose in your own voice -- refining the rules with every rewrite.

**版本 / Version:** 1.0.1

> **白板声明 / Blank-template notice**：仓库中不含任何特定使用者的文风数据。首次启用须先用 `references/questionnaire.md` 与真实样本把 `references/style-card.md` 从 v0 校准到 v1。此后全部判断以规则卡为准，不以模型语感为准。
> No personal writing-voice data is bundled. Calibrate `references/style-card.md` from v0 to v1 using `references/questionnaire.md` and real samples before first use.

---

## 功能 / Features

| 动作 / Action | 工作流 / Workflow | 产出 / Output |
|---|---|---|
| 写稿 / Draft | 定文体 → 补信息 → 报规则 → 写 → 四步自检 | 正文 + 自检说明 + 1–2 处可选替换句 |
| 改稿 / Revise | 定文体与尺度 → 信息量守恒改写 → 改动清单 | 改后全文 + 原文/改后对照 + 规则依据 |
| 思路评审 / Review | L3 思路 → L2 文风 → L1 语气逐层对照 | 差异说明 + 1–2 处完整段落示范 |

两道关：**像不像**（对照规则卡）与 **够不够成熟**（论证落点、措辞准确、语体正式、铺开而非压缩）。冲突时先成熟，再像。

Two gates: resemblance to the rule card, and maturity (argument landing, defensible wording, formal register, expansion over compression). Maturity wins when they conflict.

## 触发示例 / Example prompts

- 用我的文风写一段文献综述。
- 按我的风格改这一段。
- 审一下这段像不像我写的。
- 接着我上一段的调子写。

## 不触发边界 / Out of scope

通用写作、翻译、摘要、润色通用文本（未指向使用者本人文风）；非中文人文社科类文本；无规则卡且不希望校准的一次性写作。

Not for: generic writing, translation, summarization, non-Chinese humanities/social-science prose, or one-off writing without calibration.

## 安装 / Installation

1. 解压 `my-writing-voice-template.zip`，得到 `my-writing-voice-template/` 目录。
2. 将整个目录放入 `~/.workbuddy/skills/`（Windows: `C:\Users\<用户名>\.workbuddy\skills\`）。
3. 目录名必须与 `SKILL.md` 中的 `name` 逐字符一致。
4. 刷新会话后说出触发问法；首次使用先完成规则卡校准。

平台导入请用 `my-writing-voice-template-import.zip`（包根部直接包含 `SKILL.md`）。
For platform import, use `my-writing-voice-template-import.zip` (with `SKILL.md` at archive root).

## 依赖 / Requirements

- Python ≥ 3.11；`scripts/quantify.py` 仅用标准库，用于句长、段长、虚词等量化自检。
- 不需要第三方包；不需联网。

## 文风数据 / Voice data

仓库为空白模板，`references/style-card.md` 初始为 v0。文风规则由使用者用真实样本校准后写入本地副本，不随仓库分发。

The repository is a blank template with `style-card.md` at v0. Voice rules are calibrated locally from the user's own samples and are never distributed with the repository.

## 目录结构 / Repository layout

```
SKILL.md                  # 技能定义 / definition
avatar.png                # 头像 512×512 PNG / avatar
locales/                  # 中英显示名与简介 / display names and briefs
references/
  anti-ai.md              # 反向禁令 / anti-AI patterns
  genre-matrix.md         # 文体矩阵 / genre matrix
  questionnaire.md        # 校准题库 / calibration questionnaire
  style-card.md           # 文风规则卡（v0 空白）/ voice rule card (blank v0)
scripts/quantify.py       # 量化自检 / quantitative self-check
```

## 版本 / Changelog

- **v1.0.1**：脱敏为白板模板；补齐平台 frontmatter 字段；头像与打包规范对齐；frontmatter 全值加引号以通过 YAML 解析。
- **v1.0.0**：首个可用版本（含个人文风数据，已不分发）。

Desensitized to a blank template, platform-ready frontmatter and avatar, YAML-safe quoting in v1.0.1. The original v1.0.0 contained personal voice data and is not distributed.
