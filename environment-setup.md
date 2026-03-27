# 开发与部署环境安装说明文档

## 1. 文档目标

本文档用于说明“长期事项记录网站”项目所需的开发环境和部署环境准备方式，覆盖本地开发、容器化运行、生产服务器初始化、上线部署和运维建议，便于开发人员和运维人员按统一标准搭建环境。

## 2. 适用范围

本文档适用于以下场景：

- 开发人员首次搭建本地开发环境
- 使用 Docker Compose 搭建联调环境
- 在单台 Linux 云服务器上部署生产环境
- 为后续 CI/CD、备份和运维提供基础环境标准

## 3. 技术环境总览

根据当前方案，项目运行环境最低要求如下：

> 说明：本文中带版本号的环境要求，默认表示“最低支持版本”。如无特殊约束，建议优先使用当前稳定 LTS 或本文示例版本，以降低依赖兼容风险。

- 前端：`Vue 3`、`TypeScript`、`Vite`、`Node.js 22 LTS+`
- 后端：`Python 3.12+`
- 数据库：`PostgreSQL 16+`
- 缓存与会话：`Redis 7+`
- 反向代理：`Nginx`
- 容器编排：`Docker`、`Docker Compose`

## 4. 环境规划建议

建议按以下方式区分环境：

- `local`：开发人员本地环境，用于代码开发和单机调试
- `dev`：共享开发环境，用于前后端联调
- `staging`：预发布环境，用于上线前验证
- `prod`：生产环境，用于正式对外服务

第一阶段如果资源有限，至少应具备：

- 本地开发环境
- 生产环境

## 5. 本地开发环境安装说明

## 5.1 开发机建议配置

- 操作系统：`Windows 11`、`macOS` 或 `Ubuntu 22.04+`
- CPU：4 核及以上
- 内存：至少 8 GB，推荐 16 GB
- 磁盘可用空间：至少 20 GB

## 5.2 必装软件清单

开发人员本地建议安装以下满足最低版本要求的软件：

- `Git`
- `Node.js 22 LTS` 或更高版本
- `pnpm 9+` 或 `npm 10+`
- `Python 3.12+`
- `Docker Desktop` 或 `Docker Engine + Docker Compose`
- `VS Code`

可选但推荐安装：

- `DBeaver` 或 `pgAdmin`
- `Postman` 或 `Apifox`
- `Redis Insight`

## 5.3 Git 安装

### Windows

建议安装 Git for Windows，并确认以下命令可用：

```powershell
git --version
```

### Ubuntu

```bash
sudo apt update
sudo apt install -y git
git --version
```

## 5.4 Node.js 安装（最低 22 LTS）

最低要求为 `Node.js 22 LTS`。为降低前端依赖版本差异风险，建议优先使用 `22 LTS` 或更高的稳定 LTS 版本。

### Windows

可通过官网安装包或 `nvm-windows` 安装。

安装后验证：

```powershell
node -v
npm -v
```

### Ubuntu

如需安装推荐基线版本，可使用 `nvm` 安装：

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
source ~/.bashrc
nvm install 22
nvm use 22
node -v
npm -v
```

## 5.5 pnpm 安装

推荐使用 `pnpm` 作为前端包管理器，最低建议版本为 `pnpm 9`。

```bash
npm install -g pnpm
pnpm -v
```

如果团队最终统一使用 `npm`，也可以不安装 `pnpm`，但建议 `npm` 版本不低于 `10`，并尽量统一一种工具。需要注意，当前仓库的日常启动脚本默认调用 `pnpm`。

## 5.6 Python 安装（最低 3.12）

最低要求为 `Python 3.12`。为降低依赖兼容风险，建议优先使用 `3.12` 或更高的稳定版本。

### Windows

建议从 Python 官网安装，并勾选：

- Add Python to PATH
- Install launcher for all users

安装后验证：

```powershell
python --version
pip --version
```

### Ubuntu

如需安装推荐基线版本，可执行：

```bash
sudo apt update
sudo apt install -y python3.12 python3.12-venv python3-pip
python3.12 --version
```

## 5.7 Docker 安装

### Windows

建议安装 `Docker Desktop`，并启用：

- WSL2
- Docker Compose v2

安装后验证：

```powershell
docker --version
docker compose version
```

### Ubuntu

```bash
sudo apt update
sudo apt install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
docker --version
docker compose version
```

如需免 `sudo` 使用 Docker：

```bash
sudo usermod -aG docker $USER
newgrp docker
```

## 5.8 VS Code 推荐插件

建议安装以下插件：

- `Vue - Official`
- `TypeScript Vue Plugin`
- `Python`
- `Pylance`
- `Docker`
- `EditorConfig`
- `ESLint`

## 6. 本地开发目录建议

建议项目结构如下：

```text
project-root/
  frontend/
  backend/
  deploy/
  docs/
  .env.example
  docker-compose.yml
