# 工程健康审查报告（2026-03-28）

## 审查范围

本次审查覆盖：

- 前端：`frontend/`
- 后端：`backend/`
- 本地开发脚本：`dev.ps1`、`run-dev.cmd`
- 文档与当前可执行验证链路

本报告只记录**有证据支撑**的发现，并把结论分为三类：

1. **已验证 bug / 脆弱点**：已经通过运行、测试、构建或直接代码证据确认。
2. **高置信优化点**：代码模式已能明确说明存在性能或工程成本问题。
3. **高置信重构点**：当前实现可工作，但复杂度、重复度或边界清晰度已经开始影响维护。

## 本次实际执行的验证

### 已执行并通过

- 后端测试：`backend/.venv/Scripts/python.exe -m pytest -q`
  - 结果：`14 passed`
- 前端构建：`pnpm build`（工作目录 `frontend/`）
  - 结果：构建通过，Vite 正常产出 `dist/`

### 已执行并暴露问题

- 本地服务状态检查：`powershell -ExecutionPolicy Bypass -File .\dev.ps1 -Action status`
  - 结果：在服务不可访问时，脚本仍输出：
    - `Frontend: residual process tracked by pid file, PID 16448`
    - `Backend: residual process tracked by pid file, PID 21764`
- 健康检查：
  - `http://127.0.0.1:8000/api/v1/health`
  - `http://127.0.0.1:5173`
  - 结果：当前检查时均不可访问，说明 `.pid` 文件与真实运行状态不一致。

### 当前审查限制

- 环境缺少 `rg`（ripgrep），导致全库自动搜索能力受限。
- 环境缺少前端/后端 LSP 服务：
  - `typescript-language-server`
  - `vue-language-server`
  - `basedpyright-langserver`

这意味着本次报告对“全仓库穷举式搜索”的覆盖不完整，但不影响下面列出的**直接证据型结论**。

---

## 一、已验证 bug / 脆弱点

### 1. `dev.ps1` 的状态判断会被残留 `.pid` 文件误导

**结论**：这是一个真实的开发体验 bug，会让“服务已经死掉”的场景看起来像“还有残留进程”。

**证据**：

- `backend/.backend-dev.pid` 当前存在，内容为 `21764`
- `frontend/.frontend-dev.pid` 当前存在，内容为 `16448`
- `dev.ps1:321-341` 中 `Show-Status` 的逻辑是：
  - 先检查端口上是否有监听进程
  - 如果没有，则退回到 `.pid` 文件内容并输出 `residual process tracked by pid file`
- 但本次实际 HTTP 探活失败：
  - `http://127.0.0.1:8000/api/v1/health` 不可访问
  - `http://127.0.0.1:5173` 不可访问

**风险**：

- 误导开发者判断当前系统状态
- 容易让“服务没起来”和“服务刚被异常退出”混淆
- 会降低脚本作为统一入口的可信度

**建议方向**：

- 在 `Show-Status` 里，如果端口未监听，应再校验 `.pid` 对应进程是否仍存在且命令行匹配目标服务。
- 若 `.pid` 对应进程不存在，应直接清理 `.pid` 文件并输出 `stopped`，不要继续输出 residual 信息。

**优先级**：高

---

### 2. `create_item` 存在分两次提交事务的完整性风险

**结论**：这是一个高置信正确性风险点，不一定已在线上触发，但当前写法允许“事项已创建、标签未写全”的中间态落库。

**证据**：`backend/app/api/v1/endpoints/items.py:129-145`

- `create_item()` 先：
  - `db.add(item)`
  - `db.commit()`
  - `db.refresh(item)`
- 然后才：
  - `_replace_item_tags(db, item.id, tags)`
  - `db.commit()`

这意味着“创建事项”和“写入标签关系”不是一个原子事务。

**风险**：

- 如果第二次提交失败，数据库里会保留一个“主体事项已经存在，但标签关系不完整”的状态
- 前端可能看到半成功数据，后续难以排查
- 同文件里的 `update_item()` 是单次提交完成（`items.py:168-180`），和 `create_item()` 的事务策略不一致

**建议方向**：

- 把 `create_item()` 改为单事务处理：
  - 创建 `item`
  - flush / 获取 id
  - 写 tag 关系
  - 最后统一 `commit`

**优先级**：高

---

### 3. 登录限流器是进程内内存实现，部署到多实例时会失效或不一致

**结论**：这不是本地开发 bug，但属于明显的生产脆弱点。

**证据**：`backend/app/core/rate_limit.py:7-36`

- 当前限流实现是：
  - 进程内 `defaultdict(deque)`
  - 单个 `Lock`
  - 数据完全保存在当前 Python 进程内存中

`backend/app/api/v1/endpoints/auth.py:21-35` 与 `:44-49` 直接依赖这个限流器处理登录失败频率。

