/**
 * ECharts图表封装
 */

// 通用图表主题
const chartTheme = {
    color: ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#43e97b'],
    backgroundColor: '#fff',
};

/**
 * 创建折线图
 */
function createLineChart(domId, options = {}) {
    const chart = echarts.init(document.getElementById(domId));
    
    const defaultOptions = {
        title: {
            text: options.title || '',
            left: 'center'
        },
        tooltip: {
            trigger: 'axis'
        },
        legend: {
            data: options.legend || [],
            bottom: 10
        },
        xAxis: {
            type: 'category',
            data: options.xData || []
        },
        yAxis: {
            type: 'value'
        },
        series: options.series || [],
        grid: {
            left: '3%',
            right: '4%',
            bottom: '15%',
            containLabel: true
        }
    };
    
    chart.setOption(defaultOptions);
    return chart;
}

/**
 * 创建饼图
 */
function createPieChart(domId, options = {}) {
    const chart = echarts.init(document.getElementById(domId));
    
    const defaultOptions = {
        title: {
            text: options.title || '',
            left: 'center'
        },
        tooltip: {
            trigger: 'item',
            formatter: '{b}: {c} ({d}%)'
        },
        legend: {
            orient: 'vertical',
            left: 'left',
            top: 'middle'
        },
        series: [{
            type: 'pie',
            radius: '60%',
            data: options.data || [],
            emphasis: {
                itemStyle: {
                    shadowBlur: 10,
                    shadowOffsetX: 0,
                    shadowColor: 'rgba(0, 0, 0, 0.5)'
                }
            }
        }]
    };
    
    chart.setOption(defaultOptions);
    return chart;
}

/**
 * 创建柱状图
 */
function createBarChart(domId, options = {}) {
    const chart = echarts.init(document.getElementById(domId));
    
    const defaultOptions = {
        title: {
            text: options.title || '',
            left: 'center'
        },
        tooltip: {
            trigger: 'axis',
            axisPointer: {
                type: 'shadow'
            }
        },
        xAxis: {
            type: 'category',
            data: options.xData || []
        },
        yAxis: {
            type: 'value'
        },
        series: options.series || [],
        grid: {
            left: '3%',
            right: '4%',
            bottom: '10%',
            containLabel: true
        }
    };
    
    chart.setOption(defaultOptions);
    return chart;
}

/**
 * 创建控制图(SPC)
 */
function createControlChart(domId, options = {}) {
    const chart = echarts.init(document.getElementById(domId));
    
    const { data, ucl, cl, lcl } = options;
    
    const option = {
        title: {
            text: '控制图',
            left: 'center'
        },
        tooltip: {
            trigger: 'axis'
        },
        xAxis: {
            type: 'category',
            data: data.map((_, i) => i + 1)
        },
        yAxis: {
            type: 'value'
        },
        series: [
            {
                name: '测量值',
                type: 'line',
                data: data,
                markLine: {
                    data: [
                        { yAxis: ucl, name: 'UCL', lineStyle: { color: 'red' } },
                        { yAxis: cl, name: 'CL', lineStyle: { color: 'green' } },
                        { yAxis: lcl, name: 'LCL', lineStyle: { color: 'red' } }
                    ]
                }
            }
        ]
    };
    
    chart.setOption(option);
    return chart;
}

/**
 * 调整图表大小(响应式)
 */
function resizeCharts() {
    const chartDom = document.getElementById('production-chart');
    if (!chartDom) {
        // 如果图表容器不存在,跳过
        return;
    }
    
    try {
        const charts = echarts.getInstanceByDom(chartDom);
        if (charts) {
            charts.resize();
        }
    } catch (error) {
        console.warn('Resize图表时出错:', error);
    }
}

// 监听窗口大小变化
window.addEventListener('resize', debounce(resizeCharts, 300));

// 导出函数
window.createLineChart = createLineChart;
window.createPieChart = createPieChart;
window.createBarChart = createBarChart;
window.createControlChart = createControlChart;
