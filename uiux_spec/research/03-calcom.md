# cal.com / cal.diy UI/UX 研究

## 1. 研究范围

本地克隆：`repos/caldiy`。重点直读：

- `packages/config/theme/tokens.css`（471 行）
- `packages/ui/components/button/Button.tsx`（392 行）
- `packages/features/bookings/Booker/config.ts`
- `packages/platform/atoms/globals.css`

仓库为 Next.js + Tailwind v4 monorepo，通用组件位于 `packages/ui`，业务复合组件位于 `packages/features`。研究聚焦可跨业务复用的 Token、状态和反馈机制。

## 2. Tailwind v4 语义 Token

`tokens.css` 使用 `@theme inline`，把设计变量直接接入 Tailwind 工具类。相比“CSS 变量一套、组件类名另一套”，这缩短了从 Token 到组件的路径，但也要求命名更稳定。

### 2.1 状态色三段式

info、success、attention、error 都有 `-subtle`、默认、`-emphasis`：

- `subtle`：浅底、弱提示、状态背景。
- 默认：正文、图标、常规状态识别。
- `emphasis`：高强调文字、边框、 hover 或重要状态。

因此，状态色不能只交付一个 Hex；至少要交付“背景—主体—强调”三档以及各自 On 色。

### 2.2 品牌与文本分开

`--cal-brand`、`--cal-brand-emphasis`、`--cal-brand-text`、`--cal-brand-subtle` 分离，避免把品牌底色同时当作品牌文字色。旧 `--fill-*` 通过别名映射到新 `--cal-text-*`，展示了 Token 演进中的兼容层：**先别名、再迁移、后删除，不在一次改版中硬切。**

### 2.3 图表色板

`--visualization-1..7-subtle/-emphasis` 共 14 个变量，独立于界面状态色。规范可要求分类色默认不超过 7 个主槽位，超过时合并“其他”、分面、筛选或使用纹理/标签，不无限增加近似色。

## 3. 圆角与密度

圆角从 `--radius-cal-none` 到 `full`，基准为 0.25rem（4px），常用 sm/md/lg 为 2/6/8px。它比 shadcn/ui 默认 10px 基准更紧凑，符合表单密集与日程工具的效率定位。

结论不是“4px 一定更好”，而是：**圆角基准必须服从产品密度；紧凑工作界面与展示型消费页面可以采用不同基准，但同一产品内部仍由统一变量派生。**

## 4. Button 组件行为合同

`Button.tsx` 使用 cva 组合：

- variant：button / icon / fab。
- color：primary / secondary / minimal / destructive。
- size：xs / sm / base / lg。
- loading：布尔状态，并与 color 形成 compoundVariants。

### 4.1 值得借鉴

1. **Loading 强制禁用**：`disabled = props.disabled || loading`，并拦截 click，直接降低重复提交风险。
2. **尺寸稳定**：加载时原图标和文字 invisible，Spinner 绝对定位于中心，避免按钮宽度跳动。
3. **状态集中**：hover、active、focus-visible、disabled、loading 在 cva 中成组维护。
4. **链接与按钮分流**：有 href 时渲染 Link，否则渲染 button，默认 `type="button"`。
5. **按压反馈克制**：普通按钮内容 active 时仅下移 0.5px。
6. **移动 FAB 响应式**：fab 在移动端 `min-w-14 min-h-14`（56px），桌面恢复普通尺寸。

### 4.2 需要规范修正的实现风险

1. 大量 `disabled:opacity-30` 会让禁用文本过淡。禁用态可以免对比度达标，但仍需保持可辨识，并说明原因；不能靠“几乎消失”表达。
2. icon 的 xs/sm 复合尺寸为 20×20、24×24px，base 为 36×36px；这些可以保留视觉尺寸，但触摸环境必须扩展命中区。
3. 加载时文字 `invisible` 且 Spinner 无文本，组件需额外验证 `aria-busy`、可访问名称和状态播报；视觉不跳并不等于读屏可理解。
4. disabled 元素通常不可聚焦，若禁用原因只在 Tooltip 中，键盘和触摸用户可能无法获取；原因应在邻近帮助文字或表单状态中可达。
5. Link 分支与 button 分支需同样处理 loading 的可访问语义，不能只靠阻止 click。

## 5. 动效与平台能力

- Button 过渡以 100/200ms 为主，符合高频表单工具。
- `Booker/config.ts` 明确动画会考虑 `prefers-reduced-motion`。
- `tokens.css` 定义 `@variant mac/windows/linux/pwa`，允许同一代码库按宿主环境调整交互和视觉细节。

规范可将“平台变体”与“明暗主题”拆开：前者处理滚动条、窗口控制、触摸/鼠标、PWA 安全区等，后者处理颜色与材质，两者不得互相污染。

## 6. 规范增量清单

1. 状态色交付 subtle/default/emphasis 三档与 On 色。
2. Token 弃用采用别名过渡期，并记录移除版本。
3. 分类图表色独立于品牌色、状态色。
4. Loading 同时定义防重复、尺寸稳定、可访问名称、aria-busy、失败恢复。
5. 禁用态不能只降透明度，原因必须可发现。
6. 触摸命中区与视觉尺寸解耦。
7. 平台差异使用受控变体，不在页面里散落操作系统判断。
