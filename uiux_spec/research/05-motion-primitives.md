# Motion Primitives UI/UX 与动效研究

## 1. 研究范围

- 仓库：https://github.com/ibelick/motion-primitives.git
- 本地：`repos/motion-primitives`
- 提交：`120f64f6ca60348e251f929e9c81f11ccbe45eda`
- 规模：371 个文件，约 2.1 MB；只读源码，未运行构建。
- 技术：Next.js、React、Tailwind CSS、Motion（`motion: ^11.12.0`）、Registry/CLI 源码分发。
- 状态：README 明确标注 beta，组件和 API 仍可能显著变化。

重点读取 `components/core/` 中的 Dialog、Morphing Dialog、Disclosure、Text Effect、Animated Number、Animated Group、Carousel、Infinite Slider、Scroll Progress、Toolbar Expandable、Transition Panel。

## 2. 组件目录体现的不是“页面模板”，而是动效能力库

`app/docs/navigation.ts` 将组件分为 Core、Text Effects、Number Effects、Interactive Elements、Toolbars、Advanced Effects。它覆盖三类能力：

1. **结构状态**：Accordion、Dialog、Disclosure、Transition Panel、Toolbar。
2. **对象连续性**：Morphing Dialog、Morphing Popover、Animated Background、Shared layout。
3. **表现效果**：Text Effect、Glow、Spotlight、Tilt、Magnetic、Border Trail、Infinite Slider。

规范应先使用第一类、谨慎使用第二类、默认限制第三类。高频工作台不能因为效果组件容易安装，就把每个标题、数字和卡片都动画化。

## 3. 关键实现机制

### 3.1 Dialog：退出动画结束后才关闭原生对话框

`components/core/dialog.tsx`：

- 默认 initial 为 `opacity: 0, scale: 0.9`，animate 到 1，transition 为 `easeOut + 0.2s`。
- 使用原生 `showModal()`，并监听原生 `cancel` 处理 Escape。
- 退出时先让 `isOpen=false`，`AnimatePresence` 播放 exit；`onAnimationComplete('exit')` 后才调用 `dialog.close()`。
- 使用 `aria-labelledby`、`aria-describedby`、`aria-modal` 和 Portal，打开时锁定页面滚动。

**可借鉴**：业务可见状态、原生对话框生命周期和动画生命周期需要协调；不能先卸载 DOM 再声称有退出动画。
**需补强**：全仓未检索到 reduced-motion；减弱动效时应跳过 exit 动画并立即完成原生 close 与焦点恢复。

### 3.2 Morphing Dialog：Shared Layout 保持对象来源

`components/core/morphing-dialog.tsx`：

- Trigger 与 Content 共享 `layoutId={`dialog-${uniqueId}`}`，让卡片/按钮连续变形为对话框。
- 标题、描述、图片也可分别使用 layoutId，保持对象连续性。
- 有 `aria-haspopup="dialog"`、`aria-expanded`、`aria-controls`，打开后聚焦第一个可聚焦元素，Tab 在首尾循环，关闭后回到 trigger。

**可借鉴**：来源对象与浮层使用同一逻辑 ID；焦点陷阱和返回焦点是 Morphing 的一部分，不是额外装饰。
**需补强**：Trigger 默认 aria-label 含内部 uniqueId，生产环境应改成用户可理解的对象名称；自定义焦点选择器还需排除 disabled、隐藏和不可见元素。

### 3.3 Disclosure / Toolbar：内容高度测量与展开收起

- Disclosure 在 `height: 0 ↔ auto` 与 opacity 间切换，并用 `aria-expanded`、Enter/Space 支持触发器。
- Toolbar Expandable 用 `react-use-measure` 测量内容高度和工具栏宽度，再动画到实际高度；弹簧基线为 `bounce: 0.1, duration: 0.25`。
- 工具栏图标按钮视觉尺寸 36×36px，active 仅 scale 0.98。

**可借鉴**：动态内容高度来自真实测量，避免写死；展开与选中状态分离。
**需补强**：高度动画会引起布局与滚动位置变化，长列表/编辑器需优先 transform 或保持滚动锚定；36px 视觉按钮在触摸下仍需 44px 命中区。

### 3.4 Text Effect：动画拆分与完整读屏文本分离

`components/core/text-effect.tsx`：

