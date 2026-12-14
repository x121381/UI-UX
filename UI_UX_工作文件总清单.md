# UI/UX 工作文件总清单

## 一、日常使用的三个入口

| 文件 | 负责什么 | 什么时候用 |
|---|---|---|
| [通用_UI_UX_设计规范_v3.0_自主设计版.docx](通用_UI_UX_设计规范_v3.0_自主设计版.docx) | 设计原则、Token、组件、表单、动效、响应式、无障碍、商业级主动审计、重构与真实验收规则 | 需要确定“应该怎么做、做到什么程度”时 |
| [UI_UX_大白话术语对照.md](UI_UX_大白话术语对照.md) | 把“底下弹个条”“右边滑出来”等日常表达映射为专业组件和交互 | 描述需求、理解组件名称、区分易混淆概念时 |
| [图标调用速查.md](图标调用速查.md) | 图标中文别名、风格选择、命令行示例、输出格式和离线说明 | 需要查找、生成或导出图标时 |

**日常不需要手动打开其他文件。直接描述需求，我会自动组合规范、术语和图标工具。**

## 二、图标实际调用所需文件

| 文件或目录 | 作用 | 是否需要手动处理 |
|---|---|---|
| [icones.py](uiux_spec/icones_tool/icones.py) | 搜索图标、解析中文、筛选风格、生成 SVG/TSX/Vue 等代码、管理缓存 | 我调用；需要命令行时也可自行运行 |
| [icon_aliases.json](uiux_spec/icones_tool/icon_aliases.json) | 105 组中文大白话到英文检索词、首选图标 ID 的映射 | 新增或调整中文叫法时编辑 |
| [catalog-manifest.json](uiux_spec/icones_tool/catalog-manifest.json) | 图标数量、默认风格集合、离线集合和验证状态清单 | 查看当前能力时打开 |
| [collections-meta.json](uiux_spec/icones_tool/data/collections-meta.json) | 273 个有效集合、581,464 个图标名称的全量索引 | 后台检索数据，不需手动阅读 |
| [collections.json](uiux_spec/icones_tool/data/collections.json) | 集合名称、作者、许可证等索引 | 查询集合与许可证时使用 |
| [llms.txt](uiux_spec/icones_tool/data/llms.txt) | Icônes 官方 Agent 调用说明 | 需要核对在线接口时参考 |
| [collections/](uiux_spec/icones_tool/data/collections/) | 九个完整离线集合：Lucide、Tabler、MDI、Phosphor、Solar、Logos、Line MD、Struq、SVG Spinners | 后台生成 SVG，不需手动阅读 |
| [cache/](uiux_spec/icones_tool/cache/) | 已生成或下载的 SVG 缓存 | 需要复用实际 SVG 文件时取用 |
| [examples/](uiux_spec/icones_tool/examples/) | 删除、GitHub、动画加载等示例输出 | 查看输出格式示例 |
| [validate_icones_tool.py](uiux_spec/icones_tool/validate_icones_tool.py) | 检查全部中文别名、首选 ID、风格结果和 SVG XML | 修改别名或更新索引后运行 |
| [validation-report.json](uiux_spec/icones_tool/validation-report.json) | 图标工具最终自检结果 | 查看是否全部通过 |
| [THIRD_PARTY_LICENSES.md](uiux_spec/icones_tool/THIRD_PARTY_LICENSES.md) | 九个离线集合的作者、许可证与上游链接 | 再分发图标前核对 |

### 图标调用关系

```text
你的大白话
  → icon_aliases.json 识别语义
  → collections-meta.json 搜索 58 万余个名称
  → 按规范确定 Line / Filled / Duotone / Color 等风格
  → collections/ 或 Iconify API 取得图形
  → cache/ 保存 SVG
  → icones.py 输出 SVG、React、Vue、UnoCSS 等格式
```

九个离线集合可直接使用；其他集合首次获取图形时需要联网，之后进入缓存。

## 三、二次仓库学习总结与研究证据

