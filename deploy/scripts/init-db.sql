-- ======================================================
-- MES平台 - 数据库初始化脚本
-- 在MySQL容器首次启动时自动执行
-- ======================================================

-- 创建数据库(如果不存在)
CREATE DATABASE IF NOT EXISTS mes_platform 
    CHARACTER SET utf8mb4 
    COLLATE utf8mb4_unicode_ci;

-- 创建用户并授权
CREATE USER IF NOT EXISTS 'mes_user'@'%' IDENTIFIED BY 'mes_password_2026';
GRANT ALL PRIVILEGES ON mes_platform.* TO 'mes_user'@'%';
FLUSH PRIVILEGES;

-- 设置时区
SET GLOBAL time_zone = '+8:00';