**风险**：

- 多进程 / 多实例部署时限流数据不会共享
- 服务重启后限流记录全部丢失
- 如果后续接入 Docker Compose / 生产多实例，安全预期会和实际不一致

**建议方向**：

- 若仅本地开发使用，可保留并明确标注限制
- 若作为正式安全控制，建议迁移到 Redis 这类共享存储

**优先级**：中高

---

### 4. 健康检查只检查两个表，可能掩盖“部分数据库结构缺失”的问题

**结论**：当前 `/health` 足以覆盖“数据库完全没准备好”的场景，但不足以覆盖“部分迁移缺失”的场景。

**证据**：`backend/app/api/v1/endpoints/health.py:9-27`

- `REQUIRED_TABLES = {"users", "habit_items"}`
- 健康检查只要求这两个表存在，就返回：
  - `status=ok`
  - `database=ok`

**风险**：

- 如果其它功能依赖的表缺失，例如分类、标签、打卡、令牌等表损坏或未迁移，健康检查仍可能返回 200
- 运维和本地排障会被“健康”结果误导

**建议方向**：

- 如果此接口定位为“最小存活检查”，当前写法可以保留，但应改名或文档说明
- 如果定位为“应用可用性检查”，应覆盖所有核心表，或增加更严格的 readiness 检查

**优先级**：中

---

## 二、高置信优化点

### 1. `list_items` 存在明显 N+1 查询模式

**结论**：这是当前后端最清晰的性能热点之一。

**证据**：`backend/app/api/v1/endpoints/items.py:96-110`

- `list_items()` 先查询所有 `HabitItem`
- 然后对每个 item 调用 `_serialize_item(db, item)`
- `_serialize_item()` 内部又会单独执行一次 tag 关系查询（`items.py:68-87`）

也就是说，列表页数据规模变大后，查询模式会变成：

- 1 次查事项列表
- N 次查事项标签关系

**影响**：

- 用户事项数增长后，接口响应时间会线性放大
- 首页、事项页、日历侧边栏等依赖事项列表的地方都会被拖慢

**建议方向**：

- 用 join / 聚合查询 / 预取关系一次性取回 tag 信息
- 或在 ORM 层建立更明确的关系加载策略，避免序列化阶段逐条查库

**优先级**：高

---

### 2. `CalendarView.vue` 组件过大，且包含多条请求驱动链路

**结论**：这是前端目前最明显的复杂度和性能双热点。

**证据**：`frontend/src/views/CalendarView.vue` 全文件约 **932 行**。

同时该文件在一个组件内混合了：

- 日历渲染
- 分类树可见性控制
- 快捷打卡弹窗
- 日期视角数据表
- 事项视角数据表
- 多个异步加载函数
- 多个 watcher 触发链

典型触发点：

- `datesSet` 中调用 `loadCalendarEvents()` / `loadSelectedItemRange()`（`CalendarView.vue:421-429`）
- `displayMode` watcher 再次触发加载（`688-696`）
- `selectedItemId` watcher 继续触发加载（`698-702`）
- `privacyUnlocked` watcher 再次整体刷新（`717-723`）

**影响**：

- 难以判断某次 UI 变更会触发几次请求
- 容易出现重复加载、状态交叉覆盖、后续回归风险高
- 维护和排障成本都偏高

**建议方向**：

- 拆成至少 3 层：
  - 日历容器 / 数据协调层
  - 快捷打卡侧栏
  - 日期视角与事项视角展示组件
- 把“范围变化 -> 请求什么数据”的逻辑集中到一个 composable 或 store，减少 watcher 之间的串联触发

**优先级**：高

---

### 3. `ItemsView.vue` 也已进入“大而全页面组件”状态

**结论**：虽没有 `CalendarView` 那么重，但已经明显开始承担过多职责。

**证据**：`frontend/src/views/ItemsView.vue` 全文件约 **501 行**，单文件同时承担：

- 列表筛选
- 新建/编辑事项
- 打卡弹窗
- 历史抽屉
- 归档/恢复
- 错误提示和成功提示
- 关联数据加载

**影响**：

- 单文件变更冲突概率高
- 业务规则分散在多个函数和多种 UI 交互中
- 后续要补表单校验、权限提示、批量操作时，复杂度会继续抬升

**建议方向**：

- 拆分为：
  - `ItemListTable`
  - `ItemEditDialog`
  - `CheckinDialog`
  - `CheckinHistoryDrawer`
- 提取公共错误处理和提交状态逻辑

**优先级**：中高

---

### 4. 当前前端构建已做 chunk 拆分，但 `fullcalendar` 仍然是明显的大块资源

**结论**：这不是错误，但确实是可继续优化的点。

**证据**：本次 `pnpm build` 输出显示：