| 文件 | 内容 | 日常使用 |
|---|---|---|
| [06-second-pass-summary.md](uiux_spec/research/06-second-pass-summary.md) | shadcn/ui、Motion Primitives、cal.com/cal.diy 二次学习与综合结论 | 需要理解规范为何采用某些规则时 |
| [08-icones.md](uiux_spec/research/08-icones.md) | Icônes 源码机制、本地工具结构、429 处理与验证结论 | 需要理解图标工具实现时 |
| [00-token-evidence.md](uiux_spec/research/00-token-evidence.md) | Token、主题、对比度和无障碍的一手源码证据 | 审计依据 |
| [00-benchmark.md](uiux_spec/research/00-benchmark.md) | 多仓库横向基准 | 审计依据 |
| [01-penpot.md](uiux_spec/research/01-penpot.md) | Penpot 三层 Token、组件状态与焦点规则 | 审计依据 |
| [02-plane.md](uiux_spec/research/02-plane.md) | Plane 深度层级、容器查询与组件边界 | 审计依据 |
| [03-caldiy.md](uiux_spec/research/03-caldiy.md) | cal.com/cal.diy 表单、异步、状态色和组件变体 | 审计依据 |
| [04-shadcn.md](uiux_spec/research/04-shadcn.md) | shadcn/ui 语义色、主题轴、组件文档与 Registry | 审计依据 |
| [05-motion-primitives.md](uiux_spec/research/05-motion-primitives.md) | Motion Primitives 动效、退出生命周期、数字/文字动画与风险 | 动效专项依据 |

这些报告是规范的证据附件，不影响日常图标或组件调用。克隆的六个仓库已经清理，报告和生成数据仍保留。

## 四、规范文档的校验与预览文件

| 文件 | 用途 |
|---|---|
| [通用_UI_UX_设计规范_v3.0_校验版.pdf](uiux_spec/通用_UI_UX_设计规范_v3.0_校验版.pdf) | 92 页固定版式预览、打印或核对分页 |
| [qa_report.json](uiux_spec/qa_report.json) | DOCX 结构、目录、页码、表格、页脚、PDF 和元数据检查结果 |

DOCX 用于继续编辑，PDF 用于查看固定版式；两者内容对应。

## 五、只有重新生成规范时才需要

| 文件 | 作用 |
|---|---|
| [build_spec_v3.py](uiux_spec/build_spec_v3.py) | 组装并生成完整规范 |
| [docx_kit.py](uiux_spec/docx_kit.py) | 页面、标题、表格、代码块、目录、页眉页脚构建器 |
| [spec_front.py](uiux_spec/spec_front.py) | 文档信息、阅读指南、第 1–2 章 |
| [spec_foundations.py](uiux_spec/spec_foundations.py) | 第 3–6 章：Token、排版、间距、图标等基础规则 |
| [spec_components.py](uiux_spec/spec_components.py) | 第 7–12 章：布局、组件、表单、数据与反馈 |
| [spec_advanced.py](uiux_spec/spec_advanced.py) | 第 13–18 章：动效、AI、无障碍、性能等专项 |
| [spec_delivery.py](uiux_spec/spec_delivery.py) | 第 19–24 章：交付、测试、治理、迁移和研究依据 |
| [finalize_docx.ps1](uiux_spec/finalize_docx.ps1) | 用 WPS 更新目录、页码并导出 PDF |
| [patch_docx_metadata.py](uiux_spec/patch_docx_metadata.py) | 恢复 WPS 未保留的语言元数据 |
| [qa_spec.py](uiux_spec/qa_spec.py) | 规范最终结构校验 |

如果只是使用规范、查术语或调用图标，不需要运行这些脚本。

## 六、最简配合方式

### 你只需记住

1. **设计规则**看 DOCX。
2. **大白话组件名称**看术语对照。
3. **找图标、生成图标**看图标速查。

### 我会自动完成

```text
理解大白话 → 选择正确组件 → 套用设计规范 → 选择图标与风格
→ 生成 SVG/组件代码 → 检查状态、可访问性和文件完整性
```

因此，日常沟通不需要逐个打开本清单中的技术文件。
