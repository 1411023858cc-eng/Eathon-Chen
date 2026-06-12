// 实时监控模块
console.log('Real-time monitor module loaded');

let wsClient = null;

function connectWebSocket() {
    if (wsClient) {
        wsClient.disconnect();
    }
    
    wsClient = new WebSocketClient('ws://' + window.location.host + '/ws/realtime/general/');
    
    wsClient.onMessage('connection', (data) => {
        document.getElementById('ws-status').textContent = 'WebSocket已连接';
        document.getElementById('ws-status').style.color = '#27ae60';
    });
    
    wsClient.onMessage('realtime_data', (data) => {
        // 更新实时数据显示
        const dataContainer = document.getElementById('realtime-data');
        const dataItem = document.createElement('div');
        dataItem.className = 'data-item';
        dataItem.textContent = JSON.stringify(data.data);
        dataContainer.insertBefore(dataItem, dataContainer.firstChild);
    });
    
    wsClient.onMessage('alert', (data) => {
        // 显示告警
        const alertsContainer = document.getElementById('realtime-alerts');
        const alertItem = document.createElement('div');
        alertItem.className = `alert-item ${data.level}`;
        alertItem.textContent = data.message;
        alertsContainer.insertBefore(alertItem, alertsContainer.firstChild);
    });
    
    wsClient.connect();
}
