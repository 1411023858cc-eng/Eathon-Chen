"""
数据模拟服务 - 生成生产测试数据
支持120台设备,每10秒生成一批数据,每天约80万条记录
"""
import random
import time
import logging
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any
from django.db import transaction
from apps.devices.models import Device, DeviceType
from apps.production_data.models import ProductionLine, WorkStation, Product, TestRecord

logger = logging.getLogger(__name__)


class DataSimulationService:
    """数据模拟服务 - 高性能批量数据生成"""
    
    # 预设的不良类型及其概率分布
    DEFECT_TYPES = [
        ('DEF-001', '外观缺陷', 0.35),      # 35%概率
        ('DEF-002', '尺寸超差', 0.25),      # 25%概率
        ('DEF-003', '功能失效', 0.20),      # 20%概率
        ('DEF-004', '材料不良', 0.12),      # 12%概率
        ('DEF-005', '其他', 0.08),          # 8%概率
    ]
    
    # OEE正常范围
    OEE_MIN = 60.0
    OEE_MAX = 95.0
    OEE_MEAN = 82.0
    OEE_STD = 8.0
    
    # 良率正常范围
    YIELD_MIN = 90.0
    YIELD_MAX = 99.5
    YIELD_MEAN = 96.5
    YIELD_STD = 2.0
    
    @staticmethod
    def generate_test_value(mean: float, std_dev: float, min_val: float = None, max_val: float = None) -> float:
        """
        生成符合正态分布的测试值
        
        Args:
            mean: 平均值
            std_dev: 标准差
            min_val: 最小值(可选)
            max_val: 最大值(可选)
        
        Returns:
            生成的测试值
        """
        value = np.random.normal(mean, std_dev)
        if min_val is not None:
            value = max(value, min_val)
        if max_val is not None:
            value = min(value, max_val)
        return round(float(value), 2)
    
    @staticmethod
    def select_defect_type() -> tuple:
        """
        根据概率分布选择不良类型
        
        Returns:
            (defect_code, defect_name) 元组
        """
        rand = random.random()
        cumulative_prob = 0
        
        for code, name, prob in DataSimulationService.DEFECT_TYPES:
            cumulative_prob += prob
            if rand <= cumulative_prob:
                return code, name
        
        return DataSimulationService.DEFECT_TYPES[-1][:2]
    
    @staticmethod
    def generate_single_record(device_id: int, product_id: int, line_id: int = None, 
                               station_id: int = None, timestamp: datetime = None) -> Dict[str, Any]:
        """
        生成单条测试记录数据(不写入数据库)
        
        Args:
            device_id: 设备ID
            product_id: 产品ID
            line_id: 生产线ID(可选)
            station_id: 工位ID(可选)
            timestamp: 时间戳(可选,默认当前时间)
        
        Returns:
            包含所有字段的字典
        """
        if timestamp is None:
            timestamp = datetime.now()
        
        # 决定是否产生不良品 (3-8%不良率)
        defect_rate = random.uniform(0.03, 0.08)
        is_defective = random.random() < defect_rate
        
        # 生成数量数据
        total_count = random.randint(80, 120)  # 每批次80-120件
        
        if is_defective:
            bad_count = random.randint(1, int(total_count * 0.15))  # 不良数不超过15%
            good_count = total_count - bad_count
            test_result = 'fail'
            defect_code, defect_name = DataSimulationService.select_defect_type()
        else:
            good_count = total_count
            bad_count = 0
            test_result = 'pass'
            defect_code = ''
            defect_name = ''
        
        # 计算质量率
        quality_rate = round((good_count / total_count) * 100, 2) if total_count > 0 else 0
        
        # 生成OEE三要素
        availability = DataSimulationService.generate_test_value(
            mean=92, std_dev=4, min_val=85, max_val=98
        )
        performance = DataSimulationService.generate_test_value(
            mean=90, std_dev=5, min_val=80, max_val=97
        )
        
        # 计算OEE = 可用率 × 性能率 × 质量率 / 10000
        oee = round((availability * performance * quality_rate) / 10000, 2)
        
        # 确保OEE在合理范围内
        oee = max(DataSimulationService.OEE_MIN, min(DataSimulationService.OEE_MAX, oee))
        
        # 生成批次号
        batch_no = f"BATCH-{timestamp.strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
        
        # 操作员和班次
        operators = ['张三', '李四', '王五', '赵六', '钱七']
        shifts = ['早班', '中班', '晚班']
        hour = timestamp.hour
        if 6 <= hour < 14:
            shift = '早班'
        elif 14 <= hour < 22:
            shift = '中班'
        else:
            shift = '晚班'
        
        record = {
            'device_id': device_id,
            'product_id': product_id,
            'production_line_id': line_id,
            'work_station_id': station_id,
            'product_batch': batch_no,
            'test_result': test_result,
            'good_count': good_count,
            'bad_count': bad_count,
            'total_count': total_count,
            'oee': oee,
            'availability': availability,
            'performance': performance,
            'quality_rate': quality_rate,
            'defect_type': defect_code,
            'defect_description': defect_name,
            'tested_at': timestamp,
            'start_time': timestamp - timedelta(seconds=random.randint(30, 120)),
            'end_time': timestamp,
            'duration_seconds': random.randint(30, 120),
            'operator': random.choice(operators),
            'shift': shift,
            'remarks': '模拟数据',
        }
        
        return record
    
    @staticmethod
    def generate_batch_records(batch_size: int = 120, timestamp: datetime = None) -> List[Dict[str, Any]]:
        """
        生成一批测试记录(120台设备)
        
        Args:
            batch_size: 批次大小(设备数量)
            timestamp: 时间戳
        
        Returns:
            记录列表
        """
        if timestamp is None:
            timestamp = datetime.now()
        
        # 获取所有在线设备
        devices = list(Device.objects.filter(status='online', is_active=True).values_list('id', flat=True))
        
        if not devices:
            logger.warning("没有在线设备,无法生成数据")
            return []
        
        # 如果设备不足120台,循环使用
        if len(devices) < batch_size:
            devices = devices * (batch_size // len(devices) + 1)
            devices = devices[:batch_size]
        
        # 获取产品和产线信息
        products = list(Product.objects.filter(is_active=True).values_list('id', flat=True))
        lines = list(ProductionLine.objects.filter(is_active=True).values_list('id', flat=True))
        stations = list(WorkStation.objects.filter(is_active=True).values_list('id', flat=True))
        
        if not products:
            logger.warning("没有可用产品")
            return []
        
        records = []
        for i, device_id in enumerate(devices):
            # 轮询选择产品和产线
            product_id = products[i % len(products)]
            line_id = lines[i % len(lines)] if lines else None
            station_id = stations[i % len(stations)] if stations else None
            
            # 每台设备的时间略有差异(±5秒)
            record_timestamp = timestamp + timedelta(seconds=random.randint(-5, 5))
            
            record = DataSimulationService.generate_single_record(
                device_id=device_id,
                product_id=product_id,
                line_id=line_id,
                station_id=station_id,
                timestamp=record_timestamp
            )
            records.append(record)
        
        logger.info(f"生成 {len(records)} 条模拟数据")
        return records
