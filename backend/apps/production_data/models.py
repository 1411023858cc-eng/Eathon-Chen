"""
生产数据模块 - 数据模型
包含：生产测试记录、测试参数、生产线/工位信息、OEE统计等
"""
from django.db import models
from django.db.models import Avg, Sum, Count
from apps.devices.models import Device


class ProductionLine(models.Model):
    """生产线"""
    line_code = models.CharField('生产线编号', max_length=50, unique=True, db_index=True)
    line_name = models.CharField('生产线名称', max_length=200)
    description = models.TextField('描述', blank=True)
    is_active = models.BooleanField('是否激活', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'production_data_production_line'
        verbose_name = '生产线'
        verbose_name_plural = '生产线'
        ordering = ['line_code']
    
    def __str__(self):
        return f"{self.line_code} - {self.line_name}"


class WorkStation(models.Model):
    """工位/工作站"""
    station_code = models.CharField('工位编号', max_length=50, unique=True, db_index=True)
    station_name = models.CharField('工位名称', max_length=200)
    production_line = models.ForeignKey(
        ProductionLine, 
        on_delete=models.CASCADE, 
        related_name='stations', 
        verbose_name='所属生产线'
    )
    description = models.TextField('描述', blank=True)
    is_active = models.BooleanField('是否激活', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'production_data_work_station'
        verbose_name = '工位'
        verbose_name_plural = '工位'
        ordering = ['station_code']
        indexes = [
            models.Index(fields=['production_line']),
        ]
    
    def __str__(self):
        return f"{self.station_code} - {self.station_name}"


class Product(models.Model):
    """产品型号"""
    product_code = models.CharField('产品编号', max_length=100, unique=True, db_index=True)
    product_name = models.CharField('产品名称', max_length=200)
    specification = models.TextField('规格说明', blank=True)
    category = models.CharField('产品分类', max_length=100, blank=True)
    is_active = models.BooleanField('是否激活', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'production_data_product'
        verbose_name = '产品'
        verbose_name_plural = '产品'
        ordering = ['product_code']
    
    def __str__(self):
        return f"{self.product_code} - {self.product_name}"


class TestRecord(models.Model):
    """生产测试记录(核心表)
    
    业务用途：
    - 记录每次生产测试的完整信息
    - 关联设备、产品、产线、工位
    - 统计良品/不良品数量
    - 计算OEE(设备综合效率)
    - 支持质量追溯和分析
    """
    RESULT_CHOICES = [
        ('pass', '合格'),
        ('fail', '不合格'),
        ('pending', '待检测'),
    ]
    
    # 基础信息
    device = models.ForeignKey(
        Device, 
        on_delete=models.PROTECT, 
        related_name='test_records', 
        verbose_name='设备'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='test_records',
        verbose_name='产品',
        null=True,
        blank=True
    )
    production_line = models.ForeignKey(
        ProductionLine,
        on_delete=models.PROTECT,
        related_name='test_records',
        verbose_name='生产线',
        null=True,
        blank=True
    )
    work_station = models.ForeignKey(
        WorkStation,
        on_delete=models.PROTECT,
        related_name='test_records',
        verbose_name='工位',
        null=True,
        blank=True
    )
    
    # 批次和结果
    product_batch = models.CharField('产品批次', max_length=100, db_index=True)
    test_result = models.CharField('测试结果', max_length=20, choices=RESULT_CHOICES, default='pending')
    
    # 数量统计
    good_count = models.IntegerField('良品数量', default=0)
    bad_count = models.IntegerField('不良品数量', default=0)
    total_count = models.IntegerField('总数量', default=0)
    
    # OEE指标
    oee = models.FloatField('设备综合效率(%)', null=True, blank=True, help_text='0-100之间的百分比')
    availability = models.FloatField('可用率(%)', null=True, blank=True, help_text='时间可用率')
    performance = models.FloatField('性能率(%)', null=True, blank=True, help_text='性能效率')
    quality_rate = models.FloatField('质量率(%)', null=True, blank=True, help_text='良品率')
    
    # 不良信息
    defect_type = models.CharField('不良类型', max_length=100, blank=True, help_text='主要不良类型代码')
    defect_description = models.TextField('不良描述', blank=True)
    
    # 时间信息
    tested_at = models.DateTimeField('测试时间', db_index=True, help_text='测试完成时间')
    start_time = models.DateTimeField('开始时间', null=True, blank=True, help_text='测试开始时间')
    end_time = models.DateTimeField('结束时间', null=True, blank=True, help_text='测试结束时间')
    duration_seconds = models.IntegerField('持续时间(秒)', null=True, blank=True, help_text='测试耗时')
    
    # 人员信息
    operator = models.CharField('操作员', max_length=100, blank=True)
    supervisor = models.CharField('主管', max_length=100, blank=True)
    
    # 其他信息
    shift = models.CharField('班次', max_length=20, blank=True, help_text='早班/中班/晚班')
    remarks = models.TextField('备注', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'production_data_test_record'
        verbose_name = '生产测试记录'
        verbose_name_plural = '生产测试记录'
        ordering = ['-tested_at']
        indexes = [
            models.Index(fields=['device', '-tested_at']),
            models.Index(fields=['product', '-tested_at']),
            models.Index(fields=['production_line', '-tested_at']),
            models.Index(fields=['work_station', '-tested_at']),
            models.Index(fields=['product_batch']),
            models.Index(fields=['test_result']),
            models.Index(fields=['-oee']),
        ]
    
    def __str__(self):
        return f"{self.device.device_code} - {self.product_batch} - {self.tested_at}"
    
    def save(self, *args, **kwargs):
        # 自动计算总数
        self.total_count = self.good_count + self.bad_count
        
        # 自动计算质量率
        if self.total_count > 0:
            self.quality_rate = round((self.good_count / self.total_count) * 100, 2)
        
        # 自动计算OEE (如果提供了三个因子)
        if self.availability and self.performance and self.quality_rate:
            self.oee = round((self.availability * self.performance * self.quality_rate) / 10000, 2)
        
        super().save(*args, **kwargs)
    
    @property
    def yield_rate(self):
        """计算良率"""
        if self.total_count == 0:
            return 0
        return round((self.good_count / self.total_count) * 100, 2)


class TestParameter(models.Model):
    """测试参数"""
    test_record = models.ForeignKey(TestRecord, on_delete=models.CASCADE, related_name='parameters', verbose_name='测试记录')
    parameter_name = models.CharField('参数名称', max_length=100)
    parameter_value = models.FloatField('参数值')
    unit = models.CharField('单位', max_length=50, blank=True)
    standard_min = models.FloatField('标准下限', null=True, blank=True)
    standard_max = models.FloatField('标准上限', null=True, blank=True)
    is_out_of_spec = models.BooleanField('是否超差', default=False)
    
    class Meta:
        db_table = 'production_data_test_parameter'
        verbose_name = '测试参数'
        verbose_name_plural = '测试参数'
        indexes = [
            models.Index(fields=['test_record', 'parameter_name']),
        ]
    
    def __str__(self):
        return f"{self.parameter_name}: {self.parameter_value} {self.unit}"
    
    def save(self, *args, **kwargs):
        # 自动判断是否超差
        if self.standard_min is not None and self.standard_max is not None:
            self.is_out_of_spec = not (self.standard_min <= self.parameter_value <= self.standard_max)
        super().save(*args, **kwargs)
