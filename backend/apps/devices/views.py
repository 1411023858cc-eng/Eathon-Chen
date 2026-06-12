"""
设备管理视图
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Device, DeviceType, DeviceStatusHistory
from .serializers import DeviceSerializer, DeviceTypeSerializer, DeviceStatusHistorySerializer
from .services import DeviceService


class DeviceViewSet(viewsets.ModelViewSet):
    """设备视图集"""
    queryset = Device.objects.all().select_related('device_type')
    serializer_class = DeviceSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'device_type', 'is_active']
    search_fields = ['device_code', 'device_name', 'ip_address']
    ordering_fields = ['-created_at', 'device_code']
    ordering = ['-created_at']
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """获取设备统计信息"""
        stats = DeviceService.get_device_statistics()
        return Response(stats)
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """更新设备状态"""
        device = self.get_object()
        new_status = request.data.get('status')
        changed_by = request.data.get('changed_by', '')
        remark = request.data.get('remark', '')
        
        if not new_status:
            return Response(
                {'error': '请提供状态值'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            updated_device = DeviceService.update_device_status(
                device.id, new_status, changed_by, remark
            )
            serializer = self.get_serializer(updated_device)
            return Response(serializer.data)
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )


class DeviceTypeViewSet(viewsets.ModelViewSet):
    """设备类型视图集"""
    queryset = DeviceType.objects.all()
    serializer_class = DeviceTypeSerializer


class DeviceStatusHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """设备状态历史视图集(只读)"""
    queryset = DeviceStatusHistory.objects.all().select_related('device')
    serializer_class = DeviceStatusHistorySerializer
    filterset_fields = ['device']
    ordering_fields = ['-changed_at']
    ordering = ['-changed_at']