```

目录职责建议：

- `frontend/`：前端工程
- `backend/`：后端工程
- `deploy/`：部署脚本、Nginx 配置、备份脚本
- `docs/`：设计文档、接口文档、运维文档

## 7. 本地开发运行方式

建议同时支持两种模式：

- 方式一：本机安装依赖运行，适合日常开发
- 方式二：通过 Docker Compose 启动依赖服务，适合前后端联调

## 7.1 前端本地运行

进入前端目录后执行：

```bash
pnpm install
pnpm dev
```

默认建议端口：

- 前端开发端口：`5173`

## 7.2 后端本地运行

进入后端目录后执行：

```bash
python -m venv .venv
```

### Windows

```powershell
.\.venv\Scripts\activate
pip install -U pip
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Ubuntu / macOS

```bash
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

默认建议端口：

- 后端 API 端口：`8000`

## 7.3 本地数据库与 Redis 启动

开发阶段建议优先使用 Docker 启动 PostgreSQL 和 Redis：

```bash
docker compose up -d postgres redis
```

默认建议端口：

- PostgreSQL：`5432`
- Redis：`6379`

## 7.4 环境变量配置

建议项目根目录提供 `.env.example`，开发人员复制为 `.env` 使用。

示例内容如下：

```env
APP_ENV=local
APP_HOST=0.0.0.0
APP_PORT=8000

FRONTEND_PORT=5173

POSTGRES_DB=habit_tracker
POSTGRES_USER=habit_user
POSTGRES_PASSWORD=change_me
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432

REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_PASSWORD=

JWT_SECRET_KEY=replace_with_strong_secret
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

CORS_ALLOW_ORIGINS=http://localhost:5173
```

说明：

- 本地开发环境的密钥可使用测试值，但不得直接复制到生产环境。
- 生产环境必须单独配置强密码和强密钥。

## 7.5 数据库初始化

当后端项目创建完成后，建议通过 Alembic 管理数据库迁移。

常用命令示例：

```bash
alembic init migrations
alembic revision --autogenerate -m "init tables"
alembic upgrade head
```

## 8. Docker Compose 开发环境说明

## 8.1 目标

通过 Docker Compose 统一管理以下服务：

- PostgreSQL
- Redis
- Backend
- Frontend
- Nginx

## 8.2 推荐文件结构

```text
deploy/
  nginx/
    default.conf
  compose/
    docker-compose.dev.yml
    docker-compose.prod.yml
```

如果项目规模较小，也可以先只保留根目录一个 `docker-compose.yml`。

## 8.3 开发环境启动顺序

推荐顺序：

1. 启动 PostgreSQL 和 Redis
2. 运行数据库迁移
3. 启动后端服务
4. 启动前端服务
5. 验证接口与页面可访问

## 8.4 开发环境验证项

环境启动后应至少验证：

- 前端首页可以打开
- 后端 `/docs` 可以访问
- PostgreSQL 可连接
- Redis 可连接
- 注册、登录接口正常
- 数据库迁移可成功执行

## 9. 生产部署环境安装说明

## 9.1 服务器建议配置

第一期生产环境建议：

- 操作系统：`Ubuntu 24.04 LTS` 或更高版本
- CPU：至少 2 核，推荐 4 核
- 内存：至少 4 GB，推荐 8 GB
- 磁盘：至少 50 GB SSD
- 公网带宽：按访问量选择，建议至少 5 Mbps

## 9.2 域名与网络准备

部署前需要准备：

- 一个可解析到服务器公网 IP 的域名
- 开放端口：
  - `80`
  - `443`
- 若数据库和 Redis 仅容器内使用，不建议暴露公网端口

## 9.3 服务器基础软件安装

### 更新系统

```bash
sudo apt update && sudo apt upgrade -y
```

### 安装基础工具

```bash
sudo apt install -y curl wget git vim unzip htop ufw
```

### 配置时区

建议统一为服务器所在地时区，若团队需要统一，也可使用 UTC。

```bash
timedatectl
sudo timedatectl set-timezone Asia/Shanghai
timedatectl
```

## 9.4 服务器安装 Docker

生产环境同样建议使用 Docker 官方源安装：

```bash
sudo apt update
sudo apt install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
docker --version
docker compose version
```

## 9.5 服务器目录规划

建议部署目录：

```text
/opt/habit-tracker/
  app/
  deploy/
  logs/
  backups/
```

目录说明：

- `app/`：项目代码或构建产物
- `deploy/`：Compose 文件、Nginx 配置、环境变量文件
- `logs/`：日志挂载目录
- `backups/`：数据库备份目录

## 9.6 生产环境变量建议

建议在服务器使用单独的 `.env.prod` 文件，例如：

```env
APP_ENV=prod
APP_HOST=0.0.0.0
APP_PORT=8000

