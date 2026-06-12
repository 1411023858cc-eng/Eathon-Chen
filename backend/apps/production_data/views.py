"""
生产数据视图
"""
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import TestRecord, TestParameter
from .serializers import TestRecordSerializer, TestParameterSerializer
from .services import ProductionDataService


class TestRecordViewSet(viewsets.ReadOnlyModelViewSet):
    """测试记录视图集(只读)"""
    queryset = TestRecord.objects.all().select_related('device').prefetch_related('parameters')
    serializer_class = TestRecordSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['device', 'test_result', 'product_batch']
    search_fields = ['product_batch', 'operator']
    ordering_fields = ['-tested_at']
    ordering = ['-tested_at']
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """获取生产统计"""
        stats = ProductionDataService.get_production_statistics()
        return Response(stats)
    
    @action(detail=False, methods=['get'])
    def trend(self, request):
        """获取生产趋势"""
        days = int(request.query_params.get('days', 30))
        trend = ProductionDataService.get_daily_production_trend(days)
        return Response(trend)


class TestParameterViewSet(viewsets.ReadOnlyModelViewSet):
    """测试参数视图集(只读)"""
    queryset = TestParameter.objects.all().select_related('test_record')
    serializer_class = TestParameterSerializer
    filterset_fields = ['test_record', 'parameter_name', 'is_out_of_spec']
