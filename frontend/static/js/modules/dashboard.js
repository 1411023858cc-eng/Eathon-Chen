// Dashboard模块JavaScript
console.log('Dashboard module loaded');

// TODO: 实现Dashboard功能
// 1. 加载关键指标
// 2. 初始化图表
// 3. 设置WebSocket连接接收实时数据

document.addEventListener('DOMContentLoaded', function() {
    console.log('Dashboard initialized');
    
    // 示例:加载统计数据
    loadDashboardData();
});

async function loadDashboardData() {
    try {
        // 获取生产统计
        const stats = await apiRequest('/api/v1/production/records/statistics/');
        
        // 更新指标卡片
        document.getElementById('today-production').textContent = stats.total || 0;
        document.getElementById('pass-rate').textContent = (stats.pass_rate || 0) + '%';
        document.getElementById('fail-rate').textContent = (stats.fail_rate || 0) + '%';
        
        // 获取设备统计
        const deviceStats = await apiRequest('/api/v1/devices/statistics/');
        document.getElementById('active-devices').textContent = deviceStats.online || 0;
        
    } catch (error) {
        showError('加载Dashboard数据失败');
    }
}
