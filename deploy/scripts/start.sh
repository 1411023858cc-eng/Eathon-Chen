#!/bin/bash
# ======================================================
# MES平台 - 一键启动脚本(Linux/Mac)
# 用法: ./deploy/scripts/start.sh [dev|prod]
# ======================================================

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 项目根目录
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
COMPOSE_FILE="${PROJECT_ROOT}/deploy/docker-compose.yml"
ENV_FILE="${PROJECT_ROOT}/.env"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  MES平台 Docker 启动脚本${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 检查.env文件
if [ ! -f "$ENV_FILE" ]; then
    echo -e "${YELLOW}⚠️  未找到 .env 文件,从示例复制...${NC}"
    cp "${PROJECT_ROOT}/deploy/env.example" "$ENV_FILE"
    echo -e "${GREEN}✓ 已创建 .env 文件,请编辑配置后重新运行${NC}"
    exit 1
fi

# 加载环境变量
set -a
source "$ENV_FILE"
set +a

# 检查Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}✗ Docker 未安装${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}✗ Docker Compose 未安装${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Docker 版本: $(docker --version)${NC}"
echo -e "${GREEN}✓ Docker Compose 版本: $(docker-compose --version)${NC}"
echo ""

# 函数: 启动服务
start_services() {
    local env=$1
    
    echo -e "${BLUE}📦 启动MES平台 (${env}环境)...${NC}"
    echo ""
    
    cd "$PROJECT_ROOT"
    
    # 构建镜像
    echo -e "${YELLOW}Step 1/4: 构建Docker镜像...${NC}"
    docker-compose -f "$COMPOSE_FILE" build
    
    # 启动服务
    echo -e "${YELLOW}Step 2/4: 启动服务容器...${NC}"
    docker-compose -f "$COMPOSE_FILE" up -d
    
    # 等待服务就绪
    echo -e "${YELLOW}Step 3/4: 等待服务就绪...${NC}"
    sleep 10
    
    # 检查服务状态
    echo -e "${YELLOW}Step 4/4: 检查服务状态...${NC}"
    docker-compose -f "$COMPOSE_FILE" ps
    
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}  ✓ MES平台启动成功!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo -e "访问地址:"
    echo -e "  ${BLUE}后端API:${NC} http://localhost:${WEB_PORT:-8000}/api/"
    echo -e "  ${BLUE}Admin后台:${NC} http://localhost:${WEB_PORT:-8000}/admin/"
    echo -e "  ${BLUE}Dashboard:${NC} http://localhost:${WEB_PORT:-8000}/"
    echo ""
    echo -e "常用命令:"
    echo -e "  ${YELLOW}查看日志:${NC} docker-compose -f deploy/docker-compose.yml logs -f"
    echo -e "  ${YELLOW}停止服务:${NC} docker-compose -f deploy/docker-compose.yml down"
    echo -e "  ${YELLOW}重启服务:${NC} docker-compose -f deploy/docker-compose.yml restart"
    echo ""
}

# 函数: 初始化数据库
init_database() {
    echo -e "${BLUE}🗄️  初始化数据库...${NC}"
    
    # 等待MySQL就绪
    echo -e "${YELLOW}等待MySQL就绪...${NC}"
    for i in {1..30}; do
        if docker exec mes_mysql mysqladmin ping -h localhost &> /dev/null; then
            echo -e "${GREEN}✓ MySQL已就绪${NC}"
            break
        fi
        echo -n "."
        sleep 2
    done
    echo ""
    
    # 执行数据迁移
    echo -e "${YELLOW}执行数据库迁移...${NC}"
    docker exec mes_web python manage.py migrate --noinput
    
    # 创建超级用户(如果不存在)
    echo -e "${YELLOW}创建超级用户(如需要)...${NC}"
    docker exec -it mes_web python manage.py createsuperuser || true
    
    echo -e "${GREEN}✓ 数据库初始化完成${NC}"
    echo ""
}

# 主流程
case "${1:-dev}" in
    dev)
        echo -e "${BLUE}🔧 开发环境模式${NC}"
        export DJANGO_SETTINGS_MODULE=mes_platform.settings.development
        start_services "dev"
        ;;
    prod)
        echo -e "${BLUE}🚀 生产环境模式${NC}"
        export DJANGO_SETTINGS_MODULE=mes_platform.settings.production
        start_services "prod"
        ;;
    init)
        echo -e "${BLUE}🔧 仅初始化数据库${NC}"
        init_database
        exit 0
        ;;
    *)
        echo -e "${RED}用法: $0 [dev|prod|init]${NC}"
        exit 1
        ;;
esac

# 询问是否初始化数据库
read -p "是否初始化数据库? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    init_database
fi

echo -e "${GREEN}🎉 所有操作完成!${NC}"
