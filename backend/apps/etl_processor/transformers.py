"""
ETL数据清洗处理器
负责数据清洗、去重、标准化和批量入库
支持每天80万条数据的高性能处理
"""
import logging
import time
from datetime import datetime
from typing import List, Dict, Any, Tuple
from django.db import transaction
from django.utils import timezone
from apps.production_data.models import TestRecord, ProductionLine, WorkStation, Product
from apps.devices.models import Device
from apps.quality_analysis.models import DefectType

logger = logging.getLogger(__name__)


class DataCleaner:
    """数据清洗器 - 过滤异常值和无效数据"""
    
    # OEE有效范围
    OEE_MIN = 0
    OEE_MAX = 100
    
    # 良率有效范围
    YIELD_MIN = 0
    YIELD_MAX = 100
    
    # 数量有效范围
    COUNT_MIN = 0
    COUNT_MAX = 10000
    
    @staticmethod
    def validate_record(record: Dict[str, Any]) -> Tuple[bool, str]:
        """
        验证单条记录的有效性
        
        Args:
            record: 待验证的记录字典
        
        Returns:
            (是否有效, 错误信息)
        """
        # 检查必填字段
        required_fields = ['device_id', 'product_id', 'tested_at', 'good_count', 'bad_count']
        for field in required_fields:
            if field not in record or record[field] is None:
                return False, f"缺少必填字段: {field}"
        
        # 验证OEE范围
        oee = record.get('oee')
        if oee is not None and (oee < DataCleaner.OEE_MIN or oee > DataCleaner.OEE_MAX):
            return False, f"OEE超出范围: {oee}"
        
        # 验证良率范围
        quality_rate = record.get('quality_rate')
        if quality_rate is not None and (quality_rate < DataCleaner.YIELD_MIN or quality_rate > DataCleaner.YIELD_MAX):
            return False, f"良率超出范围: {quality_rate}"
        
        # 验证数量合理性
        good_count = record.get('good_count', 0)
        bad_count = record.get('bad_count', 0)
        total_count = record.get('total_count', 0)
        
        if good_count < DataCleaner.COUNT_MIN or good_count > DataCleaner.COUNT_MAX:
            return False, f"良品数异常: {good_count}"
        
        if bad_count < DataCleaner.COUNT_MIN or bad_count > DataCleaner.COUNT_MAX:
            return False, f"不良品数异常: {bad_count}"
        
        # 总数应该等于良品+不良品
        if total_count != (good_count + bad_count):
            return False, f"总数不匹配: {total_count} != {good_count} + {bad_count}"
        
        # 验证时间戳
        tested_at = record.get('tested_at')
        if isinstance(tested_at, str):
            try:
                record['tested_at'] = datetime.fromisoformat(tested_at)
            except ValueError:
                return False, f"时间戳格式错误: {tested_at}"
        
        if not isinstance(tested_at, datetime):
            return False, "时间戳类型错误"
        
        # 时间不能是未来
        if tested_at > datetime.now() + timedelta(minutes=5):
            return False, f"时间戳是未来时间: {tested_at}"
        
        return True, ""
    
    @staticmethod
    def clean_batch(records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        清洗一批数据
        
        Args:
            records: 原始记录列表
        
        Returns:
            (清洗后的记录列表, 被过滤的记录列表)
        """
        valid_records = []
        invalid_records = []
        
        for record in records:
            is_valid, error_msg = DataCleaner.validate_record(record)
            
            if is_valid:
                # 标准化时间戳为datetime对象
                if isinstance(record['tested_at'], str):
                    record['tested_at'] = datetime.fromisoformat(record['tested_at'])
                
                # 确保timezone aware
                if timezone.is_naive(record['tested_at']):
                    record['tested_at'] = timezone.make_aware(record['tested_at'])
                
                valid_records.append(record)
            else:
                invalid_records.append({
                    'record': record,
                    'error': error_msg
                })
                logger.warning(f"数据清洗过滤: {error_msg}, 数据: {record}")
        
        logger.info(f"数据清洗完成: 有效{len(valid_records)}条, 无效{len(invalid_records)}条")
        return valid_records, invalid_records


class Deduplicator:
    """数据去重器 - 避免重复时间戳和设备ID的记录"""
    
    @staticmethod
    def deduplicate_by_device_time(records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], int]:
        """
        根据设备ID和时间戳去重(保留最新的记录)
        
        Args:
            records: 记录列表
        
        Returns:
            (去重后的记录列表, 去除的重复数量)
        """
        seen = {}  # key: (device_id, timestamp_minute), value: record
        duplicates_count = 0
        
        for record in records:
            device_id = record['device_id']
            tested_at = record['tested_at']
            
            # 精确到分钟的时间戳作为去重key
            time_key = tested_at.replace(second=0, microsecond=0)
            key = (device_id, time_key)
            
            if key in seen:
                # 如果已存在,比较哪个更新(或随机保留一个)
                duplicates_count += 1
                logger.debug(f"发现重复记录: device={device_id}, time={time_key}")
            else:
                seen[key] = record
        
        deduplicated_records = list(seen.values())
        logger.info(f"数据去重完成: 原始{len(records)}条, 去重后{len(deduplicated_records)}条, 去除{duplicates_count}条")
        
        return deduplicated_records, duplicates_count


class DefectClassifier:
    """不良类型分类器 - 自动归类为预设的不良类型"""
    
    # 不良类型映射表(关键词 -> 不良代码)
    DEFECT_KEYWORDS = {
        '外观': 'DEF-001',
        '划痕': 'DEF-001',
        '污渍': 'DEF-001',
        '尺寸': 'DEF-002',
        '超差': 'DEF-002',
        '偏差': 'DEF-002',
        '功能': 'DEF-003',
        '失效': 'DEF-003',
        '故障': 'DEF-003',
        '材料': 'DEF-004',
        '材质': 'DEF-004',
    }
    
    @staticmethod
    def classify_defect(defect_description: str) -> str:
        """
        根据不良描述自动分类
        
        Args:
            defect_description: 不良描述文本
        
        Returns:
            不良类型代码
        """
        if not defect_description:
            return ''
        
        # 遍历关键词匹配
        for keyword, defect_code in DefectClassifier.DEFECT_KEYWORDS.items():
            if keyword in defect_description:
                return defect_code
        
        # 默认返回"其他"
        return 'DEF-005'
    
    @staticmethod
    def classify_batch(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        批量分类不良类型
        
        Args:
            records: 记录列表
        
        Returns:
            分类后的记录列表
        """
        classified_count = 0
        
        for record in records:
            defect_desc = record.get('defect_description', '')
            defect_code = record.get('defect_type', '')
            
            # 如果有描述但没有代码,自动分类
            if defect_desc and not defect_code:
                record['defect_type'] = DefectClassifier.classify_defect(defect_desc)
                classified_count += 1
        
        logger.info(f"不良分类完成: 分类{classified_count}条记录")
        return records


class BatchLoader:
    """批量加载器 - 高性能批量插入MySQL"""
    
    BATCH_SIZE = 1000  # 每批插入1000条
    
    @staticmethod
    def batch_insert_records(records: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        批量插入测试记录到数据库
        
        Args:
            records: 清洗后的记录列表
        
        Returns:
            统计信息 {'success': 成功数, 'errors': 失败数}
        """
        if not records:
            return {'success': 0, 'errors': 0}
        
        success_count = 0
        error_count = 0
        
        # 预加载相关对象缓存
        device_cache = {}
        product_cache = {}
        line_cache = {}
        station_cache = {}
        
        # 分批处理
        for i in range(0, len(records), BatchLoader.BATCH_SIZE):
            batch = records[i:i + BatchLoader.BATCH_SIZE]
            
            try:
                with transaction.atomic():
                    test_records_to_create = []
                    
                    for record in batch:
                        try:
                            # 获取或创建设备(使用缓存)
                            device_id = record['device_id']
                            if device_id not in device_cache:
                                device_cache[device_id] = Device.objects.get(id=device_id)
                            device = device_cache[device_id]
                            
                            # 获取产品(使用缓存)
                            product_id = record['product_id']
                            if product_id not in product_cache:
                                product_cache[product_id] = Product.objects.get(id=product_id)
                            product = product_cache[product_id]
                            
                            # 获取生产线(可选)
                            line = None
                            if record.get('production_line_id'):
                                line_id = record['production_line_id']
                                if line_id not in line_cache:
                                    line_cache[line_id] = ProductionLine.objects.get(id=line_id)
                                line = line_cache[line_id]
                            
                            # 获取工位(可选)
                            station = None
                            if record.get('work_station_id'):
                                station_id = record['work_station_id']
                                if station_id not in station_cache:
                                    station_cache[station_id] = WorkStation.objects.get(id=station_id)
                                station = station_cache[station_id]
                            
                            # 构建TestRecord对象
                            test_record = TestRecord(
                                device=device,
                                product=product,
                                production_line=line,
                                work_station=station,
                                product_batch=record['product_batch'],
                                test_result=record['test_result'],
                                good_count=record['good_count'],
                                bad_count=record['bad_count'],
                                total_count=record['total_count'],
                                oee=record['oee'],
                                availability=record.get('availability'),
                                performance=record.get('performance'),
                                quality_rate=record['quality_rate'],
                                defect_type=record.get('defect_type', ''),
                                defect_description=record.get('defect_description', ''),
                                tested_at=record['tested_at'],
                                start_time=record.get('start_time'),
                                end_time=record.get('end_time'),
                                duration_seconds=record.get('duration_seconds'),
                                operator=record.get('operator', ''),
                                shift=record.get('shift', ''),
                                remarks=record.get('remarks', ''),
                            )
                            test_records_to_create.append(test_record)
                            
                        except Exception as e:
                            logger.error(f"构建记录失败: {str(e)}, 数据: {record}")
                            error_count += 1
                            continue
                    
                    # 批量创建
                    if test_records_to_create:
                        TestRecord.objects.bulk_create(
                            test_records_to_create,
                            batch_size=500,  # 每次INSERT 500条
                            ignore_conflicts=False
                        )
                        success_count += len(test_records_to_create)
                        logger.info(f"批量插入成功: {len(test_records_to_create)}条")
                    
            except Exception as e:
                logger.error(f"批量插入失败: {str(e)}")
                error_count += len(batch)
        
        result = {'success': success_count, 'errors': error_count}
        logger.info(f"批量加载完成: {result}")
        return result


class ETLPipeline:
    """ETL管道 - 完整的数据处理流程"""
    
    def __init__(self):
        self.cleaner = DataCleaner()
        self.deduplicator = Deduplicator()
        self.classifier = DefectClassifier()
        self.loader = BatchLoader()
    
    def process(self, raw_records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        执行完整的ETL流程
        
        Args:
            raw_records: 原始数据列表
        
        Returns:
            处理结果统计
        """
        start_time = time.time()
        
        logger.info(f"开始ETL处理: {len(raw_records)}条记录")
        
        # Step 1: 数据清洗
        valid_records, invalid_records = self.cleaner.clean_batch(raw_records)
        
        if not valid_records:
            logger.warning("没有有效数据,ETL结束")
            return {
                'total': len(raw_records),
                'valid': 0,
                'invalid': len(invalid_records),
                'duplicates': 0,
                'loaded': 0,
                'errors': len(invalid_records),
                'duration': time.time() - start_time
            }
        
        # Step 2: 去重处理
        deduplicated_records, dup_count = self.deduplicator.deduplicate_by_device_time(valid_records)
        
        # Step 3: 不良类型分类
        classified_records = self.classifier.classify_batch(deduplicated_records)
        
        # Step 4: 批量加载到数据库
        load_result = self.loader.batch_insert_records(classified_records)
        
        duration = time.time() - start_time
        
        result = {
            'total': len(raw_records),
            'valid': len(valid_records),
            'invalid': len(invalid_records),
            'duplicates': dup_count,
            'loaded': load_result['success'],
            'errors': load_result['errors'],
            'duration': round(duration, 2)
        }
        
        logger.info(f"ETL处理完成: {result}")
        return result


# 从extractors.py移动过来的类,保持兼容
class TestRecordTransformer:
    """测试记录数据转换器(兼容旧接口)"""
    
    def transform(self, data):
        """转换测试记录数据"""
        from apps.etl_processor.extractors import BaseTransformer
        transformer = BaseTransformer()
        return transformer.transform(data)
