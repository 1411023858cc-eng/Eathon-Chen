# WebSocket实时推送 - 5分钟快速开始

## 🚀 快速部署

### Step 1: 启动Redis(使用Docker)

```bash
cd e:\EMS数据看板

# 启动Redis容器
docker-compose -f docker-compose.websocket.yml up -d redis

# 验证Redis运行
docker exec -it mes-redis redis-cli ping
# 应返回: PONG
```

**如果没有Docker**,可以:
- Windows: 下载 [Redis for Windows](https://github.com/microsoftarchive/redis/releases)
- Linux: `sudo apt install redis-server`

### Step 2: 安装Python依赖

```bash
cd backend

pip install channels==4.0.0
pip install channels-redis==4.0.0
pip install redis==5.0.0
pip install daphne==4.0.0
pip install websockets  # 用于测试脚本
```

### Step 3: 配置环境变量

创建 `.env` 文件(在backend目录):

```bash
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

DJANGO_SECRET_KEY=your-secret-key
DB_NAME=mes_platform
DB_USER=root
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=3306
```

### Step 4: 启动Django服务器

```bash
cd backend

# 开发环境
python manage.py runserver

# 或使用ASGI服务器(推荐)
daphne -b 0.0.0.0 -p 8000 mes_platform.asgi:application
```

服务器将在 `http://localhost:8000` 和 `ws://localhost:8000` 启动。

---

## 🧪 测试WebSocket连接

### 方法1: 浏览器控制台

打开浏览器,按F12打开控制台,运行:

```javascript
// 连接WebSocket
const ws = new WebSocket('ws://localhost:8000/ws/realtime/general/');

// 连接成功
ws.onopen = () => {
    console.log('✓ WebSocket连接成功');
};

// 接收消息
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('收到消息:', data);
};

// 订阅设备1
setTimeout(() => {
    ws.send(JSON.stringify({
        type: 'subscribe_device',
        device_id: 1
    }));
}, 1000);
```

### 方法2: Python测试脚本

```bash
cd backend

# 运行自动化测试
python scripts/test_websocket.py
```

这将执行7个测试:
1. ✓ 基本连接
2. ✓ 设备订阅
3. ✓ 产线订阅
4. ✓ 获取当前数据
5. ✓ 心跳检测
6. ✓ 实时数据推送
7. ✓ 多客户端并发

### 方法3: cURL + websocat

```bash
# 安装websocat
# https://github.com/vi/websocat

# 连接WebSocket
websocat ws://localhost:8000/ws/realtime/general/

# 发送订阅消息
{"type": "subscribe_device", "device_id": 1}
```

---

## 💻 前端集成示例

### 完整JavaScript客户端

```javascript
class MESWebSocketClient {
    constructor(url = 'ws://localhost:8000/ws/realtime/general/') {
        this.url = url;
        this.ws = null;
        this.reconnectInterval = 3000;
        this.maxReconnectAttempts = 10;
        this.reconnectAttempts = 0;
        
        // 事件回调
        this.onConnect = null;
        this.onMessage = null;
        this.onRealtimeData = null;
        this.onAlert = null;
    }
    
    connect() {
        this.ws = new WebSocket(this.url);
        
        this.ws.onopen = () => {
            console.log('✓ 连接成功');
            this.reconnectAttempts = 0;
            if (this.onConnect) this.onConnect();
        };
        
        this.ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (this.onMessage) this.onMessage(data);
            
            if (data.type === 'realtime_data' && this.onRealtimeData) {
                this.onRealtimeData(data.data);
            }
            
            if (data.type === 'alert' && this.onAlert) {
                this.onAlert(data);
            }
        };
        
        this.ws.onclose = () => {
            console.log('✗ 连接关闭,尝试重连...');
            this._attemptReconnect();
        };
        
        this.ws.onerror = (error) => {
            console.error('WebSocket错误:', error);
        };
    }
    
    subscribeDevice(deviceId) {
        this.ws.send(JSON.stringify({
            type: 'subscribe_device',
            device_id: deviceId
        }));
    }
    
    _attemptReconnect() {
        if (this.reconnectAttempts >= this.maxReconnectAttempts) {
            console.error('达到最大重连次数');
            return;
        }
        
        this.reconnectAttempts++;
        setTimeout(() => this.connect(), this.reconnectInterval);
    }
}

// 使用示例
const client = new MESWebSocketClient();

client.onConnect = () => {
    console.log('已连接,订阅设备1');
    client.subscribeDevice(1);
};

client.onRealtimeData = (data) => {
    console.log('实时数据:', data);
    // 更新Dashboard图表
    updateDashboard(data);
};

client.onAlert = (data) => {
    console.warn(`告警: ${data.message}`);
    showNotification(data);
};

client.connect();
```

### ECharts实时更新

```javascript
// OEE趋势图
const oeeChart = echarts.init(document.getElementById('oee-chart'));
const oeeData = [];

client.onRealtimeData = (data) => {
    if (data.stats && data.stats.avg_oee) {
        const now = new Date();
        oeeData.push({
            name: now.toString(),
            value: [now, data.stats.avg_oee]
        });
        
        // 保持最近50个点
        if (oeeData.length > 50) {
            oeeData.shift();
        }
        
        oeeChart.setOption({
            series: [{
                data: oeeData
            }]
        });
    }
};
```

---

## 🔧 后端推送数据

### 在代码中推送实时数据

```python
from apps.realtime_monitor.services import RealtimeService

# 推送OEE更新
RealtimeService.push_oee_update(
    device_id=1,
    oee=85.5,
    availability=92.3,
    performance=95.1,
    quality_rate=99.5
)

# 推送良率更新
RealtimeService.push_yield_update(
    device_id=1,
    product_id=2,
    good_count=95,
    bad_count=5,
    yield_rate=95.0
)

# 推送告警
RealtimeService.push_alert(
    level='warning',
    message='设备DEV-001 OEE低于阈值',
    device_id=1,
    alert_type='oee'
)

# 推送批次完成
RealtimeService.push_batch_complete(
    device_id=1,
    product_id=2,
    batch_no='BATCH-20260612-001',
    good_count=100,
    bad_count=5,
    oee=87.5
)
```

### 与ETL模块集成

```python
# apps/etl_processor/transformers.py

from apps.realtime_monitor.services import RealtimeService

class ETLPipeline:
    @staticmethod
    def process_batch(raw_data_list):
        """处理一批数据并推送实时通知"""
        # ... ETL处理逻辑 ...
        
        # 推送实时数据
        for record in cleaned_data[:10]:
            RealtimeService.push_realtime_data(
                room='general',
                data={
                    'type': 'new_record',
                    'device_id': record['device_id'],
                    'oee': record['oee'],
                    'timestamp': record['timestamp']
                }
            )
            
            # 检查告警条件
            if record['oee'] and record['oee'] < 70:
                RealtimeService.push_alert(
                    level='warning',
                    message=f"设备{record['device_id']} OEE过低: {record['oee']}%",
                    device_id=record['device_id'],
                    alert_type='oee'
                )
```

---

## 📊 监控与调试

### 查看WebSocket连接数

访问: `http://localhost:8000/admin/`

或使用Redis命令:

```bash
docker exec -it mes-redis redis-cli

# 查看频道订阅数
PUBSUB CHANNELS
PUBSUB NUMSUB realtime_general

# 查看内存使用
INFO memory
```

### 启用日志

在 `settings.py` 中:

```python
LOGGING = {
    'loggers': {
        'channels': {
            'level': 'INFO',
        },
        'apps.realtime_monitor': {
            'level': 'DEBUG',
        },
    },
}
```

### 常见问题

**Q1: 连接失败**

检查:
1. Redis是否运行: `docker ps | grep redis`
2. Django是否启动: `python manage.py runserver`
3. URL是否正确: `ws://localhost:8000/ws/realtime/general/`

**Q2: 收不到实时数据**

检查:
1. 是否已订阅设备/产线
2. 数据库中是否有数据
3. 定时推送任务是否启动

**Q3: Redis连接失败**

检查:
```bash
# 测试Redis连接
redis-cli ping

# 查看Redis日志
docker logs mes-redis

# 检查端口占用
netstat -an | grep 6379
```

---

## 🎯 下一步

1. **阅读完整文档**: [WEBSOCKET_GUIDE.md](./WEBSOCKET_GUIDE.md)
2. **查看API文档**: [API_DOCUMENTATION.md](./API_DOCUMENTATION.md)
3. **前端集成**: 参考docs中的JavaScript示例
4. **性能优化**: 查看文档中的性能优化章节
5. **生产部署**: 使用Docker Compose部署完整系统

---

## 📞 技术支持

遇到问题?

1. 查看日志: `docker logs mes-redis` 和 Django控制台输出
2. 运行测试: `python scripts/test_websocket.py`
3. 查阅文档: [WEBSOCKET_GUIDE.md](./WEBSOCKET_GUIDE.md)
4. 检查Redis: `docker exec -it mes-redis redis-cli info`

祝您使用愉快!🎉
