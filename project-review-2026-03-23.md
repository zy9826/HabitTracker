# 当前工程检查结果（2026-03-23）

## 结论

当前工程可以通过基础测试与构建验证：
- `backend`: `pytest -q` 通过
- `frontend`: `pnpm typecheck` 通过
- `frontend`: `pnpm build` 通过

但仍存在几项需要优先处理的问题，主要集中在权限边界、安全配置、异常处理和后续运维可维护性。

## 主要问题

### 1. High - PAT 权限边界失效，可被低权限令牌自助提权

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

### 2. High - JWT 默认密钥不安全，配置遗漏时可伪造登录态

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

### 3. Medium - 重复邮箱注册会直接返回 500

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

### 4. Medium - 登录与隐私解锁缺少限流/防爆破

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

### 5. Medium - 缺少正式迁移机制，后续 schema 变更风险高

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

## 开放问题 / 说明

- 本次检查包含：代码静态审查 + 后端测试 + 前端类型检查 + 前端生产构建
- 本次未做系统性的浏览器端交互回归与渗透测试
- PAT 问题默认按“外部程序受控访问”设计目标来判断；如果你本来就打算把 PAT 设计成账户级 root token，则第 1 条应从“漏洞”改为“高风险设计选择”

## 建议处理优先级

1. 先修 PAT 提权与权限边界问题
2. 强制校验 `JWT_SECRET_KEY`
3. 修复重复邮箱注册返回 500
4. 增加登录与隐私解锁限流
5. 引入 Alembic 迁移机制
