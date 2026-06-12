"""
实时监控工具函数
"""
import json


def serialize_test_record(test_record):
    """序列化测试记录用于WebSocket推送"""
    return {
        'id': test_record.id,
        'device_code': test_record.device.device_code,
        'product_batch': test_record.product_batch,
        'test_result': test_record.test_result,
        'tested_at': test_record.tested_at.isoformat(),
    }


def format_alert_message(alert_level, message, device=None, batch=None):
    """格式化告警消息"""
    return {
        'level': alert_level,
        'message': message,
        'device': device,
        'batch': batch,
    }
