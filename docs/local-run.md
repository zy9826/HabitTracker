# 本地运行与使用说明

## 1. 推荐启动方式

在项目根目录直接执行：

```powershell
.\run-dev.cmd
```

这会自动：

- 检查前端依赖目录是否存在
- 检查后端虚拟环境是否存在
- 如果 `backend/.env` 缺失则自动生成本地开发配置
- 启动后端 `FastAPI`
- 启动前端 `Vite`
- 自动打开浏览器访问前端首页

## 2. 脚本入口

### 2.1 一键启动

```powershell
powershell -ExecutionPolicy Bypass -File .\dev.ps1 -Action start
```

### 2.2 查看运行状态

```powershell
powershell -ExecutionPolicy Bypass -File .\dev.ps1 -Action status
```

### 2.3 停止服务

```powershell
powershell -ExecutionPolicy Bypass -File .\dev.ps1 -Action stop
```

## 3. 默认访问地址

- 前端：`http://localhost:5173`
- 后端：`http://127.0.0.1:8000`
- 健康检查：`http://127.0.0.1:8000/api/v1/health`
- Swagger 文档：`http://127.0.0.1:8000/docs`

## 4. 手动启动方式

如果你不想用脚本，也可以手动启动。

### 4.1 前端

```powershell
cd frontend
pnpm install
pnpm dev --host 0.0.0.0 --port 5173
```

### 4.2 后端

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 5. 日志文件

脚本启动后会把日志写到以下位置：

- [backend-dev.out.log](/d:/projects/web/backend/backend-dev.out.log)
- [backend-dev.err.log](/d:/projects/web/backend/backend-dev.err.log)
- [frontend-dev.out.log](/d:/projects/web/frontend/frontend-dev.out.log)
- [frontend-dev.err.log](/d:/projects/web/frontend/frontend-dev.err.log)

查看日志示例：

```powershell
Get-Content .\backend\backend-dev.err.log -Tail 50
Get-Content .\frontend\frontend-dev.out.log -Tail 50
```

## 6. 首次准备

如果脚本提示缺少环境，请先准备：

### 6.1 后端依赖

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 6.2 前端依赖

```powershell
cd frontend
pnpm install
```

## 7. 基本使用流程

### 7.1 注册并登录

1. 打开前端首页。
2. 切换到“注册”标签。
3. 输入用户名和密码，邮箱可选。
4. 注册成功后会自动进入系统。

### 7.2 创建分类和标签

1. 进入“分类”页面创建分类。
2. 进入“标签”页面创建标签。

### 7.3 创建事项

1. 进入“事项”页面。
2. 点击“新建事项”。
3. 填写名称，可选分类、多个标签、颜色和描述。
4. 如果要创建私密事项，先去“设置”页设置并解锁隐私密码。

### 7.4 打卡

1. 在事项列表点击“打卡”。
2. 打卡时间必填。
3. 次数、时长、备注均为可选。

### 7.5 查看日历

1. 进入“日历”页面。
2. 默认按日期查看某天完成了哪些事项。
3. 也可以切到事项视角查看某个事项在当前范围内的完成情况。

## 8. 开发验证命令

### 8.1 前端

```powershell
cd frontend
pnpm typecheck
pnpm build
```

### 8.2 后端

```powershell
cd backend
.\.venv\Scripts\python.exe -m compileall app
.\.venv\Scripts\python.exe -m pytest -q
```

## 9. 常见问题

### 9.1 前端打不开

先看服务状态：

```powershell
powershell -ExecutionPolicy Bypass -File .\dev.ps1 -Action status
```

### 9.2 后端接口报错

先看后端错误日志：

```powershell
Get-Content .\backend\backend-dev.err.log -Tail 100
```

### 9.3 私密事项不显示

请确认：

- 是否已设置隐私密码
- 是否在当前登录会话中完成了解锁
- 是否已经退出登录导致隐私会话失效