- 支持按 word / char / line 拆分，预设 blur、fade-in-blur、scale、fade、slide。
- 默认 stagger：char 0.03s、word 0.05s、line 0.1s；segment 默认 0.3s。
- word/char 的视觉分段 `aria-hidden=true`，同时提供 `.sr-only` 完整文本；exit 使用反向 stagger。

**可借鉴**：视觉拆分不能导致读屏逐字朗读；应提供完整、稳定的可访问文本。
**需补强**：逐字 stagger 的总时长会随文本长度增长，必须设置总时长上限；减少动效时直接渲染完整文本，不能保留透明分段。

### 3.5 Animated Number：等宽数字与本地化

`components/core/animated-number.tsx` 使用 `useSpring(value)`、`useTransform` 和 `tabular-nums`，值经 `toLocaleString()` 格式化。

**可借鉴**：动态数字使用等宽数字和区域格式化。
**限制**：当前实现对中间值 `Math.round()`，只保留整数，因此不能直接用于金额、比率和高精度计量；同时未处理 reduced-motion、位数增长和读屏播报。规范必须把这些作为使用前置条件。

### 3.6 Carousel：拖拽只是增强

`components/core/carousel.tsx` 提供前后按钮、指示器和拖拽；默认 spring `damping 18 / stiffness 90`，拖拽位移超过 ±10px 即切换。

**可借鉴**：具备受控/非受控 index、前后按钮、禁用边界和指示器按钮。
**需补强**：10px 阈值对真实触摸过低，应结合容器宽度、速度、方向和风险校准；指示器只有 8×8px，必须扩展命中区；导航默认 hover 才显示，在触摸/键盘场景要使用 alwaysShow 或 focus-within 可见。

### 3.7 Infinite Slider：速度变化保持当前位置

`components/core/infinite-slider.tsx` 复制两份 children 形成循环；Hover 改速时从当前 translation 计算剩余距离，避免跳回起点。

**可借鉴**：速度改变从当前位置接续，符合可中断原则。
**需补强**：无限运动需要暂停/停止、页面不可见时降耗和 reduced-motion 静态回退；重复内容必须对辅助技术隐藏其中一份，避免重复朗读。

### 3.8 Scroll Progress：弹簧平滑只用于视觉

`components/core/scroll-progress.tsx` 将 `scrollYProgress` 经 spring（stiffness 200、damping 50）映射到 `scaleX`，并使用 `origin-left`。

**可借鉴**：进度条用 transform 而非 width，减少布局；真实滚动进度是唯一数据源。
**需补强**：RTL 下起点和方向需按语义检查；减少动效时直接绑定真实进度，不应滞后于用户滚动。

## 4. 动效采用分级

| 等级 | 组件类型 | 工作台默认 | 验收重点 |
|---|---|---|---|
| A 功能反馈 | Hover、Pressed、Disclosure、Toast、保存状态 | 推荐 | 状态真实、快速、可中断、减少动效 |
| B 空间连续 | Morphing Dialog、Transition Panel、共享元素 | 有来源关系时使用 | 焦点、返回位置、对象 ID、静态回退 |
| C 数据变化 | Animated/Sliding Number、Scroll Progress | 真实变化时使用 | 精度、等宽数字、位数增长、读屏、真实数据 |
| D 品牌表现 | Text Effect、Spotlight、Glow、Magnetic、Tilt | 首启/营销可选，高频工作区默认关闭 | 不阻塞、不眩晕、可跳过、性能与减少动效 |
| E 无限运动 | Infinite Slider、Spinning Text、持续 Shimmer | 默认不使用 | 暂停/停止、不可见降耗、重复内容语义、静态回退 |

## 5. 对规范的八条新增硬结论

1. **动画生命周期与业务生命周期分离**：关闭命令、退出动画、原生 close、焦点恢复按顺序协调。
2. **Shared Layout 必须绑定同一对象 ID**，同时完成焦点返回，不做无来源的“魔术变形”。
3. **文字动画的视觉分段与完整读屏文本分离**，并限制总时长。
4. **数字动画不得损失精度**；金额、比率和科学计量默认直接显示最终值或按真实单位插值。
5. **无限动画必须可暂停并有静态回退**；重复 DOM 内容需避免重复朗读。
6. **Carousel 的按钮、键盘、触摸和拖拽同等可达**，小指示器扩展命中区。
7. **弹簧与速度变化从当前状态接续**，不排队、不跳回起点。
8. **Motion Primitives 全仓未检索到 reduced-motion**，采用任何组件都必须自行补齐该合同。
