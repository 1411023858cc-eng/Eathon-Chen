"""
数据模拟URL配置
"""
from django.urls import path
from .views import StartSimulationView

urlpatterns = [
    path('start/', StartSimulationView.as_view(), name='start-simulation'),
]
