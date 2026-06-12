"""
数据模拟定时任务
支持后台持续运行,每10秒生成一批数据(120台设备)
每天约生成864,000条记录
"""
import time
import logging
import signal
import sys
from datetime import datetime
from typing import Optional
from django.utils import timezone
from apps.data_simulation.services import DataSimulationService
from apps.etl_processor.transformers import ETLPipeline

logger = logging.getLogger(__name__)


class DataSimulationTask:
    """数据模拟定时任务 - 后台运行"""
    
    def __init__(self, interval_seconds: int = 10, batch_size: int = 120):
        """
        初始化任务
        
        Args:
            interval_seconds: 生成间隔(秒),默认10秒
            batch_size: 每批设备数量,默认120台
        """
        self.interval_seconds = interval_seconds
        self.batch_size = batch_size
        self.running = False
        self.total_generated = 0
        self.total_loaded = 0
        self.start_time = None
        self.etl_pipeline = ETLPipeline()
        
        # 注册信号处理器(优雅退出)
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """处理中断信号,优雅退出"""
        logger.info(f"收到信号 {signum},准备退出...")
        self.stop()
    
    def start(self):
        """启动定时任务"""
        self.running = True
        self.start_time = datetime.now()
        
        logger.info("=" * 60)
        logger.info("数据模拟任务启动")
        logger.info(f"  - 设备数量: {self.batch_size}台")
        logger.info(f"  - 生成间隔: {self.interval_seconds}秒")
        logger.info(f"  - 预计日产量: {self.batch_size * (86400 // self.interval_seconds)}条")
        logger.info("=" * 60)
        
        try:
            while self.running:
                cycle_start = time.time()
                
                # 生成数据
                timestamp = timezone.now()
                raw_records = DataSimulationService.generate_batch_records(
                    batch_size=self.batch_size,
                    timestamp=timestamp
                )
                
                if not raw_records:
                    logger.warning("未生成数据,等待下一个周期")
                    time.sleep(self.interval_seconds)
                    continue
                
                self.total_generated += len(raw_records)
                
                # ETL处理
                etl_result = self.etl_pipeline.process(raw_records)
                self.total_loaded += etl_result['loaded']
                
                # 统计信息
                cycle_duration = time.time() - cycle_start
                uptime = datetime.now() - self.start_time
                
                logger.info(
                    f"[{datetime.now().strftime('%H:%M:%S')}] "
                    f"生成:{etl_result['total']} | "
                    f"有效:{etl_result['valid']} | "
                    f"入库:{etl_result['loaded']} | "
                    f"耗时:{cycle_duration:.2f}s | "
                    f"累计:{self.total_loaded}条 | "
                    f"运行:{uptime}"
                )
                
                # 计算下次执行时间(确保固定间隔)
                sleep_time = max(0, self.interval_seconds - cycle_duration)
                if sleep_time > 0:
                    time.sleep(sleep_time)
        
        except Exception as e:
            logger.error(f"任务异常: {str(e)}", exc_info=True)
        finally:
            self._print_summary()
    
    def stop(self):
        """停止定时任务"""
        logger.info("正在停止数据模拟任务...")
        self.running = False
    
    def _print_summary(self):
        """打印运行总结"""
        if self.start_time:
            uptime = datetime.now() - self.start_time
            logger.info("=" * 60)
            logger.info("数据模拟任务结束")
            logger.info(f"  - 运行时长: {uptime}")
            logger.info(f"  - 总生成数: {self.total_generated}")
            logger.info(f"  - 总入库数: {self.total_loaded}")
            if uptime.total_seconds() > 0:
                avg_rate = self.total_loaded / uptime.total_seconds()
                logger.info(f"  - 平均速率: {avg_rate:.1f}条/秒")
                logger.info(f"  - 预计日产量: {avg_rate * 86400:.0f}条")
            logger.info("=" * 60)


def run_simulation_daemon(interval_seconds: int = 10, batch_size: int = 120):
    """
    以守护进程方式运行数据模拟
    
    Args:
        interval_seconds: 生成间隔
        batch_size: 批次大小
    """
    task = DataSimulationTask(interval_seconds, batch_size)
    task.start()


if __name__ == '__main__':
    # 需要在Django环境中运行
    # python manage.py shell < scripts/run_data_simulation.py
    
    import os
    import django
    
    # 设置Django环境
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mes_platform.settings.development')
    django.setup()
    
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('data_simulation.log', encoding='utf-8')
        ]
    )
    
    # 启动任务
    run_simulation_daemon(interval_seconds=10, batch_size=120)
