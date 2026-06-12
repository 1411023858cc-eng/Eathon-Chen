# MES平台 - 项目打包清单

## ✅ 已完成的准备工作

### 1. 依赖导出
- [x] requirements.txt - Python依赖列表(已生成)

### 2. 启动脚本
- [x] start.bat - 一键启动脚本(智能检测、自动安装)
- [x] backup_db.bat - 数据库备份脚本
- [x] restore_db.bat - 数据库恢复脚本

### 3. 文档
- [x] README_DEPLOY.md - 完整部署指南
- [x] DEPLOYMENT_CHECKLIST.md - 迁移检查清单
- [x] QUICK_START.txt - 快速参考卡片
- [x] PROJECT_PACKAGE.md - 本文件

### 4. 配置文件
- [x] .gitignore - Git忽略文件配置

---

## 📦 打包步骤

### 方法1: 使用压缩软件(推荐)

1. **清理不必要的文件**:
   ```bash
   # 在backend目录下执行
   rmdir /s /q .venv
   del /s /q __pycache__
   del /s /q *.pyc
   ```

2. **压缩整个项目**:
   - 右键点击 `EMS数据看板` 文件夹
   - 选择"发送到" → "压缩(zipped)文件夹"
   - 或使用7-Zip/WinRAR创建压缩包

3. **传输到目标电脑**:
   - U盘拷贝
   - 网络共享
   - 云存储

### 方法2: 使用Git(推荐用于团队协作)

1. **初始化Git仓库**:
   ```bash
   cd e:\EMS数据看板
   git init
   git add .
   git commit -m "Initial commit - MES Platform v1.0"
   ```

2. **推送到远程仓库**:
   ```bash
   # GitHub
   git remote add origin https://github.com/yourusername/mes-platform.git
   git push -u origin main
   
   # 或 Gitee(国内更快)
   git remote add origin https://gitee.com/yourusername/mes-platform.git
   git push -u origin master
   ```

3. **在其他电脑克隆**:
   ```bash
   git clone https://github.com/yourusername/mes-platform.git
   cd mes-platform/backend
   start.bat
   ```

---

## 📋 需要复制的文件清单

### ✅ 必须包含:

```
EMS数据看板/
├── backend/
│   ├── mes_platform/              # Django核心配置
│   │   ├── settings/
│   │   │   ├── base.py
│   │   │   ├── development.py
│   │   │   └── production.py
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   ├── apps/                      # 所有应用模块
│   │   ├── api_core/
│   │   ├── devices/
│   │   ├── production_data/
│   │   ├── quality_analysis/
│   │   ├── realtime_monitor/
│   │   ├── data_simulation/
│   │   └── etl_processor/
│   ├── frontend/                  # 前端文件
│   │   ├── templates/
│   │   └── static/
│   ├── manage.py                  # Django管理命令
│   ├── requirements.txt           # Python依赖
│   ├── start.bat                  # 启动脚本
│   ├── backup_db.bat              # 备份脚本
│   ├── restore_db.bat             # 恢复脚本
│   └── generate_test_data.py      # 测试数据生成
├── docs/                          # 文档(可选)
├── .gitignore                     # Git配置
├── README_DEPLOY.md               # 部署指南
├── DEPLOYMENT_CHECKLIST.md        # 迁移清单
├── QUICK_START.txt                # 快速参考
└── PROJECT_PACKAGE.md             # 本文件
```

### ❌ 不需要包含:

```
backend/.venv/                     # 虚拟环境(会自动重建,约200-500MB)
backend/__pycache__/               # Python缓存
backend/**/*.pyc                   # 编译文件
backend/logs/*.log                 # 日志文件(可选)
*.sql                              # 数据库备份(太大,单独传输)
node_modules/                      # Node依赖(本项目没有)
```

---

## 🎯 在目标电脑上运行

### 前置条件检查清单:

- [ ] Python 3.11+ 已安装
- [ ] MySQL 8.0+ 已安装并运行
- [ ] 已创建数据库 `mes_platform`
- [ ] 知道MySQL的root密码

### 运行步骤:

1. **解压项目**到任意位置(路径不要有中文或空格)

2. **配置数据库**(如果需要):
   - 编辑 `backend/mes_platform/settings/development.py`
   - 修改DATABASES中的用户名和密码

3. **双击运行**:
   ```
   backend/start.bat
   ```

4. **等待自动完成**:
   - 创建虚拟环境
   - 安装依赖
   - 数据库迁移
   - 创建管理员账户

5. **访问系统**:
   - 浏览器打开: http://localhost:8001/
   - 用户名: admin
   - 密码: admin123

---

## 💡 优化建议

### 减小压缩包体积

1. **删除虚拟环境**: 节省200-500MB
2. **删除Python缓存**: 节省10-50MB
3. **使用7-Zip压缩**: 比ZIP压缩率高30%

### 加快首次启动

如果目标电脑网络较慢,可以:
1. 先在源电脑导出所有依赖包:
   ```bash
   pip download -r requirements.txt -d packages/
   ```
2. 将`packages/`文件夹一起打包
3. 在目标电脑离线安装:
   ```bash
   pip install --no-index --find-links=packages/ -r requirements.txt
   ```

### 使用Docker(高级)

如果目标电脑支持Docker:
1. 使用已有的 `deploy/docker-compose.yml`
2. 一键启动所有服务(DB + Redis + Web)
3. 无需手动安装MySQL和Python

---

## 🔍 验证清单

迁移完成后,请逐项检查:

- [ ] Python版本 >= 3.11 (`python --version`)
- [ ] MySQL服务正在运行
- [ ] 能访问 http://localhost:8001/
- [ ] Dashboard显示图表数据
- [ ] 能登录Admin后台 (admin/admin123)
- [ ] 设备监控页面正常
- [ ] SPC分析页面正常
- [ ] 不良分析页面正常
- [ ] API接口正常 (http://localhost:8001/api/realtime/data?limit=1)

---

## ⚠️ 常见问题

### Q1: 压缩包太大怎么办?
A: 删除`.venv`文件夹后再压缩,可减小200-500MB

### Q2: 目标电脑没有网络怎么办?
A: 先在源电脑下载所有依赖包,一起打包传输

### Q3: 数据库怎么迁移?
A: 使用`backup_db.bat`备份,在目标电脑用`restore_db.bat`恢复

### Q4: 端口被占用怎么办?
A: 修改`start.bat`最后一行的端口号,如改为8080

### Q5: 能否同时运行多个实例?
A: 可以,使用不同端口即可(8001, 8002, 8003...)

---

## 📞 技术支持

如遇到问题:
1. 查看控制台错误信息
2. 检查 `backend/logs/mes_platform.log`
3. 参考 `README_DEPLOY.md` 常见问题章节
4. 确认所有前置条件都满足

---

## 🎉 打包完成!

现在您可以:
1. 将整个 `EMS数据看板` 文件夹压缩
2. 传输到目标电脑
3. 按照 `QUICK_START.txt` 的说明运行

**祝部署顺利!**
