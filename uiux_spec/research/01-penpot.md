# Penpot UI/UX 研究

## 1. 研究范围

本地克隆：`repos/penpot`。重点直读：

- `frontend/resources/styles/common/refactor/`：原始色、语义色、组件色、间距、焦点、阴影、层级、字体。
- `frontend/src/app/main/ui/ds/`：现行组件实现、Storybook 与 SCSS。
- `frontend/src/app/main/ui/ds/buttons/button.cljs`
- `frontend/src/app/main/ui/ds/buttons/button.scss`
- `frontend/src/app/main/ui/ds/buttons/_buttons.scss`

研究只读源码，不运行构建。`refactor/` 与 `ui/ds/` 同时存在，说明仓库包含不同演进阶段；规范借鉴其机制，不把某个旧文件当成全部现行实现。

## 2. 设计系统结构

### 2.1 三层 Token 链路

`color-defs.scss` 保存原始色，`themes/default-theme.scss` 将原始色映射为语义角色，`design-tokens.scss` 再将语义角色分配给组件属性与状态。链路可概括为：

```text
原始色 --df-secondary
  → 语义色 --color-background-disabled
    → 组件色 --button-primary-background-color-disabled
```

这种拆分让换肤发生在语义层，组件无需知道品牌色值。规范应保留三层结构，但要求每一层都有清晰负责人和弃用策略，避免只增加变量而没有删除硬编码。

### 2.2 状态进入 Token 名称

`design-tokens.scss` 将按钮拆成 primary、secondary、tertiary，并为 background、border、foreground 分别定义 rest、hover、active、focus、disabled。与只定义一个主色、在组件中临时写 hover 色相比，这种方式可审查、可测试、可自动校验完整性。

现行 `_buttons.scss` 进一步把状态收口到组件局部自定义属性：`--button-bg-color`、`--button-hover-bg-color`、`--button-active-bg-color`、`--button-disabled-bg-color`，再通过 `:hover`、`:active`、`[aria-pressed="true"]`、`:disabled` 切换属性值。也就是说，**全局语义 Token 与组件局部状态变量可以共存**：前者负责跨组件一致，后者负责组件内部状态机。

## 3. 组件合同

### 3.1 Button 的多态与变体

`button.cljs` 中 variant 为 `primary / secondary / ghost / destructive`，默认 primary；存在 `to` 时输出锚点，否则输出 button，且 button 默认 `type="button"`。这给出两条通用规则：

1. 导航用链接，动作用按钮，不用 button 模拟所有点击目标。
2. 表单内按钮必须显式处理 type，默认 button 可避免意外提交。

图标通过受控 `icon-list` 校验，防止任意字符串造成缺图；样式层 `button-link` 对链接态取消 hover 下划线，说明同一视觉组件可以映射到不同语义元素。

### 3.2 焦点采用内外双环

`_buttons.scss:45-50` 的 `:focus-visible` 使用内环 outline 与外环 border：内环常为表面色，外环为强调色。它比单色 outline 更能在深浅背景和彩色按钮上保持可见。规范可抽象为“**双色焦点环：相邻表面隔离环 + 高对比识别环**”，并要求在每种表面上分别验收。

### 3.3 按压与选中共享视觉语义

`:active` 与 `[aria-pressed="true"]` 共用 active 背景与前景。这能减少瞬时按压和持续选中的视觉断裂，但规范仍须区分两者：pressed 是持续状态，active 是瞬时输入反馈，ARIA 属性只表达真实持续状态。

## 4. 基础尺度

- 间距：`spacing.scss` 采用 0.25rem 网格，`$s-N` 中 N 对应 px；同时保留 1、2、3、6px 小档，用于描边和光学微调。
- 字号：`fonts.scss` 以 16px 为基准，包含 10–36px 档，字重仅 400/500/700，行高主要为 1.5。小集合有利于一致性，但**没有形成完整字体家族 Token**，实际项目需要补齐。
- 层级：`z-index.scss` 给浮动元素、侧栏、顶栏、菜单、模态分层，末端出现 modal 300、dropdown 400。数值可调整，关键是建立单一台账而非临时堆大数。
- 阴影：`shadows.scss` 只有菜单阴影 `0 0 12px 0 var(--menu-shadow-color)`。优点是克制，缺口是没有完整 elevation 阶梯。

## 5. 可借鉴与需补强

### 直接借鉴

1. 原始色 → 语义色 → 组件状态色的三层链路。
2. 组件局部变量驱动 rest/hover/active/focus/disabled。
3. 双色焦点环与 `:focus-visible`。
4. Button/Link 语义分流、按钮默认 type、受控图标清单。
5. 间距小档保留给描边和光学修正。

### 规范必须补强

1. 建立完整 elevation 级别，不只给菜单一条阴影。
2. 建立字体家族、字重、行高、字距、排版组合的独立 Token 层。
3. `outline: none` 只有在替代焦点指示等效或更强时才允许。
4. z-index 用区间与包含关系管理，禁止以 999999 解决遮挡。
5. 新旧 Token 体系并存时，提供别名、迁移映射和硬编码扫描门禁。
