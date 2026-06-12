@echo off
REM ======================================================
REM MES平台 - 一键启动脚本(Windows PowerShell)
REM 用法: .\deploy\scripts\start.bat [dev|prod]
REM ======================================================

setlocal enabledelayedexpansion

echo ========================================
echo   MES平台 Docker 启动脚本
echo ========================================
echo.

REM 项目根目录
set "PROJECT_ROOT=%~dp0..\.."
set "COMPOSE_FILE=%PROJECT_ROOT%\deploy\docker-compose.yml"
set "ENV_FILE=%PROJECT_ROOT%\.env"

REM 检查.env文件
if not exist "%ENV_FILE%" (
    echo [WARN] 未找到 .env 文件,从示例复制...
    copy "%PROJECT_ROOT%\deploy\env.example" "%ENV_FILE%"
    echo [INFO] 已创建 .env 文件,请编辑配置后重新运行
    pause
    exit /b 1
)

REM 检查Docker
where docker >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Docker 未安装
    pause
    exit /b 1
)

where docker-compose >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Docker Compose 未安装
    pause
    exit /b 1
)

echo [OK] Docker 已安装
echo [OK] Docker Compose 已安装
echo.

REM 获取环境参数
set "ENV_MODE=%1"
if "%ENV_MODE%"=="" set "ENV_MODE=dev"

echo ========================================
echo   启动MES平台 (%ENV_MODE%环境)
echo ========================================
echo.

cd /d "%PROJECT_ROOT%"

REM Step 1: 构建镜像
echo [Step 1/4] 构建Docker镜像...
docker-compose -f "%COMPOSE_FILE%" build
if %errorlevel% neq 0 (
    echo [ERROR] 镜像构建失败
    pause
    exit /b 1
)

REM Step 2: 启动服务
echo [Step 2/4] 启动服务容器...
docker-compose -f "%COMPOSE_FILE%" up -d
if %errorlevel% neq 0 (
    echo [ERROR] 服务启动失败
    pause
    exit /b 1
)

REM Step 3: 等待服务就绪
echo [Step 3/4] 等待服务就绪...
timeout /t 10 /nobreak >nul

REM Step 4: 检查服务状态
echo [Step 4/4] 检查服务状态...
docker-compose -f "%COMPOSE_FILE%" ps

echo.
echo ========================================
echo   MES平台启动成功!
echo ========================================
echo.
echo 访问地址:
echo   后端API:   http://localhost:8000/api/
echo   Admin后台: http://localhost:8000/admin/
echo   Dashboard: http://localhost:8000/
echo.
echo 常用命令:
echo   查看日志:   docker-compose -f deploy\docker-compose.yml logs -f
echo   停止服务:   docker-compose -f deploy\docker-compose.yml down
echo   重启服务:   docker-compose -f deploy\docker-compose.yml restart
echo.

REM 询问是否初始化数据库
set /p INIT_DB="是否初始化数据库? (y/n): "
if /i "%INIT_DB%"=="y" (
    call :init_database
)

echo.
echo 所有操作完成!
pause
exit /b 0

:init_database
echo.
echo ========================================
echo   初始化数据库
echo ========================================
echo.

echo 等待MySQL就绪...
for /l %%i in (1,1,30) do (
    docker exec mes_mysql mysqladmin ping -h localhost >nul 2>nul
    if !errorlevel! equ 0 (
        echo MySQL已就绪
        goto :mysql_ready
    )
    echo -n "."
    timeout /t 2 /nobreak >nul
)
echo MySQL启动超时
exit /b 1

:mysql_ready
echo.
echo 执行数据库迁移...
docker exec mes_web python manage.py migrate --noinput

echo.
echo 创建超级用户(如需要)...
docker exec -it mes_web python manage.py createsuperuser

echo.
echo 数据库初始化完成
exit /b 0