- `fullcalendar-*.js` 约 **260.05 kB**（gzip **77.24 kB**）
- `vue-vendor-*.js` 约 **107.76 kB**
- `el-table-column-*.js` 约 **141.13 kB`

其中 `fullcalendar` 已被单独拆包，说明基础优化已经做了，但它仍然是前端较大的单块依赖。

**影响**：

- 首次进入日历相关页面时，加载成本偏高
- 如果未来继续叠加日历增强功能，该块还会继续膨胀

**建议方向**：

- 继续保持按路由懒加载
- 评估日历页面内是否还能推迟加载某些非首屏功能
- 如果未来移动端体验成为重点，可专门对 Calendar 页面做加载链路优化

**优先级**：中

---

## 三、高置信重构点

### 1. 前端错误提取与提示逻辑已有重复趋势

**证据**：

- `frontend/src/views/ItemsView.vue:255-258` 定义了 `getErrorDetail()`
- `frontend/src/views/LoginView.vue:59-62` 也定义了几乎同构的 `getErrorDetail()`

**问题**：

- 这类错误提取逻辑已经出现在多个页面
- 后续若后端错误格式扩展，多个页面都要同步改

**建议方向**：

- 提取到统一的 API / error utility 中
- 页面只负责决定 fallback message，不重复解析 AxiosError 结构

**优先级**：中

---

### 2. 前端“数据加载 + 错误消息 + loading 状态”模式高度重复

**证据**：

- `CalendarView.vue` 中 `loadItemsAndCategories()`、`loadCalendarEvents()`、`loadDaySummary()`、`loadSelectedItemRange()` 都有同类结构
- `ItemsView.vue` 中 `loadItems()`、`loadItemRelations()`、`openHistoryDrawer()` 也有相似模式

**问题**：

- 每个页面都在手写一套：
  - 清空错误
  - try/catch
  - 写 loading
  - 更新数据
- 一旦以后要统一错误展示或取消重复请求，修改会分散

**建议方向**：

- 抽一层 composable，例如 `useAsyncState` / `useRequestState`
- 或者把领域数据提到 store 中，把页面更多退回到展示层

**优先级**：中

---

### 3. `dev.ps1` 现在已经承担了较多进程管理、迁移、健康探活和日志轮转逻辑

**证据**：

- 文件本身接近 400 行
- 同时负责：
  - 环境准备
  - 端口探测
  - 进程启动/停止
  - 迁移执行
  - 日志轮转
  - 浏览器打开
  - 状态显示

**问题**：

- 该脚本已经不再只是“薄入口”
- 每次修一处边界条件，都可能影响其它子流程

**建议方向**：

- 至少把下面三块拆成独立函数组或独立脚本：
  - 迁移与环境文件准备
  - 进程生命周期管理
  - 状态与健康检查

**优先级**：中

---

## 四、工程工具链改进建议

这部分不属于业务 bug，但会直接影响后续排错与重构效率。

### 1. 缺少仓库搜索基础工具 `rg`

**影响**：

- 影响全库代码搜索
- 影响更完整的自动化审查
- 影响大规模重构前的风险评估

**建议**：

- 为开发环境补齐 ripgrep

### 2. 缺少前后端 LSP 服务

**缺失项**：

- `typescript-language-server`
- `@vue/language-server`
- `basedpyright-langserver`

**影响**：

- 无法做前端 TypeScript/Vue 和后端 Python 的快速诊断
- 大幅降低“改前先看静态错误”的收益

**建议**：

- 把这些工具纳入开发环境安装文档或团队标准环境

---

## 优先级建议（从最值得先做开始）

### P1（建议优先处理）

1. 修复 `dev.ps1` 的残留 `.pid` 状态误报问题
2. 把 `create_item` 改成单事务提交，避免半成功写入
3. 优化 `list_items` 的 N+1 查询
4. 拆分 `CalendarView.vue`

### P2（建议随后处理）

1. 拆分 `ItemsView.vue`
2. 明确 `/health` 与 readiness 的职责边界
3. 评估登录限流是否需要迁移到 Redis
4. 提取前端统一错误处理 / 请求状态管理

### P3（工具链与体验优化）

1. 给开发环境补齐 `rg`
2. 补齐 TS/Vue/Python LSP
3. 继续观察前端日历页的包体积与加载链路

---

## 结论

当前工程整体状态并不差：

- 后端测试通过
- 前端构建通过
- 核心功能链路已有一定测试覆盖

但也已经出现了几个很明确的“下一阶段问题”：

1. **本地开发脚本的状态可信度不足**
2. **后端个别写接口存在事务边界不一致问题**
3. **事项列表接口存在性能热点**
4. **前端两大页面组件复杂度已明显升高**

如果后续你要继续推进，我建议按照本报告的 P1 顺序处理，这样收益最高，也最容易形成可见改进。