POSTGRES_DB=habit_tracker
POSTGRES_USER=habit_user
POSTGRES_PASSWORD=strong_password_here
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=strong_redis_password

JWT_SECRET_KEY=replace_with_long_random_secret
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

CORS_ALLOW_ORIGINS=https://your-domain.com
```

生产环境要求：

- 所有密码使用强随机值
- JWT 密钥长度建议不少于 32 位
- 不允许把 `.env.prod` 提交到代码仓库

## 9.7 防火墙配置

建议启用 `ufw`，仅开放必要端口：

```bash
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status
```

## 10. 生产部署流程

## 10.1 部署前检查清单

上线前建议确认以下事项：

- 域名解析已生效
- 服务器时间正确
- Docker 与 Docker Compose 可用
- `.env.prod` 已正确配置
- Nginx 配置文件已准备
- 数据卷路径已创建
- 数据库备份策略已准备

## 10.2 首次部署步骤

建议流程如下：

1. 上传项目代码或拉取代码仓库到服务器
2. 配置生产环境变量
3. 构建镜像
4. 启动 PostgreSQL 与 Redis
5. 执行数据库迁移
6. 启动 Backend、Frontend、Nginx
7. 配置 HTTPS 证书
8. 执行上线验证

示例命令：

```bash
docker compose -f docker-compose.prod.yml --env-file .env.prod build
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d postgres redis
docker compose -f docker-compose.prod.yml --env-file .env.prod run --rm backend alembic upgrade head
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d
```

## 10.3 HTTPS 证书

建议使用 `Let's Encrypt`。

常见方式有两种：

- 方式一：宿主机使用 `certbot` 签发证书，再挂载给 Nginx
- 方式二：使用支持自动签发的 Nginx 网关方案

如果使用 `certbot`，常见步骤为：

```bash
sudo apt install -y certbot
sudo certbot certonly --standalone -d your-domain.com
```

证书通常位于：

```text
/etc/letsencrypt/live/your-domain.com/
```

## 10.4 上线后验证

建议至少验证以下内容：

- 首页可以通过 HTTPS 正常访问
- 注册、登录流程正常
- 私密模式解锁流程正常
- 新建事项、打卡、日历展示正常
- `/health` 健康检查正常
- Nginx 与后端日志无严重错误

## 11. 备份与恢复说明

## 11.1 PostgreSQL 备份

建议使用 `pg_dump` 做定时备份。

示例脚本：

```bash
pg_dump -h 127.0.0.1 -U habit_user -d habit_tracker > /opt/habit-tracker/backups/habit_tracker_$(date +%F).sql
```

建议：

- 每天至少备份一次
- 保留最近 7 到 14 天备份
- 定期将备份同步到外部存储

## 11.2 恢复示例

```bash
psql -h 127.0.0.1 -U habit_user -d habit_tracker < /opt/habit-tracker/backups/habit_tracker_2026-03-21.sql
```

## 12. 日志与监控建议

## 12.1 日志

建议分别保留：

- Nginx 访问日志
- Nginx 错误日志
- 后端应用日志
- Docker 容器日志

## 12.2 监控

第一阶段至少应具备：

- 服务存活监控
- CPU、内存、磁盘使用情况监控
- 数据库空间监控
- HTTPS 证书有效期监控

后续可接入：

- `Prometheus`
- `Grafana`
- `Sentry`

## 13. 常见问题与建议

## 13.1 本地端口冲突

若 `5173`、`8000`、`5432`、`6379` 已被占用，应在环境变量或 Compose 文件中调整端口映射。

## 13.2 Docker 权限问题

Linux 下如果出现 Docker 权限不足，通常是当前用户未加入 `docker` 用户组。

## 13.3 数据库连接失败

建议按以下顺序检查：

- PostgreSQL 容器是否已启动
- 连接地址和端口是否正确
- 用户名和密码是否正确
- 防火墙或网络是否阻断

## 13.4 前后端跨域问题

重点检查：

- 后端 CORS 配置
- Cookie 策略
- Nginx 代理配置
- 前端请求地址是否正确

## 14. 建议的交付物清单

在正式进入开发和部署前，建议项目至少准备以下文件：

- `README.md`
- `.env.example`
- `docker-compose.yml`
- `docker-compose.prod.yml`
- `deploy/nginx/default.conf`
- `deploy/scripts/backup.sh`
- `backend/requirements.txt` 或 `pyproject.toml`
- `frontend/package.json`

## 15. 结论

本项目建议采用“本地原生开发 + Docker Compose 联调 + Linux 单机容器化部署”的环境策略。该方式的优点是搭建成本低、上手快、维护简单，同时也足以支撑当前第一期的开发和上线需求。

如果后续项目访问量提升或团队规模扩大，可以在此基础上继续演进到：

- 自动化 CI/CD
- 预发布环境
- 镜像仓库管理
- 容器编排平台
