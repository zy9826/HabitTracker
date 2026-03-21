# Habit Tracker

前后端分离的长期事项记录网站项目骨架。

## 目录结构

```text
frontend/    Vue 3 + TypeScript + Vite
backend/     FastAPI
docs/        预留文档目录
```

## 本地开发

### 前端

```bash
cd frontend
pnpm install
pnpm dev
```

### 后端

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 已初始化内容

- 前端项目骨架
- 路由与基础布局
- 日历页与事项页占位
- FastAPI 应用骨架
- 版本化 API 路由
- 健康检查、认证占位、事项占位接口

