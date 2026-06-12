"""
生产数据序列化器
"""
from rest_framework import serializers
from .models import TestRecord, TestParameter


class TestParameterSerializer(serializers.ModelSerializer):
    """测试参数序列化器"""
    
    class Meta:
        model = TestParameter
        fields = '__all__'


class TestRecordSerializer(serializers.ModelSerializer):
    """测试记录序列化器"""
    device_code = serializers.CharField(source='device.device_code', read_only=True)
    device_name = serializers.CharField(source='device.device_name', read_only=True)
    result_display = serializers.CharField(source='get_test_result_display', read_only=True)
    parameters = TestParameterSerializer(many=True, read_only=True)
    
    class Meta:
        model = TestRecord
        fields = [
            'id', 'device', 'device_code', 'device_name', 'product_batch',
            'test_result', 'result_display', 'tested_at', 'operator',
            'remarks', 'parameters', 'created_at'
        ]
        read_only_fields = ['created_at']
