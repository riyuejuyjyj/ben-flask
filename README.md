# 项目使用与启动指南

本仓库包含前端与后端两个应用，用于演示基于 Vben Admin 的前端界面与 Flask 后端的整合，以及“图书管理”模块的完整功能。

## 架构概览

- 前端：Vue 3 + Vite + Element Plus + Vben Admin
  - 位置：`apps/web-ele`
  - 代理：`/api` 代理到后端（开发环境）
- 后端：Flask + Flask-RESTX + SQLAlchemy + JWT
  - 位置：`apps/backend-flask`
  - 接口前缀：`/api`

## 目录结构

- `apps/web-ele` 前端应用（开发端口默认 `5777`）
- `apps/backend-flask` 后端应用（开发端口默认 `5002`）
- `packages/*` 工作区依赖（Vben Admin 相关）

## 环境准备

- Node.js >= 18
- pnpm（推荐）或 npm
  - 全局安装：`npm i -g pnpm`
- Python >= 3.10
- 建议使用虚拟环境（venv）隔离后端依赖

## 后端启动

1. 进入后端目录：
   - `cd apps/backend-flask`
2. 创建并激活虚拟环境（可选，但建议）：
   - macOS/Linux：
     - `python3 -m venv venv`
     - `source venv/bin/activate`
   - Windows：
     - `python -m venv venv`
     - `venv\Scripts\activate`
3. 安装依赖：
   - `pip install -r requirements.txt`
   - 如无 `requirements.txt`，执行：
     - `pip install flask flask-cors flask-restx flask-sqlalchemy flask-migrate pyjwt`
4. 启动服务（工厂模式）：
   - `FLASK_APP=app:create_app FLASK_RUN_PORT=5002 flask run`
   - Windows PowerShell：`$env:FLASK_APP="app:create_app"; $env:FLASK_RUN_PORT=5002; flask run`
5. 数据初始化：首次启动会自动创建表并注入示例用户与图书数据。

重要代码位置：
- 命名空间注册：`apps/backend-flask/app.py:22-26`
- 用户与权限初始化：`apps/backend-flask/app.py:33-101`
- 图书示例数据：`apps/backend-flask/app.py:103-142`
- 图书接口：`apps/backend-flask/api/book.py:53-68`（列表）、`apps/backend-flask/api/book.py:70-91`（创建）等
- 菜单接口：`apps/backend-flask/api/menu.py:12-35`

## 前端启动

1. 安装依赖（在仓库根目录）：
   - `pnpm install`
2. 进入前端目录并启动：
   - `cd apps/web-ele`
   - 开发：`pnpm run dev`
3. 访问：
   - `http://localhost:5777/`

开发代理：
- 配置文件：`apps/web-ele/vite.config.mts:13-23`
- 将前端 `/api` 请求代理到后端 `http://127.0.0.1:5002/api`

接口基址与环境变量：
- `apps/web-ele/src/api/request.ts:22` 使用 `useAppConfig` 注入 `apiURL`
- 开发环境 `.env.development`：`apps/web-ele/.env.development:7` 设置 `VITE_GLOB_API_URL=/api`

类型检查：
- 在 `apps/web-ele` 执行：`pnpm run typecheck`

## 登录说明

默认账户（初次运行自动注入）：
- 管理员：`admin / 123456`
- 普通用户：`vben / 123456`
- 测试用户：`jack / 123456`

登录接口：`POST /api/auth/login`，返回 `accessToken`（JWT）。前端会自动携带 `Authorization: Bearer <token>` 访问受限接口。

## 图书管理模块

- 菜单：`GET /api/menu/all` 返回“图书管理 → 图书列表”菜单
- 接口前缀：`/api/book`
  - `GET /items` 列表（支持 `keyword`, `page`, `pageSize`）
  - `POST /items` 新增（管理员）
  - `GET /items/{id}` 查询详情
  - `PUT /items/{id}` 更新（管理员）
  - `DELETE /items/{id}` 删除（管理员）

前端页面位置：
- 列表页：`apps/web-ele/src/views/book/index.vue`
- 前端 API：`apps/web-ele/src/api/core/book.ts`

## 常见问题

- 无法访问后端接口：确认后端端口为 `5002`，且前端代理目标为 `http://127.0.0.1:5002/api`
- 列表为空：首次启动已注入示例图书，如为空可点击“新增”创建
- Token 过期或未携带：前端已自动附加 `Authorization`；确保已登录并刷新后再试

## 开发辅助命令

- 前端：
  - 开发：`pnpm run dev`
  - 构建：`pnpm run build`
  - 类型检查：`pnpm run typecheck`
- 后端：
  - 运行：`FLASK_APP=app:create_app FLASK_RUN_PORT=5002 flask run`
  - 数据迁移（示例）：
    - `flask db init` / `flask db migrate -m "msg"` / `flask db upgrade`

## 部署建议

- 后端使用生产 WSGI（如 gunicorn 或 uWSGI）并配置反向代理（Nginx）
- 前端打包后静态化部署，并通过同域或反向代理将 `/api` 指向后端服务

---
如需进一步定制文档（环境、CI/CD、部署脚本等），可告知你的目标平台与要求。
