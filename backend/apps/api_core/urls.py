"""
核心API接口路由配置
包含实时数据、OEE趋势、良率趋势、SPC分析、不良Pareto、设备状态等接口
"""
from django.urls import path
from apps.api_core.views import (
    RealtimeDataView,
    OEETrendView,
    YieldTrendView,
    SPCDataView,
    DefectParetoView,
    DeviceStatusView,
)

app_name = 'api_core'

urlpatterns = [
    # 实时生产数据
    path('realtime/data', RealtimeDataView.as_view(), name='realtime-data'),
    
    # OEE趋势数据
    path('oee/trend', OEETrendView.as_view(), name='oee-trend'),
    
    # 良率趋势数据
    path('yield/trend', YieldTrendView.as_view(), name='yield-trend'),
    
    # SPC控制图数据
    path('spc/data', SPCDataView.as_view(), name='spc-data'),
    
    # 不良品帕累托分析
    path('defect/pareto', DefectParetoView.as_view(), name='defect-pareto'),
    
    # 设备状态列表
    path('device/status', DeviceStatusView.as_view(), name='device-status'),
]
