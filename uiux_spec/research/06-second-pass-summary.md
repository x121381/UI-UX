# 二次学习总结：shadcn/ui × Motion Primitives × cal.com

> 用户列出的 shadcn/ui 链接重复，本报告按一个仓库分析；新增重点为 Motion Primitives。
> 结论来自本地源码直读，不以组件宣传文案代替实现证据。

## 1. 一句话定位

| 仓库 | 它最擅长解决的问题 | 不应直接照搬的部分 |
|---|---|---|
| shadcn/ui | 可主题化的基础组件、Token、Registry 分发、行为原语与长文排版 | 自由复制后的版本漂移；部分默认 disabled/动画覆盖不等于完整验收 |
| Motion Primitives | 进入/退出、Shared Layout、弹簧、 stagger、动态尺寸和表现力组件 | 未内置完整 reduced-motion；部分数字、Carousel、无限运动需生产加固 |
| cal.com / cal.diy | 表单密集型业务、语义状态色、按钮复合变体、Loading 与平台差异 | 小图标命中区、禁用低透明度、硬编码 red/dark 类与加载读屏语义 |

三者不是替代关系：**shadcn/ui 提供基础合同，cal.com 展示业务落地，Motion Primitives 提供可选动效层。**

## 2. 二次学习后的核心架构

```text
用户任务与真实业务状态
  ↓
Semantic / Component Token（颜色、排版、间距、圆角、层级）
  ↓
行为原语（键盘、焦点、ARIA、Portal、表单与异步）
  ↓
业务组件（对象、字段、权限、风险、数据口径）
  ↓
可选 Motion 层（确认反馈、空间连续、真实变化、品牌表现）
  ↓
减少动效 / 强制色彩 / 低性能 / 弱网的静态与功能回退
```

关键原则：**动效层订阅状态，不拥有业务真相；动画完成回调不能伪造请求完成。**

## 3. 三仓库相互补强的十项结论

### 3.1 Token 负责风格，Variants 负责组件选择，Motion 负责变化

- shadcn/ui 用 OKLCH 语义变量、圆角派生和正交主题轴管理风格。
- shadcn/ui 与 cal.com 都用 cva 组织 variant/size/color；cal.com 进一步用 compoundVariants 处理 loading × color。
- Motion Primitives 用 variants、transition、spring、layoutId 描述变化。

因此，设计交付不能只给“默认卡片 + hover 截图”，而应分别交付 Token、组件变体和状态转移。

### 3.2 组件的默认状态与异步状态必须一起设计

cal.com 的 Button 在 loading 时强制 disabled、保留原尺寸并居中 Spinner，这是生产可用的基础。二次复核同时发现：

- `disabled:opacity-30` 和 loading 的低透明度可能让文本过淡。
- 原文本 invisible 后，需要验证可访问名称与 `aria-busy`。
- 禁用原因不能只在 disabled 元素的 Tooltip 中。

规范结论：Loading 合同 = 防重复 + 尺寸稳定 + 可访问名称 + aria-busy + 超时/取消 + 成功/失败恢复。

### 3.3 行为原语与动效原语必须分层

shadcn/ui 的 Dialog 借助 Radix/Base UI 管理行为；Motion Primitives 的 Dialog 用原生 `showModal()`、Portal、cancel 和 AnimatePresence 协调生命周期。

生产实现应先满足 Title/Description、焦点陷阱、Escape、滚动锁定、关闭后焦点恢复，再添加 opacity/scale 或 layoutId。动效缺失时功能仍须完整。

### 3.4 退出动画需要“延迟卸载”，但不能拖延真实风险操作

Motion Primitives 在 exit 完成后才执行原生 `dialog.close()`；这是保持退出动画的必要手段。规范需要区分：

- **界面卸载**：可以等待很短的退出动画。
- **业务提交**：只由真实请求结果决定，不能等动画完成才上报成功。
- **减少动效**：跳过等待，直接到最终可见和焦点状态。

### 3.5 空间连续性必须保留对象身份与返回位置

Morphing Dialog 的 Trigger 与 Content 共享 layoutId，标题和图片也可连续过渡。这比“所有弹窗从屏幕中央缩放”更有解释力。

但共享元素只用于同一对象或明确来源；关闭后焦点回到触发器，路由返回恢复滚动和选中。无来源的装饰变形不进入高频工作流。

### 3.6 数字与文字动效需要额外数据/语义合同

- Motion Animated Number 有 `tabular-nums` 和 `toLocaleString`，但 `Math.round` 会损失小数精度。
- Text Effect 用 sr-only 完整文本 + aria-hidden 分段避免逐字读屏，这是正确方向。
- cal.com 的业务表单与金额场景要求精度、单位、币种、时区和错误口径优先于动画。

