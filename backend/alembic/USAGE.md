# Alembic 使用说明

初始化后的常用命令：

```bash
alembic upgrade head
alembic downgrade -1
alembic revision --autogenerate -m "describe your change"
```

建议约定：

- 新增或修改表结构时，不再只依赖 `Base.metadata.create_all()`
- 开发完成模型改动后，生成并检查迁移脚本
- 部署前先执行 `alembic upgrade head`
- 本地使用 `dev.ps1 start` 时，会先自动执行一次 `alembic upgrade head`
