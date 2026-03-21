# 长期事项记录网站方案文档

## 1. 文档目标

本文档用于明确“长期事项记录网站”第一期版本的产品边界、技术选型、系统架构、数据库设计、接口设计、部署方案与开发排期，作为后续设计评审、开发实施和验收的基础文档。

## 2. 项目背景与目标

项目目标是建设一个前后端分离的 Web 网站，面向多用户提供长期事项和习惯记录能力。用户可以创建自己的事项，按实际打卡记录完成情况，并通过日历视图查看每天、每周、每月的完成数据。

第一期核心目标如下：

- 支持多用户注册、登录和独立数据隔离。
- 支持创建长期事项，例如健身、学英语、阅读等。
- 支持为事项设置分类、标签和展示颜色。
- 支持按日历方式查看打卡数据，默认查看某一天完成了哪些事项，也支持切换为某个事项在一段时间内的完成情况。
- 支持私密事项，并通过用户级隐私密码进入隐私模式后访问。
- 保证方案可扩展，便于后续增加统计、提醒、周期规则等能力。

## 3. 已确认需求与业务规则

### 3.1 用户与数据范围

- 系统支持多用户注册和登录。
- 每个用户只能管理自己的事项、分类、标签和打卡记录。
- 数据天然按用户隔离，所有业务表均需带 `user_id` 或通过外键间接关联到用户。

### 3.2 事项模型

- “事项”定义为长期存在的习惯型项目。
- 所有事项默认都按“每天都可以打卡”处理。
- 第一阶段不支持每周几、每月几或自定义周期规则。
- 系统只记录用户实际打卡，不判断某天“应不应该完成”。
- 因此，某天没有打卡记录时，只能表示“当日无记录”，不强制判定为“未完成”。

### 3.3 打卡记录规则

- 打卡记录的必填字段为打卡时间。
- 可选字段为次数、时长、备注，三者支持任选其一或多个同时填写。
- 同一事项在同一天允许存在多条打卡记录。
- 某事项在某日期只要存在至少一条打卡记录，即可在“按日期查看”场景中标记为“当日已打卡”。

### 3.4 视图规则

- 日/周/月视图默认展示“某一天完成了哪些事项”。
- 视图支持切换为“某个事项在选定时间范围内的完成情况”。
- 侧边栏展示当前用户现存事项在当前选定日期下的打卡情况。
- 因为暂不支持周期规则，统计口径以“实际打卡数据”作为唯一依据，不输出严格意义上的“计划完成率”。

### 3.5 私密事项规则

- 每个账户有一个独立隐私密码。
- 事项可标记为私密事项，并允许后续修改。
- 未进入隐私模式时，私密事项完全不显示。
- 用户输入隐私密码后，本次登录会话内持续处于隐私已解锁状态。
- 登出、会话过期或主动锁定后，需要重新输入隐私密码。

### 3.6 分类、标签、颜色规则

- 一个事项只能属于一个分类。
- 一个事项可以绑定多个标签。
- 一个事项有一个展示颜色。

## 4. 非目标与第一期边界

为保证第一期能快速落地，以下能力不纳入当前开发范围：

- 自定义周期规则，例如每周一三五、每月固定日期。
- 提醒通知、邮件推送、短信推送。
- 团队协作、事项共享、好友可见。
- 文件上传、图片打卡、语音备注。
- 数据导入导出。
- 复杂 BI 报表与高级可视化大屏。
- 第三方登录，例如微信、GitHub、Google。

## 5. 技术栈选型

## 5.1 总体选型结论

### 前端

- `Vue 3`
- `TypeScript`
- `Vite`
- `Vue Router`
- `Pinia`
- `Element Plus`
- `FullCalendar`
- `Axios`

### 后端

- `Python 3.12`
- `FastAPI`
- `SQLAlchemy 2.0`
- `Alembic`
- `Pydantic v2`
- `psycopg 3`
- `Redis`
- `PyJWT` 或 `python-jose`
- `pwdlib[argon2]` 或 `passlib[argon2]`

