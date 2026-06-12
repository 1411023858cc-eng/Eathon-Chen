"""
设备管理模块 - 数据模型
"""
from django.db import models
from django.utils import timezone


class DeviceType(models.Model):
    """设备类型"""
    name = models.CharField('设备类型名称', max_length=100, unique=True)
    description = models.TextField('描述', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'devices_device_type'
        verbose_name = '设备类型'
        verbose_name_plural = '设备类型'
    
    def __str__(self):
        return self.name


class Device(models.Model):
    """设备"""
    STATUS_CHOICES = [
        ('online', '在线'),
        ('offline', '离线'),
        ('maintenance', '维护中'),
        ('error', '故障'),
    ]
    
    device_code = models.CharField('设备编号', max_length=50, unique=True, db_index=True)
    device_name = models.CharField('设备名称', max_length=200)
    device_type = models.ForeignKey(DeviceType, on_delete=models.PROTECT, verbose_name='设备类型')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='offline')
    ip_address = models.GenericIPAddressField('IP地址', null=True, blank=True)
    location = models.CharField('位置', max_length=200, blank=True)
    manufacturer = models.CharField('制造商', max_length=200, blank=True)
    model = models.CharField('型号', max_length=100, blank=True)
    install_date = models.DateField('安装日期', null=True, blank=True)
    last_maintenance_date = models.DateField('最后维护日期', null=True, blank=True)
    is_active = models.BooleanField('是否激活', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'devices_device'
        verbose_name = '设备'
        verbose_name_plural = '设备'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['device_code']),
        ]
    
    def __str__(self):
        return f"{self.device_code} - {self.device_name}"


class DeviceStatusHistory(models.Model):
    """设备状态历史"""
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='status_history', verbose_name='设备')
    old_status = models.CharField('旧状态', max_length=20)
    new_status = models.CharField('新状态', max_length=20)
    changed_at = models.DateTimeField('变更时间', auto_now_add=True)
    changed_by = models.CharField('操作人', max_length=100, blank=True)
    remark = models.TextField('备注', blank=True)
    
    class Meta:
        db_table = 'devices_device_status_history'
        verbose_name = '设备状态历史'
        verbose_name_plural = '设备状态历史'
        ordering = ['-changed_at']
        indexes = [
            models.Index(fields=['device', '-changed_at']),
        ]
    
    def __str__(self):
        return f"{self.device.device_code}: {self.old_status} -> {self.new_status}"


class DevicePerformanceStats(models.Model):
    """设备性能统计表
    
    业务用途：
    - 记录设备的实时状态和性能指标
    - 统计平均OEE和良率
    - 支持设备健康度监控
    - 用于设备维护决策
    """
    STATUS_CHOICES = [
        ('running', '运行中'),
        ('stopped', '停机'),
        ('idle', '待机'),
        ('error', '异常/故障'),
        ('maintenance', '维护中'),
        ('setup', '换型/调试'),
    ]
    
    device = models.OneToOneField(
        Device,
        on_delete=models.CASCADE,
        related_name='performance_stats',
        verbose_name='设备'
    )
    
    # 当前状态
    status = models.CharField(
        '当前状态', 
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='stopped',
        db_index=True
    )
    status_description = models.TextField('状态描述', blank=True)
    
    # 性能指标
    oee_avg = models.FloatField('平均OEE(%)', null=True, blank=True, help_text='最近30天平均OEE')
    yield_avg = models.FloatField('平均良率(%)', null=True, blank=True, help_text='最近30天平均良率')
    availability_avg = models.FloatField('平均可用率(%)', null=True, blank=True)
    performance_avg = models.FloatField('平均性能率(%)', null=True, blank=True)
    quality_avg = models.FloatField('平均质量率(%)', null=True, blank=True)
    
    # 统计数据
    total_run_time = models.FloatField('总运行时间(小时)', default=0)
    total_idle_time = models.FloatField('总待机时间(小时)', default=0)
    total_down_time = models.FloatField('总停机时间(小时)', default=0)
    total_production = models.IntegerField('总产量', default=0)
    total_defects = models.IntegerField('总不良数', default=0)
    
    # 时间信息
    last_update = models.DateTimeField('最后更新时间', auto_now=True, db_index=True)
    last_running_time = models.DateTimeField('最后运行时间', null=True, blank=True)
    last_stop_time = models.DateTimeField('最后停机时间', null=True, blank=True)
    
    # 统计周期
    stats_date = models.DateField('统计日期', db_index=True, help_text='统计数据所属日期')
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'devices_device_performance_stats'
        verbose_name = '设备性能统计'
        verbose_name_plural = '设备性能统计'
        ordering = ['-stats_date']
        unique_together = ['device', 'stats_date']  # 每天一条记录
        indexes = [
            models.Index(fields=['status', '-last_update']),
            models.Index(fields=['-oee_avg']),
            models.Index(fields=['-yield_avg']),
        ]
    
    def __str__(self):
        return f"{self.device.device_code} - {self.get_status_display()} - {self.stats_date}"
    
    @property
    def health_score(self):
        """计算设备健康度分数 (0-100)"""
        if self.oee_avg is None:
            return 0
        # OEE权重60%, 良率权重40%
        yield_weight = self.yield_avg if self.yield_avg else 100
        score = (self.oee_avg * 0.6) + (yield_weight * 0.4)
        return round(min(score, 100), 2)
