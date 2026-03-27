# Habit Tracker

长期习惯打卡记录项目，当前采用前后端分离架构：

- `frontend/`: Vue 3 + TypeScript + Vite
- `backend/`: FastAPI + SQLAlchemy
- `docs/`: 说明文档

说明：环境说明文档中的版本号默认表示“最低支持版本”，建议优先使用稳定 LTS 或文档示例版本，以降低依赖兼容风险。

## 一键运行

推荐直接在项目根目录使用：

```powershell
.\run-dev.cmd
```

或：

```powershell
powershell -ExecutionPolicy Bypass -File .\dev.ps1 -Action start
```

启动完成后默认访问：

- 前端：`http://localhost:5173`
- 后端：`http://127.0.0.1:8000`
- 接口文档：`http://127.0.0.1:8000/docs`

## 常用脚本命令

查看状态：

```powershell
powershell -ExecutionPolicy Bypass -File .\dev.ps1 -Action status
```

停止服务：

```powershell
powershell -ExecutionPolicy Bypass -File .\dev.ps1 -Action stop
```

## 本地运行说明

完整说明见：

- [docs/local-run.md](/d:/projects/web/docs/local-run.md)

## 当前已实现

- 用户注册、登录、多用户数据隔离
- 事项管理、归档、恢复
- 分类、标签、颜色管理
- 打卡记录管理
- 日历页日期视角与事项视角
- 私密事项与隐私密码解锁
- 后端关键回归测试