### 数据层

- `PostgreSQL 16`
- `Redis 7`

### 部署层

- `Docker`
- `Docker Compose`
- `Nginx`
- `Let's Encrypt` 证书

### 测试与质量

- `pytest`
- `pytest-asyncio`
- `httpx`
- `Ruff`
- `Black`
- `mypy`

## 5.2 选型理由

### 5.2.1 前端选择 Vue 3 + TypeScript + Vite

选择理由：

- Vue 3 对中后台类页面开发效率高，学习与维护成本低，适合事项管理、表单、列表、日历这类页面组合。
- TypeScript 有利于接口类型约束、组件复用和长期维护。
- Vite 启动快、构建快，适合独立前端工程。
- Vue Router 与 Pinia 是成熟的官方生态，和 Vue 3 配合稳定。

不优先选择 React 的原因：

- 本项目第一期以快速上线和稳定交付为核心，Vue 3 在 CRUD、筛选、弹窗、表单等典型场景下的整体交付速度更占优势。

### 5.2.2 前端组件库选择 Element Plus

选择理由：

- 表单、表格、抽屉、弹窗、日期组件完善，适合后台管理和数据录入类页面。
- 中文开发资料丰富，降低开发和维护门槛。
- 与 Vue 3 生态契合，集成成本低。

### 5.2.3 日历组件选择 FullCalendar

选择理由：

- 已成熟支持日、周、月等视图。
- 扩展性强，适合承载“按日期看事项”和“按事项看时间段记录”两类视图。
- 可通过自定义事件渲染满足颜色、标签、私密过滤等需求。

### 5.2.4 后端选择 FastAPI + SQLAlchemy 2.0

选择理由：

- FastAPI 适合构建结构清晰、类型明确、接口文档自动生成的 REST API。
- 与 Pydantic 配合后，参数校验、序列化与接口文档能力强。
- SQLAlchemy 2.0 适合中长期维护，ORM 能力与扩展性较强。
- Alembic 便于数据库版本管理和多环境迁移。

### 5.2.5 数据库选择 PostgreSQL

选择理由：

- 对事务、一致性、索引、时间类型和 JSON 字段支持成熟。
- 适合关系模型清晰的业务，例如用户、事项、分类、标签、打卡记录等。
- 后期如需增加统计、物化视图、全文检索，也具备较强扩展性。

### 5.2.6 引入 Redis 的原因

选择理由：

- 适合存储登录会话、刷新令牌上下文和隐私模式会话状态。
- 支持限流、验证码、短期缓存等未来能力扩展。
- 对“登录态”和“隐私模式解锁态”这种带过期时间的状态管理更合适。

## 6. 系统架构设计

## 6.1 架构目标

- 前后端彻底分离，便于独立开发和部署。
- 具备较强可维护性，方便后续增加周期规则、提醒、统计分析等能力。
- 支持安全认证、隐私会话控制和基础运维监控。

## 6.2 总体架构

```text
Browser
  -> Nginx
    -> Frontend Static App (Vue 3)
    -> FastAPI API Service
         -> PostgreSQL
         -> Redis
```

### 架构说明

- Nginx 负责 HTTPS、反向代理、静态资源分发和基础安全头配置。
- 前端应用负责页面渲染、状态管理、筛选交互和图表展示。
- FastAPI 提供认证、事项管理、打卡记录、日历查询、隐私模式等 API。
- PostgreSQL 存储核心业务数据。
- Redis 存储登录会话、刷新令牌上下文、隐私模式解锁状态和基础限流信息。

## 6.3 分层设计

### 前端分层

