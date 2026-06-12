# MES平台API接口 - 快速开始指南

## 🚀 5分钟快速上手

### 前置条件

确保已安装以下依赖:
- Python 3.8+
- Django 4.2+
- Django REST Framework 3.14+
- MySQL 8.0+

### Step 1: 启动Django服务器

```bash
cd backend
python manage.py runserver
```

服务器将在 `http://localhost:8000` 启动。

### Step 2: 创建测试数据(可选)

如果需要测试数据,运行:

```bash
python manage.py shell < scripts/test_api_endpoints.py
```

这将创建:
- 10台测试设备
- 3个测试产品
- 5种不良类型
- 105条测试记录(7天×5设备×3产品)
- SPC分析数据
- 不良统计数据

### Step 3: 测试API接口

#### 方法1: 浏览器直接访问

打开浏览器访问以下URL:

- **实时数据**: http://localhost:8000/api/realtime/data?limit=10
- **OEE趋势**: http://localhost:8000/api/oee/trend?device_id=1&interval=day
- **良率趋势**: http://localhost:8000/api/yield/trend
- **SPC数据**: http://localhost:8000/api/spc/data?product_id=1&process=voltage
- **Pareto分析**: http://localhost:8000/api/defect/pareto
- **设备状态**: http://localhost:8000/api/device/status?page=1&page_size=10

#### 方法2: 使用cURL命令

```bash
# 实时数据
curl http://localhost:8000/api/realtime/data?limit=10 | python -m json.tool

# OEE趋势
curl "http://localhost:8000/api/oee/trend?device_id=1&interval=day" | python -m json.tool

# 设备状态
curl "http://localhost:8000/api/device/status?page=1&page_size=5" | python -m json.tool
```

#### 方法3: 使用Postman

导入Postman集合文件(需自行创建),或使用上述URL进行测试。

#### 方法4: 运行自动化测试脚本

```bash
python manage.py shell < scripts/test_api_endpoints.py
```

---

## 📋 API接口清单

| 接口 | URL | 说明 |
|------|-----|------|
| 实时数据 | `GET /api/realtime/data` | 获取最新生产数据 |
| OEE趋势 | `GET /api/oee/trend` | 获取设备OEE趋势 |
| 良率趋势 | `GET /api/yield/trend` | 获取良率趋势 |
| SPC数据 | `GET /api/spc/data` | 获取SPC控制图数据 |
| Pareto分析 | `GET /api/defect/pareto` | 获取不良品帕累托分析 |
| 设备状态 | `GET /api/device/status` | 获取设备状态列表 |

详细参数说明请查看 [API_DOCUMENTATION.md](./API_DOCUMENTATION.md)

---

## 💡 常用查询示例

### 1. 查询指定设备的最新数据

```bash
curl "http://localhost:8000/api/realtime/data?device_id=1&limit=20"
```

### 2. 查询某设备最近30天的OEE趋势(按周)

```bash
curl "http://localhost:8000/api/oee/trend?device_id=1&start_date=2026-05-13&end_date=2026-06-12&interval=week"
```

### 3. 查询生产线1的良率趋势

```bash
curl "http://localhost:8000/api/yield/trend?line_id=1&start_date=2026-06-05&end_date=2026-06-12"
```

### 4. 查询产品的SPC过程能力分析

```bash
curl "http://localhost:8000/api/spc/data?product_id=1&process=voltage"
```

### 5. 查询今天的不良Pareto分析

```bash
curl "http://localhost:8000/api/defect/pareto?period_type=daily&date=2026-06-12"
```

### 6. 查询所有故障设备

```bash
curl "http://localhost:8000/api/device/status?status=error&page_size=20"
```

---

## 🔧 前端集成示例

### JavaScript Fetch API

```javascript
// 获取实时数据并更新Dashboard
async function updateDashboard() {
    try {
        const response = await fetch('/api/realtime/data?limit=50');
        const result = await response.json();
        
        if (result.code === 200) {
            const data = result.data;
            
            // 更新图表
            updateRealtimeChart(data);
            
            // 更新统计卡片
            updateStatCards(data);
        }
    } catch (error) {
        console.error('获取实时数据失败:', error);
    }
}

// 每10秒刷新一次
setInterval(updateDashboard, 10000);
updateDashboard(); // 立即执行一次
```

### ECharts集成

```javascript
// 绘制OEE趋势图
async function renderOEETrend(deviceId) {
    const response = await fetch(`/api/oee/trend?device_id=${deviceId}&interval=day`);
    const result = await response.json();
    
    if (result.code === 200) {
        const data = result.data;
        const chart = echarts.init(document.getElementById('oee-chart'));
        
        const option = {
            xAxis: {
                type: 'category',
                data: data.trend.map(item => item.date)
            },
            yAxis: {
                type: 'value',
                name: 'OEE (%)'
            },
            series: [{
                name: '平均OEE',
                type: 'line',
                data: data.trend.map(item => item.avg_oee),
                smooth: true
            }]
        };
        
        chart.setOption(option);
    }
}
```

