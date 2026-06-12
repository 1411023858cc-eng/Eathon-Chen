/**
 * MES平台 - 通用工具函数
 */

/**
 * 格式化数字,保留指定小数位
 * @param {number} num - 数字
 * @param {number} decimals - 小数位数
 * @returns {string} 格式化后的字符串
 */
function formatNumber(num, decimals = 2) {
    if (num === null || num === undefined || isNaN(num)) {
        return '--';
    }
    return Number(num).toFixed(decimals);
}

/**
 * 格式化百分比
 * @param {number} value - 数值(0-100)
 * @param {number} decimals - 小数位数
 * @returns {string} 格式化后的百分比字符串
 */
function formatPercent(value, decimals = 1) {
    if (value === null || value === undefined || isNaN(value)) {
        return '--%';
    }
    return Number(value).toFixed(decimals) + '%';
}

/**
 * 格式化日期时间
 * @param {Date|string} date - 日期对象或字符串
 * @param {string} format - 格式模板
 * @returns {string} 格式化后的日期字符串
 */
function formatDateTime(date, format = 'YYYY-MM-DD HH:mm:ss') {
    if (!date) return '--';
    
    const d = new Date(date);
    if (isNaN(d.getTime())) return '--';
    
    const year = d.getFullYear();
    const month = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    const hours = String(d.getHours()).padStart(2, '0');
    const minutes = String(d.getMinutes()).padStart(2, '0');
    const seconds = String(d.getSeconds()).padStart(2, '0');
    
    return format
        .replace('YYYY', year)
        .replace('MM', month)
        .replace('DD', day)
        .replace('HH', hours)
        .replace('mm', minutes)
        .replace('ss', seconds);
}

/**
 * 获取最近N天的日期范围
 * @param {number} days - 天数
 * @returns {Object} 包含start_date和end_date的对象
 */
function getDateRange(days = 7) {
    const end = new Date();
    const start = new Date();
    start.setDate(start.getDate() - days);
    
    return {
        start_date: start.toISOString().split('T')[0],
        end_date: end.toISOString().split('T')[0]
    };
}

/**
 * 根据OEE值获取颜色类名
 * @param {number} oee - OEE值(0-100)
 * @returns {string} CSS类名
 */
function getOEEColorClass(oee) {
    if (oee >= 85) return 'good';
    if (oee >= 75) return 'warning';
    return 'bad';
}

/**
 * 根据良率值获取颜色类名
 * @param {number} yield - 良率值(0-100)
 * @returns {string} CSS类名
 */
function getYieldColorClass(yieldValue) {
    if (yieldValue >= 95) return 'good';
    if (yieldValue >= 90) return 'warning';
    return 'bad';
}

/**
 * 根据健康度获取颜色类名
 * @param {number} score - 健康度(0-100)
 * @returns {string} CSS类名
 */
function getHealthColorClass(score) {
    if (score >= 90) return 'excellent';
    if (score >= 80) return 'good';
    if (score >= 70) return 'fair';
    return 'poor';
}

/**
 * 防抖函数
 * @param {Function} func - 要防抖的函数
 * @param {number} delay - 延迟时间(毫秒)
 * @returns {Function} 防抖后的函数
 */
function debounce(func, delay = 300) {
    let timer = null;
    return function(...args) {
        clearTimeout(timer);
        timer = setTimeout(() => func.apply(this, args), delay);
    };
}

/**
 * 节流函数
 * @param {Function} func - 要节流的函数
 * @param {number} limit - 时间限制(毫秒)
 * @returns {Function} 节流后的函数
 */
function throttle(func, limit = 300) {
    let inThrottle = false;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

/**
 * 显示通知
 * @param {string} title - 通知标题
 * @param {string} message - 通知内容
 * @param {string} icon - 图标URL
 */
function showNotification(title, message, icon = '') {
    if ('Notification' in window && Notification.permission === 'granted') {
        new Notification(title, {
            body: message,
            icon: icon
        });
    }
}

/**
 * 请求通知权限
 * @returns {Promise<string>} 权限状态
 */
function requestNotificationPermission() {
    if ('Notification' in window) {
        return Notification.requestPermission();
    }
    return Promise.reject('浏览器不支持通知');
}

/**
 * 下载数据为CSV文件
 * @param {Array} data - 数据数组
 * @param {string} filename - 文件名
 */
function downloadCSV(data, filename = 'data.csv') {
    if (!data || data.length === 0) {
        console.warn('没有数据可下载');
        return;
    }
    
    // 获取表头
    const headers = Object.keys(data[0]);
    
    // 构建CSV内容
    const csvContent = [
        headers.join(','),
        ...data.map(row => 
            headers.map(header => {
                const value = row[header];
                // 如果值包含逗号或换行,用引号包裹
                return typeof value === 'string' && (value.includes(',') || value.includes('\n'))
                    ? `"${value}"`
                    : value;
            }).join(',')
        )
    ].join('\n');
    
    // 创建Blob并下载
    const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    link.click();
}

/**
 * 本地存储工具
 */
const Storage = {
    /**
     * 设置存储项
     * @param {string} key - 键名
     * @param {*} value - 值
     * @param {number} ttl - 过期时间(秒),可选
     */
    set(key, value, ttl = null) {
        const item = {
            value: value,
            expiry: ttl ? Date.now() + ttl * 1000 : null
        };
        localStorage.setItem(key, JSON.stringify(item));
    },
    
    /**
     * 获取存储项
     * @param {string} key - 键名
     * @param {*} defaultValue - 默认值
     * @returns {*} 存储的值
     */
    get(key, defaultValue = null) {
        const item = localStorage.getItem(key);
        if (!item) return defaultValue;
        
        try {
            const parsed = JSON.parse(item);
            
            // 检查是否过期
            if (parsed.expiry && Date.now() > parsed.expiry) {
                localStorage.removeItem(key);
                return defaultValue;
            }
            
            return parsed.value;
        } catch (e) {
            return defaultValue;
        }
    },
    
    /**
     * 删除存储项
     * @param {string} key - 键名
     */
    remove(key) {
        localStorage.removeItem(key);
    },
    
    /**
     * 清空所有存储
     */
    clear() {
        localStorage.clear();
    }
};

/**
 * HTTP请求工具
 */
const HTTP = {
    /**
     * GET请求
     * @param {string} url - 请求URL
     * @param {Object} params - 查询参数
     * @returns {Promise<Object>} 响应数据
     */
    async get(url, params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const fullUrl = queryString ? `${url}?${queryString}` : url;
        
        const response = await fetch(fullUrl);
        return await response.json();
    },
    
    /**
     * POST请求
     * @param {string} url - 请求URL
     * @param {Object} data - 请求体数据
     * @returns {Promise<Object>} 响应数据
     */
    async post(url, data = {}) {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        return await response.json();
    }
};

// 导出工具函数
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        formatNumber,
        formatPercent,
        formatDateTime,
        getDateRange,
        getOEEColorClass,
        getYieldColorClass,
        getHealthColorClass,
        debounce,
        throttle,
        showNotification,
        requestNotificationPermission,
        downloadCSV,
        Storage,
        HTTP
    };
}
