# 一手 Token 证据（本地克隆直读，非二手描述）

> 采集方式：`git clone --depth 1` 四个仓库后直接读取源文件。所有数值均可在给出路径的原文中复核。
> 采集时间：本次会话。用途：为《通用 UI/UX 设计规范 v3.0》提供可追溯的实证依据。

---

## 1. shadcn/ui（`repos/shadcn-ui`）

### 1.1 色彩：OKLCH + 语义双轨

路径：`apps/v4/app/globals.css`

基础语义对（明/暗成对出现，共 20 组）：

| Token | Light | Dark |
|---|---|---|
| `--background` | `oklch(1 0 0)` | `oklch(0.145 0 0)` |
| `--foreground` | `oklch(0% 0 0)` | `oklch(0.985 0 0)` |
| `--card` | `oklch(1 0 0)` | `oklch(0.205 0 0)` |
| `--popover` | `oklch(1 0 0)` | `oklch(0.205 0 0)` |
| `--primary` | `oklch(0% 0 0)` | `oklch(0.922 0 0)` |
| `--secondary` | `oklch(0.97 0 0)` | `oklch(0.269 0 0)` |
| `--muted` | `oklch(0.97 0 0)` | `oklch(0.269 0 0)` |
| `--accent` | `oklch(0.97 0 0)` | `oklch(0.371 0 0)` |
| `--destructive` | `oklch(0.577 0.245 27.325)` | `oklch(0.704 0.191 22.216)` |
| `--border` | `oklch(0.922 0 0)` | `oklch(1 0 0 / 10%)` |
| `--input` | `oklch(0.922 0 0)` | `oklch(1 0 0 / 15%)` |
| `--ring` | `oklch(0.708 0 0)` | `oklch(0.556 0 0)` |
| `--surface` | `oklch(0.98 0 0)` | `oklch(0.2 0 0)` |
| `--selection` | `oklch(0% 0 0)` | `oklch(0.922 0 0)` |

关键结论：
1. **暗色不是明色的反相**。`--border` 明色用实色 `oklch(0.922 0 0)`，暗色改用 **透明度叠加** `oklch(1 0 0 / 10%)`——因为暗色背景下叠加比实色更能保持层级感。
2. `--primary` 明色是纯黑、暗色是近白（`0.985`），说明 primary 是"最高对比度的动作色"，不是"品牌色"。品牌色应另设 `--brand-*`（cal.com 正是这么做的）。
3. `--chart-1..5` 不写死色值，而是引用 Tailwind 调色板（`--color-blue-300/500/600/700/800`），即**图表色板是可替换的映射层**，不是硬编码。
4. 有独立的 `--sidebar-*` 十件套（`sidebar / foreground / primary / primary-foreground / accent / accent-foreground / border / ring`）——**侧边栏被当作独立色彩上下文**，而不是复用主色板。
5. 有 `--code / --code-foreground / --code-highlight / --code-number` 代码块专用色。

### 1.2 圆角：单一基准 + 比例派生（本文档最重要的可移植机制）

```css
--radius: 0.625rem;                       /* 唯一基准 */
--radius-sm: calc(var(--radius) * 0.6);   /* 0.375rem */
--radius-md: calc(var(--radius) * 0.8);   /* 0.5rem  */
--radius-lg: var(--radius);               /* 1.0×    */
--radius-xl: calc(var(--radius) * 1.4);   /* 0.875rem*/
--radius-2xl: calc(var(--radius) * 1.8);
--radius-3xl: calc(var(--radius) * 2.2);
--radius-4xl: calc(var(--radius) * 2.6);
```

比例序列 **0.6 / 0.8 / 1.0 / 1.4 / 1.8 / 2.2 / 2.6**。改一个 `--radius` 即整体换风格，组件零改动。

### 1.3 断点：超出常规的两档

```css
--breakpoint-3xl: 1600px;
--breakpoint-4xl: 2000px;
```
容器：`max-w-[1400px]`，`lg:px-8`；文档锚点跳转用 `scroll-padding-top: var(--header-height)` 避开吸顶头。

### 1.4 主题矩阵：四轴正交（不是一堆整包主题）

路径：`apps/v4/app/legacy-themes.css`（22 KB）

