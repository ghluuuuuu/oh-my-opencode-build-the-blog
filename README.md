# FastAPI 博客平台

> 一个基于 Python FastAPI 的现代化异步博客系统，具有管理员界面、文章管理、评论功能和访问分析等特性。

---

## 功能特性

- **现代化异步架构**：使用 FastAPI 框架配合现代异步编程技术
- **用户认证管理**：包含管理员认证、登录注册等功能
- **文章管理系统**：支持文章编辑、分页显示、分类整理
- **评论系统**：完整的文章评论、审核与管理功能
- **访问数据分析**：详细的访问记录和统计信息
- **响应式设计**：优化的前端界面，支持各种设备访问

## 技术栈

- **后端框架**：[FastAPI](https://fastapi.tiangolo.com/) - 高性能、易于使用的Web框架
- **数据库ORM**：[SQLAlchemy 2.0](https://www.sqlalchemy.org/) - 现代Python ORM工具
- **前端模板**：[Jinja2](https://jinja.palletsprojects.com/) - 强大的模板引擎
- **异步驱动**：[AsyncIO](https://docs.python.org/3/library/asyncio.html) - 高效的异步I/O操作
- **数据验证**：[Pydantic](https://pydantic-docs.helpmanual.io/) - 数据验证和设置管理

## 主要模块

### 用户模型
- 支持角色权限管理（管理员/普通用户）
- 安全的密码哈希处理

### 文章管理
- 文章创建、编辑、删除功能
- 基于slug的URL友好地址
- 分类系统支持嵌套结构

### 访问统计
- 访问日志自动跟踪
- 网站统计数据分析

### 管理员后台
- 直观的仪表盘界面
- 文章分类管理
- 评论审核功能
- 站点配置选项

## 依赖库

该项目使用以下核心依赖包：
- fastapi==0.109.2
- sqlalchemy==2.0.25
- jinja2==3.1.3
- python-jose==3.3.0
- pydantic==2.6.1
- markdown==3.5.2
- aiosqlite==0.19.0
- uvicorn[standard]==0.27.1

## 快速开始

### 开发环境准备

1. 克隆项目仓库
```bash
git clone <your-repository-url>
cd blog
```

2. 使用虚拟环境安装依赖
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

3. 启动开发服务器
```bash
python main.py
```

4. 打开浏览器访问 `http://localhost:8000`

### 默认管理员账户
- 用户名：admin
- 密码：admin123

## 目录结构

```
./
├── app/              # 应用程序包
│   ├── models/       # SQLAlchemy 数据模型
│   ├── routes/       # FastAPI 路由定义
│   ├── services/     # 业务逻辑处理层
│   ├── schemas/      # Pydantic 数据序列化模型
│   ├── database.py   # 数据库配置
│   └── config.py     # 应用设置配置
├── templates/        # Jinja2 模板文件
├── static/           # 静态资源文件夹
├── tests/            # 测试文件
├── main.py           # 应用程序入口
└── requirements.txt  # 依赖项列表
```

## 服务层设计

项目遵循服务层架构模式，将业务逻辑从处理器中分离出来：

- `auth_service.py` - 用户认证相关业务逻辑
- `article_service.py` - 文章管理相关的业务逻辑
- `comment_service.py` - 评论管理的业务逻辑
- `visit_service.py` - 访问统计相关业务

## API接口

系统提供了完整的 RESTful API 接口支持移动端和第三方应用集成。

## 安全特性

- JWT Token 认证机制
- 密码 BCrypt 加密
- 输入内容验证和净化处理
- 防止常见的安全漏洞

## 部署建议

- 生产环境中应更换默认管理员密码
- 推荐使用Nginx作为反向代理
- 配置HTTPS加密连接
- 定期备份数据库

---

## 关于

本项目由 **OpenCode + OMo (OhMyOpenCode)** 构建，旨在提供一个功能完整且易于扩展的开源博客平台，展示了现代Python异步Web开发的最佳实践。

OpenCode 是一个强大的AI辅助编程工具，OMo (OhMyOpenCode) 提供了智能的代码生成、重构和自动化能力。本项目是在OMo智能助手的协助下设计和构建的，融合了最佳代码实践和现代Web开发标准。

欢迎提交PR和Issue，让我们一起完善这个项目！