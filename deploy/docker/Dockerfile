# ======================================================
# MES平台 - Django后端 Dockerfile
# 多阶段构建优化镜像大小
# ======================================================

# ---------- 阶段1: 构建依赖 ----------
FROM python:3.11-slim AS builder

WORKDIR /app

# 安装构建依赖
RUN apt-get update && apt-get install -y \
    gcc \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# 复制并安装Python依赖
COPY backend/requirements/production.txt /app/requirements.txt
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---------- 阶段2: 运行环境 ----------
FROM python:3.11-slim

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    DJANGO_SETTINGS_MODULE=mes_platform.settings.production

# 安装运行时依赖
RUN apt-get update && apt-get install -y \
    default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*

# 从builder阶段复制已安装的包
COPY --from=builder /install /usr/local

# 设置工作目录
WORKDIR /app

# 复制项目文件
COPY backend/ /app/

# 创建必要目录
RUN mkdir -p /app/logs \
    && mkdir -p /app/staticfiles \
    && mkdir -p /app/media

# 收集静态文件(可选,在docker-compose中执行)
# RUN python manage.py collectstatic --noinput || true

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/realtime/data?limit=1')" || exit 1

# 启动命令(默认使用gunicorn)
CMD ["gunicorn", "mes_platform.asgi:application", \
     "-k", "uvicorn.workers.UvicornWorker", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "4", \
     "--threads", "2", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
