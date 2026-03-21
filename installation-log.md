# 本机开发环境安装与排查日志

## 1. 任务目标

在当前 Windows 开发电脑上完成项目本地开发所需环境准备，并记录：

- 已有环境
- 实际安装动作
- 遇到的问题
- 排查过程
- 最终解决方案

## 2. 范围调整说明

根据最新确认，当前电脑仅用于本地开发，不承担容器化部署任务，因此本次不安装以下组件：

- `Python 3.12`
- `WSL`
- `Docker`

最终采用的本地开发环境基线为：

- `Python 3.14`
- `Git`
- `Node.js`
- `npm`
- `pnpm`
- `VS Code`

## 3. 环境检查结果

### 3.1 已存在环境

通过命令检查，当前机器已安装以下工具：

| 工具 | 版本 | 说明 |
| --- | --- | --- |
| Git | `2.53.0.windows.1` | 已可直接使用 |
| Node.js | `v24.14.0` | 已可直接使用 |
| npm | `11.12.0` | 已可直接使用 |
| Python | `3.14.3` | 按最新要求直接作为开发版本使用 |
| pip | `25.3` | 已可直接使用 |
| VS Code | `1.112.0` | 已安装，可直接使用 |
| Chocolatey | `2.7.0` | 可用于后续软件安装 |
| Corepack | `0.34.6` | 已存在，但本次未采用其安装 pnpm |

### 3.2 未继续安装的组件

以下组件原本属于候选项，但根据你后续确认，当前机器无需安装：

- `Python 3.12`
- `WSL`
- `Docker Desktop`

## 4. 实际安装动作

本次实际新增安装项如下：

### 4.1 安装 pnpm

最终执行成功的命令：

```powershell
npm install -g pnpm@9.15.9
```

安装结果：

- `pnpm` 已成功安装到用户目录
- 命令路径：`C:\Users\zy\AppData\Roaming\npm\pnpm.ps1`
- 验证版本：`9.15.9`

## 5. 执行过程日志

## 5.1 初始检查

执行了基础环境检查，确认：

- 系统为 `Windows 10 Pro`
- PowerShell 可用
- `Git`、`Node.js`、`npm`、`Python`、`pip` 已安装
- `pnpm` 未安装
- `Docker` 未安装
- `winget` 当前不可正常使用

## 5.2 首次尝试安装 pnpm

首次采用 `corepack` 安装方案：

```powershell
corepack prepare pnpm@9.15.9 --activate
```

执行结果：

- 安装失败
- 报错核心信息为：

```text
Internal Error: EPERM: operation not permitted, mkdir 'C:\Users\zy\AppData\Local\node\corepack\v1'
```

## 5.3 排查 corepack 失败原因

针对 `corepack` 失败，继续进行了以下排查：

### 排查项 1：确认 corepack 是否存在

检查结果：

- `corepack --version` 正常返回 `0.34.6`
- 说明工具本身存在，不是缺失问题

### 排查项 2：确认目标目录是否可写

尝试手动创建目录：

```powershell
New-Item -ItemType Directory -Path $env:LOCALAPPDATA\node\corepack\v1 -Force
```

执行结果：

- 创建失败
- 报错为路径访问被拒绝

结论：

- 当前环境下，`corepack` 使用的目标目录写入受限
- 即使是用户目录路径，也无法按该方式完成写入

### 排查项 3：确认 npm 全局安装目录

执行：

```powershell
npm config get prefix
```

检查结果：

```text
C:\Users\zy\AppData\Roaming\npm
```

结论：

- `npm` 全局安装目标位于用户目录
- 适合改用 `npm install -g` 的方式安装 `pnpm`

## 5.4 改用 npm 全局安装 pnpm

执行：

```powershell
npm install -g pnpm@9.15.9
```

执行结果：

- 安装成功
- 输出显示已新增 1 个包

安装后验证：

```powershell
pnpm -v
```

返回结果：

```text
9.15.9
```

最终确认 `pnpm` 安装成功。

## 5.5 WSL 与 Docker 检查情况

在前期排查中曾尝试确认 `WSL` 与 Windows 可选功能状态，发现：

- `docker` 命令不存在，说明本机未安装 Docker
- 读取部分 Windows 可选功能状态时需要管理员权限

但由于后续已明确：

- 当前电脑不需要安装 `WSL`
- 当前电脑不需要安装 `Docker`

因此不再继续进行这部分安装和排查。

## 5.6 VS Code 版本检查补充

执行：

```powershell
code.cmd --version
```

返回结果中已成功输出 VS Code 版本信息：

- `1.112.0`

同时附带一条 Crashpad 访问拒绝日志：

```text
CreateFile: 拒绝访问。 (0x5)
```

分析：

- 该信息出现在版本输出后
- 不影响 VS Code 已安装和可执行的结论
- 当前不影响项目开发

处理结论：

- 暂不作为阻塞问题处理

## 6. 最终环境状态

当前本机已满足本项目“本地开发”所需基础条件。

### 6.1 可直接使用的开发环境

| 类型 | 工具 | 状态 |
| --- | --- | --- |
| 版本控制 | Git | 已就绪 |
| 前端运行时 | Node.js | 已就绪 |
| 前端包管理 | npm | 已就绪 |
| 前端包管理 | pnpm | 已安装完成 |
| 后端运行时 | Python 3.14 | 已就绪 |
| 后端依赖管理 | pip / venv | 已就绪 |
| 编辑器 | VS Code | 已就绪 |

### 6.2 当前不在本机安装范围内

| 工具 | 状态 | 原因 |
| --- | --- | --- |
| Python 3.12 | 不安装 | 已确认直接使用 Python 3.14 |
| WSL | 不安装 | 当前电脑仅做本地开发 |
| Docker | 不安装 | 后续在其他主机部署 |

## 7. 最终解决方案总结

本次环境准备最终采用以下方案：

1. 保留本机已安装的 `Git`、`Node.js`、`npm`、`Python 3.14`、`VS Code`
2. 放弃安装 `Python 3.12`
3. 放弃安装 `WSL` 与 `Docker`
4. `pnpm` 不使用 `corepack` 安装，改为使用 `npm install -g pnpm@9.15.9`

其中最关键的问题与解决路径如下：

- 问题：`corepack prepare pnpm@9.15.9 --activate` 因目录写入权限问题失败
- 排查：确认 `corepack` 本身存在，确认目标路径写入被拒绝，确认 `npm` 全局目录可用
- 解决：切换为 `npm` 全局安装 `pnpm`
- 结果：`pnpm 9.15.9` 安装成功并可正常执行

## 8. 后续建议

当前电脑已可以进入项目本地开发阶段。建议后续继续准备以下项目级内容：

- 创建前端工程并统一使用 `pnpm`
- 创建后端虚拟环境并安装依赖
- 准备 `.env.example`
- 初始化 `frontend/` 与 `backend/` 目录结构
- 在后续部署主机上再安装 `Docker`、`Nginx`、`PostgreSQL`、`Redis`
