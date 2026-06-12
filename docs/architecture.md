# 架构设计文档

详见项目根目录下的README.md和计划文档。

## 核心架构要点

### 1. 分层架构
- **表示层**: Django Templates + ECharts
- **API层**: Django REST Framework
- **业务逻辑层**: Apps Services
- **数据访问层**: Django ORM
- **基础设施层**: MySQL, Redis, Channels

### 2. 模块划分
- api_core: API基础设施
- devices: 设备管理
- production_data: 生产数据
- quality_analysis: 质量分析
- realtime_monitor: 实时监控
- data_simulation: 数据模拟
- etl_processor: ETL处理

### 3. 数据流
```
设备/模拟器 → ETL处理 → 数据库 → API/WebSocket → 前端展示
```

### 4. 实时通信
- WebSocket (Django Channels)
- Redis作为Channel Layer后端
- 支持房间订阅机制

### 5. 扩展性设计
- 模块化App设计
- 插件式ETL处理器
- API版本化管理
- 微服务友好架构
