"""
质量分析URL配置
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SPCAnalysisView, DefectParetoView, DefectTrendView, QualityAlertViewSet

router = DefaultRouter()
router.register(r'alerts', QualityAlertViewSet, basename='quality-alert')

urlpatterns = [
    path('', include(router.urls)),
    path('spc/cpk/', SPCAnalysisView.as_view(), name='spc-cpk'),
    path('defects/pareto/', DefectParetoView.as_view(), name='defect-pareto'),
    path('defects/trend/', DefectTrendView.as_view(), name='defect-trend'),
]
