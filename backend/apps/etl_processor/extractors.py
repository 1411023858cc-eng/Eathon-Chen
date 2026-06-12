"""
ETL处理器 - 数据抽取、转换、加载
"""
import csv
import logging
from datetime import datetime
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class BaseExtractor(ABC):
    """数据抽取器基类"""
    
    @abstractmethod
    def extract(self):
        """抽取数据"""
        pass


class CSVExtractor(BaseExtractor):
    """CSV文件抽取器"""
    
    def __init__(self, file_path):
        self.file_path = file_path
    
    def extract(self):
        """从CSV文件抽取数据"""
        data = []
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    data.append(row)
            logger.info(f"成功从 {self.file_path} 抽取 {len(data)} 条记录")
        except Exception as e:
            logger.error(f"CSV抽取失败: {str(e)}")
            raise
        
        return data


class BaseTransformer(ABC):
    """数据转换器基类"""
    
    @abstractmethod
    def transform(self, data):
        """转换数据"""
        pass


class TestRecordTransformer(BaseTransformer):
    """测试记录数据转换器"""
    
    def transform(self, data):
        """转换测试记录数据"""
        transformed = []
        
        for record in data:
            try:
                # 数据清洗和格式化
                cleaned = {
                    'device_code': record.get('device_code', '').strip(),
                    'product_batch': record.get('batch', '').strip(),
                    'test_result': self._normalize_result(record.get('result', '')),
                    'tested_at': self._parse_datetime(record.get('test_time', '')),
                    'parameters': self._extract_parameters(record),
                }
                
                # 验证必要字段
                if not cleaned['device_code'] or not cleaned['tested_at']:
                    logger.warning(f"跳过无效记录: {record}")
                    continue
                
                transformed.append(cleaned)
                
            except Exception as e:
                logger.error(f"转换记录失败: {str(e)}, 原始数据: {record}")
                continue
        
        logger.info(f"成功转换 {len(transformed)} 条记录")
        return transformed
    
    def _normalize_result(self, result):
        """标准化测试结果"""
        result_lower = result.lower().strip()
        if result_lower in ['pass', 'ok', '合格', '通过']:
            return 'pass'
        elif result_lower in ['fail', 'ng', '不合格', '失败']:
            return 'fail'
        return 'pending'
    
    def _parse_datetime(self, dt_str):
        """解析日期时间字符串"""
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y/%m/%d %H:%M:%S',
            '%Y-%m-%dT%H:%M:%S',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(dt_str, fmt)
            except ValueError:
                continue
        
        return None
    
    def _extract_parameters(self, record):
        """提取测试参数"""
        parameters = []
        
        # 假设CSV中有 voltage, current, temperature, pressure 列
        param_fields = {
            'voltage': ('V', 210, 230),
            'current': ('A', 8, 12),
            'temperature': ('°C', 35, 55),
            'pressure': ('MPa', 1.2, 1.8),
        }
        
        for param_name, (unit, min_val, max_val) in param_fields.items():
            if param_name in record:
                try:
                    value = float(record[param_name])
                    parameters.append({
                        'name': param_name,
                        'value': value,
                        'unit': unit,
                        'min': min_val,
                        'max': max_val,
                    })
                except (ValueError, TypeError):
                    continue
        
        return parameters


class BaseLoader(ABC):
    """数据加载器基类"""
    
    @abstractmethod
    def load(self, data):
        """加载数据到数据库"""
        pass


class TestRecordLoader(BaseLoader):
    """测试记录加载器"""
    
    def load(self, data):
        """加载测试记录到数据库"""
        from apps.devices.models import Device
        from apps.production_data.models import TestRecord, TestParameter
        
        success_count = 0
        error_count = 0
        
        for record in data:
            try:
                # 查找或创建设备
                device, _ = Device.objects.get_or_create(
                    device_code=record['device_code'],
                    defaults={
                        'device_name': f"设备-{record['device_code']}",
                    }
                )
                
                # 创建测试记录
                test_record = TestRecord.objects.create(
                    device=device,
                    product_batch=record['product_batch'],
                    test_result=record['test_result'],
                    tested_at=record['tested_at'],
                )
                
                # 创建测试参数
                for param in record.get('parameters', []):
                    TestParameter.objects.create(
                        test_record=test_record,
                        parameter_name=param['name'],
                        parameter_value=param['value'],
                        unit=param['unit'],
                        standard_min=param['min'],
                        standard_max=param['max'],
                    )
                
                success_count += 1
                
            except Exception as e:
                logger.error(f"加载记录失败: {str(e)}")
                error_count += 1
                continue
        
        logger.info(f"加载完成: 成功 {success_count}, 失败 {error_count}")
        return {'success': success_count, 'errors': error_count}
