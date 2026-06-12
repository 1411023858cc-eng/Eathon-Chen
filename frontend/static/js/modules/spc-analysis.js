// SPC分析模块
console.log('SPC analysis module loaded');

async function loadSPCData() {
    const parameter = document.getElementById('parameter-select').value;
    const days = document.getElementById('days-select').value;
    
    try {
        const response = await apiRequest(`/api/v1/quality/spc/cpk/?parameter=${parameter}&days=${days}`);
        
        // 更新CPK指标
        document.getElementById('cpk-value').textContent = response.cpk || '-';
        document.getElementById('cpu-value').textContent = response.cpu || '-';
        document.getElementById('cpl-value').textContent = response.cpl || '-';
        
        // TODO: 绘制控制图和直方图
        
    } catch (error) {
        showError('加载SPC数据失败');
    }
}
