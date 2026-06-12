"""
WebSocket消费者 - 实时数据推送
支持设备/产线订阅、实时数据推送、异常告警
每5秒自动推送最新生产数据
"""
import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from datetime import datetime, timedelta
from typing import Set, Dict

logger = logging.getLogger(__name__)


class RealtimeDataConsumer(AsyncWebsocketConsumer):
    """
    实时数据WebSocket消费者
    
    功能:
    - 支持客户端订阅指定设备、产线的数据
    - 每5秒推送最新生产数据
    - 处理设备连接、断开、重连逻辑
    - 推送实时良率、OEE数据和异常告警
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 订阅的设备ID集合
        self.subscribed_devices: Set[int] = set()
        # 订阅的产线ID集合
        self.subscribed_lines: Set[int] = set()
        # 房间名称
        self.room_group_name: str = ''
        # 客户端唯一标识
        self.client_id: str = ''
    
    async def connect(self):
        """
        WebSocket连接建立时的处理
        
        流程:
        1. 生成客户端ID
        2. 加入默认房间组
        3. 接受连接
        4. 发送欢迎消息和当前时间
        """
        try:
            # 从URL参数获取房间名称,默认为'general'
            self.room_name = self.scope['url_route']['kwargs'].get('room', 'general')
            self.room_group_name = f'realtime_{self.room_name}'
            
            # 生成客户端唯一标识
            self.client_id = f"{self.room_name}_{id(self)}"
            
            # 加入房间组
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
            
            # 接受WebSocket连接
            await self.accept()
            
            logger.info(f"客户端 {self.client_id} 已连接")
            
            # 发送欢迎消息
            await self.send(text_data=json.dumps({
                'type': 'connection_established',
                'client_id': self.client_id,
                'message': '已连接到MES实时监控平台',
                'timestamp': datetime.now().isoformat(),
                'push_interval': 5,  # 推送间隔(秒)
            }))
            
            # 发送当前订阅状态
            await self._send_subscription_status()
            
        except Exception as e:
            logger.error(f"连接建立失败: {str(e)}", exc_info=True)
            await self.close(code=1011)  # 内部错误
    
    async def disconnect(self, close_code):
        """
        WebSocket连接断开时的处理
        
        Args:
            close_code: 关闭代码
        """
        try:
            # 离开房间组
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
            
            # 清空订阅信息
            self.subscribed_devices.clear()
            self.subscribed_lines.clear()
            
            logger.info(f"客户端 {self.client_id} 已断开 (code={close_code})")
            
        except Exception as e:
            logger.error(f"断开连接失败: {str(e)}", exc_info=True)
    
    async def receive(self, text_data=None, bytes_data=None):
        """
        接收并处理客户端发送的消息
        
        Args:
            text_data: 文本消息
            bytes_data: 二进制消息
        """
        try:
            if text_data:
                data = json.loads(text_data)
            else:
                data = json.loads(bytes_data.decode('utf-8'))
            
            # 获取消息类型
            message_type = data.get('type', '')
            
            logger.debug(f"收到消息: type={message_type}, client={self.client_id}")
            
            # 根据消息类型分发处理
            if message_type == 'subscribe_device':
                await self._handle_subscribe_device(data)
            
            elif message_type == 'unsubscribe_device':
                await self._handle_unsubscribe_device(data)
            
            elif message_type == 'subscribe_line':
                await self._handle_subscribe_line(data)
            
            elif message_type == 'unsubscribe_line':
                await self._handle_unsubscribe_line(data)
            
            elif message_type == 'get_current_data':
                await self._handle_get_current_data()
            
            elif message_type == 'ping':
                # 心跳检测
                await self._handle_ping()
            
            else:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'message': f'未知的消息类型: {message_type}'
                }))
        
        except json.JSONDecodeError as e:
            logger.warning(f"JSON解析失败: {str(e)}")
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': '消息格式错误,请使用JSON格式'
            }))
        
        except Exception as e:
            logger.error(f"消息处理失败: {str(e)}", exc_info=True)
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': f'消息处理失败: {str(e)}'
            }))
    
    async def _handle_subscribe_device(self, data: dict):
        """处理设备订阅请求"""
        device_id = data.get('device_id')
        
        if not device_id:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': '请提供设备ID(device_id)'
            }))
            return
        
        # 添加到订阅集合
        self.subscribed_devices.add(int(device_id))
        
        logger.info(f"客户端 {self.client_id} 订阅设备: {device_id}")
        
        # 发送确认消息
        await self.send(text_data=json.dumps({
            'type': 'subscribed',
            'subscription_type': 'device',
            'device_id': device_id,
            'message': f'已订阅设备 {device_id}',
            'total_subscriptions': len(self.subscribed_devices)
        }))
        
        # 立即推送该设备的最新数据
        await self._push_device_data(device_id)
    
    async def _handle_unsubscribe_device(self, data: dict):
        """处理设备取消订阅请求"""
        device_id = data.get('device_id')
        
        if device_id and int(device_id) in self.subscribed_devices:
            self.subscribed_devices.remove(int(device_id))
            
            logger.info(f"客户端 {self.client_id} 取消订阅设备: {device_id}")
            
            await self.send(text_data=json.dumps({
                'type': 'unsubscribed',
                'subscription_type': 'device',
                'device_id': device_id,
                'message': f'已取消订阅设备 {device_id}'
            }))
    
    async def _handle_subscribe_line(self, data: dict):
        """处理产线订阅请求"""
        line_id = data.get('line_id')
        
        if not line_id:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': '请提供产线ID(line_id)'
            }))
            return
        
        # 添加到订阅集合
        self.subscribed_lines.add(int(line_id))
        
        logger.info(f"客户端 {self.client_id} 订阅产线: {line_id}")
        
        # 发送确认消息
        await self.send(text_data=json.dumps({
            'type': 'subscribed',
            'subscription_type': 'line',
            'line_id': line_id,
            'message': f'已订阅产线 {line_id}',
            'total_subscriptions': len(self.subscribed_lines)
        }))
        
        # 立即推送该产线的最新数据
        await self._push_line_data(line_id)
    
    async def _handle_unsubscribe_line(self, data: dict):
        """处理产线取消订阅请求"""
        line_id = data.get('line_id')
        
        if line_id and int(line_id) in self.subscribed_lines:
            self.subscribed_lines.remove(int(line_id))
            
            logger.info(f"客户端 {self.client_id} 取消订阅产线: {line_id}")
            
            await self.send(text_data=json.dumps({
                'type': 'unsubscribed',
                'subscription_type': 'line',
                'line_id': line_id,
                'message': f'已取消订阅产线 {line_id}'
            }))
    
    async def _handle_get_current_data(self):
        """处理获取当前数据请求"""
        await self._push_latest_data()
    
    async def _handle_ping(self):
        """处理心跳检测"""
        await self.send(text_data=json.dumps({
            'type': 'pong',
            'timestamp': datetime.now().isoformat()
        }))
    
    async def _send_subscription_status(self):
        """发送当前订阅状态"""
        await self.send(text_data=json.dumps({
            'type': 'subscription_status',
            'devices': list(self.subscribed_devices),
            'lines': list(self.subscribed_lines),
            'total_devices': len(self.subscribed_devices),
            'total_lines': len(self.subscribed_lines)
        }))
    
    async def _push_device_data(self, device_id: int):
        """推送指定设备的最新数据"""
        try:
            # 从数据库查询设备最新数据
            device_data = await self._get_device_latest_data(device_id)
            
            if device_data:
                await self.send(text_data=json.dumps({
                    'type': 'device_data',
                    'device_id': device_id,
                    'data': device_data,
                    'timestamp': datetime.now().isoformat()
                }))
        except Exception as e:
            logger.error(f"推送设备数据失败: {str(e)}")
    
    async def _push_line_data(self, line_id: int):
        """推送指定产线的最新数据"""
        try:
            # 从数据库查询产线最新数据
            line_data = await self._get_line_latest_data(line_id)
            
            if line_data:
                await self.send(text_data=json.dumps({
                    'type': 'line_data',
                    'line_id': line_id,
                    'data': line_data,
                    'timestamp': datetime.now().isoformat()
                }))
        except Exception as e:
            logger.error(f"推送产线数据失败: {str(e)}")
    
    async def _push_latest_data(self):
        """推送最新的综合数据(设备状态、OEE、良率等)"""
        try:
            # 获取所有订阅设备和产线的最新数据
            all_data = {
                'devices': [],
                'lines': [],
                'alerts': []
            }
            
            # 获取订阅设备的最新数据
            for device_id in self.subscribed_devices:
                device_data = await self._get_device_latest_data(device_id)
                if device_data:
                    all_data['devices'].append(device_data)
            
            # 获取订阅产线的最新数据
            for line_id in self.subscribed_lines:
                line_data = await self._get_line_latest_data(line_id)
                if line_data:
                    all_data['lines'].append(line_data)
            
            # 获取最近的告警
            recent_alerts = await self._get_recent_alerts()
            all_data['alerts'] = recent_alerts
            
            # 推送数据
            await self.send(text_data=json.dumps({
                'type': 'latest_data',
                'data': all_data,
                'timestamp': datetime.now().isoformat()
            }))
            
        except Exception as e:
            logger.error(f"推送最新数据失败: {str(e)}")
    
    # ========== 接收来自Channel Layer的消息 ==========
    
    async def realtime_data(self, event):
        """
        接收并推送实时数据
        
        此方法由Channel Layer调用,用于广播实时数据
        """
        try:
            data = event.get('data', {})
            device_id = data.get('device_id')
            line_id = data.get('line_id')
            
            # 如果客户端订阅了该设备或产线,则推送数据
            should_push = (
                not self.subscribed_devices and not self.subscribed_lines or  # 未订阅任何内容,推送所有
                (device_id and int(device_id) in self.subscribed_devices) or  # 订阅了该设备
                (line_id and int(line_id) in self.subscribed_lines)  # 订阅了该产线
            )
            
            if should_push:
                await self.send(text_data=json.dumps({
                    'type': 'realtime_data',
                    'data': data,
                    'timestamp': event.get('timestamp', datetime.now().isoformat())
                }))
        
        except Exception as e:
            logger.error(f"推送实时数据失败: {str(e)}")
    
    async def alert_notification(self, event):
        """
        接收并推送告警通知
        
        此方法由Channel Layer调用,用于广播告警信息
        """
        try:
            alert_data = {
                'type': 'alert',
                'level': event.get('level', 'info'),
                'message': event.get('message', ''),
                'device_id': event.get('device_id'),
                'line_id': event.get('line_id'),
                'alert_type': event.get('alert_type', 'general'),
                'timestamp': event.get('timestamp', datetime.now().isoformat())
            }
            
            await self.send(text_data=json.dumps(alert_data))
            
        except Exception as e:
            logger.error(f"推送告警通知失败: {str(e)}")
    
    async def oee_update(self, event):
        """
        接收并推送OEE更新数据
        """
        try:
            await self.send(text_data=json.dumps({
                'type': 'oee_update',
                'device_id': event.get('device_id'),
                'oee': event.get('oee'),
                'availability': event.get('availability'),
                'performance': event.get('performance'),
                'quality_rate': event.get('quality_rate'),
                'timestamp': event.get('timestamp', datetime.now().isoformat())
            }))
        except Exception as e:
            logger.error(f"推送OEE更新失败: {str(e)}")
    
    async def yield_update(self, event):
        """
        接收并推送良率更新数据
        """
        try:
            await self.send(text_data=json.dumps({
                'type': 'yield_update',
                'device_id': event.get('device_id'),
                'product_id': event.get('product_id'),
                'good_count': event.get('good_count'),
                'bad_count': event.get('bad_count'),
                'yield_rate': event.get('yield_rate'),
                'timestamp': event.get('timestamp', datetime.now().isoformat())
            }))
        except Exception as e:
            logger.error(f"推送良率更新失败: {str(e)}")
    
    # ========== 数据库查询方法(使用database_sync_to_async) ==========
    
    @database_sync_to_async
    def _get_device_latest_data(self, device_id: int) -> dict:
        """从数据库获取设备最新数据"""
        from apps.devices.models import Device, DevicePerformanceStats
        from apps.production_data.models import TestRecord
        
        try:
            # 获取设备基本信息
            device = Device.objects.filter(id=device_id).first()
            if not device:
                return None
            
            # 获取设备性能统计
            stats = DevicePerformanceStats.objects.filter(
                device_id=device_id,
                stats_date=datetime.now().date()
            ).order_by('-last_update').first()
            
            # 获取最新测试记录
            latest_record = TestRecord.objects.filter(
                device_id=device_id
            ).order_by('-tested_at').first()
            
            return {
                'device_id': device.id,
                'device_code': device.device_code,
                'device_name': device.device_name,
                'status': stats.status if stats else 'unknown',
                'oee_avg': stats.oee_avg if stats else None,
                'yield_avg': stats.yield_avg if stats else None,
                'health_score': stats.health_score if stats else None,
                'latest_oee': latest_record.oee if latest_record else None,
                'latest_yield': latest_record.quality_rate if latest_record else None,
                'last_update': stats.last_update.isoformat() if stats and stats.last_update else None,
            }
        
        except Exception as e:
            logger.error(f"查询设备数据失败: {str(e)}")
            return None
    
    @database_sync_to_async
    def _get_line_latest_data(self, line_id: int) -> dict:
        """从数据库获取产线最新数据"""
        from apps.production_data.models import ProductionLine, TestRecord
        from django.db.models import Avg, Sum
        
        try:
            # 获取产线基本信息
            from apps.production_data.models import ProductionLine
            line = ProductionLine.objects.filter(id=line_id).first()
            if not line:
                return None
            
            # 获取今日统计数据
            today = datetime.now().date()
            today_start = datetime.combine(today, datetime.min.time())
            
            stats = TestRecord.objects.filter(
                production_line_id=line_id,
                tested_at__gte=today_start
            ).aggregate(
                avg_oee=Avg('oee'),
                avg_yield=Avg('quality_rate'),
                total_good=Sum('good_count'),
                total_bad=Sum('bad_count'),
                total_count=Sum('total_count')
            )
            
            return {
                'line_id': line.id,
                'line_code': line.line_code,
                'line_name': line.line_name,
                'avg_oee': round(stats['avg_oee'], 2) if stats['avg_oee'] else None,
                'avg_yield': round(stats['avg_yield'], 2) if stats['avg_yield'] else None,
                'total_good': stats['total_good'] or 0,
                'total_bad': stats['total_bad'] or 0,
                'total_count': stats['total_count'] or 0,
                'last_update': datetime.now().isoformat(),
            }
        
        except Exception as e:
            logger.error(f"查询产线数据失败: {str(e)}")
            return None
    
    @database_sync_to_async
    def _get_recent_alerts(self, limit: int = 10) -> list:
        """获取最近的告警信息"""
        # TODO: 实现告警表查询
        # 这里暂时返回空列表
        return []


class AlertConsumer(AsyncWebsocketConsumer):
    """告警WebSocket消费者"""
    
    async def connect(self):
        """连接建立"""
        self.room_group_name = 'alerts'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        """连接断开"""
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def alert_message(self, event):
        """推送告警消息"""
        await self.send(text_data=json.dumps(event['data']))
