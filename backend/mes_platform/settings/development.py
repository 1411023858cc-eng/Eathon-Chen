"""
开发环境配置
"""
from .base import *

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Development logging - more verbose
LOGGING['root']['level'] = 'DEBUG'

# Email backend for development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# 覆盖基础配置中的数据库设置
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'mes_platform',       # 任务6中创建的数据库名
        'USER': 'root',               # 你的MySQL用户名
        'PASSWORD': '123456',   # <--- 任务7：在这里填入你的MySQL密码
        'HOST': '127.0.0.1',          # 如果是本地Docker或本机，通常是这个
        'PORT': '3306',               # MySQL默认端口
        'OPTIONS': {
            'charset': 'utf8mb4',     # 建议加上，防止中文乱码
        },
    }
}