- `views`：页面级组件，例如登录页、首页、事项页、日历页、设置页。
- `components`：可复用组件，例如事项表单、分类选择器、标签选择器、打卡弹窗。
- `stores`：Pinia 状态管理，例如用户状态、隐私模式状态、筛选条件。
- `api`：统一接口封装。
- `router`：路由配置与权限守卫。

### 后端分层

- `api`：路由与请求响应定义。
- `schemas`：Pydantic 请求响应模型。
- `services`：业务逻辑层。
- `models`：SQLAlchemy 数据模型。
- `repositories`：数据访问层。
- `core`：配置、认证、中间件、异常处理。
- `tasks`：预留异步任务扩展。

## 7. 核心业务设计

## 7.1 认证与会话设计

推荐使用“双令牌 + Redis 会话态”的方案：

- 登录成功后签发短期 `access_token`。
- 同时签发较长期 `refresh_token`。
- 刷新令牌对应的会话元数据保存在 Redis。
- 前端优先通过 `HttpOnly Cookie` 存储令牌，减少 XSS 风险。
- Access Token 过期后通过 Refresh Token 换发。
- 用户登出时删除 Redis 中的会话。

### 隐私模式设计

- 用户设置隐私密码后，可调用“隐私解锁”接口。
- 服务端验证隐私密码成功后，在 Redis 中将当前登录会话标记为 `privacy_unlocked=true`。
- 私密事项相关查询必须同时满足：
  - 用户已登录。
  - 当前会话已通过隐私密码解锁。
- 登录会话失效、主动退出登录或主动锁定时，隐私模式自动失效。

这样设计的优点：

- 隐私模式明确绑定当前登录会话，符合“本次登录会话内持续有效”的要求。
- 不需要在数据库中频繁更新临时状态。
- 便于后期引入会话管理、设备管理和风险控制。

## 7.2 事项与打卡设计

### 事项状态建议

- `active`：正常使用中。
- `archived`：已归档，不再参与默认列表，但历史打卡保留。

不建议物理删除事项，建议默认使用归档，原因如下：

- 有利于保留历史打卡记录。
- 避免误删导致统计口径被破坏。
- 更符合“长期事项”产品形态。

### 打卡口径建议

- 每条打卡记录都是一次独立事件。
- 日历中某日是否已打卡，按“是否存在记录”判断。
- 区间统计支持：
  - 打卡天数
  - 打卡总次数
  - 总时长
  - 最近打卡时间
- 在没有周期规则前，不输出强绑定计划口径的“应完成次数”。

## 8. 数据库设计

## 8.1 表设计总览

建议核心表如下：

- `users`：用户基础信息
- `user_security`：用户安全信息与隐私密码
- `categories`：事项分类
- `tags`：事项标签
- `habit_items`：事项主体
- `habit_item_tags`：事项与标签关联表
- `habit_checkins`：打卡记录

## 8.2 数据表详细设计

### 8.2.1 users

| 字段名 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | bigserial | PK | 用户 ID |
| username | varchar(50) | UNIQUE, NOT NULL | 登录用户名 |
| email | varchar(100) | UNIQUE, NULL | 邮箱，可选 |
| password_hash | varchar(255) | NOT NULL | 登录密码哈希 |
| status | varchar(20) | NOT NULL, default 'active' | 用户状态 |
| last_login_at | timestamptz | NULL | 最近登录时间 |
| created_at | timestamptz | NOT NULL | 创建时间 |
| updated_at | timestamptz | NOT NULL | 更新时间 |

索引建议：

- `uk_users_username`
- `uk_users_email`

### 8.2.2 user_security

| 字段名 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| user_id | bigint | PK, FK(users.id) | 用户 ID |
| privacy_password_hash | varchar(255) | NULL | 隐私密码哈希 |
| privacy_password_set_at | timestamptz | NULL | 隐私密码设置时间 |
| updated_at | timestamptz | NOT NULL | 更新时间 |

设计说明：

- 隐私密码与登录密码分表存储，降低业务耦合。
- 未设置隐私密码的用户不可创建私密事项，或者创建时强制引导先设置隐私密码。