---

## 🎯 性能优化建议

### 1. 启用数据库索引

确保以下字段已添加索引:

```python
# 在models.py中
class TestRecord(models.Model):
    tested_at = models.DateTimeField(db_index=True)  # 时间索引
    device_id = models.IntegerField(db_index=True)   # 设备ID索引
    product_id = models.IntegerField(db_index=True)  # 产品ID索引
```

### 2. 使用分页

对于大数据量查询,务必使用分页:

```bash
# 每次只查询50条
curl "http://localhost:8000/api/device/status?page=1&page_size=50"
```

### 3. 添加缓存

对于频繁查询的数据,使用Redis缓存:

```python
from django.core.cache import cache

def get_oee_trend_cached(device_id, start_date, end_date):
    cache_key = f"oee_trend_{device_id}_{start_date}_{end_date}"
    
    # 尝试从缓存获取
    cached_data = cache.get(cache_key)
    if cached_data:
        return cached_data
    
    # 查询数据库
    data = query_database(device_id, start_date, end_date)
    
    # 缓存5分钟
    cache.set(cache_key, data, timeout=300)
    
    return data
```

### 4. 限制返回字段

只查询需要的字段,减少数据传输:

```python
# 使用only()限制字段
queryset = TestRecord.objects.only(
    'id', 'device__device_code', 'oee', 'good_count', 'tested_at'
)
```

---

## 🐛 常见问题

### Q1: 返回404错误

**问题**: 访问API返回404

**解决**: 
1. 检查URL是否正确(注意大小写)
2. 确认Django服务器已启动
3. 检查`urls.py`配置是否正确

### Q2: 返回空数据

**问题**: API返回成功但data为空数组

**解决**:
1. 确认数据库中有数据
2. 检查筛选条件是否过于严格
3. 运行测试脚本创建测试数据

### Q3: 查询速度慢

**问题**: API响应时间超过1秒

**解决**:
1. 检查是否有合适的数据库索引
2. 使用分页限制返回数量
3. 启用查询缓存
4. 使用Django Debug Toolbar分析SQL查询

### Q4: CORS跨域错误

**问题**: 前端调用API时出现CORS错误

**解决**:
安装`django-cors-headers`:

```bash
pip install django-cors-headers
```

在`settings.py`中配置:

```python
INSTALLED_APPS = [
    ...
    'corsheaders',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # 放在最前面
    ...
]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8080",
]
```

---

## 📊 监控与日志

### 查看API访问日志

在`settings.py`中启用日志:

```python
LOGGING = {
    'version': 1,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'apps.api_core': {
            'handlers': ['console'],
            'level': 'INFO',
        },
    },
}
```

### 性能监控

使用Django Debug Toolbar:

```bash
pip install django-debug-toolbar
```

在`settings.py`中配置:

```python
INSTALLED_APPS = [
    ...
    'debug_toolbar',
]

MIDDLEWARE = [
    ...
    'debug_toolbar.middleware.DebugToolbarMiddleware',
]

INTERNAL_IPS = [
    '127.0.0.1',
]
```

访问任意页面,右上角会出现Debug Toolbar面板,可以查看:
- SQL查询时间和次数
- 缓存命中率
- 请求耗时
- 内存使用情况

---

## 🎓 学习资源

### 官方文档

- [Django REST Framework](https://www.django-rest-framework.org/)
- [Django ORM](https://docs.djangoproject.com/en/4.2/topics/db/queries/)
- [ECharts](https://echarts.apache.org/)

### 推荐阅读

- [RESTful API设计最佳实践](https://restfulapi.net/)
- [Django性能优化技巧](https://docs.djangoproject.com/en/4.2/topics/performance/)
- [MySQL索引优化](https://dev.mysql.com/doc/refman/8.0/en/optimization-indexes.html)

---

## 📞 技术支持

如遇到问题,请:

1. 查看日志文件: `backend/logs/django.log`
2. 检查数据库连接: `python manage.py dbshell`
3. 运行测试脚本: `python manage.py shell < scripts/test_api_endpoints.py`
4. 查阅完整文档: [API_DOCUMENTATION.md](./API_DOCUMENTATION.md)

---

## ✅ 下一步

完成API测试后,您可以:

1. **开发前端界面**: 使用HTML + ECharts创建可视化Dashboard
2. **实现WebSocket**: 添加实时数据推送功能
3. **部署到生产环境**: 使用Docker + Nginx + Gunicorn
4. **添加用户认证**: 集成JWT或OAuth2
5. **编写单元测试**: 确保代码质量

祝您开发顺利!🎉