| 轴 | 取值 | 证据 |
|---|---|---|
| 基准风格 | `default` / `mono` / `scaled` | `.theme-default` `.theme-mono` `.theme-scaled` |
| 圆角 | `none` / `small` / `medium` / `large` / `full` | `--radius: 0 / 0.4rem / 0.65rem / 1rem / 1.2rem` |
| 字体 | `inter` / `noto-sans` / `nunito-sans` / `figtree` | `.theme-inter` `.theme-noto-sans` … |
| 色相 | `blue/green/amber/rose/purple/orange/teal/red/yellow/violet` | `.theme-blue` … |

密度轴实现方式极简：
```css
.theme-mono  { --spacing: 0.222222rem; }
.theme-scaled{ --spacing: 0.2rem; }
```
**只改 `--spacing` 一个变量，整套 Tailwind 间距比例尺同步缩放**——这是最省成本的密度切换方案。

`apps/v4/registry/styles/` 另有 8 个完整视觉风格：`vega / nova / lyra / maia / mira / luma / sera / rhea`（每个约 80 KB CSS），其中 `sera` 配 `Noto Sans + Playfair Display`（`apps/v4/app/(app)/(styles)/sera/style.css`）。说明"风格"可以是**整套 CSS 快照**，而"主题"是**变量覆盖**，两者是不同粒度的机制。

### 1.5 Typeset：全 em 相对排版系统

路径：`apps/v4/app/(app)/(typeset)/typeset.css`（506 行）

```css
.typeset {
  --typeset-size: 1em;
  --typeset-leading: 1.75;
  --typeset-flow: 1.25em;      /* 段落节奏基准 */
  font-size: calc(var(--typeset-size) * 1.125);   /* 移动端放大 12.5% */
  line-height: var(--typeset-leading);
  margin-trim: block-start;
  overflow-wrap: break-word;
}
@media (min-width: 48rem), print {
  .typeset { font-size: var(--typeset-size); }    /* 桌面回到 1× */
}
```

标题阶梯（全部相对 `em`）：

| 级别 | 字号 | 行高 | 字重 | 上边距 |
|---|---|---|---|---|
| h1 | 1.75em | 1.3 | 600 | `flow` |
| h2 | 1.25em | 1.4 | 600 | `flow × 1.4` |
| h3 | 1.125em | 1.45 | 600 | `flow` |
| h4 | 1em | 1.5 | 600 | `flow` |
| h5 | 0.875em | 1.5 | 500 | `flow ÷ 0.875` |
| h6 | 0.8125em | 1.5 | 500 + `letter-spacing: .08em` + 全大写 | `flow ÷ 0.8125` |

三个可直接搬走的机制：
1. **移动端字号大于桌面端**（1.125× → 1×），与常见"移动端缩小"相反，理由是手持距离更远/环境光更差。
2. **上边距按字号反比补偿**（`flow ÷ font-size`），保证视觉间距在所有级别上恒定——这是中文排版最容易出错的地方。
3. **标题拥有下方留白**：`h1 + * { margin-block-start: 1em }`，避免"标题紧贴正文"或"双倍间距"。
4. 链接下划线用 `color-mix(in oklab, currentColor 30%, transparent)`，hover 变 `currentColor`；`focus-visible` 用 `outline: 2px solid var(--color-ring); outline-offset: 2px`。

### 1.6 触摸目标扩展（不改变视觉尺寸）

```css
@utility extend-touch-target {
  @media (pointer: coarse) {
    @apply relative touch-manipulation after:absolute after:-inset-2;
  }
}
```
用伪元素向外扩 8px（合计 +16px），**视觉不变、命中区达标**。这是解决"44×44 与紧凑视觉冲突"的标准答案。

---

## 2. Plane（`repos/plane`）

### 2.1 Canvas / Surface / Layer：三层深度模型（本规范第 5 章的核心增量）

路径：`packages/tailwind-config/AGENTS.md`（设计系统哲学文档，逐条给出正反例）

- **Canvas**：应用级底色，**全应用只出现一次**，绑在 `<body>` 上（`body { @apply font-body bg-canvas text-primary; }`）。禁止用于页面、卡片、弹窗、侧栏。
- **Surface**：直接坐在 Canvas 上的一级容器，`surface-1` / `surface-2`。**Surface 互为兄弟，不嵌套**。唯一例外：弹窗/浮层处于"不同平面"（不同 z-index 栈），允许在已有 surface 之上再用 surface。
- **Layer**：surface 内部的堆叠层，`layer-1/2/3`。**层级号必须与 surface 号对应**：`surface-1 → layer-1`，`surface-2 → layer-2`。唯一例外：弹窗内的输入框/按钮可用高一层做视觉分离，仅限交互控件，不得用于内容盒子。
- **状态变体必须同层**：`bg-layer-1 hover:bg-layer-1-hover`，禁止 `bg-layer-1 hover:bg-layer-2-hover`；另有 `-active`、`-selected`。
- 侧边栏菜单项用**透明背景 + hover 态**，不设基础 `bg-layer-1`。

