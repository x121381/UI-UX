# UI/UX 大白话术语对照

> 用途：后续描述界面时，可以直接说“右边滑出来”“底下弹个条”“点问号看说明”，不必先记专业名词。本文件把这些表达映射到明确的组件、行为和状态。
>
> 主要来源：[UI · UX Dex](https://uiuxdex.com/en) 与 [NN/g User-Interface Elements Glossary](https://www.nngroup.com/articles/ui-elements-glossary/)。
> UI · UX Dex 当前英文索引列出 442 个术语：Components 166、Layout & Patterns 72、Motion 55、UX Principles 80、Visual Style 69；NN/g 页面本次解析出 61 个 UI 元素。本对照重点覆盖高频词和易混淆词，不机械复制全部定义。

## 1. 以后我怎样理解“大白话”

不只看“弹窗、下拉、开关、卡片”这些名词，而是同时判断六件事：

1. **对象**：它展示的是导航、对象详情、设置、动作、提示还是媒体。
2. **位置**：在原位展开、附着在按钮旁、屏幕中央、侧边、底部，还是新页面。
3. **触发**：点击、Hover、键盘 Focus、右键、长按、滑动、自动出现。
4. **阻断**：后面内容能否继续操作；能操作是 nonmodal，必须处理是 modal。
5. **内容**：只有文字，还是有链接、按钮、表单和列表。
6. **结果**：如何关闭、是否 Undo、是否保留输入、焦点回到哪里、读屏怎样播报。

如果只说“弄个弹窗”，我会先按任务推测最合理的一种，并用一句话写明假设；不会把所有“弹”都做成居中 Modal。

## 2. 最容易说混的术语

| 你说的大白话 | 应理解为 | 关键区别 | 不应误做成 |
|---|---|---|---|
| 中间弹个窗，后面不能点 | **Modal Dialog 模态对话框** | 阻断后台，必须处理或关闭 | 普通 Popup、Popover |
| 旁边浮出一个小面板，后面还能点 | **Popover 弹出面板** | 附着触发器，外部点击/Esc 关闭 | Modal |
| 鼠标放上去出一句说明 | **Tooltip 工具提示** | Hover/Focus 触发，短文本，不放交互 | Toggletip |
| 点一下问号出说明，里面还有链接 | **Toggletip 点击式提示** | 点击触发，可含链接/按钮 | Tooltip |
| 底下弹个条，告诉我成功了 | **Toast 只读轻提示** | 短暂、只读、不阻断 | Snackbar |
| 底下弹个条，还能撤销 | **Snackbar 带操作提示条** | 通常最多一个动作，如 Undo | 只有文本的 Toast、Bottom Sheet |
| 从底部升起一块操作面板 | **Bottom Sheet 底部面板** | 承载选项/详情/表单，可为模态 | Snackbar |
| 右边滑出这条的详情 | **Side Sheet 侧面板** | 当前对象的辅助内容，可不阻断 | Navigation Drawer |
| 左边滑出网站菜单 | **Navigation Drawer 导航抽屉** | 内容是主导航 | Side Sheet |
| 点标题就在下面展开 | **Disclosure 单项展开** | 一个按钮对应一段内容 | Popover |
| 一排问题都能分别展开 | **Accordion 手风琴** | 多个同类 Disclosure 组成 | Tabs |
| 几个标签切换不同内容区 | **Tabs 标签页** | 同一位置切换不同 Panel | Segmented Control |
| 几个挤在一起的按钮改排序/单位 | **Segmented Control 分段控件** | 改变同一内容的值，单选 | Tabs |
| 下拉选一个值 | **Dropdown / Select 下拉选择** | 选择字段值，不是执行动作 | Menu Button |
| 输入几个字，下拉自动过滤 | **Combobox / Autocomplete 组合框** | 可输入并过滤候选 | 普通 Select |
| 下拉里点编辑、删除 | **Menu Button 动作菜单** | 选项是动作，不是表单值 | Select |
| 转圈等待 | **Spinner 不确定进度指示** | 只表示进行中，不表示多少 | Progress Bar |
| 加载前先摆灰色轮廓 | **Skeleton Screen 骨架屏** | 形状接近最终内容 | Placeholder、Spinner |
| 显示完成百分之多少 | **Progress Bar 进度条** | 必须有真实进度 | Spinner |
| 没有数据时显示插画和按钮 | **Empty State 空态** | 加载已结束，说明为何为空和下一步 | Skeleton |
| 图片点开后放大、左右切换 | **Lightbox 媒体灯箱** | 专注图片/视频预览 | 普通 Modal 表单 |
| 点某个卡片，卡片连续变成详情 | **Shared Layout / Morphing 共享元素转场** | 同一对象保持空间连续 | 无来源的缩放动画 |

## 3. 输入与选择控件

| 大白话 | 专业术语 | 我的默认理解 |
|---|---|---|
| 开关 | Toggle / Switch | 一个二元状态立即切换；高风险线上行为仍需确认 |
| 打勾框 | Checkbox | 独立确认或多选；全选可有半选态 |
| 小圆点单选 | Radio Button | 一组互斥选项，方向键移动 |
| 好几个都能打勾 | Checkbox Group / Multi-select | 多选；选项很多时用带搜索的多选 |
| 只能选一个 | Radio / Select / Segmented | 根据数量、空间和是否立即生效进一步选择 |
| 输文字还能选建议 | Combobox | 输入过滤，焦点留在输入框，方向键选候选 |
| 搜索框一边输一边出建议 | Combobox pattern | 若提交关键词得到结果页，则同时是 Search Field |
| 标签一个个输进去 | Tag Input | 输入生成多个 Chip，可删除、去重、校验 |
| 输入 @ 后选人 | Mentions | 在自由文本的 @ 位置出现候选，不是整字段 Combobox |
| 点加号减号改数量 | Input Stepper | 按固定步长增减，支持直接输入与边界 |
| 拖一根条调数值 | Slider | 连续/步进范围；必须有键盘和数值输入替代 |
| 拖两端选范围 | Range Slider | 双 Thumb，最小值不能越过最大值 |
| 转圆盘调数值 | Knob | 特殊范围控件，仅适合有真实隐喻的专业场景 |
| 选日期 | Date Picker / Calendar Picker | 可输入 + 日历；明确时区、禁用日期和格式 |
| 选开始和结束日期 | Date Range Picker | 范围、时区、跨月和清空状态完整 |
| 选时间 | Time Input / Time Picker | 24/12 小时制、时区、步长和非法时间处理 |
| 省市区一层一层选 | Cascader | 每级选择后打开下一级，支持搜索和路径回显 |
| 树里面选节点 | Tree Select | 层级对象选择，父子选中规则明确 |
| 左右两框搬数据 | Transfer List | 在两组对象间移动，保留顺序、选择和禁用项 |
| 拖列表换顺序 | Sortable List | 拖拽之外提供上下移动按钮/键盘 |
| 点文字直接改 | Inline Edit | 原位编辑，保存/取消/校验/冲突完整 |
| 写加粗、链接、图片 | Rich Text Editor | 工具栏、快捷键、粘贴清理、只读和撤销 |
| 上传文件 | File Upload | 类型/大小限制、进度、取消、失败、重试和恢复 |
| 输入验证码 | OTP / PIN Input | 支持粘贴整段、自动前进、退格和读屏，不依赖认知测试 |
| 密码框带小眼睛 | Password Input | 显示/隐藏不改变值，支持密码管理器和粘贴 |
| 框里灰灰的示例字 | Placeholder | 只作示例/格式提示，不替代 Label |
| 字段上方那个名称 | Label | 持久标签，与输入框程序化关联 |
| 框下面红字 | Inline Error | 就近说明问题和修正方式，并关联到字段 |
| 表单顶部一堆错误 | Error Summary | 汇总并可定位字段，保留全部输入 |

## 4. 按钮、菜单与导航

| 大白话 | 专业术语 | 我的默认理解 |
|---|---|---|
| 主按钮 | Primary Button | 当前区域最高优先级动作，通常一个 |
| 次要按钮 | Secondary Button | 常规辅助动作，不与主按钮争夺焦点 |
| 没边框的按钮 | Ghost Button | 低频/辅助动作，仍有完整状态与命中区 |
| 只有图标的按钮 | Icon Button | 必须有可访问名称，触摸命中区可大于视觉图标 |
| 三个竖点 | Kebab Menu | 更多动作菜单 |
| 三个横点 | Meatball Menu | 更多动作菜单；与竖点主要差在视觉习惯 |
| 右键出来的菜单 | Context Menu | 当前对象相关动作，核心功能另留可见入口 |
| 一半点按钮、一半点箭头 | Split Button | 默认动作 + 相关备选动作 |
| 右下角一直浮着的加号 | Floating Action Button / FAB | 当前屏幕唯一高频主行动，不为装饰 |
| 点加号再散开几个按钮 | Speed Dial | 一组相关快速动作，需清晰标签和焦点管理 |
| 列表往左滑出删除 | Swipe Actions | 手势增强；同时提供可见按钮和 Undo |
| 上面一排工具 | Toolbar | 当前对象/任务的工具集合，按容器宽度收纳 |
| 按 Ctrl+K 出来搜命令 | Command Palette | 搜索对象/命令并执行，危险命令仍需确认 |
| 顶部一排栏目 | Top Navigation Bar | 一级导航，溢出收纳，窄屏可抽屉化 |
| 左边一排栏目 | Side Navigation | 多任务域导航，支持折叠和当前项 |
| 手机下面几个图标 | Bottom Tab Bar | 3–5 个一级主入口，不是页内 Tabs |
| 顶部那个路径 | Breadcrumbs | 展示层级路径，可返回父级 |
| 一上去就回顶部 | Back-to-Top Button | 回到页面顶部，需不遮内容且键盘可用 |
| 点标题跳到本页某处 | Anchor Link | 页内跳转；吸顶头不能挡住目标 |
| 右侧这篇文章的小目录 | Table of Contents | 当前页章节导航，可标记阅读位置 |
| 点开一大堆分栏导航 | Mega Menu | 大型导航面板，不是普通小 Menu |
| 直接跳到主要内容 | Skip Link | 键盘/读屏跳过重复导航 |

## 5. 提示、状态与弹层

| 大白话 | 专业术语 | 我的默认理解 |
|---|---|---|
| 顶部一直挂着的通知 | Banner | 页面/全局持续通知，不自动消失 |
| 内容里面一块提示 | Callout / Inline Notice | 与邻近内容相关的说明或警告 |
| 图标右上角小红点 | Badge / Dot Badge | 有新内容；数字表示数量，不只装饰 |
| 在线状态小绿点 | Status Dot | 状态需另有文字/名称，不只靠颜色 |
| 圈圈转 | Spinner | 不确定等待；长任务需阶段/取消/超时 |
| 灰块闪一下 | Skeleton + Shimmer/Pulse | 骨架是组件，Shimmer/Pulse 是动效；减少动效时停止 |
| 一条往前走 | Progress Bar | 真实完成比例；不确定进度不能伪造百分比 |
| 显示额度用到哪 | Meter | 当前值相对已知范围，不是过程进度 |
| 点错了弹个严重警告 | Alert Dialog | 重要警告，需要明确响应 |
| 删除前问一句 | Confirmation Dialog | 写清对象、范围、后果，安全操作默认聚焦 |
| 页面上随便弹个东西 | Popup / Overlay（泛称） | 先根据对象、位置、阻断和内容细化 |
| 后面那层黑幕 | Backdrop | 遮罩层；真正阻断还依赖 inert/showModal，不只是黑色背景 |
| 新手引导指着某处 | Coachmark | 教学指示，不应反复打断或遮挡任务 |
| Hover 出一张预览卡 | Hover Card | 悬浮预览，不含必须操作的唯一功能 |
| 点了小图标再点一次关掉 | Toggletip | 点击式上下文说明 |
| 旁边出来的详情设置 | Popover / Side Sheet | 小面板用 Popover，大详情/编辑用 Side Sheet |
| 右边出来但不挡后面 | Nonmodal Side Sheet | 不陷阱焦点，主内容仍可操作 |
| 右边出来且后面不能点 | Modal Side Sheet | 有焦点管理和关闭恢复，只是位置在侧边 |

## 6. 状态词：看起来一样，含义不同

| 大白话 | 专业状态 | 必须区别 |
|---|---|---|
| 鼠标放上去 | Hover | 只作增强，不能成为唯一入口 |
| 键盘走到这里 | Focus-visible | 清晰焦点环，不被裁切或遮挡 |
| 正按着 | Active / Pressed | 瞬时输入反馈 |
| 一直选中 | Selected / Checked / Pressed | 持续状态，使用正确 ARIA |
| 灰了不能点 | Disabled | 不可操作；原因应可发现 |
| 能看不能改 | Read-only | 仍可聚焦、复制；不等于 Disabled |
| 正在弄 | Loading / Busy | 防重复、尺寸稳定、状态播报 |
| 已经受理但还没做 | Queued | 不等于 Running |
| 正在执行 | Running | 来自真实执行事件 |
| 等我确认 | Waiting for Auth | 不等于 Running，显示参数和范围 |
| 等我补充 | Waiting for Input | 允许补充或取消 |
| 停止中 | Stopping | 停止请求已发，尚未确认停止 |
| 已经停了 | Stopped | 系统确认停止，可查看部分结果 |
| 没数据 | Empty | 区分尚未创建、无结果、无权限 |
| 没权限 | Forbidden / Restricted | 不伪装成空态，不泄露敏感信息 |
| 网断了 | Offline | 显示缓存/队列/重连，不笼统报“失败” |
| 内容没换但正在刷新 | Refreshing / Stale | 保留旧数据并标更新时间 |

## 7. 布局、视觉与排版

| 大白话 | 专业术语 | 我的默认理解 |
|---|---|---|
| 一张卡 | Card | 一个对象的短摘要容器；不是所有内容都卡片化 |
| 页面分成几块 | Section / Layout Region | 按任务与内容关系分区 |
| 左边和右边能拖宽 | Splitter / Resizable Panel | 有最小宽度、键盘调整和恢复默认 |
| 页面吸顶那一条 | Sticky Header / Toolbar | 不遮锚点和焦点 |
| 留点呼吸感 | Whitespace / Spacing | 用空间表达关系，不靠堆阴影 |
| 界面紧凑一点 | Compact Density | 缩间距和行高为主，不缩坏正文和命中区 |
| 宽一点松一点 | Comfortable Density | 增加间距与行高，不盲目放大所有文字 |
| 圆一点 | Radius Token | 由统一圆角基准派生，嵌套保持同心圆 |
| 有点层次 | Surface / Layer / Elevation | 先用表面与留白，浮层再用阴影和 z-index |
| 玻璃感 | Glassmorphism | 仅用于浮层语义；降低透明度时回退实底 |
| 扁扁的 | Flat Design | 少阴影和材质，但保留可点击与焦点线索 |
| 深色模式 | Dark Theme | 独立设计表面、文字、描边和图片，不直接反相 |
| 对比强一点 | Increased Contrast | 提升文字、描边、焦点和图表辅助线 |
| 字粗一点 | Font Weight | 使用字体真实字重，不过度合成 |
| 行与行松一点 | Line Height | 正文通常 1.5–1.7，长文可更高 |
| 字和字开一点 | Letter Spacing | 中文正文谨慎；英文短大写标签更常用 |
| 数字别来回跳 | Tabular Numbers | 等宽数字 + 位数增长预留空间 |
| 字太多省略 | Truncation / Line Clamp | 必须能看完整内容；关键风险和金额不省略 |
| 手机上重新排 | Responsive Reflow | 不是等比缩小；按任务和容器重排 |
| 侧栏窄了组件自己变 | Container Query | 根据组件容器而不是整个窗口适配 |
| 阿语从右往左 | RTL / Bidirectionality | 布局与方向性图标按语义镜像，代码数字仍 LTR |

## 8. 动效大白话

| 大白话 | 专业术语 | 使用约束 |
|---|---|---|
| 淡进淡出 | Fade In / Out | 适合轻量状态，不遮真实内容 |
| 从小放大出来 | Scale In | Modal/Popover 可轻微使用，注意缩放来源 |
| 从旁边滑进来 | Slide In | 与方向、来源和返回一致 |
| 高度慢慢展开 | Expand / Collapse | 高度真实测量，保持滚动锚定 |
| 卡片变成详情 | Shared Layout / Morphing | 同一对象 ID，关闭回到触发器 |
| 弹一下 | Spring / Overshoot | 高频工具低过冲；不要误听成 Toast |
| 先快后慢 | Ease-out / Deceleration | 适合进入；退出通常加速 |
| 一个个出来 | Stagger | 总时长设上限，长列表不无限排队 |
| 数字滚起来 | Animated Number | 只表达真实值；金额与高精度不损失小数 |
| 灰色扫光 | Shimmer | Skeleton 的动效，减少动效时静态回退 |
| 慢慢呼吸 | Pulse | 无限运动需可暂停，不能伪造进行中 |
| 跟着滚动往前走 | Scroll Progress | 来自真实滚动位置，RTL/减少动效另测 |
| 卡片跟着鼠标斜 | Tilt | 展示增强，高频工作区默认不用 |
| 按钮被鼠标吸过去 | Magnetic | 不改变实际命中区，不影响精确点击 |
| 鼠标那儿有光 | Spotlight / Glow | 不遮文字、不降低对比度 |
| 无限跑马灯 | Infinite Slider / Marquee | 默认谨慎；暂停、静止回退、重复内容不重复朗读 |
| 页面有橡皮筋 | Rubber Band / Over-scroll | 只提示边界，不永久留白、不抢控制 |
| 滚到某块自动吸住 | Scroll Snap | 只用于明确内容边界，允许自由离开 |

## 9. 你这样说，我会这样翻译

| 你的表达 | 我会转换成 |
|---|---|
| “删除后底下弹个条，可以撤销” | 非阻断 Snackbar，文案“已删除”，一个 Undo 按钮；Hover/Focus 暂停计时，读屏通过 status 播报 |
| “点安全码旁边的小问号，里面能点链接” | Toggletip；点击/Enter/Space 打开，Esc/外部点击关闭，焦点留在触发器 |
| “点订单，右边出来详情，列表还要能看” | Nonmodal Side Sheet；右侧详情，主列表保持可操作，窄屏改全屏/Bottom Sheet |
| “常见问题点一下就在下面展开” | Accordion；每个问题是标题内 Button，aria-expanded/controls，内容原位展开 |
| “只折叠这一段说明” | 单个 Disclosure / details，不搭 Accordion 组 |
| “城市那里输几个字就过滤” | Combobox；输入过滤、方向键选择、Enter 填入、结果数量播报 |
| “最新、热门、价格三个挤一起改排序” | Segmented Control；单选 Radio 行为，不用 Tabs |
| “加载时先摆出卡片样子” | Skeleton Screen；灰块尺寸与真实卡片一致，减少动效下停止扫光 |
| “点图片放大，还能左右看” | Lightbox；媒体预览、前后切换、Esc 关闭、焦点返回缩略图 |
| “卡片点开后变成详情，不要突然冒出来” | Shared Layout / Morphing；同一对象连续变形，焦点与返回位置完整 |
| “这个页面紧凑一点，但手机上还要好点” | Compact Density + 粗指针命中区扩展；不直接缩小所有文字和图标 |
| “数字变化时别抖” | Tabular Numbers、右对齐、预留位数；动画不能改变真实精度 |

## 10. 后续描述模板

当你想把需求说得更准确时，可以直接套这句，不需要堆专业词：

> 当用户【触发方式】时，在【位置】展示【对象/内容】；它【阻断/不阻断】后面页面，支持【键盘/触摸/手势】，通过【关闭方式】结束，并处理【加载、失败、空态、权限、恢复】。

例如：

> 当用户点击订单行时，在右侧展示这条订单详情；不阻断列表，支持键盘和触摸，Esc/关闭按钮返回订单行，并处理加载失败、无权限和未保存修改。

## 11. 本次重点深读页面

- UI · UX Dex：[Modal Dialog](https://uiuxdex.com/en/components/modal)、[Popover](https://uiuxdex.com/en/components/popover)、[Toggletip](https://uiuxdex.com/en/components/toggletip)、[Snackbar](https://uiuxdex.com/en/components/snackbar)。
- UI · UX Dex Markdown：[Dropdown](https://uiuxdex.com/en/md/dropdown.md)、[Combobox](https://uiuxdex.com/en/md/combobox.md)、[Tabs](https://uiuxdex.com/en/md/tabs.md)、[Segmented Control](https://uiuxdex.com/en/md/segmented-control.md)、[Accordion](https://uiuxdex.com/en/md/accordion.md)、[Disclosure](https://uiuxdex.com/en/md/disclosure.md)、[Skeleton](https://uiuxdex.com/en/md/skeleton.md)、[Side Sheet](https://uiuxdex.com/en/md/side-sheet.md)。
- NN/g：[User-Interface Elements: Glossary](https://www.nngroup.com/articles/ui-elements-glossary/)；用于核对 Button、Link、Control、Picker、Overlay、Dialog、Snackbar、Spinner、Skeleton 等基础定义与父子概念。

这份对照是后续沟通的默认语义基线；具体任务仍以用户目标、对象、风险和平台习惯为准。
