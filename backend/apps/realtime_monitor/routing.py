"""
WebSocket路由配置
支持实时数据、告警推送等WebSocket连接
"""
from django.urls import re_path, path
from . import consumers

websocket_urlpatterns = [
    # 实时数据监控 (支持设备/产线订阅)
    # 用法: ws://localhost:8000/ws/realtime/general/
    #       ws://localhost:8000/ws/realtime/production_line_1/
    re_path(r'ws/realtime/(?P<room>[\w-]+)/$', consumers.RealtimeDataConsumer.as_asgi()),
    
    # 告警专用通道
    # 用法: ws://localhost:8000/ws/alerts/
    re_path(r'ws/alerts/$', consumers.AlertConsumer.as_asgi()),
]
