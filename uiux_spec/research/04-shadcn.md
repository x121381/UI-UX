# shadcn/ui UI/UX 研究

## 1. 研究范围

本地克隆：`repos/shadcn-ui`。重点直读：

- `apps/v4/app/globals.css`（474 行）
- `apps/v4/app/(app)/(typeset)/typeset.css`（506 行）
- `apps/v4/app/legacy-themes.css`
- `apps/v4/registry/bases/{base,radix,aria,ui-sdk}/ui/`
- `packages/shadcn/src/tailwind.css`
- `apps/v4/registry/styles/`

shadcn/ui 的核心不是传统“安装后不可改的组件包”，而是 registry 分发源码、样式与依赖描述，组件进入用户代码库后继续演进。

## 2. 分发与组件架构

### 2.1 Registry 源码分发

优点：用户可直接修改组件、Token 与变体，适合多品牌产品；代价：源码分叉后升级成本由使用方承担。因此规范必须同时定义组件 API、视觉 Token 和测试基线，不能只交付复制后的 TSX。

### 2.2 多基础原语

当前 registry 同时存在 `base / radix / aria / ui-sdk` 四套基础实现。以 Button 为例，`bases/base/ui/button.tsx` 使用 Base UI primitive + cva；以 Dialog 为例，`bases/radix/ui/dialog.tsx` 使用 Radix 的 Root、Portal、Overlay、Content、Title、Description、Close。

可迁移原则：

1. **视觉变体与行为原语分层**。颜色、尺寸由变体负责，焦点管理、Portal、键盘和 ARIA 由原语负责。
2. `data-slot` 为每个部件提供稳定定位点，便于样式、测试和自动化审查。
3. Dialog 必须有 Title/Description 关联、明确 Close，关闭图标需要 `sr-only` 文本。
4. 弹层 footer 在窄屏 `flex-col-reverse`，桌面 `sm:flex-row sm:justify-end`，说明按钮顺序与布局需随视口重排而非缩小。

## 3. 色彩与主题

### 3.1 OKLCH 与语义配对

`globals.css` 用 OKLCH 定义 background/foreground、card、popover、primary、secondary、muted、accent、destructive、border、input、ring 等，并配对 foreground。另有 sidebar、code、selection、chart 专用角色。

暗色不是明色反转：例如 border 明色为实色，暗色为 `oklch(1 0 0 / 10%)`，input 为 `/15%`。透明度叠加拿准了暗色层级，但必须在实际合成背景上计算最终对比度。

### 3.2 四轴正交主题

`legacy-themes.css` 将风格拆为：

- 基准：default / mono / scaled。
- 圆角：none / small / medium / large / full。
- 字体：Inter / Noto Sans / Nunito Sans / Figtree。
- 色相：blue / green / amber / rose / purple / orange / teal / red / yellow / violet。

另有 8 套完整 style registry。规范应区分“变量主题”和“整包视觉风格”：前者只覆盖 Token，后者可以改变部件结构与装饰，两者采用不同验收范围。

### 3.3 圆角派生

`--radius: 0.625rem`，sm/md/lg/xl/2xl/3xl/4xl 分别乘 0.6/0.8/1/1.4/1.8/2.2/2.6。单一基准改变，所有组件保持比例。嵌套场景仍需满足 `R_inner = max(0, R_outer − padding)`，比例派生不能替代同心圆修正。

### 3.4 密度单变量

`theme-mono` 与 `theme-scaled` 分别把 `--spacing` 改为 0.222222rem、0.2rem，整套 Tailwind 间距随之缩放。规范可将其抽象为密度系数，但需设置控件高度、正文、命中区的最低约束，不能让整体缩放把可用性一起缩掉。

## 4. Typeset 排版系统

`typeset.css` 是全 em 的独立长文排版合同：

- `--typeset-size: 1em`、`--typeset-leading: 1.75`、`--typeset-flow: 1.25em`。
- 小屏正文为 1.125×，≥48rem 和打印回到 1×，反驳“移动端一定要缩字”的惯性。
- h1–h6 为 1.75/1.25/1.125/1/0.875/0.8125em，行高 1.3–1.75。
- 标题上边距按字号反比补偿，使视觉节奏一致。
- `margin-trim: block-start` 清理多余首边距；`[id]` 设置 scroll margin，避免锚点被吸顶头遮挡。
- 链接下划线用 currentColor 的 color-mix，focus-visible 用 2px ring + 2px offset。
- 通过 `.not-typeset` 和 `[data-not-typeset]` 提供退出机制，避免污染应用组件。

规范应把“产品 UI 排版”和“长文排版”分成两套组合 Token，共用字体与颜色，但不共用所有间距和标题规则。

## 5. 触摸、滚动与减少动效

- `extend-touch-target` 在 `(pointer: coarse)` 下用 `after:-inset-2` 向外扩展命中区，同时保留视觉尺寸。
- `.no-scrollbar`、container、fixed layout 等工具类集中维护，减少一次性 CSS。
- `html { scroll-padding-top: var(--header-height) }` 处理锚点与吸顶头。
- shimmer 在 reduced-motion 下同时取消 animation、background-image，并恢复 text fill。规范必须检查动画停止后的静态画面，而非只写 `animation: none`。
- 方向性动画在 `[dir="rtl"]` 下 reverse，国际化需覆盖动画方向。

## 6. 审计发现与采用边界

1. 全仓 reduced-motion 检索只有少量真实实现，高对比/forced-colors 也很少；采用开源组件不等于自动通过无障碍。
2. 默认 destructive 只表达危险语义，并不自动提供确认、Undo 或权限控制；这些属于产品流程合同。
3. `disabled:opacity-50` 等模式需结合文字可辨性和禁用原因使用。
4. registry 的自由度高，项目必须锁定组件合同与回归测试，否则复制源码后会快速漂移。
5. 主题轴应正交，但组合数量会指数增长；采用“核心组合全测 + 其余组合自动 Token 检查”的测试矩阵。

## 7. 对规范最重要的贡献

1. 语义 Token 配对与暗色透明描边。
2. 圆角单一基准比例派生。
3. 色彩、字体、圆角、密度正交主题轴。
4. 长文 Typeset 的相对字号与节奏。
5. 行为原语、视觉变体、data-slot 三层组件结构。
6. 粗指针下扩展命中区。
7. 减弱动效必须同时设计静态降级结果。
