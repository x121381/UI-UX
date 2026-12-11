# Plane UI/UX 研究

## 1. 研究范围

本地克隆：`repos/plane`。重点直读：

- `packages/tailwind-config/AGENTS.md`（656 行设计系统哲学与正反例）
- `packages/tailwind-config/index.css`
- `packages/tailwind-config/package.json`
- `apps/web/styles/globals.css`
- `packages/blocks/src/toast/`
- 根目录 `AGENTS.md`

当前仓库的基础组件来自已发布包 `@makeplane/propel`，Plane 业务复合组件位于 `@plane/blocks`；不是早期结构中的 `packages/ui`。这一边界本身就是重要的设计系统治理样本。

## 2. Canvas / Surface / Layer 深度合同

Plane 把层级定义为明确的对象关系，而不只是一组灰色：

| 角色 | 规则 | 反例 |
|---|---|---|
| Canvas | 全应用唯一，根节点一次 | 页面、卡片、弹窗重复使用 canvas |
| Surface | Canvas 上的一级容器；同平面互为兄弟，不嵌套 | surface-1 内直接嵌套 surface-2 |
| Layer | Surface 内的堆叠层，1→2→3 | 为了“更有层次”任意跳级 |

关键配对：`surface-1 → layer-1`，`surface-2 → layer-2`。浮层属于不同 stacking plane，因此可以在已有 Surface 上再次使用 Surface。少数输入、按钮、开关可高一层增强可识别性，但内容卡片不得滥用该例外。

状态必须同层变化：`bg-layer-1 hover:bg-layer-1-hover`，禁止 `bg-layer-1 hover:bg-layer-2-hover`。这条规则把“hover 更亮”与“对象升层”分开，避免指针经过时层级体系跳动。

规范可将此固化为：**布局层级由背景角色和分隔表达，z-index 只管理真实浮层，阴影只强化脱离文档流的对象。**

## 3. Token 与组件包的发布边界

`packages/tailwind-config/index.css` 通过：

```css
@import "tailwindcss";
@import "@makeplane/propel/styles";
@source "../**/*.{ts,tsx}";
```

接入样式，并以 `body { @apply font-body bg-canvas text-primary; }` 建立全局默认。`package.json` 将 `@makeplane/propel` 作为依赖，根 `AGENTS.md` 规定 primitives 来自 propel，复合业务组件来自 `@plane/blocks`。

可迁移结论：

1. **Primitives、设计 Token、业务复合组件、应用页面是四种不同交付物**。
2. 多应用共享基础包，业务差异在复合层完成，避免每个应用复制按钮和颜色。
3. 规范中的组件合同必须同时说明“基础组件可复用什么”和“业务组件可以组合什么”。

## 4. 排版、描边与状态语义

- 文本：`text-primary / secondary / tertiary / placeholder` 四级。
- 描边：`border-subtle / subtle-1 / strong / strong-1` 四级。
- 状态：每层有 `-hover / -active / -selected`，selected 必须对应真实选择逻辑。
- 侧栏菜单项默认透明，仅 hover 时使用同层 hover 背景，不为每一行铺一个实底卡片。
- 全局文字渲染开启抗锯齿、`optimizeLegibility`，并关闭字体连字，适合高密度工作界面；具体项目仍需按字体实测。

## 5. 响应式与滚动条

### 5.1 具名容器查询

`apps/web/styles/globals.css` 使用 `page-toolbar-container` 和 `page-content-container`，主要边界为 760、912、930、1344px。组件根据自身容器而非整个窗口重排，适合侧栏可折叠、多面板工作台。

审计还发现一条 `(max-width: 912)` 缺少单位。它提醒我们：响应式规则需要静态检查和真实宽度测试，不能只写设计稿说明。

### 5.2 滚动条白名单

全局隐藏原生 WebKit 滚动条，只通过 `.vertical-scrollbar`、`.horizontal-scrollbar` 和 `scrollbar-xs/sm/md/lg` 白名单恢复；不支持 WebKit 伪元素时用 `scrollbar-width` 兜底。优点是可控制桌面工具的滚动噪声，风险是内容是否可滚动不够明显。

规范应要求：隐藏滚动条时必须有溢出阴影、内容裁切提示或其他可滚动线索；键盘滚动和触摸滚动不得受影响。

## 6. 反馈与国际化工程

- `@plane/blocks` 单独维护 Toast provider 与 manager，说明反馈需要有统一排队、去重、关闭和生命周期，不应每个页面各写一条提示。
- 根 `AGENTS.md` 要求所有用户可见字符串进入 i18n，并通过 hardcoded-string 检查阻止 JSX 文本、placeholder、title、label 绕过翻译。
- 这把“文案可翻译”从设计建议变成持续集成门禁，值得纳入规范交付验收。

## 7. 缺口与规范增量

1. 全仓未检索到 `prefers-reduced-motion`，规范必须将减少动效设为强制能力。
2. 未检索到 `prefers-contrast / forced-colors`，规范应补充系统高对比与强制色彩模式。
3. 隐藏滚动条必须配合可滚动线索，不能只为视觉干净。
4. 深度层级规则很强，但不能机械多层嵌套；大多数内容只需 Surface + Layer 1。
5. 外部包中的 Token 需纳入版本、变更和兼容性管理，不能因源码不在本仓就失去审计。