### 8.2.3 categories

| 字段名 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | bigserial | PK | 分类 ID |
| user_id | bigint | NOT NULL, FK(users.id) | 所属用户 |
| name | varchar(50) | NOT NULL | 分类名称 |
| color | varchar(20) | NULL | 分类默认颜色 |
| sort_order | int | NOT NULL, default 0 | 排序值 |
| created_at | timestamptz | NOT NULL | 创建时间 |
| updated_at | timestamptz | NOT NULL | 更新时间 |

索引与约束建议：

- `idx_categories_user_id`
- `uk_categories_user_id_name`

### 8.2.4 tags

| 字段名 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | bigserial | PK | 标签 ID |
| user_id | bigint | NOT NULL, FK(users.id) | 所属用户 |
| name | varchar(50) | NOT NULL | 标签名称 |
| color | varchar(20) | NULL | 标签颜色 |
| created_at | timestamptz | NOT NULL | 创建时间 |
| updated_at | timestamptz | NOT NULL | 更新时间 |

索引与约束建议：

- `idx_tags_user_id`
- `uk_tags_user_id_name`

### 8.2.5 habit_items

| 字段名 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | bigserial | PK | 事项 ID |
| user_id | bigint | NOT NULL, FK(users.id) | 所属用户 |
| category_id | bigint | NULL, FK(categories.id) | 所属分类 |
| name | varchar(100) | NOT NULL | 事项名称 |
| description | text | NULL | 事项描述 |
| color | varchar(20) | NOT NULL | 展示颜色 |
| is_private | boolean | NOT NULL, default false | 是否私密事项 |
| status | varchar(20) | NOT NULL, default 'active' | 状态 |
| created_at | timestamptz | NOT NULL | 创建时间 |
| updated_at | timestamptz | NOT NULL | 更新时间 |
| archived_at | timestamptz | NULL | 归档时间 |

索引建议：

- `idx_habit_items_user_id`
- `idx_habit_items_user_id_status`
- `idx_habit_items_user_id_category_id`
- `idx_habit_items_user_id_is_private`

### 8.2.6 habit_item_tags

| 字段名 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| item_id | bigint | PK, FK(habit_items.id) | 事项 ID |
| tag_id | bigint | PK, FK(tags.id) | 标签 ID |
| created_at | timestamptz | NOT NULL | 创建时间 |

索引建议：

- `idx_habit_item_tags_tag_id`

### 8.2.7 habit_checkins

| 字段名 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | bigserial | PK | 打卡记录 ID |
| user_id | bigint | NOT NULL, FK(users.id) | 所属用户 |
| item_id | bigint | NOT NULL, FK(habit_items.id) | 所属事项 |
| checkin_at | timestamptz | NOT NULL | 打卡时间 |
| checkin_date | date | NOT NULL | 打卡日期，便于按天聚合 |
| count_value | int | NULL | 次数 |
| duration_minutes | int | NULL | 时长，单位分钟 |
| note | text | NULL | 备注 |
| created_at | timestamptz | NOT NULL | 创建时间 |
| updated_at | timestamptz | NOT NULL | 更新时间 |

索引建议：

- `idx_habit_checkins_user_id_checkin_date`
- `idx_habit_checkins_item_id_checkin_date`
- `idx_habit_checkins_user_id_item_id_checkin_date`
- `idx_habit_checkins_checkin_at`

设计说明：

- `checkin_at` 用于保留精确打卡时间。
- `checkin_date` 用于日历聚合和范围查询，减少频繁日期转换成本。
- 同一事项同一天允许多条记录，因此不设置 `(item_id, checkin_date)` 唯一约束。

## 8.3 建表补充建议

- 所有表统一维护 `created_at` 与 `updated_at`。
- 所有时间字段使用 `timestamptz`。
- 所有查询必须基于当前登录用户做数据过滤。
- 分类、标签、事项删除前需要校验所属用户，避免越权。

