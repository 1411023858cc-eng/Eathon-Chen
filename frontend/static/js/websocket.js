/**
 * MES平台 - WebSocket客户端工具类
 * 提供统一的WebSocket连接、消息处理、自动重连功能
 */

class MESWebSocketClient {
    /**
     * 构造函数
     * @param {string} url - WebSocket服务器地址
     * @param {Object} options - 配置选项
     */
    constructor(url, options = {}) {
        this.url = url;
        this.ws = null;
        
        // 配置选项
        this.reconnectInterval = options.reconnectInterval || 3000;
        this.maxReconnectAttempts = options.maxReconnectAttempts || 10;
        this.heartbeatInterval = options.heartbeatInterval || 30000;
        
        // 状态
        this.reconnectAttempts = 0;
        this.isConnecting = false;
        this.subscriptions = {
            devices: new Set(),
            lines: new Set()
        };
        
        // 回调函数
        this.callbacks = {
            onConnect: null,
            onDisconnect: null,
            onMessage: null,
            onError: null,
            onRealtimeData: null,
            onOEEUpdate: null,
            onYieldUpdate: null,
            onAlert: null,
            onDeviceUpdate: null
        };
        
        // 心跳定时器
        this.heartbeatTimer = null;
    }
    
    /**
     * 连接WebSocket
     */
    connect() {
        if (this.isConnecting) {
            console.warn('正在连接中,请勿重复调用');
            return;
        }
        
        this.isConnecting = true;
        console.log(`正在连接WebSocket: ${this.url}`);
        
        try {
            this.ws = new WebSocket(this.url);
            
            this.ws.onopen = (event) => {
                console.log('✓ WebSocket连接成功');
                this.isConnecting = false;
                this.reconnectAttempts = 0;
                
                // 触发连接回调
                if (this.callbacks.onConnect) {
                    this.callbacks.onConnect(event);
                }
                
                // 恢复订阅
                this._restoreSubscriptions();
                
                // 启动心跳
                this._startHeartbeat();
            };
            
            this.ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                console.log('收到消息:', data.type);
                
                // 触发通用消息回调
                if (this.callbacks.onMessage) {
                    this.callbacks.onMessage(data);
                }
                
                // 根据消息类型触发特定回调
                this._handleMessage(data);
            };
            
            this.ws.onclose = (event) => {
                console.log(`✗ WebSocket连接关闭 (code=${event.code})`);
                this.isConnecting = false;
                this._stopHeartbeat();
                
                // 触发断开回调
                if (this.callbacks.onDisconnect) {
                    this.callbacks.onDisconnect(event);
                }
                
                // 尝试重连
                this._attemptReconnect();
            };
            
            this.ws.onerror = (error) => {
                console.error('WebSocket错误:', error);
                this.isConnecting = false;
                
                // 触发错误回调
                if (this.callbacks.onError) {
                    this.callbacks.onError(error);
                }
            };
            
        } catch (error) {
            console.error('连接失败:', error);
            this.isConnecting = false;
        }
    }
    
    /**
     * 断开连接
     */
    disconnect() {
        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }
        this._stopHeartbeat();
    }
    
    /**
     * 订阅设备
     * @param {number} deviceId - 设备ID
     */
    subscribeDevice(deviceId) {
        this.subscriptions.devices.add(deviceId);
        
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({
                type: 'subscribe_device',
                device_id: deviceId
            }));
        }
    }
    
    /**
     * 取消订阅设备
     * @param {number} deviceId - 设备ID
     */
    unsubscribeDevice(deviceId) {
        this.subscriptions.devices.delete(deviceId);
        
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({
                type: 'unsubscribe_device',
                device_id: deviceId
            }));
        }
    }
    
    /**
     * 订阅产线
     * @param {number} lineId - 产线ID
     */
    subscribeLine(lineId) {
        this.subscriptions.lines.add(lineId);
        
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({
                type: 'subscribe_line',
                line_id: lineId
            }));
        }
    }
    
    /**
     * 取消订阅产线
     * @param {number} lineId - 产线ID
     */
    unsubscribeLine(lineId) {
        this.subscriptions.lines.delete(lineId);
        
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({
                type: 'unsubscribe_line',
                line_id: lineId
            }));
        }
    }
    
    /**
     * 获取当前数据
     */
    getCurrentData() {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({
                type: 'get_current_data'
            }));
        }
    }
    
    /**
     * 发送心跳
     */
    ping() {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({
                type: 'ping'
            }));
        }
    }
    
    /**
     * 设置回调函数
     * @param {string} eventName - 事件名称
     * @param {Function} callback - 回调函数
     */
    on(eventName, callback) {
        if (this.callbacks.hasOwnProperty(eventName)) {
            this.callbacks[eventName] = callback;
        }
    }
    
    /**
     * 移除回调函数
     * @param {string} eventName - 事件名称
     */
    off(eventName) {
        if (this.callbacks.hasOwnProperty(eventName)) {
            this.callbacks[eventName] = null;
        }
    }
    
    /**
     * 处理接收到的消息
     * @private
     */
    _handleMessage(data) {
        switch (data.type) {
            case 'realtime_data':
                if (this.callbacks.onRealtimeData) {
                    this.callbacks.onRealtimeData(data.data);
                }
                break;
            
            case 'oee_update':
                if (this.callbacks.onOEEUpdate) {
                    this.callbacks.onOEEUpdate(data);
                }
                break;
            
            case 'yield_update':
                if (this.callbacks.onYieldUpdate) {
                    this.callbacks.onYieldUpdate(data);
                }
                break;
            
            case 'alert':
                if (this.callbacks.onAlert) {
                    this.callbacks.onAlert(data);
                }
                break;
            
            case 'device_update':
                if (this.callbacks.onDeviceUpdate) {
                    this.callbacks.onDeviceUpdate(data);
                }
                break;
            
            case 'pong':
                // 心跳响应,无需处理
                break;
        }
    }
    
    /**
     * 尝试重连
     * @private
     */
    _attemptReconnect() {
        if (this.reconnectAttempts >= this.maxReconnectAttempts) {
            console.error('达到最大重连次数,停止重连');
            return;
        }
        
        this.reconnectAttempts++;
        
        console.log(
            `${this.reconnectInterval / 1000}秒后尝试重连 ` +
            `(${this.reconnectAttempts}/${this.maxReconnectAttempts})`
        );
        
        setTimeout(() => {
            this.connect();
        }, this.reconnectInterval);
    }
    
    /**
     * 恢复订阅
     * @private
     */
    _restoreSubscriptions() {
        // 重新订阅设备
        this.subscriptions.devices.forEach(deviceId => {
            this.subscribeDevice(deviceId);
        });
        
        // 重新订阅产线
        this.subscriptions.lines.forEach(lineId => {
            this.subscribeLine(lineId);
        });
    }
    
    /**
     * 启动心跳
     * @private
     */
    _startHeartbeat() {
        this._stopHeartbeat();
        
        this.heartbeatTimer = setInterval(() => {
            this.ping();
        }, this.heartbeatInterval);
    }
    
    /**
     * 停止心跳
     * @private
     */
    _stopHeartbeat() {
        if (this.heartbeatTimer) {
            clearInterval(this.heartbeatTimer);
            this.heartbeatTimer = null;
        }
    }
    
    /**
     * 获取连接状态
     * @returns {boolean} 是否已连接
     */
    isConnected() {
        return this.ws && this.ws.readyState === WebSocket.OPEN;
    }
}

// 导出类(如果使用模块化)
if (typeof module !== 'undefined' && module.exports) {
    module.exports = MESWebSocketClient;
}
