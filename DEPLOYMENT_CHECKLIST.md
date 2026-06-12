# MES平台 - 迁移到其他电脑清单

## ✅ 需要复制的文件/文件夹

### 必须复制:
```
EMS数据看板/
├── backend/
│   ├── mes_platform/          # Django配置(必需)
│   ├── apps/                  # 所有应用模块(必需)
│   ├── frontend/              # 前端模板和静态文件(必需)
│   ├── manage.py              # Django管理命令(必需)
│   ├── requirements.txt       # Python依赖列表(必需)
│   ├── start.bat              # 一键启动脚本(必需)
│   ├── backup_db.bat          # 数据库备份脚本(推荐)
│   ├── restore_db.bat         # 数据库恢复脚本(推荐)
│   └── generate_test_data.py  # 测试数据生成脚本(可选)
├── docs/                      # 文档(可选)
├── README_DEPLOY.md           # 部署指南(必需)
└── DEPLOYMENT_CHECKLIST.md    # 本文件(可选)
```

### 不需要复制:
```
backend/.venv/                 # 虚拟环境(会自动重建)
backend/__pycache__/           # Python缓存(会自动生成)
backend/**/*.pyc               # 编译文件(会自动生成)
backend/logs/*.log             # 日志文件(可选,建议不复制)
backend/db.sqlite3             # SQLite数据库(如果使用MySQL则没有)
*.sql                          # 数据库备份文件(太大,单独传输)
```

---

## 📋 迁移步骤

### 在源电脑上:

1. **备份数据库**(重要!)
   ```bash
   cd backend
   backup_db.bat
   ```
   会生成类似 `backup_20260612_140000.sql` 的文件

2. **清理不必要的文件**
   - 删除 `.venv` 文件夹(减小体积)
   - 删除 `__pycache__` 文件夹
   - 删除 `.pyc` 文件

3. **压缩项目文件夹**
   - 右键点击 `EMS数据看板` 文件夹
   - 选择"发送到" → "压缩(zipped)文件夹"
   - 或使用7-Zip/WinRAR压缩

4. **传输到目标电脑**
   - U盘拷贝
   - 网络共享
   - 云存储(百度网盘、OneDrive等)
   - Git仓库(如果使用了版本控制)

---

### 在目标电脑上:

1. **安装前置软件**
   
   a. **Python 3.11+**
   - 下载: https://www.python.org/downloads/
   - 安装时勾选"Add Python to PATH"
   - 验证: `python --version`

   b. **MySQL 8.0+**
   - 下载: https://dev.mysql.com/downloads/mysql/
   - 或使用XAMPP/WAMP
   - 记住root密码

2. **解压项目文件**
   - 解压到任意位置,如 `D:\Projects\EMS数据看板`

3. **创建数据库**
   ```bash
   mysql -u root -p
   CREATE DATABASE mes_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   exit;
   ```

4. **恢复数据库**(如果有备份)
   ```bash
   cd backend
   restore_db.bat backup_20260612_140000.sql
   ```

5. **修改数据库配置**(如果需要)
   - 打开 `backend/mes_platform/settings/development.py`
   - 修改DATABASES中的用户名和密码

6. **启动项目**
   ```bash
   cd backend
   start.bat
   ```

7. **访问系统**
   - 浏览器打开: http://localhost:8001/
   - 管理员账户: admin / admin123

---

## 🔍 验证清单

迁移完成后,请检查:

- [ ] Python版本 >= 3.11
- [ ] MySQL服务正在运行
- [ ] 数据库 `mes_platform` 已创建
- [ ] 数据库表已创建(运行start.bat会自动迁移)
- [ ] 能访问 http://localhost:8001/
- [ ] Dashboard页面显示图表数据
- [ ] 能登录Admin后台
- [ ] 设备监控页面正常
- [ ] SPC分析页面正常
- [ ] 不良分析页面正常

---

## 💡 优化建议

### 减小传输体积

1. **删除虚拟环境**:
   ```bash
   rmdir /s /q backend\.venv
   ```
   可节省约200-500MB

2. **删除Python缓存**:
   ```bash
   del /s /q backend\__pycache__
   del /s /q backend\*.pyc
   ```

3. **使用Git**(推荐):
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   ```
   然后推送到GitHub/Gitee,在其他电脑clone即可

### 加快首次启动

在目标电脑上,可以预先安装常用依赖:
```bash
pip install Django==4.2.7 djangorestframework==3.14.0 channels==4.0.0
```

---

## ⚠️ 注意事项

1. **路径不要包含中文或空格**
   - ❌ 错误: `C:\用户\我的项目\EMS 数据看板`
   - ✅ 正确: `D:\Projects\EMS_Platform`

2. **确保端口未被占用**
   - 默认使用8001端口
   - 如被占用,修改 `start.bat` 中的端口号

3. **防火墙设置**
   - 如需局域网访问,需在防火墙中允许8001端口

4. **数据库字符集**
   - 确保使用 `utf8mb4` 字符集
   - 避免中文乱码

5. **Python环境变量**
   - 确保Python已添加到系统PATH
   - 重启命令行后生效

---

## 🆘 遇到问题?

### 常见错误及解决:

**错误1**: "python不是内部或外部命令"
- 解决: 重新安装Python,勾选"Add to PATH"

**错误2**: "Can't connect to MySQL server"
- 解决: 检查MySQL服务是否启动

**错误3**: "ModuleNotFoundError: No module named 'django'"
- 解决: 运行 `pip install -r requirements.txt`

**错误4**: "Permission denied"
- 解决: 以管理员身份运行命令行

**错误5**: 页面空白或404
- 解决: 检查Django服务器是否正常启动,查看控制台错误信息

---

## 📞 获取帮助

如果以上方法都无法解决问题:

1. 查看控制台错误信息
2. 检查 `backend/logs/mes_platform.log` 日志文件
3. 确认所有前置条件都满足
4. 尝试重新执行 `start.bat`

---

**迁移完成!祝使用愉快! 🎉**