## 9. 接口设计

接口统一前缀建议为 `/api/v1`。

## 9.1 认证与账户接口

### 注册与登录

- `POST /api/v1/auth/register`
  - 功能：用户注册
  - 请求体：`username`、`password`、`email?`

- `POST /api/v1/auth/login`
  - 功能：用户登录
  - 请求体：`username`、`password`
  - 返回：访问令牌、刷新令牌、基础用户信息

- `POST /api/v1/auth/refresh`
  - 功能：刷新访问令牌

- `POST /api/v1/auth/logout`
  - 功能：退出登录并清除当前会话

### 账户信息

- `GET /api/v1/users/me`
  - 功能：获取当前登录用户信息

- `PUT /api/v1/users/me`
  - 功能：更新个人资料

- `PUT /api/v1/users/me/password`
  - 功能：修改登录密码

### 隐私密码与隐私模式

- `PUT /api/v1/users/me/privacy-password`
  - 功能：设置或修改隐私密码
  - 请求体：`old_privacy_password?`、`new_privacy_password`

- `POST /api/v1/privacy/unlock`
  - 功能：输入隐私密码，解锁本次登录会话

- `POST /api/v1/privacy/lock`
  - 功能：主动锁定隐私模式

- `GET /api/v1/privacy/status`
  - 功能：获取当前会话是否已解锁隐私模式

## 9.2 分类与标签接口

- `GET /api/v1/categories`
- `POST /api/v1/categories`
- `PUT /api/v1/categories/{category_id}`
- `DELETE /api/v1/categories/{category_id}`

- `GET /api/v1/tags`
- `POST /api/v1/tags`
- `PUT /api/v1/tags/{tag_id}`
- `DELETE /api/v1/tags/{tag_id}`

约束建议：

- 删除分类前，若仍有事项引用该分类，可选择阻止删除或转移到“未分类”。
- 删除标签时，仅删除关联关系，不影响事项主体。

## 9.3 事项接口

- `GET /api/v1/items`
  - 功能：获取事项列表
  - 查询参数：
    - `keyword`
    - `category_id`
    - `tag_ids`
    - `status`
    - `include_archived`
  - 返回规则：
    - 未进入隐私模式时，不返回私密事项。
    - 已进入隐私模式时，返回全部可见事项。

- `POST /api/v1/items`
  - 功能：新建事项

- `GET /api/v1/items/{item_id}`
  - 功能：获取事项详情

- `PUT /api/v1/items/{item_id}`
  - 功能：更新事项

- `PATCH /api/v1/items/{item_id}/archive`
  - 功能：归档事项

- `PATCH /api/v1/items/{item_id}/activate`
  - 功能：恢复事项

### 事项创建请求体建议

```json
{
  "name": "健身",
  "description": "每次完成后记录时长",
  "category_id": 1,
  "tag_ids": [2, 3],
  "color": "#409EFF",
  "is_private": false
}
```

## 9.4 打卡记录接口

- `POST /api/v1/checkins`
  - 功能：新增打卡记录

- `PUT /api/v1/checkins/{checkin_id}`
  - 功能：修改打卡记录

- `DELETE /api/v1/checkins/{checkin_id}`
  - 功能：删除打卡记录

- `GET /api/v1/items/{item_id}/checkins`
  - 功能：查看单个事项在时间范围内的打卡记录
  - 查询参数：`start_date`、`end_date`

### 打卡创建请求体建议

```json
{
  "item_id": 1,
  "checkin_at": "2026-03-21T20:30:00+08:00",
  "count_value": 2,
  "duration_minutes": 45,
  "note": "完成力量训练"
}
```

校验规则建议：

- `checkin_at` 必填。
- `count_value` 必须大于 0。
- `duration_minutes` 必须大于 0。
- `note` 允许为空，但建议限制最大长度，例如 1000。