规范结论：金额和高精度数据默认直接显示最终值；文字动画限制总时长，并为读屏提供完整文本。

### 3.7 无限运动与小命中区是默认风险，不是默认风格

Motion Infinite Slider 和 Spinning Text 等持续运动需要暂停/停止、不可见降耗和静态回退；Carousel 指示器 8×8px、cal.com 小图标 20/24/36px 都需要在触摸下扩展命中区。

shadcn/ui 的 `extend-touch-target` 提供了可直接采用的解决思路：粗指针下伪元素外扩，视觉尺寸不变。

### 3.8 主题、平台与动效偏好是三条独立轴

- shadcn/ui：颜色、字体、圆角、密度可正交。
- cal.com：mac/windows/linux/pwa 平台变体。
- Motion：应增加 reduced-motion 和性能降级轴。

因此测试矩阵至少包含 `light/dark × compact/standard × fine/coarse pointer × normal/reduced motion × 关键平台`，而不是只测“浅色桌面鼠标”。

### 3.9 Registry 分发要求项目自己承担合同治理

shadcn/ui 与 Motion Primitives 都采用源码/Registry 思路。复制后容易改，也容易分叉。项目必须保留：

- 上游仓库、提交和本地修改记录。
- 组件状态与 API 合同。
- reduced-motion、键盘、读屏、视觉和性能回归。
- 安全修复与升级策略。

### 3.10 开源组件的“精致”不能代替可访问与性能验收

本次审计中 Motion Primitives 未检索到 reduced-motion；cal.com 与 shadcn/ui 也只有少量针对性实现。最常见的缺口不是颜色不够漂亮，而是：

- 动画停止后的静态结果不完整。
- 小视觉目标没有扩展命中区。
- Loading/Disabled 的名称、原因和状态不可达。
- 无限动画、重复内容和逐字动画造成读屏或性能问题。

### 3.11 组件文档本身也需要可验收

二次阅读 `shadcn-ui/skills/shadcn/design-system-page.md` 得到一组很具体的文档合同：

- 用 `data-preview` 固定 hover、focus、active，让评审无需实际操作就能并排比较；状态名称放在组件外，不把“Hover”写进按钮文案。
- Primitives 展示 variant × state 矩阵；复合组件展示典型案例和逐项增量，所有组合放到自动测试，避免文档页面膨胀。
- 使用真实品牌内容，并并列展示长文本、空、错误、Loading、缺失图片和 RTL。
- Do/Don't 必须渲染成对照，而不是只写抽象原则。
- 最后用一个真实页面只由 Token 和组件重建；如果还必须写裸值，说明 Token 映射不完整。
- 色彩展示为背景/前景配对并实时计算对比度，而不是只展示色卡。

这使“设计规范”从文字说明变成可执行的验收环境。

## 4. 推荐的组件落地顺序

1. **先做无动画的完整状态机**：idle、pending、success、error、cancelled、disabled、read-only。
2. **接入语义 Token 和行为原语**：焦点、键盘、ARIA、Portal、表单关联。
3. **加入最小反馈**：100–200ms 颜色/透明度，保持布局稳定。
4. **确有空间关系时加入 Shared Layout**，并验证焦点返回与路由恢复。
5. **品牌页再选 Text/Glow/Spotlight 等效果**，设总时长和跳过。
6. **最后统一实现 reduced-motion、forced-colors、低性能与弱网回退**。

## 5. 对现有 v3.0 规范的增强点

- 第 13 章补充 Motion Primitives 的 Shared Layout、退出生命周期、stagger 总时长、无限运动和数字精度。
- 第 14 章补充 Carousel 的触摸阈值、指示器命中区和 alwaysShow/focus-within。
- 第 16 章补充文字动画的完整读屏文本与重复 DOM 内容处理。
- 第 17 章补充高度测量、布局动画、持续运动和不可见降耗。
- 第 20 章补充 Registry 源码分发的上游提交与本地分叉治理。
- 第 21 章把“减少动效后的静态结果”和“动画不拥有业务真相”列为发布门禁。

## 6. 最终判断

如果目标是搭建可长期维护的产品：

- 用 **shadcn/ui** 的语义 Token、组件分层和主题机制做基础，而不是复制每一套皮肤。
- 用 **cal.com** 的真实表单、Loading、状态色和业务密度校验基础组件，同时修复其小命中区与禁用/加载语义风险。
- 用 **Motion Primitives** 补足有任务价值的动效，优先 Dialog/Disclosure/Shared Layout，谨慎使用无限运动、逐字、磁吸和发光。

最终标准不是“页面动起来”，而是：**用户始终知道对象在哪里、任务进行到哪一步、能否停止、失败后怎么办；关闭动画后这一切仍完整成立。**
