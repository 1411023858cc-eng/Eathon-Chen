# MES生产监控平台 - 部署指南

## 📦 项目概述

MES(MES)生产测试数据实时监控与质量分析平台,提供:
- Dashboard总览 - 关键指标实时展示
- 设备监控 - 状态实时监控和历史记录
- SPC质量分析 - CPK/PPK、控制图
- 不良分析 - Pareto分析、根因分析
- 实时监控 - WebSocket推送(可选)

---

## 🚀 快速开始(3步部署)

### 前置要求

1. **Python 3.11+** 
   - 下载地址: https://www.python.org/downloads/
   - 安装时勾选"Add Python to PATH"

2. **MySQL 8.0+**
   - 下载地址: https://dev.mysql.com/downloads/mysql/
   - 或使用XAMPP/WAMP集成环境

3. **Git**(可选,用于版本控制)
   - 下载地址: https://git-scm.com/

---

### 步骤1: 准备数据库

```bash
# 登录MySQL
mysql -u root -p

# 创建数据库
CREATE DATABASE mes_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 退出
exit;
```

### 步骤2: 配置项目

1. **复制整个项目文件夹**到目标位置

2. **修改数据库配置**(如果需要):
   - 打开 `backend/mes_platform/settings/development.py`
   - 修改DATABASES配置中的用户名和密码

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'mes_platform',
        'USER': 'root',          # 修改为你的MySQL用户名
        'PASSWORD': '123456',    # 修改为你的MySQL密码
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 步骤3: 一键启动

```bash
# 进入backend目录
cd backend

# 运行启动脚本
start.bat
```

脚本会自动完成:
- ✅ 创建Python虚拟环境
- ✅ 安装所有依赖
- ✅ 执行数据库迁移
- ✅ 创建管理员账户(admin/admin123)
- ✅ 启动Django服务器

访问: http://localhost:8001/

---

## 📁 项目结构

```
EMS数据看板/
├── backend/                    # Django后端
│   ├── .venv/                 # Python虚拟环境(自动生成)
│   ├── mes_platform/          # 项目配置
│   │   ├── settings/          # 配置文件
│   │   ├── urls.py            # URL路由
│   │   └── asgi.py            # ASGI配置
│   ├── apps/                  # 应用模块
│   │   ├── api_core/          # 核心API
│   │   ├── devices/           # 设备管理
│   │   ├── production_data/   # 生产数据
│   │   ├── quality_analysis/  # 质量分析
│   │   └── realtime_monitor/  # 实时监控
│   ├── frontend/              # 前端模板
│   │   ├── templates/         # HTML模板
│   │   └── static/            # 静态文件(CSS/JS)
│   ├── manage.py              # Django管理命令
│   ├── requirements.txt       # Python依赖
│   ├── start.bat              # 一键启动脚本
│   ├── backup_db.bat          # 数据库备份脚本
│   └── restore_db.bat         # 数据库恢复脚本
├── docs/                      # 文档
└── README_DEPLOY.md           # 本文件
```

---

## 🔧 常用操作

### 启动服务器

```bash
cd backend
start.bat
```

### 停止服务器

在命令行窗口按 `Ctrl+C`

### 备份数据库

```bash
cd backend
backup_db.bat
```

生成的备份文件: `backup_YYYYMMDD_HHMMSS.sql`

### 恢复数据库

```bash
cd backend
restore_db.bat backup_20260612_140000.sql
```

### 重新生成测试数据

```bash
cd backend
.venv\Scripts\activate
python generate_test_data.py
```

### 创建新的管理员账户

```bash
cd backend
.venv\Scripts\activate
python manage.py createsuperuser
```

---

## 🌐 访问地址

启动成功后,可以访问以下页面:

| 页面 | 地址 | 说明 |
|------|------|------|
| Dashboard | http://localhost:8001/ | 总览面板 |
| 设备监控 | http://localhost:8001/devices/ | 设备状态监控 |
| SPC分析 | http://localhost:8001/quality/spc/ | 统计过程控制 |
| 不良分析 | http://localhost:8001/quality/defects/ | 不良品分析 |
| 实时监控 | http://localhost:8001/realtime/ | 实时监控(需Redis) |
| Admin后台 | http://localhost:8001/admin/ | 管理后台 |

**默认管理员账户:**
- 用户名: admin
- 密码: admin123

---

## ⚙️ 高级配置

### 修改端口号

编辑 `backend/start.bat`,找到最后一行:
```batch
python manage.py runserver 8001
```
将 `8001` 改为其他端口,如 `8080`

### 启用WebSocket实时推送

需要安装Redis和Daphne:

1. **安装Redis for Windows**:
   - 下载: https://github.com/microsoftarchive/redis/releases
   - 或使用Chocolatey: `choco install redis-64`

2. **启动Redis**:
   ```bash
   redis-server.exe
   ```

3. **安装Daphne**:
   ```bash
   cd backend
   .venv\Scripts\pip.exe install daphne
   ```

4. **使用Daphne启动**:
   ```bash
   daphne mes_platform.asgi:application --bind 0.0.0.0 --port 8001
   ```

### 生产环境部署

生产环境建议使用:
- **Web服务器**: Nginx + Gunicorn/Daphne
- **数据库**: MySQL主从复制
- **缓存**: Redis集群
- **进程管理**: Supervisor/Systemd

详细配置请参考 `docs/DOCKER_DEPLOYMENT.md`

---

## ❓ 常见问题

### 1. 启动时报错 "No module named 'django'"

**原因**: 虚拟环境未激活或依赖未安装

**解决**:
```bash
cd backend
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 数据库连接失败

**检查项**:
- MySQL服务是否启动
- 用户名密码是否正确
- 数据库是否已创建
- 端口是否正确(默认3306)

### 3. 页面显示但图表没有数据

**原因**: API权限问题或CORS配置

**解决**:
- 检查 `settings/base.py` 中的 `CORS_ALLOWED_ORIGINS`
- 确保包含 `http://localhost:8001`

### 4. 静态文件404错误

**解决**:
```bash
cd backend
python manage.py collectstatic --noinput
```

### 5. Python版本不兼容

**要求**: Python 3.11 或更高版本

**检查版本**:
```bash
python --version
```

---

## 📞 技术支持

如遇到问题,请检查:
1. Python版本是否符合要求
2. MySQL服务是否正常运行
3. 数据库配置是否正确
4. 控制台是否有错误信息

---

## 📝 更新日志

### v1.0.0 (2026-06-12)
- ✅ 初始版本发布
- ✅ 完整的Dashboard功能
- ✅ 设备监控与分析
- ✅ SPC质量控制
- ✅ 不良品分析
- ✅ 一键部署脚本

---

**祝您使用愉快! 🎉**
