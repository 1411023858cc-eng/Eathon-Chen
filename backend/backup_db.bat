@echo off
REM ========================================
REM MES平台 - 数据库备份脚本
REM 用法: backup_db.bat
REM ========================================

echo ========================================
echo MES平台数据库备份工具
echo ========================================
echo.

REM 配置数据库连接信息
set DB_HOST=localhost
set DB_PORT=3306
set DB_USER=root
set DB_PASSWORD=123456
set DB_NAME=mes_platform

REM 生成备份文件名(包含日期时间)
for /f "tokens=1-4 delims=/-:. " %%a in ("%date%_%time%") do (
    set BACKUP_FILE=backup_%%a%%b%%c_%%d%%e%%f.sql
)

echo 正在备份数据库 %DB_NAME% ...
echo 备份文件: %BACKUP_FILE%
echo.

REM 执行备份
mysqldump -h %DB_HOST% -P %DB_PORT% -u %DB_USER% -p%DB_PASSWORD% %DB_NAME% > "%BACKUP_FILE%"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ 数据库备份成功!
    echo 备份文件位置: %CD%\%BACKUP_FILE%
) else (
    echo.
    echo ❌ 数据库备份失败!
    echo 请检查MySQL是否正常运行,以及数据库连接信息是否正确
)

echo.
pause
