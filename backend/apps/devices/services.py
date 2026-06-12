"""
设备管理服务
"""
from django.utils import timezone
from .models import Device, DeviceStatusHistory


class DeviceService:
    """设备服务类"""
    
    @staticmethod
    def update_device_status(device_id, new_status, changed_by='', remark=''):
        """更新设备状态并记录历史"""
        device = Device.objects.get(id=device_id)
        old_status = device.status
        
        # 更新状态
        device.status = new_status
        device.save(update_fields=['status', 'updated_at'])
        
        # 记录状态历史
        DeviceStatusHistory.objects.create(
            device=device,
            old_status=old_status,
            new_status=new_status,
            changed_by=changed_by,
            remark=remark
        )
        
        return device
    
    @staticmethod
    def get_device_statistics():
        """获取设备统计信息"""
        total = Device.objects.filter(is_active=True).count()
        online = Device.objects.filter(status='online', is_active=True).count()
        offline = Device.objects.filter(status='offline', is_active=True).count()
        maintenance = Device.objects.filter(status='maintenance', is_active=True).count()
        error = Device.objects.filter(status='error', is_active=True).count()
        
        return {
            'total': total,
            'online': online,
            'offline': offline,
            'maintenance': maintenance,
            'error': error,
            'online_rate': round((online / total * 100) if total > 0 else 0, 2),
        }
