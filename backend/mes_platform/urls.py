"""
URL Configuration for mes_platform project.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # 核心API接口 (实时数据、OEE趋势、良率趋势、SPC、Pareto、设备状态)
    path('api/', include('apps.api_core.urls')),
    
    # 模块化API endpoints (v1版本)
    path('api/v1/devices/', include('apps.devices.urls')),
    path('api/v1/production/', include('apps.production_data.urls')),
    path('api/v1/quality/', include('apps.quality_analysis.urls')),
    path('api/v1/simulation/', include('apps.data_simulation.urls')),
    
    # Frontend pages
    path('', TemplateView.as_view(template_name='dashboard/index.html'), name='dashboard'),
    path('devices/', TemplateView.as_view(template_name='devices/monitor.html'), name='device-monitor'),
    path('quality/spc/', TemplateView.as_view(template_name='quality/spc.html'), name='spc-analysis'),
    path('quality/defects/', TemplateView.as_view(template_name='quality/defects.html'), name='defect-analysis'),
    path('realtime/', TemplateView.as_view(template_name='realtime/monitor.html'), name='realtime-monitor'),
    
    # Debug page
    path('debug/api/', TemplateView.as_view(template_name='debug_api.html'), name='debug-api'),
]