语义文本四级：`text-primary` / `text-secondary` / `text-tertiary` / `text-placeholder`。
语义描边四级：`border-subtle` / `border-subtle-1` / `border-strong` / `border-strong-1`。
附带 `text-13` 这类**字号即 token 名**的写法（13px 档）。

### 2.2 Token 来源与暗色选择器

路径：`packages/tailwind-config/index.css`

- Token 与动画统一来自已发布包 `@makeplane/propel`（`@import "@makeplane/propel/styles"`），本地包只负责接线。**设计系统以 npm 包形式对外发布**，多应用（web/admin/space）共享同一份。
- 明暗切换选择器：`[data-theme*="dark"]` 与 `[data-theme="dark-contrast"]`——**用属性包含选择器，天然支持 `dark` / `dark-contrast` / `dark-*` 变体族**，而不是单一 `.dark` 类。
- `:where(:root)` 用于零特异性兜底（注释明确写出：普通 `:root` 会与 `<html>` 上的主题选择器打平，且在后者之后出现，导致暗色模式下锁死明色）。
- 滚动条策略：默认 `::-webkit-scrollbar { display: none }`，仅白名单类（`.vertical-scrollbar` 等）显示，并按 `xs/sm/md/lg` 分档；无 `::-webkit-scrollbar` 支持时用 `scrollbar-width: none` 兜底。

### 2.3 其他实测数值

- 全局字体渲染：`font-variant-ligatures: none`、`text-rendering: optimizeLegibility`、`-webkit-font-smoothing: antialiased`、`-moz-osx-font-smoothing: grayscale`。
- 遮罩模糊：`backdrop-filter: blur(9px)`（`.backdrop-blur-custom`）。
- 自定义阴影：`box-shadow: 2px 2px 8px 2px rgba(234,231,250,0.3)`（`.shadow-custom`，紫色调阴影）。
- 进度条：高 `2.5px`，`will-change: width, opacity`。
- 高亮态：`border-left: 5px solid var(--border-color-accent-strong)` + `background: var(--background-color-layer-2)`。
- 自动填充守卫：`&:-webkit-autofill { -webkit-background-clip: text }`，抹掉 WebKit 默认黄底。

---

## 3. cal.com / cal.diy（`repos/caldiy`）

路径：`packages/config/theme/tokens.css`（471 行，Tailwind v4 `@theme inline`）

### 3.1 圆角：自带命名空间前缀

```css
--radius-cal-none: 0px;    --radius-cal-sm: 0.125rem;
--radius-cal: 0.25rem;     --radius-cal-md: 0.375rem;
--radius-cal-lg: 0.5rem;   --radius-cal-xl: 0.75rem;
--radius-cal-2xl: 1rem;    --radius-cal-3xl: 1.5rem;
--radius-cal-full: 9999px;
```
比 shadcn 更小更密（基准 4px 级），因为 cal.com 是**表单密集型**产品。结论：圆角基准应随产品密度调整，而非全行业统一。

### 3.2 状态色三段式

每个状态色族都有 `-subtle` / 默认 / `-emphasis` 三档：
`info` / `success` / `attention` / `error` 各 3 档 = 12 个语义色。
可视化另有 `--visualization-1..7-subtle` 与 `-emphasis`，即 **7 色 × 2 档 = 14 个图表色**。

### 3.3 品牌色与文本色分离

```css
--cal-brand: …;  --cal-brand-emphasis: …;
--cal-brand-text: …;  --cal-brand-subtle: #9CA3AF;
```
另有 `--fill-*` 旧别名映射到 `--cal-text-*`（**向后兼容别名层**，值得写入规范：废弃 token 不删除，先降级为别名）。

### 3.4 平台变体

```css
@variant mac / windows / linux / pwa
```
桌面/PWA 环境下可覆写样式——**同一套 token 支持多宿主**。

---

## 4. Penpot（`repos/penpot`）

### 4.1 分层结构：原始色 → 语义色 → 组件色

```
color-defs.scss     原始色（--db-* 暗背景 / --df-* 暗前景 / --la-* 亮强调 …）
   ↓
default-theme.scss  语义映射（--color-background-disabled: var(--df-secondary) …）
   ↓
design-tokens.scss  组件级（--button-primary-background-color-rest / -hover / -active / -focus …）
```