## 9.5 日历与统计接口

- `GET /api/v1/calendar/day`
  - 功能：返回指定日期下完成了哪些事项
  - 查询参数：`date`

- `GET /api/v1/calendar/range`
  - 功能：返回某时间范围内的日历数据
  - 查询参数：`view=week|month`、`anchor_date`

- `GET /api/v1/items/{item_id}/calendar`
  - 功能：返回单个事项在某个时间范围内的打卡分布
  - 查询参数：`view=day|week|month`、`anchor_date`

- `GET /api/v1/sidebar/summary`
  - 功能：返回侧边栏所需摘要数据
  - 查询参数：`date`

### 建议返回字段

- `calendar/day`
  - 当日已打卡事项列表
  - 当日未记录事项列表
  - 当日打卡总次数

- `calendar/range`
  - 每日打卡事项数
  - 每日打卡总次数
  - 每日打卡总时长

- `sidebar/summary`
  - 当前活跃事项数
  - 当前日期已打卡事项数
  - 各事项在当前日期的打卡状态

## 10. 前端页面规划

建议第一期包含以下页面：

- 登录页
- 注册页
- 首页仪表盘
- 日历页
- 事项列表页
- 分类管理页
- 标签管理页
- 账户与安全设置页

### 10.1 首页仪表盘

展示内容建议：

- 今日已打卡事项
- 最近打卡记录
- 当前事项总数
- 私密模式状态
- 侧边栏事项打卡概览

### 10.2 日历页

展示能力建议：

- 日视图、周视图、月视图切换
- 默认按日期查看事项完成情况
- 支持切换到单事项模式
- 支持按分类、标签、关键词筛选
- 私密模式未解锁时，私密事项不显示

### 10.3 事项列表页

展示能力建议：

- 列表查询与筛选
- 新建、编辑、归档事项
- 标签绑定
- 分类选择
- 私密开关
- 快捷打卡入口

### 10.4 设置页

展示能力建议：

- 修改登录密码
- 设置或修改隐私密码
- 查看当前登录状态
- 主动锁定隐私模式

## 11. 安全设计

## 11.1 认证安全

- 登录密码和隐私密码均使用 `Argon2` 哈希存储。
- Access Token 设置较短有效期，例如 30 分钟。
- Refresh Token 设置较长有效期，例如 7 天，并支持轮换。
- 所有修改类接口都必须校验当前用户身份。

## 11.2 隐私安全

- 未解锁隐私模式时，后端层面直接过滤私密事项，不仅是前端隐藏。
- 私密事项详情接口同样必须校验会话是否解锁。
- 隐私密码错误次数可加入基础限流，例如 5 次后短时冻结。

## 11.3 Web 安全

- 全站启用 HTTPS。
- 使用 `HttpOnly`、`Secure`、`SameSite=Lax` Cookie 策略。
- 配置 CORS 白名单，仅允许前端域名访问。
- 增加登录、隐私解锁、注册等接口的限流能力。
- 对备注、名称等字段做长度限制和输入校验。

## 12. 部署方案

## 12.1 部署目标

部署环境为单台 Linux 云服务器，使用 Docker Compose 编排。

## 12.2 服务组成

建议容器如下：

- `nginx`
- `frontend`
- `backend`
- `postgres`
- `redis`

## 12.3 Docker Compose 结构建议

```text
services:
  nginx:
  frontend:
  backend:
  postgres:
  redis:
volumes:
  postgres_data:
```

## 12.4 各服务职责

- `nginx`
  - 反向代理
  - HTTPS 终止
  - 静态资源分发

- `frontend`
  - 承载前端构建产物

- `backend`
  - 运行 FastAPI 服务

- `postgres`
  - 存储核心业务数据

- `redis`
  - 存储会话、缓存和限流状态

## 12.5 部署建议

