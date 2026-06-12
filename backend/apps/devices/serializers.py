"""
设备序列化器
"""
from rest_framework import serializers
from .models import Device, DeviceType, DeviceStatusHistory


class DeviceTypeSerializer(serializers.ModelSerializer):
    """设备类型序列化器"""
    
    class Meta:
        model = DeviceType
        fields = ['id', 'name', 'description', 'created_at', 'updated_at']


class DeviceSerializer(serializers.ModelSerializer):
    """设备序列化器"""
    device_type_name = serializers.CharField(source='device_type.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Device
        fields = [
            'id', 'device_code', 'device_name', 'device_type', 'device_type_name',
            'status', 'status_display', 'ip_address', 'location', 'manufacturer',
            'model', 'install_date', 'last_maintenance_date', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class DeviceStatusHistorySerializer(serializers.ModelSerializer):
    """设备状态历史序列化器"""
    device_code = serializers.CharField(source='device.device_code', read_only=True)
    
    class Meta:
        model = DeviceStatusHistory
        fields = ['id', 'device', 'device_code', 'old_status', 'new_status', 
                  'changed_at', 'changed_by', 'remark']