原始色实测：`#18181a`（暗底）、`#8f9da3`（暗前景）、`#00d1b8`（暗强调）、`#495e74`（亮前景）、`#8c33eb`（亮强调）、`#eef0f2`（亮禁用底）。
状态色：success `#2d9f8f` / `#a7e8d9`，warning `#f5a91b`，error `#ff3277`，info `#0e9be9`。

### 4.2 组件 Token 命名法：`--{组件}-{属性}-{状态}`

完整状态集：`rest` / `hover` / `active` / `focus` / `selected` / `disabled`。
例：
```
--button-primary-background-color-rest
--button-primary-background-color-hover
--button-primary-background-color-active
--button-primary-foreground-color-focus
--button-secondary-border-color-disabled
```
按钮三级：`primary` / `secondary` / `tertiary`，每级 × 4 属性（background/border/foreground/…）× 5 状态。**"状态"是一等公民，直接进 token 名**——这是四家里最彻底的组件状态建模。

### 4.3 焦点：语义化 `:focus-visible` 混入

`focus.scss`：`focus-type($type)` 生成 `&:focus-visible { outline: none; background/border/color = 对应 -focus token }`，并同步 `svg { stroke: … }`。
即**焦点样式由 token 驱动而非写死 outline**，且图标颜色跟随。注意 `outline: none` 的前提是 border 变色提供等效可见性——规范里必须写明这个前提，否则就是无障碍缺陷。

### 4.4 间距：0.25rem 网格 + 命名即数值

`spacing.scss` 163 行，`$s-N` 中 N 就是 px 数（`$s-8 = 0.5rem = 8px`），最大到 `$s-1000 = 250rem`。
`$s-1 = 1px`、`$s-2 = 0.125rem = 2px`、`$s-3 = 3px`、`$s-4 = 0.25rem = 4px`、`$s-6 = 6px`——**保留 1/2/3/6px 亚像素级档位**用于描边与图标微调，而非强行 4 的倍数。

### 4.5 层级与阴影

`z-index.scss`（注释即用途）：
```
1 浮动元素 / 2 侧边栏 / 3 顶栏 / 4 上下文菜单 / 5 模态
10 / 20 备用；modal 300；dropdown 400
```
`shadows.scss`：菜单阴影 `0 0 12px 0 var(--menu-shadow-color)`——**阴影颜色也是 token**。

### 4.6 字体

`fonts.scss`：`$fs-base: 16`，档位 10/11/12/14/16/18/20/24/36 px；字重仅 400/500/700；行高仅 `1.5` 一档。
**极简字重与行高集合**（3 字重 + 1 行高）对工程一致性极有利。

---

## 5. 横向对照：同一问题的四种答案

| 问题 | shadcn/ui | Plane | cal.com | Penpot |
|---|---|---|---|---|
| 色彩空间 | OKLCH | 包内 Token（propel） | 十六进制/RGB | 十六进制 + Sass `color.change` |
| 语义层数 | 2（基础语义 → `--color-*` 映射） | 3（canvas/surface/layer） | 2（语义 → `-subtle/-emphasis`） | 3（原始 → 语义 → 组件） |
| 圆角策略 | 单基准 × 比例派生（0.6–2.6） | Tailwind 默认 | 独立 9 档（4px 基准） | 少量档位 |
| 间距策略 | `--spacing` 可整体缩放 | Tailwind 默认 + `scrollbar-*` 档 | Tailwind 默认 | `$s-{px}` 命名即数值 |
| 密度切换 | 改 `--spacing` 一个变量 | 无 | 无 | 无 |
| 主题粒度 | 4 轴正交 + 8 套整包风格 | 单一 token 包 + 多主题属性 | 平台变体（mac/win/linux/pwa） | 明/暗双主题 |
| 组件状态建模 | cva 变体（代码层） | 类名后缀（`-hover/-active/-selected`） | 类名后缀 | **token 名内置状态**（最彻底） |
| 焦点样式 | `outline: 2px solid ring; offset 2px` | ring 类 | ring 类 | token 驱动 + `outline:none` |
| 排版体系 | `typeset` 全 em 相对阶梯 | 字号即 token（`text-13`） | Tailwind 比例 | 9 档固定 px |
| 触摸目标 | 伪元素外扩 +16px | — | — | — |
| 暗色描边 | 透明度叠加（10%/15%） | — | — | 实色 |
| 交付形态 | registry JSON + CLI 复制源码 | npm 包 `@makeplane/propel` | monorepo 内部包 | 仓库内 SCSS |

