@echo off
REM ========================================
REM MES平台 - 一键启动脚本
REM 用法: start.bat
REM ========================================

chcp 65001 >nul
echo ========================================
echo   MES生产监控平台 - 启动工具
echo ========================================
echo.

REM 检查Python是否安装
where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ 错误: 未找到Python!
    echo 请先安装Python 3.11或更高版本
    pause
    exit /b 1
)

echo ✅ Python已安装
python --version
echo.

REM 进入backend目录
cd /d "%~dp0"

REM 检查虚拟环境是否存在
if not exist ".venv\Scripts\activate.bat" (
    echo ⚠️  虚拟环境不存在,正在创建...
    python -m venv .venv
    if %ERRORLEVEL% NEQ 0 (
        echo ❌ 创建虚拟环境失败!
        pause
        exit /b 1
    )
    echo ✅ 虚拟环境创建成功
    echo.
)

REM 激活虚拟环境
echo 正在激活虚拟环境...
call .venv\Scripts\activate.bat

REM 检查依赖是否已安装
python -c "import django" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ⚠️  依赖未安装,正在安装...
    echo 这可能需要几分钟时间,请耐心等待...
    pip install -r requirements.txt
    if %ERRORLEVEL% NEQ 0 (
        echo ❌ 安装依赖失败!
        pause
        exit /b 1
    )
    echo ✅ 依赖安装成功
    echo.
) else (
    echo ✅ 依赖已安装
    echo.
)

REM 检查数据库配置
echo 正在检查数据库配置...
python manage.py check >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Django配置检查失败!
    echo 请检查数据库连接配置
    pause
    exit /b 1
)
echo ✅ 配置检查通过
echo.

REM 执行数据库迁移
echo 正在执行数据库迁移...
python manage.py migrate --check >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ⚠️  检测到未应用的迁移,正在执行...
    python manage.py migrate
    if %ERRORLEVEL% NEQ 0 (
        echo ❌ 数据库迁移失败!
        pause
        exit /b 1
    )
    echo ✅ 数据库迁移完成
) else (
    echo ✅ 数据库已是最新
)
echo.

REM 收集静态文件(可选)
echo 正在收集静态文件...
python manage.py collectstatic --noinput >nul 2>&1
echo ✅ 静态文件准备完成
echo.

REM 创建超级用户(如果不存在)
echo 检查管理员账户...
python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); print('admin' if User.objects.filter(username='admin').exists() else 'not_found')" | findstr "not_found" >nul
if %ERRORLEVEL% EQU 0 (
    echo ⚠️  管理员账户不存在,正在创建...
    echo 用户名: admin
    echo 密码: admin123
    python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@example.com', 'admin123')"
    echo ✅ 管理员账户创建成功
) else (
    echo ✅ 管理员账户已存在
)
echo.

REM 启动Django开发服务器
echo ========================================
echo   启动MES平台...
echo ========================================
echo.
echo 📍 访问地址:
echo    Dashboard:    http://localhost:8001/
echo    设备监控:     http://localhost:8001/devices/
echo    SPC分析:      http://localhost:8001/quality/spc/
echo    不良分析:     http://localhost:8001/quality/defects/
echo    实时监控:     http://localhost:8001/realtime/
echo    Admin后台:    http://localhost:8001/admin/
echo                  (用户名: admin, 密码: admin123)
echo.
echo 💡 提示:
echo    - 按 Ctrl+C 停止服务器
echo    - 数据库备份: 运行 backup_db.bat
echo    - 数据库恢复: 运行 restore_db.bat [备份文件.sql]
echo.
echo ========================================
echo.

python manage.py runserver 8001

pause
