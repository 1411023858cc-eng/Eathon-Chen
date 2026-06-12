"""
Celery异步任务 - 数据模拟和ETL处理
支持分布式部署和高并发处理
"""
import logging
from celery import shared_task
from datetime import datetime
from apps.data_simulation.services import DataSimulationService
from apps.etl_processor.transformers import ETLPipeline

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def generate_and_load_batch(self, batch_size: int = 120, timestamp_str: str = None):
    """
    异步生成并加载一批数据
    
    Args:
        batch_size: 批次大小
        timestamp_str: 时间戳字符串(ISO格式)
    
    Returns:
        处理结果统计
    """
    try:
        # 解析时间戳
        if timestamp_str:
            timestamp = datetime.fromisoformat(timestamp_str)
        else:
            from django.utils import timezone
            timestamp = timezone.now()
        
        logger.info(f"开始异步任务: 生成{batch_size}条数据")
        
        # 生成数据
        raw_records = DataSimulationService.generate_batch_records(
            batch_size=batch_size,
            timestamp=timestamp
        )
        
        if not raw_records:
            logger.warning("未生成数据")
            return {'status': 'no_data', 'count': 0}
        
        # ETL处理
        etl_pipeline = ETLPipeline()
        result = etl_pipeline.process(raw_records)
        
        logger.info(f"异步任务完成: {result}")
        
        return {
            'status': 'success',
            'result': result
        }
    
    except Exception as exc:
        logger.error(f"异步任务失败: {str(exc)}", exc_info=True)
        raise self.retry(exc=exc)


@shared_task(bind=True)
def schedule_periodic_generation(self, interval_seconds: int = 10, batch_size: int = 120):
    """
    定时调度任务 - 每隔指定时间生成一批数据
    
    Args:
        interval_seconds: 间隔秒数
        batch_size: 批次大小
    
    Returns:
        调度结果
    """
    from django.utils import timezone
    from datetime import timedelta
    
    try:
        # 生成当前批次
        timestamp = timezone.now()
        
        # 触发异步任务
        generate_and_load_batch.delay(
            batch_size=batch_size,
            timestamp_str=timestamp.isoformat()
        )
        
        # 调度下一次执行
        next_run = timezone.now() + timedelta(seconds=interval_seconds)
        
        logger.info(f"调度下一次执行: {next_run}")
        
        return {
            'status': 'scheduled',
            'next_run': next_run.isoformat()
        }
    
    except Exception as exc:
        logger.error(f"调度任务失败: {str(exc)}", exc_info=True)
        raise self.retry(exc=exc)


# Celery Beat定时任务配置示例
# 在settings.py中添加:
"""
CELERY_BEAT_SCHEDULE = {
    'generate-data-every-10-seconds': {
        'task': 'apps.data_simulation.tasks.schedule_periodic_generation',
        'schedule': 10.0,  # 每10秒
        'args': (10, 120),  # interval_seconds, batch_size
    },
}
"""
