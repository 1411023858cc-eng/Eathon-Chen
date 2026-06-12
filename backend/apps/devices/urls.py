"""
设备管理URL配置
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DeviceViewSet, DeviceTypeViewSet, DeviceStatusHistoryViewSet

router = DefaultRouter()
router.register(r'', DeviceViewSet, basename='device')
router.register(r'types', DeviceTypeViewSet, basename='device-type')
router.register(r'status-history', DeviceStatusHistoryViewSet, basename='device-status-history')

urlpatterns = [
    path('', include(router.urls)),
]
