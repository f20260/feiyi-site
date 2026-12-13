# 云南非遗手作数字科普平台（《人工智能通识》综合设计）

一个免注册、带数据库的动态科普网站：白族扎染、彝族刺绣、傣族剪纸三种云南非遗的图文科普，支持昵称留言、点赞，以及简单的管理员后台（增删改科普条目、删除留言）。

## 本地运行
1. 安装依赖：`pip install -r requirements.txt`
2. 运行：`python app.py`
3. 浏览器打开：http://127.0.0.1:5000

## 页面说明
- 首页 `/`：轮播横幅 + 非遗卡片 + 点赞 + 留言板
- 详情页 `/detail/<id>`：单种非遗的历史、工艺、纹样
- 管理后台 `/admin`：管理员口令 `admin123`（演示用，部署前请修改 app.py 中 ADMIN_PASSWORD）

## 技术栈
- 后端：Flask（Python）
- 数据库：SQLite（首次运行自动建表并初始化三种非遗内容）
- 前端：HTML + CSS + 原生 JS（轮播）

## 部署到免费平台（得到可打开网址）
推荐 Render（免费、无需信用卡）：
1. 把本文件夹推到 GitHub 仓库；
2. Render 新建 Web Service，连接该仓库；
3. Build Command：`pip install -r requirements.txt`；Start Command：`gunicorn app:app --host 0.0.0.0 --port ${PORT}`；
4. 部署完成后获得一个 `https://xxx.onrender.com` 网址，现场可直接打开。

> 注意：免费平台的 SQLite 在重新部署后会重置，仅用于课程演示；如需长期保存数据，可改用平台提供的 PostgreSQL。
