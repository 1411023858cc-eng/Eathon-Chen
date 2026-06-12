.PHONY: help install run migrate test docker-build docker-up docker-down clean

help: ## 显示帮助信息
	@echo "可用命令:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## 安装依赖
	cd backend && pip install -r requirements/development.txt

run: ## 启动开发服务器
	cd backend && python manage.py runserver

migrate: ## 执行数据库迁移
	cd backend && python manage.py makemigrations
	cd backend && python manage.py migrate

test: ## 运行测试
	cd backend && pytest tests/

superuser: ## 创建超级用户
	cd backend && python manage.py createsuperuser

docker-build: ## 构建Docker镜像
	docker-compose build

docker-up: ## 启动Docker服务
	docker-compose up -d

docker-down: ## 停止Docker服务
	docker-compose down

docker-logs: ## 查看Docker日志
	docker-compose logs -f

clean: ## 清理Python缓存
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
