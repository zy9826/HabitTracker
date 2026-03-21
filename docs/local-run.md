# 本地运行与使用说明

## 1. 运行前提

本项目当前在本机按以下方式开发：

- 操作系统：Windows
- 前端：Node.js + `pnpm`
- 后端：Python `3.14` + 虚拟环境
- 本地数据库：SQLite

## 2. 首次安装依赖

前端：

```bash
cd frontend
pnpm install
```

后端：

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## 3. 本地启动

### 3.1 启动后端

```bash
cd backend
.\.venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端启动后可访问：

- 健康检查：`http://127.0.0.1:8000/api/v1/health`
- Swagger 文档：`http://127.0.0.1:8000/docs`

### 3.2 启动前端

```bash
cd frontend
pnpm dev --host 0.0.0.0 --port 5173
```

前端启动后可访问：

- `http://127.0.0.1:5173`
- 或 `http://localhost:5173`

## 4. 当前这台机器上的运行状态

本次已经帮你启动成功：

- 前端：`http://localhost:5173`
- 后端：`http://127.0.0.1:8000`

健康检查已验证通过：

```text
GET /api/v1/health
{"status":"ok","environment":"local"}
```

## 5. 日志位置

为了便于排查，本次启动日志已写入：

- 后端标准输出：`backend/backend-dev.out.log`
- 后端错误输出：`backend/backend-dev.err.log`
- 前端标准输出：`frontend/frontend-dev.out.log`
- 前端错误输出：`frontend/frontend-dev.err.log`

查看日志示例：

```bash
Get-Content backend/backend-dev.err.log -Tail 50
Get-Content frontend/frontend-dev.out.log -Tail 50
```

## 6. 停止服务

如果你是手动在终端前台启动，直接 `Ctrl + C` 即可。

如果是像我这次这样在后台启动，可以按端口结束进程：

```bash
Stop-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess
Stop-Process -Id (Get-NetTCPConnection -LocalPort 5173).OwningProcess
```

## 7. 基本使用流程

### 7.1 注册并登录

1. 打开前端页面。
2. 在登录页切换到“注册”。
3. 输入用户名、密码，邮箱可选。
4. 注册成功后会自动进入系统。

### 7.2 创建分类和标签

1. 进入“分类”页面，可创建事项分类。
2. 进入“标签”页面，可创建多个标签。

### 7.3 创建事项

1. 进入“事项”页面。
2. 点击“新建事项”。
3. 填写名称，可选分类、多个标签、颜色、描述。
4. 如果要创建私密事项，先到“设置”里设置隐私密码并解锁隐私模式。

### 7.4 打卡

1. 在事项列表中点击“打卡”。
2. 打卡时间必填。
3. 次数、时长、备注均为可选。

### 7.5 查看日历

1. 进入“日历”页面。
2. 默认按日期查看某一天完成了哪些事项。
3. 可切换到事项视角，查看某个事项在当前日/周/月范围内的完成情况。

### 7.6 隐私模式

1. 进入“设置”页面设置隐私密码。
2. 输入隐私密码解锁后，本次登录会话内可查看私密事项。
3. 锁定或退出登录后，需要重新解锁。

## 8. 常用开发命令

前端检查：

```bash
cd frontend
pnpm typecheck
pnpm build
```

后端检查：

```bash
cd backend
.\.venv\Scripts\python.exe -m compileall app
.\.venv\Scripts\python.exe -m pytest -q
```

## 9. 常见问题

### 9.1 前端打不开

先确认 Vite 是否仍在运行：

```bash
Get-NetTCPConnection -LocalPort 5173
```

### 9.2 后端接口报错

先看后端错误日志：

```bash
Get-Content backend/backend-dev.err.log -Tail 100
```

### 9.3 私密事项不显示

这通常是正常行为，请确认：

- 是否已经设置隐私密码
- 是否在当前登录会话里完成了解锁
- 是否已经退出登录导致隐私会话失效