---

## 6. 跨仓库专项审计：无障碍与响应式（量化缺口）

对四个仓库的 `*.css / *.scss / *.ts / *.tsx` 全量检索，统计关键能力的落地次数：

| 能力 | Penpot | Plane | cal.com | shadcn/ui |
|---|---|---|---|---|
| `prefers-reduced-motion` | 1 | **0** | 2 | 6 |
| `prefers-contrast` / `forced-colors` | **0** | **0** | 3 | 1 |
| `@container`（容器查询） | **0** | 7 | **0** | **0** |

**结论（可直接作为规范论据）**：
1. **减弱动效是行业普遍欠账**。四家中 Plane 一次都没有，Penpot 仅 1 处。这不是"已经解决了的问题"，规范必须把它列为**强制项**而非建议项。
2. **高对比度 / 强制色彩模式几乎无人处理**（Penpot、Plane 为 0）。规范应要求至少保证 `forced-colors: active` 下不丢边框与焦点环（用 `border` 而非 `box-shadow` 表达边界）。
3. **容器查询仍未被主流采用**（3/4 为 0）。它解决的是"同一组件在不同容器里表现不同"的真实问题，属于规范应**主动引入**的先进实践，而非跟随现状。

### 6.1 唯一认真用了容器查询的样本：Plane

路径：`repos/plane/apps/web/styles/globals.css`

用**具名容器** + **三段式宽度带**，而不是全局断点：

```css
@container page-toolbar-container (min-width: 912px) and (max-width: 1344px) { … }
@container page-toolbar-container (max-width: 912px)  { … }
@container page-toolbar-container (max-width: 760px)  { … }

@container page-content-container (min-width: 912px) and (max-width: 1344px) { … }
@container page-content-container (max-width: 912px)  { … }
@container page-content-container (max-width: 760px)  { … }
@container page-content-container (max-width: 930px)  { … }
```

三档边界 **760 / 912 / 1344**，分别对应"工具条必须折叠文字""侧栏收起""双栏变单栏"。**容器名按区域命名**（`page-toolbar-*`、`page-content-*`），同一组件放进侧栏或主区会自动适配——这是媒体查询做不到的。
注意第 255 行存在 `(max-width: 912)` **漏写单位**的缺陷：无单位在容器查询里非法，该规则会被整条丢弃。规范应写入"长度值必须带单位"的校验项。

### 6.2 减弱动效的正确写法：shadcn 骨架屏

路径：`repos/shadcn-ui/packages/shadcn/src/tailwind.css:587` 与 `:631`

```css
@media (prefers-reduced-motion: reduce) {
  .shimmer {
    animation: none;
    background-image: none;
    -webkit-text-fill-color: currentColor;
  }
}
```
关键点：不只是 `animation: none`，还要**撤掉渐变背景**并**恢复文字填充色**——否则骨架屏会变成一块静止的彩色条或透明文字。这是"减弱动效"最常见的实现漏洞。

### 6.3 其他可复用细节

- shadcn 动画同时处理 RTL：`&:where([dir="rtl"], [dir="rtl"] *) { animation-direction: reverse }`——**方向敏感动画必须随书写方向翻转**。
- Plane 用 `@utility` 定义具名工具类（`conical-gradient`、`highlight`、`disable-autofill-style`），把一次性样式固化为可检索的语义名。

### 可直接写入规范的 7 条硬结论

1. **圆角必须由单一基准派生**（shadcn 0.6/0.8/1.0/1.4/1.8/2.2/2.6），禁止逐档手写。
2. **深度用"层级"而非"阴影"表达**（Plane canvas/surface/layer + 严格配对规则），阴影只用于真正脱离文档流的浮层。
3. **状态必须进 token 名或类名**（Penpot 的 `-rest/-hover/-active/-focus/-selected/-disabled`），禁止在组件里临时写 `:hover` 颜色。
4. **暗色描边改用透明度叠加**（shadcn `oklch(1 0 0 / 10%)`），实色在暗背景上会"发灰"。
5. **密度用单变量整体缩放**（shadcn `--spacing`），不要为紧凑模式重写一套间距。
6. **移动端正文字号不小于桌面端**（shadcn typeset 1.125× → 1×），中文尤其如此。
7. **触摸目标用伪元素外扩**，视觉尺寸与命中区解耦（`after:-inset-2` + `pointer: coarse`）。
