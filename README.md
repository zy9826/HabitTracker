# Habit Tracker

长期习惯打卡记录项目，当前采用前后端分离架构：

- `frontend/`: Vue 3 + TypeScript + Vite
- `backend/`: FastAPI + SQLAlchemy
- `docs/`: 补充文档

## 快速启动

前端：

```bash
cd frontend
pnpm install
pnpm dev --host 0.0.0.0 --port 5173
```

后端：

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

默认访问地址：

- 前端：`http://localhost:5173`
- 后端接口：`http://localhost:8000/api/v1`
- 后端文档：`http://localhost:8000/docs`

## 本地运行说明

更完整的运行、停止、日志查看和使用说明见：

- [docs/local-run.md](/d:/projects/web/docs/local-run.md)

## 当前已实现

- 用户注册、登录、多用户数据隔离
- 事项管理、归档/恢复
- 分类、标签、颜色管理
- 打卡记录管理
- 日历页日期视角与事项视角
- 私密事项与隐私密码解锁
- 后端关键回归测试
