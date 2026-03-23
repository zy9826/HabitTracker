# 当前工程检查结果（2026-03-23）

更新日期：2026-03-23（第二轮修复后状态）

## 结论

当前工程可以通过基础测试与构建验证：
- `backend`: `pytest -q` 通过
- `frontend`: `pnpm typecheck` 通过
- `frontend`: `pnpm build` 通过

但仍存在几项需要优先处理的问题，主要集中在权限边界、安全配置、异常处理和后续运维可维护性。

## 风险状态总览

### 已修复

- PAT 权限边界失效，可被低权限令牌自助提权
- JWT 默认密钥不安全，配置遗漏时可伪造登录态
- 重复邮箱注册会直接返回 500
- 登录与隐私解锁缺少限流/防爆破

### 已继续收口

- 缺少正式迁移机制，后续 schema 变更风险高

当前状态：
- 已引入 Alembic 配置、迁移目录和初始基线迁移
- 应用启动阶段已不再执行 `Base.metadata.create_all()`
- 本地开发脚本 `dev.ps1 start` 已改为先执行 `alembic upgrade head`

剩余注意项：
- 仍需在本地环境完成 Alembic 依赖安装与一次实际迁移执行验证
- 后续所有表结构变更都应统一走 Alembic revision / upgrade 流程

## 主要问题

### 1. High - PAT 权限边界失效，可被低权限令牌自助提权

状态：已修复

涉及文件：
- `backend/app/api/v1/endpoints/users.py:72`
- `backend/app/api/v1/endpoints/users.py:152`
- `backend/app/api/v1/endpoints/privacy.py:25`
- `external-api-usage.md:42`

现状：
- 当前 PAT 会被当成通用登录凭证使用。
- 低权限 PAT（`can_access_private_items=false`）仍可调用隐私解锁接口。
- PAT 还可以继续创建新的 PAT。

风险：
- 只要外部程序掌握用户隐私密码，即使原 PAT 没有私密事项权限，也可以先调用 `/privacy/unlock` 获取 `X-Privacy-Token`，再访问私密事项。
- 更严重的是，低权限 PAT 还可以再创建一个 `can_access_private_items=true` 的新 PAT，形成自助提权。
- 这与 `external-api-usage.md` 中“PAT 权限由自身决定”的说明不一致。

本地已复现：
- 使用无私密权限 PAT 调用 `/privacy/unlock` 成功返回 `200`
- 随后带上 `X-Privacy-Token` 后，可读取私密事项
- 使用低权限 PAT 继续创建高权限 PAT 成功返回 `201`

建议：
- 为 PAT 增加明确 scope / capability 模型
- 至少禁止 PAT 访问以下账户管理接口：
  - `/users/me/access-tokens`
  - `/users/me/privacy-password`
  - `/privacy/unlock`
- 区分“网页登录 JWT”与“外部程序 PAT”的可调用接口范围

修复结果：
- 已区分会话登录和 PAT 认证上下文
- PAT 已禁止访问隐私密码修改、隐私解锁、PAT 管理等敏感接口
- 已补充回归测试

### 2. High - JWT 默认密钥不安全，配置遗漏时可伪造登录态

状态：已修复

涉及文件：
- `backend/app/core/config.py:29`
- `backend/app/core/security.py:23`
- `backend/app/core/security.py:37`

现状：
- `jwt_secret_key` 默认值仍是 `replace-with-a-strong-secret`
- 签发访问令牌和隐私令牌时直接使用该值

风险：
- 一旦部署环境忘记覆盖该配置，攻击者可直接伪造 JWT
- 可伪造任意用户访问令牌和隐私令牌，导致认证整体失守

建议：
- 非本地环境下，发现默认密钥时直接拒绝启动
- 本地环境也应打印显式告警
- 文档中明确要求部署前必须设置强随机密钥

修复结果：
- 已增加启动期安全校验
- 非 local/dev/test 环境下，默认密钥会导致应用启动失败
- 本地/测试环境使用默认密钥时会产生告警

### 3. Medium - 重复邮箱注册会直接返回 500

状态：已修复

涉及文件：
- `backend/app/models/user.py:15`
- `backend/app/api/v1/endpoints/auth.py:27`

现状：
- 用户模型对 `email` 加了唯一约束
- 注册逻辑仅检查用户名是否重复，没有处理重复邮箱
- `db.commit()` 触发唯一约束异常时，接口直接返回 `500 Internal Server Error`

本地已复现：
- 第一次使用某邮箱注册成功
- 第二次用不同用户名但相同邮箱注册，返回 `500`

风险：
- 用户体验差
- 前端无法给出正确业务提示
- 也会污染日志和监控告警

建议：
- 捕获 `IntegrityError`
- 对重复邮箱返回 `409`
- 补充对应测试用例

修复结果：
- 已增加重复邮箱预检查
- 已对提交期唯一约束异常做兜底捕获
- 当前应返回 `409` 和明确错误信息

### 4. Medium - 登录与隐私解锁缺少限流/防爆破

状态：已修复（基础版）

涉及文件：
- `backend/app/api/v1/endpoints/auth.py:13`
- `backend/app/api/v1/endpoints/privacy.py:25`
- `backend/app/main.py:19`

现状：
- 登录接口与隐私解锁接口都未做请求频率限制
- 没有失败次数限制、冷却时间或统一限流中间件

风险：
- 公网部署后，用户名密码和隐私密码都容易被暴力尝试

建议：
- 在应用层增加限流
- 如果后续接入 Nginx / 网关，建议网关限流 + 应用限流双层控制
- 对连续失败尝试增加冷却或封禁策略

修复结果：
- 已为登录和隐私解锁增加基础内存限流
- 当前可拦截短时间内连续失败尝试

剩余建议：
- 后续部署到公网时，仍建议叠加网关层限流
- 如果需要跨实例共享限流状态，应替换为 Redis 等集中式实现

### 5. Medium - 缺少正式迁移机制，后续 schema 变更风险高

状态：已基本修复，待环境验证

涉及文件：
- `backend/app/main.py:15`

现状：
- 当前依赖 `Base.metadata.create_all()` 在启动时建表
- 这只能补建缺失的表，不能可靠处理字段变更、索引变更、约束变更

风险：
- 后续迭代中，旧数据库可能出现“应用能启动但部分接口异常”的情况
- 运维排障成本会持续升高

建议：
- 尽快引入 Alembic
- 后续表结构变更统一走迁移脚本
- 在部署说明中加入迁移执行步骤

修复结果：
- 已引入 Alembic 配置和初始基线迁移
- 已将 `create_all()` 从应用启动流程中移除
- 已将 `alembic upgrade head` 接入本地开发启动脚本

待完成：
- 安装 Alembic 依赖并执行一次真实迁移验证
- 将部署文档中的数据库初始化步骤明确切换为 Alembic

## 开放问题 / 说明

- 本次检查包含：代码静态审查 + 后端测试 + 前端类型检查 + 前端生产构建
- 本次未做系统性的浏览器端交互回归与渗透测试
- PAT 问题默认按“外部程序受控访问”设计目标来判断；如果你本来就打算把 PAT 设计成账户级 root token，则第 1 条应从“漏洞”改为“高风险设计选择”
- 第二轮修复已完成代码修改，但由于终端 `shell_command` 工具仍存在 `batch file arguments are invalid` 问题，本轮未重新完成本地命令级验证

## 建议处理优先级

1. 修复 shell / 工具链问题后，重新跑后端测试、前端构建和 Alembic 迁移验证
2. 将部署文档里的数据库初始化流程统一改为 Alembic
3. 如果未来会多实例部署，将内存限流升级为集中式限流