- 操作系统建议：`Ubuntu 24.04 LTS`
- 最低配置建议：`2C4G`
- 推荐配置：`4C8G`
- Python 服务使用多 worker 启动，例如 `gunicorn + uvicorn worker`
- 数据卷持久化 PostgreSQL 数据
- 使用 `.env` 管理数据库密码、JWT 密钥、Redis 密钥等敏感配置

## 12.6 备份与恢复建议

- PostgreSQL 每日自动备份
- 至少保留最近 7 至 14 天备份
- 备份文件建议定期同步到对象存储或另一台机器
- Redis 仅作为缓存与会话层，不作为核心持久化数据来源

## 12.7 日志与监控建议

- Nginx 访问日志与错误日志分离
- 后端结构化日志输出
- 第一阶段至少接入基础健康检查接口 `/health`
- 后续可扩展接入：
  - Sentry
  - Prometheus
  - Grafana

## 13. 开发规范建议

- 接口统一返回结构
- 错误码统一定义
- 数据库迁移必须通过 Alembic 管理
- 所有 PR 需要通过测试与静态检查
- 关键业务逻辑编写单元测试和接口测试

建议统一返回结构如下：

```json
{
  "code": 0,
  "message": "ok",
  "data": {}
}
```

## 14. 开发排期建议

按 4 周节奏推进第一期，建议如下：

### 第 1 周：项目初始化与基础设施

- 明确页面原型和接口范围
- 初始化前端工程与后端工程
- 完成基础认证框架
- 完成数据库建表与迁移脚本
- 搭建 Docker Compose 开发环境

### 第 2 周：核心数据管理

- 完成分类管理
- 完成标签管理
- 完成事项管理
- 完成私密事项创建和编辑逻辑
- 完成基础列表查询与筛选

### 第 3 周：打卡与日历视图

- 完成打卡记录增删改
- 完成日/周/月日历查询接口
- 完成侧边栏摘要数据接口
- 完成前端日历页与事项页联动
- 完成隐私模式解锁与过滤逻辑

### 第 4 周：测试、部署与验收

- 完成联调与问题修复
- 完成接口测试和关键用例测试
- 完成部署脚本与服务器上线
- 完成备份、日志、健康检查配置
- 完成第一期验收

## 15. 风险与注意事项

### 15.1 产品口径风险

- 当前不支持周期规则，因此“完成率”概念容易被误解。
- 第一阶段建议统一用“已打卡天数”“打卡次数”“当日是否有记录”等口径表达，避免误导。

### 15.2 隐私模式风险

- 如果仅在前端隐藏私密事项，会造成接口泄漏风险。
- 必须在后端查询层统一做私密过滤。

### 15.3 日历性能风险

- 月视图和多筛选条件下，打卡聚合查询会增多。
- 需要提前做好按 `user_id`、`item_id`、`checkin_date` 的复合索引设计。

### 15.4 扩展性风险

- 如果未来增加周期规则，当前“仅按记录统计”的口径需要补充“应完成计划”相关表结构。
- 方案已预留扩展空间，但第一期不建议提前过度设计。

## 16. 后续扩展建议

第二期可优先考虑以下扩展方向：

- 自定义周期规则
- 打卡提醒通知
- 连续打卡统计
- 数据导出
- 更丰富的统计图表
- 多端适配优化
- 设备登录管理

## 17. 结论

本方案采用 `Vue 3 + TypeScript + Vite + FastAPI + PostgreSQL + Redis + Docker Compose` 的技术组合，能够较好满足当前多用户、长期事项记录、日历查看、私密事项和后续扩展的要求。

从实施角度看，该方案具备以下优势：

- 架构清晰，前后端职责边界明确。
- 技术栈成熟，开发效率高，便于后续招聘和维护。
- 对隐私模式、数据隔离、日历查询等关键场景已有明确落地路径。
- 数据结构和接口设计足以支撑第一期直接进入开发。
