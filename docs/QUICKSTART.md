# 快速开始指南

## 📋 前置要求

- Python 3.11+
- MySQL 8.0+
- Redis 7+
- (可选) Docker & Docker Compose

## 🚀 方式一: Docker快速启动(推荐)

### 1. 配置环境变量

```bash
cp deploy/env.example .env
# 编辑 .env 文件,设置数据库密码
```

### 2. 启动服务

```bash
docker-compose up -d
```

### 3. 访问应用

浏览器打开: http://localhost

## 💻 方式二: 本地开发环境

### 1. 安装依赖

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

pip install -r requirements/development.txt
```

### 2. 配置数据库

在MySQL中创建数据库:

```sql
CREATE DATABASE mes_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

修改 `backend/mes_platform/settings/development.py` 中的数据库配置:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'mes_platform',
        'USER': 'root',
        'PASSWORD': 'your-password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 3. 启动Redis

```bash
redis-server
```

### 4. 数据库迁移

```bash
cd backend
python manage.py makemigrations
python manage.py migrate
```

### 5. 创建超级用户

```bash
python manage.py createsuperuser
```

### 6. 启动开发服务器

```bash
python manage.py runserver
```

### 7. 访问应用

浏览器打开: http://localhost:8000

## 🎯 核心功能演示

### 1. 生成模拟数据

访问 API 生成测试数据:

```bash
curl -X POST http://localhost:8000/api/v1/simulation/start/ \
  -H "Content-Type: application/json" \
  -d '{"duration_minutes": 10, "interval_seconds": 5}'
```

### 2. 查看Dashboard

访问: http://localhost:8000/

### 3. 设备监控

访问: http://localhost:8000/devices/

### 4. SPC分析

访问: http://localhost:8000/quality/spc/

### 5. 实时监控

访问: http://localhost:8000/realtime/

## 📊 API接口测试

### 获取设备列表

```bash
curl http://localhost:8000/api/v1/devices/
```

### 获取生产统计

```bash
curl http://localhost:8000/api/v1/production/records/statistics/
```

### 获取SPC分析

```bash
curl "http://localhost:8000/api/v1/quality/spc/cpk/?parameter=voltage&days=30"
```

## 🔧 常见问题

### 1. 数据库连接失败

确保MySQL服务已启动,并且数据库配置正确。

### 2. Redis连接失败

确保Redis服务已启动:

```bash
redis-cli ping  # 应返回 PONG
```

### 3. 静态文件404

运行:

```bash
python manage.py collectstatic
```

### 4. WebSocket连接失败

确保Daphne或Channels已正确配置。

## 📝 下一步

1. **完善前端页面**: 实现各模块的JavaScript逻辑
2. **配置Celery**: 设置异步任务处理
3. **添加认证**: 集成JWT或Session认证
4. **性能优化**: 添加缓存、优化查询
5. **部署生产**: 配置Nginx、HTTPS、域名

## 🛠️ 开发工具

### Make命令(如果使用Make)

```bash
make help       # 查看所有命令
make install    # 安装依赖
make run        # 启动服务器
make migrate    # 数据库迁移
make test       # 运行测试
```

### Django管理命令

```bash
python manage.py shell          # Django Shell
python manage.py dbshell        # 数据库Shell
python manage.py showmigrations # 显示迁移状态
```

## 📚 学习资源

- [Django官方文档](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Django Channels](https://channels.readthedocs.io/)
- [ECharts官方文档](https://echarts.apache.org/)

## 🤝 需要帮助?

- 查看 README.md 了解项目架构
- 查看 docs/architecture.md 了解设计细节
- 提交Issue或联系开发团队

---

**祝使用愉快!** 🎉
