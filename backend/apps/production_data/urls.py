"""
生产数据URL配置
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TestRecordViewSet, TestParameterViewSet

router = DefaultRouter()
router.register(r'records', TestRecordViewSet, basename='test-record')
router.register(r'parameters', TestParameterViewSet, basename='test-parameter')

urlpatterns = [
    path('', include(router.urls)),
]
