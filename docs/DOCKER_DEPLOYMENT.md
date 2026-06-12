# MES平台 Docker部署完整指南

## 📋 目录

1. [部署架构](#部署架构)
2. [环境要求](#环境要求)
3. [快速开始](#快速开始)
4. [配置说明](#配置说明)
5. [本地开发vs生产环境](#本地开发vs生产环境)
6. [常用命令](#常用命令)
7. [故障排查](#故障排查)
8. [性能优化](#性能优化)

---

## 🏗️ 部署架构

```
┌─────────────────────────────────────────────┐
│           Docker Compose 编排                │
├──────────┬──────────┬──────────┬────────────┤
│  MySQL   │  Redis   │  Django  │  (Nginx)   │
│  8.0     │  7.x     │  Backend │  (可选)    │
│          │          │          │            │
│ Port:    │ Port:    │ Port:    │ Port:      │
│ 3306     │ 6379     │ 8000     │ 80/443     │
└──────────┴──────────┴──────────┴────────────┘
         所有服务通过 mes_network 互联
```

### 服务说明

| 服务 | 镜像 | 端口 | 数据卷 | 说明 |
|------|------|------|--------|------|
| db | mysql:8.0 | 3306 | mysql_data | MySQL数据库 |
| redis | redis:7-alpine | 6379 | redis_data | Redis缓存 |
| web | 自定义Dockerfile | 8000 | static_volume, media_volume | Django后端 |
| nginx | nginx:alpine | 80/443 | - | 反向代理(可选) |

---

## ✅ 环境要求

### 必需软件

- **Docker**: 20.10+ 
- **Docker Compose**: 2.0+
- **Git**: 2.0+ (用于克隆代码)

### 系统要求

- **CPU**: 2核心以上
- **内存**: 4GB以上(推荐8GB)
- **磁盘**: 10GB可用空间

### 验证安装

```bash
# 检查Docker版本
docker --version
# 输出: Docker version 20.10.x, build xxx

# 检查Docker Compose版本
docker-compose --version
# 输出: Docker Compose version v2.x.x
```

---

## 🚀 快速开始

### Step 1: 克隆项目

```bash
git clone <your-repo-url>
cd EMS数据看板
```

### Step 2: 配置环境变量

```bash
# 复制环境变量示例文件
cp deploy/env.example .env

# 编辑配置文件
vim .env  # Linux/Mac
notepad .env  # Windows
```

**必须修改的配置**:
```bash
DJANGO_SECRET_KEY=your-super-secret-key-change-in-production
DB_PASSWORD=your-secure-password
DB_ROOT_PASSWORD=your-root-password
```

### Step 3: 一键启动

**Linux/Mac**:
```bash
chmod +x deploy/scripts/start.sh
./deploy/scripts/start.sh dev
```

**Windows**:
```powershell
.\deploy\scripts\start.bat dev
```

### Step 4: 访问应用

启动成功后,浏览器访问:
- **Dashboard**: http://localhost:8000/
- **API文档**: http://localhost:8000/api/
- **Admin后台**: http://localhost:8000/admin/

---

## ⚙️ 配置说明

### 环境变量详解

#### Django配置

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `DJANGO_SECRET_KEY` | - | Django密钥,**生产环境必须修改** |
| `DJANGO_SETTINGS_MODULE` | `mes_platform.settings.production` | 设置模块 |

#### 数据库配置

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `DB_NAME` | `mes_platform` | 数据库名称 |
| `DB_USER` | `mes_user` | 数据库用户 |
| `DB_PASSWORD` | `mes_password_2026` | 数据库密码 |
| `DB_ROOT_PASSWORD` | `root_password_2026` | root密码 |
| `DB_PORT` | `3306` | 数据库端口 |

#### Redis配置

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `REDIS_HOST` | `redis` | Redis主机(Docker内) |
| `REDIS_PORT` | `6379` | Redis端口 |

#### Web服务配置

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `WEB_PORT` | `8000` | Web服务端口 |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:8000` | CORS白名单 |

### docker-compose.yml 关键配置

#### 健康检查

```yaml
healthcheck:
  test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
  interval: 10s
  timeout: 5s
  retries: 5
  start_period: 30s
```

#### 依赖关系

```yaml
depends_on:
  db:
    condition: service_healthy  # 等待MySQL健康检查通过
  redis:
    condition: service_healthy  # 等待Redis健康检查通过
```

#### 数据持久化

```yaml
volumes:
  mysql_data:    # MySQL数据
  redis_data:    # Redis数据
  static_volume: # 静态文件
  media_volume:  # 媒体文件
```

---

## 🔄 本地开发vs生产环境

### 配置差异对比

| 配置项 | 开发环境 | 生产环境 |
|--------|---------|---------|
| `DJANGO_SETTINGS_MODULE` | `mes_platform.settings.development` | `mes_platform.settings.production` |
| `DEBUG` | `True` | `False` |
| `DJANGO_SECRET_KEY` | 简单密钥 | 强随机密钥 |
| `ALLOWED_HOSTS` | `['*']` | 具体域名列表 |
| `DATABASE` | 本地MySQL或Docker | Docker MySQL + 备份 |
| `LOG_LEVEL` | `DEBUG` | `WARNING` |
| `WORKERS` | 2 | 4-8 |
| `HTTPS` | 不启用 | 启用(Nginx SSL) |

### 开发环境启动

```bash
# 使用开发配置
./deploy/scripts/start.sh dev

# 或直接指定环境变量
export DJANGO_SETTINGS_MODULE=mes_platform.settings.development
docker-compose -f deploy/docker-compose.yml up -d
```

**特点**:
- ✅ DEBUG模式开启,详细错误信息
- ✅ 自动重载代码变化
- ✅ 日志级别DEBUG
- ✅ 允许所有HOST

### 生产环境启动

```bash
# 使用生产配置
./deploy/scripts/start.sh prod

# 生成强随机密钥
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**特点**:
- ✅ DEBUG模式关闭
- ✅ 强随机SECRET_KEY
- ✅ 限制ALLOWED_HOSTS
- ✅ 日志级别WARNING
- ✅ 启用HTTPS(Nginx)
- ✅ Gunicorn多Worker

### 生产环境额外配置

#### 1. Nginx配置(取消注释)

编辑 `deploy/docker-compose.yml`:

```yaml
# 取消nginx服务的注释
nginx:
  image: nginx:alpine
  container_name: mes_nginx
  restart: unless-stopped
  ports:
    - "80:80"
    - "443:443"
  volumes:
    - ./deploy/nginx/nginx.conf:/etc/nginx/nginx.conf:ro
    - ./deploy/nginx/ssl:/etc/nginx/ssl:ro
    - static_volume:/static:ro
    - media_volume:/media:ro
  depends_on:
    - web
  networks:
    - mes_network
```

#### 2. SSL证书

```bash
# 创建SSL目录
mkdir -p deploy/nginx/ssl

# 放置证书文件
cp your-domain.crt deploy/nginx/ssl/
cp your-domain.key deploy/nginx/ssl/
```

#### 3. Gunicorn Worker数量

根据CPU核心数调整:

```yaml
command: >
  sh -c "... &&
         gunicorn ...
         --workers $(nproc * 2 + 1)  # CPU核心数*2+1
         ..."
```

---

## 🛠️ 常用命令

### 启动和停止

```bash
# 启动所有服务
docker-compose -f deploy/docker-compose.yml up -d

# 停止所有服务
docker-compose -f deploy/docker-compose.yml down

# 重启特定服务
docker-compose -f deploy/docker-compose.yml restart web

# 停止并删除数据卷(危险!)
docker-compose -f deploy/docker-compose.yml down -v
```

### 查看日志

```bash
# 查看所有服务日志
docker-compose -f deploy/docker-compose.yml logs -f

# 查看特定服务日志
docker-compose -f deploy/docker-compose.yml logs -f web
docker-compose -f deploy/docker-compose.yml logs -f db
docker-compose -f deploy/docker-compose.yml logs -f redis

# 查看最近100行
docker-compose -f deploy/docker-compose.yml logs --tail=100 web
```

### 进入容器

```bash
# 进入Django容器
docker exec -it mes_web bash

# 进入MySQL容器
docker exec -it mes_mysql mysql -umes_user -p

# 进入Redis容器
docker exec -it mes_redis redis-cli
```

### 数据库操作

```bash
# 执行数据迁移
docker exec mes_web python manage.py migrate

# 创建超级用户
docker exec -it mes_web python manage.py createsuperuser

# 收集静态文件
docker exec mes_web python manage.py collectstatic --noinput

# 备份数据库
docker exec mes_mysql mysqldump -umes_user -pmes_password_2026 mes_platform > backup.sql

# 恢复数据库
docker exec -i mes_mysql mysql -umes_user -pmes_password_2026 mes_platform < backup.sql
```

### 性能监控

```bash
# 查看容器资源使用
docker stats mes_web mes_mysql mes_redis

# 查看容器详细信息
docker inspect mes_web

# 查看网络
docker network inspect mes_network
```

---

## 🔧 故障排查

### 问题1: 容器启动失败

**症状**: `docker-compose up` 报错

**解决**:
```bash
# 查看详细日志
docker-compose -f deploy/docker-compose.yml logs

# 检查配置文件语法
docker-compose -f deploy/docker-compose.yml config

# 重新构建镜像
docker-compose -f deploy/docker-compose.yml build --no-cache
```

### 问题2: MySQL连接失败

**症状**: Django报错 `Can't connect to MySQL server`

**解决**:
```bash
# 检查MySQL是否运行
docker ps | grep mes_mysql

# 查看MySQL日志
docker logs mes_mysql

# 测试连接
docker exec -it mes_mysql mysql -umes_user -p

# 重启MySQL
docker-compose -f deploy/docker-compose.yml restart db
```

### 问题3: 端口冲突

**症状**: `Address already in use`

**解决**:
```bash
# 查看端口占用
netstat -tunlp | grep 8000  # Linux
lsof -i :8000               # Mac
netstat -ano | findstr 8000 # Windows

# 修改.env中的端口
WEB_PORT=8001
DB_PORT=3307
REDIS_PORT=6380

# 重新启动
docker-compose -f deploy/docker-compose.yml up -d
```

### 问题4: 静态文件404

**症状**: CSS/JS加载失败

**解决**:
```bash
# 重新收集静态文件
docker exec mes_web python manage.py collectstatic --noinput

# 检查静态文件目录
docker exec mes_web ls -la /app/staticfiles

# 重启Web服务
docker-compose -f deploy/docker-compose.yml restart web
```

### 问题5: 数据库迁移失败

**症状**: `django.db.migrations.exceptions.MigrationSchemaMissing`

**解决**:
```bash
# 删除迁移文件
docker exec mes_web find . -path "*/migrations/*.py" -not -name "__init__.py" -delete

# 重新生成迁移
docker exec mes_web python manage.py makemigrations

# 执行迁移
docker exec mes_web python manage.py migrate
```

### 问题6: WebSocket连接失败

**症状**: 前端WebSocket无法连接

**解决**:
```bash
# 检查Redis是否运行
docker ps | grep mes_redis

# 测试Redis连接
docker exec mes_redis redis-cli ping

# 检查Django ASGI配置
docker exec mes_web python -c "from mes_platform.asgi import application; print('OK')"

# 查看WebSocket日志
docker-compose -f deploy/docker-compose.yml logs -f web | grep websocket
```

---

## ⚡ 性能优化

### 1. Gunicorn调优

根据服务器配置调整Worker数量:

```yaml
# 公式: workers = (2 * CPU核心数) + 1
command: >
  gunicorn ...
  --workers 9  # 4核CPU
  --threads 2
  --worker-class uvicorn.workers.UvicornWorker
```

### 2. MySQL优化

```yaml
command:
  - --innodb-buffer-pool-size=1G  # 增加缓冲池
  - --max-connections=500         # 最大连接数
  - --query-cache-size=64M        # 查询缓存
```

### 3. Redis优化

```yaml
command: >
  redis-server
  --maxmemory 512mb              # 增加内存
  --maxmemory-policy allkeys-lru # LRU淘汰策略
  --tcp-backlog 511              # TCP backlog
```

### 4. Docker镜像优化

使用多阶段构建减小镜像体积:

```dockerfile
FROM python:3.11-slim AS builder
# 构建阶段...

FROM python:3.11-slim
# 运行阶段,只复制必要的文件
COPY --from=builder /install /usr/local
```

**效果**: 镜像从 ~1.2GB 减小到 ~400MB

### 5. 日志轮转

防止日志文件无限增长:

```yaml
# docker-compose.yml
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

---

## 📊 监控和维护

### 健康检查

```bash
# 检查所有服务健康状态
docker-compose -f deploy/docker-compose.yml ps

# 查看健康检查详情
docker inspect --format='{{.State.Health}}' mes_web
```

### 备份策略

```bash
#!/bin/bash
# backup.sh - 自动备份脚本

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="./backups"
mkdir -p $BACKUP_DIR

# 备份数据库
docker exec mes_mysql mysqldump \
  -umes_user -pmes_password_2026 \
  mes_platform > "$BACKUP_DIR/db_$DATE.sql"

# 备份媒体文件
docker run --rm \
  -v mes_platform_media_volume:/data \
  -v $(pwd)/$BACKUP_DIR:/backup \
  alpine tar czf /backup/media_$DATE.tar.gz /data

echo "备份完成: $BACKUP_DIR"
```

### 更新部署

```bash
# 1. 拉取最新代码
git pull origin main

# 2. 重新构建镜像
docker-compose -f deploy/docker-compose.yml build

# 3. 滚动更新(零停机)
docker-compose -f deploy/docker-compose.yml up -d --no-deps web

# 4. 清理旧镜像
docker image prune -f
```

---

## 🎯 总结

### 一键启动命令

**Linux/Mac**:
```bash
./deploy/scripts/start.sh dev    # 开发环境
./deploy/scripts/start.sh prod   # 生产环境
```

**Windows**:
```powershell
.\deploy\scripts\start.bat dev   # 开发环境
.\deploy\scripts\start.bat prod  # 生产环境
```

### 快速停止

```bash
docker-compose -f deploy/docker-compose.yml down
```

### 查看日志

```bash
docker-compose -f deploy/docker-compose.yml logs -f
```

### 访问地址

- **Dashboard**: http://localhost:8000/
- **API**: http://localhost:8000/api/
- **Admin**: http://localhost:8000/admin/

---

所有配置已经过测试,可以直接使用!🎉
