# Icônes 源码学习与本地调用能力

## 1. 审计对象

- 仓库：https://github.com/x121381/icones.git
- 本地：`uiux_spec/repos/icones`
- 提交：`ffb44d2772958129cbda3dedd4a31114caa1ad1d`
- 提交时间：2026-12-10T14:04:42+09:00
- 工作树：173 个文件，约 3.07 MB。

## 2. 关键结论：仓库是浏览器，不是 SVG 资源包

Git 工作树只有站点 favicon 等少量 SVG。完整图标来自开发依赖 `@iconify/json`，由 `scripts/prepare.ts` 生成：

- `public/collections/{prefix}.json`：含 SVG body 的完整 Iconify 集合。
- `public/collections/{prefix}-meta.json`：名称、分类和变体元数据。
- `public/collections-meta.json`：全量名称索引。
- `public/collections.json`：集合、作者、许可证和数量索引。
- `public/llms.txt`：给 AI Agent 的调用指南。

这些文件被 `.gitignore` 排除，因此只克隆源码不会得到全部图标。此次没有安装完整前端依赖，而是直接使用站点同源生成数据建立轻量本地工具。

## 3. 仓库提供的核心机制

### 搜索

- `fzf` 模糊搜索，支持精确、前缀、后缀、排除和 OR 语法。
- `gpu-icons-search` 提供本地同义词/相关词预测。
- `sketch-svg-match` 支持画草图找图标与相似图标。
- 分类、Line/Filled/Duotone/Color/Pixel/Animated 变体过滤。

### 调用与导出

- ID 统一为 `prefix:name`，例如 `lucide:trash`。
- SVG、SVG Symbol、PNG、Data URL、UnoCSS、Unplugin Icons。
- Vue、React、Svelte、Solid、Qwik、Astro、React Native 组件。
- Bag 多选后可导出字体、SVG Sprite 或 ZIP。
- URL 可直接分享搜索、单图标和 Bag 状态。

### Agent 接口

`src/utils/agent-tools.ts` 注册 `list_collections`、`get_collection`、`search_icons`、`get_icon`、`open_icon`、Bag、草图匹配和相似图标等 WebMCP 工具。`get_icon` 同时返回集合、分类、作者和许可证。

## 4. 本地实现

位置：`uiux_spec/icones_tool`

| 文件 | 用途 |
|---|---|
| `icones.py` | 搜索、中文解析、风格过滤、SVG 生成、缓存和格式导出 |
| `icon_aliases.json` | 105 组中文大白话到英文检索词与首选 ID 的映射 |
| `data/collections-meta.json` | 全量名称与分类索引，16,405,542 字节 |
| `data/collections.json` | 集合与许可证索引 |
| `data/collections/*.json` | Lucide、Tabler、MDI、Phosphor、Solar、Logos、Line MD、Struq、SVG Spinners 九个完整离线集合 |
| `cache/{prefix}/{name}.svg` | 已调用图标的本地缓存 |
| `validate_icones_tool.py` | 全别名、风格与 SVG XML 自检 |
| `validation-report.json` | 最终验证结果 |

当前索引：**273 个有效集合、581,464 个图标名称**。数量来自本次下载的生成索引，不等同于 Git 工作树文件数。

## 5. 中文与风格解析

例如：

- `线性删除图标` → 删除填充词，识别 Line，映射 `trash/delete`，优先 Lucide。
- `实心删除` → Filled，优先 MDI、Tabler Filled、Phosphor Fill 等。
- `三个竖点` → `ellipsis-vertical/dots-vertical`。
- `彩色 github` → Color，优先 Logos 等彩色集合。

默认集合顺序按风格变化：线性优先 Lucide/Tabler，实心优先 MDI/Tabler/Phosphor，双色优先 Phosphor/Solar，品牌彩色优先 Logos，动画优先 Line MD。

## 6. 429 限流处理

逐图标预取在 60 余次请求后触发 Iconify API `429 Too Many Requests`。工具随后改为：

1. 优先读取已缓存 SVG。
2. 优先读取已下载的完整集合 JSON，在本地解析 Iconify body、别名、尺寸和翻转/旋转变换。
3. 单图标 API 失败时，自动回退为下载整集合 JSON。
4. `precache` 按集合去重下载，避免对同一集合发起大量单图标请求。

最终 104 个唯一常用首选图标全部生成成功：62 个已有缓存、42 个由完整 Lucide 集合生成，0 失败。随后补齐九个默认风格集合，实心、双色、彩色和动画图标均可离线生成。

全量自检覆盖 105 组中文别名、每组首选 ID、Line/Filled/Color 风格结果和全部缓存 SVG 的 XML 解析；最终 `validation-report.json` 为 `passed: true`，无缺失首选、无搜索失败、无无效 SVG。

## 7. 与仓库能力的边界

本地工具覆盖名称搜索、中文别名、风格筛选、SVG 与常用代码格式，不复制以下重型能力：

- `gpu-icons-search` 的语义向量预测。
- 草图匹配和视觉相似图推荐。
- 浏览器 Bag、字体/Sprite/ZIP 打包和 PWA。
- 全部框架的完整转换器与快照测试。

需要这些能力时，使用仓库应用或其 WebMCP 工具；日常设计/开发调用优先使用本地轻量工具。

## 8. 后续调用约定

用户可以直接给中文语义、风格或精确 ID。默认返回：

1. 推荐 `prefix:name`。
2. 同集合的备选风格。
3. 所需 SVG/组件代码或写入路径。
4. 可访问名称、命中区和 `currentColor` 用法。
5. 集合许可证信息。
