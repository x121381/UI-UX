# UI-UX 设计规范与图标调用工具包

本仓库包含自主设计的通用 UI/UX 规范、大白话术语对照、图标调用速查、完整 Iconify 图标索引与本地 SVG 生成工具，以及支撑规范结论的源码研究报告。

## 快速入口

| 文件 | 用途 |
|---|---|
| [通用 UI/UX 设计规范 v3.0](<./通用_UI_UX_设计规范_v3.0_自主设计版.docx>) | 24 章、92 页完整设计规范，含商业级主动审计、重构闭环、真实目录页码与验收清单 |
| [UI/UX 大白话术语对照](./UI_UX_大白话术语对照.md) | 将“底下弹个条”“右边滑出来”等表达映射到组件与交互 |
| [图标调用速查](./图标调用速查.md) | 中文图标别名、风格选择、命令行与导出格式 |
| [工作文件总清单](./UI_UX_工作文件总清单.md) | 全部规范、研究、工具、数据和校验文件的关系 |
| [规范校验 PDF](<./uiux_spec/通用_UI_UX_设计规范_v3.0_校验版.pdf>) | 固定版式预览与打印核对 |
| [QA 报告](./uiux_spec/qa_report.json) | 目录、页码、表格、页脚、PDF 和元数据检查结果 |

## 图标能力

- `uiux_spec/icones_tool/icones.py`：本地搜索、中文语义解析、风格过滤、SVG 与组件生成。
- `uiux_spec/icones_tool/icon_aliases.json`：105 组中文大白话别名。
- `uiux_spec/icones_tool/data/collections-meta.json`：273 个有效集合、581,464 个图标名称索引。
- `uiux_spec/icones_tool/data/collections/`：Lucide、Tabler、MDI、Phosphor、Solar、Logos、Line MD、Struq、SVG Spinners 九个完整离线集合。
- `uiux_spec/icones_tool/cache/`：108 个常用 SVG 缓存。
- `uiux_spec/icones_tool/validation-report.json`：全部别名与 SVG 自检通过。
- [第三方图标许可证](./uiux_spec/icones_tool/THIRD_PARTY_LICENSES.md)：九个离线集合的作者、许可证与上游链接。

示例：

```powershell
python uiux_spec/icones_tool/icones.py search "线性删除图标"
python uiux_spec/icones_tool/icones.py get "删除" --format svg --size 24 --out delete.svg
python uiux_spec/icones_tool/icones.py get "lucide:trash" --format tsx --out Trash.tsx
```

## 规范重建

`uiux_spec` 保留 DOCX 构建器、五章内容模块、WPS 目录更新脚本、元数据修复脚本和最终结构 QA。只有需要重新生成规范时才运行这些脚本；日常使用直接打开根目录 DOCX。

## 研究证据

`uiux_spec/research` 保留 Penpot、Plane、cal.com/cal.diy、shadcn/ui、Motion Primitives 与 Icônes 的源码审计结论。克隆仓库已清理，报告与生成数据保留在本仓库中。

## 致谢与借鉴仓库

本规范在自主整理前，逐仓读取并归纳了以下开源实现的设计机制、组件合同、动效行为与工程边界：

- [Penpot](https://github.com/penpot/penpot)：三层 Token、组件状态变量、双色焦点环与专业工具的间距/层级实践。
- [Plane](https://github.com/makeplane/plane)：Canvas/Surface/Layer 深度合同、同层 Hover、`propel`/`blocks` 边界与具名容器查询。
- [cal.com/cal.diy](https://github.com/calcom/cal.diy)：状态色三档、Token 别名、CVA 复合变体、Loading 防重复与尺寸稳定。
- [shadcn/ui](https://github.com/shadcn-ui/ui)：OKLCH 语义配对、圆角派生、正交主题轴、Typeset、Registry 源码分发与组件文档验收。
- [Motion Primitives](https://github.com/ibelick/motion-primitives)：Shared Layout、退出生命周期、Text Effect、Carousel 与无限动效实现。
- [Icônes](https://github.com/x121381/icones)：Iconify 浏览、即时搜索、Agent 工具与静态数据思路；本仓库的图标索引和离线生成工具受此启发。

同时感谢 [UI · UX Dex](https://uiuxdex.com/en) 与 [Nielsen Norman Group UI Elements Glossary](https://www.nngroup.com/articles/ui-elements-glossary/)，它们帮助确认了大量组件术语、易混淆组件与无障碍语义。以上项目与资料只用于研究、归纳与本地调用能力建设；所有许可证与出处已尽量在研究报告和 `THIRD_PARTY_LICENSES.md` 中标明。
