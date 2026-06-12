# MES生产测试数据实时监控与质量分析平台

一个基于Python + Django + MySQL + ECharts的企业级MES(制造执行系统)生产监控平台,提供实时数据采集、SPC质量分析、设备监控和不良分析等功能。

## 🚀 技术栈

### 后端
- **框架**: Django 4.2 + Django REST Framework
- **数据库**: MySQL 8.0
- **缓存/消息队列**: Redis 7
- **WebSocket**: Django Channels
- **数据分析**: NumPy, Pandas, SciPy
- **异步任务**: Celery

### 前端
- **图表库**: ECharts 5.4
- **时间处理**: Moment.js
- **样式**: 原生CSS (BEM规范)

### 部署
- **容器化**: Docker + Docker Compose
- **Web服务器**: Nginx + Gunicorn

## 📁 项目结构

```
mes-monitoring-platform/
├── backend/                    # 后端Django项目
│   ├── mes_platform/          # Django主配置
│   ├── apps/                  # 应用模块
│   │   ├── api_core/         # API核心(分页/权限/限流)
│   │   ├── devices/          # 设备管理
│   │   ├── production_data/  # 生产数据
│   │   ├── quality_analysis/ # 质量分析(SPC/不良)
│   │   ├── realtime_monitor/ # 实时监控(WebSocket)
│   │   ├── data_simulation/  # 数据模拟
│   │   └── etl_processor/    # ETL处理
│   └── requirements/         # Python依赖
├── frontend/                  # 前端资源
│   ├── static/               # 静态文件(CSS/JS)
│   └── templates/            # Django模板
├── deploy/                    # 部署配置
│   ├── docker/               # Docker配置
│   └── scripts/              # 启动脚本
└── docs/                      # 文档
```

## 🎯 核心功能

### 1. Dashboard总览
- 关键生产指标实时展示
- 产量/质量趋势图表
- 设备状态分布
- 最新告警信息

### 2. 设备监控
- 设备列表管理
- 设备状态实时监控
- 设备详情查看
- 状态历史记录

### 3. SPC质量分析
- CPK/PPK过程能力分析
- 控制图(X-bar/R图)
- Western Electric规则检测
- 直方图+正态分布

### 4. 不良分析
- Pareto分析(80/20法则)
- 不良趋势统计
- 不良类型分布
- 根因分析

### 5. 实时监控
- WebSocket实时数据推送
- 实时告警通知
- 数据动态刷新
- 历史数据回放

## 🛠️ 快速开始

### 方式一: Docker部署(推荐)

```bash
# 1. 克隆项目
git clone <repository-url>
cd mes-monitoring-platform

# 2. 配置环境变量
cp deploy/env.example .env
# 编辑.env文件,设置数据库密码等

# 3. 启动服务
docker-compose up -d

# 4. 访问应用
浏览器打开: http://localhost
```

### 方式二: 本地开发

#### 前置要求
- Python 3.11+
- MySQL 8.0+
- Redis 7+

#### 安装步骤

```bash
# 1. 创建虚拟环境
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 2. 安装依赖
pip install -r requirements/development.txt

# 3. 配置数据库
# 创建MySQL数据库 mes_platform
# 修改 backend/mes_platform/settings/development.py 中的数据库配置

# 4. 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 5. 创建超级用户
python manage.py createsuperuser

# 6. 启动开发服务器
python manage.py runserver

# 7. 启动Redis(用于WebSocket和Celery)
redis-server

# 8. 访问应用
浏览器打开: http://localhost:8000
```

## 📊 API文档

### 设备管理
- `GET /api/v1/devices/` - 获取设备列表
- `POST /api/v1/devices/` - 创建设备
- `GET /api/v1/devices/{id}/` - 获取设备详情
- `POST /api/v1/devices/{id}/update_status/` - 更新设备状态
- `GET /api/v1/devices/statistics/` - 获取设备统计

### 生产数据
- `GET /api/v1/production/records/` - 获取测试记录
- `GET /api/v1/production/records/statistics/` - 获取生产统计
- `GET /api/v1/production/records/trend/` - 获取生产趋势

### 质量分析
- `GET /api/v1/quality/spc/cpk/` - 获取SPC分析(CPK/控制图)
- `GET /api/v1/quality/defects/pareto/` - 获取Pareto分析
- `GET /api/v1/quality/defects/trend/` - 获取不良趋势

### WebSocket
- `ws://localhost:8000/ws/realtime/general/` - 实时数据推送
- `ws://localhost:8000/ws/alerts/` - 告警推送

## 🔧 配置说明

### 环境变量

在项目根目录创建 `.env` 文件:

```bash
# Django
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_SETTINGS_MODULE=mes_platform.settings.production

# 数据库
DB_HOST=localhost
DB_PORT=3306
DB_NAME=mes_platform
DB_USER=root
DB_PASSWORD=your-password

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:8000,http://localhost
```

## 📝 开发指南

### 代码规范
- Python: 遵循PEP 8规范
- JavaScript: 使用ES6+语法
- CSS: BEM命名规范
- 提交信息: Conventional Commits

### 运行测试

```bash
cd backend
pytest tests/
```

### 数据库模型

主要数据模型:
- `Device`: 设备信息
- `TestRecord`: 测试记录
- `TestParameter`: 测试参数
- `DefectType`: 不良类型
- `QualityAlert`: 质量告警

## 🚢 部署

### 生产环境部署

```bash
# 1. 构建镜像
docker-compose build

# 2. 启动服务
docker-compose up -d

# 3. 查看日志
docker-compose logs -f web

# 4. 备份数据库
docker exec mes_mysql mysqldump -u root -p mes_platform > backup.sql
```

### 扩展性

- **水平扩展**: 增加Gunicorn workers数量
- **数据库**: 配置读写分离,添加从库
- **缓存**: Redis集群支持
- **WebSocket**: Channels多实例部署

## 🔐 安全性

- JWT Token认证
- API限流保护
- SQL注入防护(Django ORM)
- XSS防护(CSP头)
- HTTPS支持(Nginx配置)

## 📈 性能优化

- 数据库索引优化
- Redis缓存热点数据
- 查询优化(select_related/prefetch_related)
- 前端虚拟滚动
- WebSocket消息压缩

## 🤝 贡献指南

1. Fork项目
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启Pull Request

## 📄 许可证

MIT License

## 👥 联系方式

如有问题或建议,请提交Issue或联系开发团队。

---

**注意**: 此为项目架构骨架,部分功能需要后续完善实现。
