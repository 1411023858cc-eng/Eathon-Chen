@echo off
REM ========================================
REM MES平台 - 数据库恢复脚本
REM 用法: restore_db.bat [备份文件.sql]
REM ========================================

echo ========================================
echo MES平台数据库恢复工具
echo ========================================
echo.

REM 配置数据库连接信息
set DB_HOST=localhost
set DB_PORT=3306
set DB_USER=root
set DB_PASSWORD=123456
set DB_NAME=mes_platform

REM 检查是否提供了备份文件
if "%1"=="" (
    echo ❌ 请指定备份文件!
    echo 用法: restore_db.bat backup_20260612_140000.sql
    echo.
    pause
    exit /b 1
)

set BACKUP_FILE=%1

if not exist "%BACKUP_FILE%" (
    echo ❌ 备份文件不存在: %BACKUP_FILE%
    echo.
    pause
    exit /b 1
)

echo 警告: 此操作将覆盖当前数据库中的所有数据!
echo 备份文件: %BACKUP_FILE%
echo.
set /p CONFIRM="确定要继续吗? (y/n): "

if /i not "%CONFIRM%"=="y" (
    echo 已取消操作
    pause
    exit /b 0
)

echo.
echo 正在恢复数据库 %DB_NAME% ...

REM 执行恢复
mysql -h %DB_HOST% -P %DB_PORT% -u %DB_USER% -p%DB_PASSWORD% %DB_NAME% < "%BACKUP_FILE%"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ 数据库恢复成功!
) else (
    echo.
    echo ❌ 数据库恢复失败!
    echo 请检查MySQL是否正常运行,以及数据库连接信息是否正确
)

echo.
pause
