"""
实时数据推送服务
支持定时推送、设备状态更新、异常告警等
"""
import logging
import asyncio
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class RealtimeService:
    """
    实时数据推送服务
    
    功能:
    - 推送实时生产数据到WebSocket客户端
    - 推送设备状态更新
    - 推送OEE和良率数据
    - 推送异常告警信息
    - 支持按房间/设备/产线推送
    """
    
    @staticmethod
    def push_realtime_data(room: str = 'general', data: Dict[str, Any] = None):
        """
        推送实时数据到指定房间
        
        Args:
            room: 房间名称(默认'general')
            data: 数据字典,包含设备ID、产线ID等信息
        """
        try:
            channel_layer = get_channel_layer()
            
            async_to_sync(channel_layer.group_send)(
                f'realtime_{room}',
                {
                    'type': 'realtime_data',
                    'data': data or {},
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            logger.debug(f"已推送实时数据到房间 realtime_{room}")
        
        except Exception as e:
            logger.error(f"推送实时数据失败: {str(e)}", exc_info=True)
    
    @staticmethod
    def push_oee_update(device_id: int, oee: float, availability: float = None,
                       performance: float = None, quality_rate: float = None):
        """
        推送OEE更新数据
        
        Args:
            device_id: 设备ID
            oee: OEE值(0-100)
            availability: 可用率(可选)
            performance: 性能率(可选)
            quality_rate: 质量率(可选)
        """
        try:
            channel_layer = get_channel_layer()
            
            async_to_sync(channel_layer.group_send)(
                'realtime_general',  # 推送到通用房间
                {
                    'type': 'oee_update',
                    'device_id': device_id,
                    'oee': round(oee, 2),
                    'availability': round(availability, 2) if availability else None,
                    'performance': round(performance, 2) if performance else None,
                    'quality_rate': round(quality_rate, 2) if quality_rate else None,
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            logger.info(f"已推送OEE更新: device={device_id}, oee={oee}")
        
        except Exception as e:
            logger.error(f"推送OEE更新失败: {str(e)}")
    
    @staticmethod
    def push_yield_update(device_id: int, product_id: int, good_count: int,
                         bad_count: int, yield_rate: float):
        """
        推送良率更新数据
        
        Args:
            device_id: 设备ID
            product_id: 产品ID
            good_count: 良品数
            bad_count: 不良品数
            yield_rate: 良率(0-100)
        """
        try:
            channel_layer = get_channel_layer()
            
            async_to_sync(channel_layer.group_send)(
                'realtime_general',
                {
                    'type': 'yield_update',
                    'device_id': device_id,
                    'product_id': product_id,
                    'good_count': good_count,
                    'bad_count': bad_count,
                    'yield_rate': round(yield_rate, 2),
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            logger.info(f"已推送良率更新: device={device_id}, yield={yield_rate}%")
        
        except Exception as e:
            logger.error(f"推送良率更新失败: {str(e)}")
    
    @staticmethod
    def push_alert(level: str = 'info', message: str = '', 
                   device_id: int = None, line_id: int = None,
                   alert_type: str = 'general', related_batch: str = ''):
        """
        推送告警通知
        
        Args:
            level: 告警级别 (info/warning/critical/error)
            message: 告警信息
            device_id: 相关设备ID(可选)
            line_id: 相关产线ID(可选)
            alert_type: 告警类型 (general/oee/yield/device/spc)
            related_batch: 相关批次号(可选)
        """
        try:
            channel_layer = get_channel_layer()
            
            alert_data = {
                'type': 'alert_notification',
                'level': level,
                'message': message,
                'device_id': device_id,
                'line_id': line_id,
                'alert_type': alert_type,
                'related_batch': related_batch,
                'timestamp': datetime.now().isoformat()
            }
            
            # 推送到实时数据房间
            async_to_sync(channel_layer.group_send)(
                'realtime_general',
                alert_data
            )
            
            # 推送到告警专用通道
            async_to_sync(channel_layer.group_send)(
                'alerts',
                {
                    'type': 'alert_message',
                    'data': alert_data
                }
            )
            
            logger.warning(f"已推送告警: level={level}, message={message}")
        
        except Exception as e:
            logger.error(f"推送告警失败: {str(e)}", exc_info=True)
    
    @staticmethod
    def push_device_update(device_id: int, status: str, data: Dict[str, Any] = None):
        """
        推送设备状态更新
        
        Args:
            device_id: 设备ID
            status: 设备状态 (running/stopped/error/idle/maintenance/setup)
            data: 附加数据(可选)
        """
        try:
            RealtimeService.push_realtime_data(
                room='general',
                data={
                    'type': 'device_update',
                    'device_id': device_id,
                    'status': status,
                    'data': data or {}
                }
            )
            
            logger.info(f"已推送设备状态更新: device={device_id}, status={status}")
        
        except Exception as e:
            logger.error(f"推送设备状态更新失败: {str(e)}")
    
    @staticmethod
    def push_batch_complete(device_id: int, product_id: int, batch_no: str,
                           good_count: int, bad_count: int, oee: float):
        """
        推送批次完成通知
        
        Args:
            device_id: 设备ID
            product_id: 产品ID
            batch_no: 批次号
            good_count: 良品数
            bad_count: 不良品数
            oee: OEE值
        """
        try:
            yield_rate = round((good_count / (good_count + bad_count)) * 100, 2) if (good_count + bad_count) > 0 else 0
            
            RealtimeService.push_realtime_data(
                room='general',
                data={
                    'type': 'batch_complete',
                    'device_id': device_id,
                    'product_id': product_id,
                    'batch_no': batch_no,
                    'good_count': good_count,
                    'bad_count': bad_count,
                    'yield_rate': yield_rate,
                    'oee': round(oee, 2),
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            logger.info(f"已推送批次完成: batch={batch_no}, yield={yield_rate}%")
        
        except Exception as e:
            logger.error(f"推送批次完成通知失败: {str(e)}")


class PeriodicDataPusher:
    """
    定时数据推送器
    
    功能:
    - 每5秒自动推送最新生产数据
    - 从数据库查询最新数据并广播
    - 支持后台持续运行
    """
    
    def __init__(self, interval_seconds: int = 5):
        """
        初始化定时推送器
        
        Args:
            interval_seconds: 推送间隔(秒),默认5秒
        """
        self.interval_seconds = interval_seconds
        self.running = False
        self.task = None
    
    async def start(self):
        """启动定时推送任务"""
        if self.running:
            logger.warning("定时推送任务已在运行")
            return
        
        self.running = True
        logger.info(f"启动定时数据推送任务,间隔: {self.interval_seconds}秒")
        
        # 创建异步任务
        self.task = asyncio.create_task(self._push_loop())
    
    async def stop(self):
        """停止定时推送任务"""
        if not self.running:
            return
        
        self.running = False
        
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        
        logger.info("定时数据推送任务已停止")
    
    async def _push_loop(self):
        """推送循环"""
        while self.running:
            try:
                # 执行数据推送
                await self._push_latest_data()
                
                # 等待下一个周期
                await asyncio.sleep(self.interval_seconds)
            
            except asyncio.CancelledError:
                logger.info("定时推送任务被取消")
                break
            
            except Exception as e:
                logger.error(f"定时推送循环异常: {str(e)}", exc_info=True)
                # 发生异常后等待一段时间再继续
                await asyncio.sleep(self.interval_seconds)
    
    async def _push_latest_data(self):
        """推送最新的综合数据"""
        try:
            from apps.production_data.models import TestRecord
            from apps.devices.models import DevicePerformanceStats
            from django.db.models import Avg, Count
            from asgiref.sync import sync_to_async
            
            # 使用sync_to_async在异步环境中执行同步数据库查询
            @sync_to_async
            def get_latest_stats():
                """获取最新统计数据"""
                now = datetime.now()
                five_minutes_ago = now - timedelta(minutes=5)
                
                # 获取最近5分钟的平均OEE
                avg_oee = TestRecord.objects.filter(
                    tested_at__gte=five_minutes_ago
                ).aggregate(
                    avg_oee=Avg('oee'),
                    total_records=Count('id')
                )
                
                # 获取当前运行中的设备数量
                running_devices = DevicePerformanceStats.objects.filter(
                    stats_date=now.date(),
                    status='running'
                ).count()
                
                # 获取总设备数量
                total_devices = DevicePerformanceStats.objects.filter(
                    stats_date=now.date()
                ).count()
                
                return {
                    'avg_oee': round(avg_oee['avg_oee'], 2) if avg_oee['avg_oee'] else None,
                    'total_records': avg_oee['total_records'] or 0,
                    'running_devices': running_devices,
                    'total_devices': total_devices,
                    'timestamp': now.isoformat()
                }
            
            # 执行查询
            stats = await get_latest_stats()
            
            # 推送到所有房间
            channel_layer = get_channel_layer()
            
            await channel_layer.group_send(
                'realtime_general',
                {
                    'type': 'realtime_data',
                    'data': {
                        'type': 'periodic_update',
                        'stats': stats
                    },
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            logger.debug(f"已推送定时数据: avg_oee={stats['avg_oee']}, "
                        f"running={stats['running_devices']}/{stats['total_devices']}")
        
        except Exception as e:
            logger.error(f"推送定时数据失败: {str(e)}", exc_info=True)
