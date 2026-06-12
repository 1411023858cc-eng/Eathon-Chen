"""
质量分析模块 - SPC和不良分析模型
包含：不良类型、不良统计、SPC分析、质量告警等
"""
from django.db import models
from apps.production_data.models import TestParameter, Product


class DefectType(models.Model):
    """不良类型"""
    code = models.CharField('不良代码', max_length=50, unique=True)
    name = models.CharField('不良名称', max_length=200)
    category = models.CharField('分类', max_length=100, blank=True)
    description = models.TextField('描述', blank=True)
    is_active = models.BooleanField('是否激活', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'quality_analysis_defect_type'
        verbose_name = '不良类型'
        verbose_name_plural = '不良类型'
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class QualityAlert(models.Model):
    """质量告警"""
    ALERT_LEVEL_CHOICES = [
        ('info', '提示'),
        ('warning', '警告'),
        ('critical', '严重'),
    ]
    
    alert_level = models.CharField('告警级别', max_length=20, choices=ALERT_LEVEL_CHOICES)
    alert_type = models.CharField('告警类型', max_length=100)
    message = models.TextField('告警信息')
    related_device = models.CharField('相关设备', max_length=50, blank=True)
    related_batch = models.CharField('相关批次', max_length=100, blank=True)
    is_acknowledged = models.BooleanField('是否已确认', default=False)
    acknowledged_by = models.CharField('确认人', max_length=100, blank=True)
    acknowledged_at = models.DateTimeField('确认时间', null=True, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'quality_analysis_quality_alert'
        verbose_name = '质量告警'
        verbose_name_plural = '质量告警'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['alert_level', '-created_at']),
            models.Index(fields=['is_acknowledged']),
        ]
    
    def __str__(self):
        return f"[{self.get_alert_level_display()}] {self.alert_type} - {self.created_at}"


class DefectStatistics(models.Model):
    """不良分类统计表
    
    业务用途：
    - 统计各不良类型的数量和比例
    - 支持Pareto分析(80/20法则)
    - 按时间段和设备维度统计
    - 用于质量改进决策
    """
    PERIOD_CHOICES = [
        ('hourly', '每小时'),
        ('daily', '每日'),
        ('weekly', '每周'),
        ('monthly', '每月'),
    ]
    
    # 关联信息
    defect_type = models.ForeignKey(
        DefectType,
        on_delete=models.PROTECT,
        related_name='statistics',
        verbose_name='不良类型'
    )
    device = models.ForeignKey(
        'devices.Device',
        on_delete=models.CASCADE,
        related_name='defect_statistics',
        verbose_name='设备',
        null=True,
        blank=True,
        help_text='可选，不填表示全局统计'
    )
    production_line = models.ForeignKey(
        'production_data.ProductionLine',
        on_delete=models.CASCADE,
        related_name='defect_statistics',
        verbose_name='生产线',
        null=True,
        blank=True
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='defect_statistics',
        verbose_name='产品',
        null=True,
        blank=True
    )
    
    # 统计数据
    count = models.IntegerField('不良数量', default=0)
    ratio = models.FloatField('占比(%)', null=True, blank=True, help_text='占总不良数的百分比')
    total_defects_in_period = models.IntegerField('周期内总不良数', default=0, help_text='用于计算占比')
    
    # 时间周期
    period_type = models.CharField('统计周期类型', max_length=20, choices=PERIOD_CHOICES, default='daily')
    period_start = models.DateTimeField('周期开始时间', db_index=True)
    period_end = models.DateTimeField('周期结束时间', db_index=True)
    
    # 排名信息
    rank = models.IntegerField('排名', default=0, help_text='在Pareto图中的排序')
    cumulative_ratio = models.FloatField('累积占比(%)', null=True, blank=True, help_text='Pareto累积百分比')
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'quality_analysis_defect_statistics'
        verbose_name = '不良统计'
        verbose_name_plural = '不良统计'
        ordering = ['-count']
        unique_together = ['defect_type', 'period_start', 'device']  # 同一周期同一设备同一不良类型唯一
        indexes = [
            models.Index(fields=['period_type', '-period_start']),
            models.Index(fields=['device', '-period_start']),
            models.Index(fields=['-count']),
            models.Index(fields=['product', '-period_start']),
        ]
    
    def __str__(self):
        device_info = f" - {self.device.device_code}" if self.device else ""
        return f"{self.defect_type.code} - {self.count} - {self.period_start}{device_info}"
    
    def save(self, *args, **kwargs):
        # 自动计算占比
        if self.total_defects_in_period > 0:
            self.ratio = round((self.count / self.total_defects_in_period) * 100, 2)
        super().save(*args, **kwargs)


class SPCAnalysis(models.Model):
    """SPC质量分析表
    
    业务用途：
    - 存储SPC统计分析结果
    - 记录过程能力指标(CP/CPK)
    - 保存控制限(UCL/LCL)和统计参数
    - 支持质量趋势分析和预警
    """
    PROCESS_CHOICES = [
        ('voltage', '电压测试'),
        ('current', '电流测试'),
        ('temperature', '温度测试'),
        ('pressure', '压力测试'),
        ('dimension', '尺寸测量'),
        ('weight', '重量测量'),
        ('other', '其他'),
    ]
    
    PERIOD_CHOICES = [
        ('hourly', '每小时'),
        ('shift', '每班次'),
        ('daily', '每日'),
        ('weekly', '每周'),
        ('monthly', '每月'),
    ]
    
    # 关联信息
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='spc_analyses',
        verbose_name='产品'
    )
    device = models.ForeignKey(
        'devices.Device',
        on_delete=models.CASCADE,
        related_name='spc_analyses',
        verbose_name='设备',
        null=True,
        blank=True
    )
    production_line = models.ForeignKey(
        'production_data.ProductionLine',
        on_delete=models.CASCADE,
        related_name='spc_analyses',
        verbose_name='生产线',
        null=True,
        blank=True
    )
    
    # 工艺参数
    process = models.CharField('工艺过程', max_length=50, choices=PROCESS_CHOICES)
    parameter_name = models.CharField('参数名称', max_length=100, help_text='具体的测量参数名')
    
    # 规格限
    usl = models.FloatField('规格上限(USL)', null=True, blank=True)
    lsl = models.FloatField('规格下限(LSL)', null=True, blank=True)
    target = models.FloatField('目标值', null=True, blank=True)
    
    # 统计参数
    sample_size = models.IntegerField('样本数量', default=0)
    mean = models.FloatField('平均值(Mean)', null=True, blank=True)
    std = models.FloatField('标准差(Std)', null=True, blank=True)
    median = models.FloatField('中位数', null=True, blank=True)
    min_value = models.FloatField('最小值', null=True, blank=True)
    max_value = models.FloatField('最大值', null=True, blank=True)
    
    # 控制限
    ucl = models.FloatField('控制上限(UCL)', null=True, blank=True, help_text='Upper Control Limit')
    lcl = models.FloatField('控制下限(LCL)', null=True, blank=True, help_text='Lower Control Limit')
    cl = models.FloatField('中心线(CL)', null=True, blank=True, help_text='Center Line')
    
    # 过程能力指标
    cp = models.FloatField('过程能力指数(CP)', null=True, blank=True, help_text='Process Capability')
    cpk = models.FloatField('过程能力指数(CPK)', null=True, blank=True, help_text='Process Capability Index')
    pp = models.FloatField('过程性能指数(PP)', null=True, blank=True)
    ppk = models.FloatField('过程性能指数(PPK)', null=True, blank=True)
    cpu = models.FloatField('上侧过程能力(CPU)', null=True, blank=True)
    cpl = models.FloatField('下侧过程能力(CPL)', null=True, blank=True)
    
    # 西格玛水平
    sigma_level = models.FloatField('西格玛水平', null=True, blank=True, help_text='Sigma Level')
    ppm = models.FloatField('百万缺陷率(PPM)', null=True, blank=True, help_text='Parts Per Million')
    
    # 周期信息
    period_type = models.CharField('统计周期', max_length=20, choices=PERIOD_CHOICES, default='daily')
    period_start = models.DateTimeField('周期开始时间', db_index=True)
    period_end = models.DateTimeField('周期结束时间', db_index=True)
    
    # 状态评估
    is_capable = models.BooleanField('过程是否有能力', default=False, help_text='CPK>=1.33为有能力')
    is_stable = models.BooleanField('过程是否稳定', default=False, help_text='无失控点')
    assessment = models.TextField('评估结论', blank=True)
    
    # 违规检测
    violation_count = models.IntegerField('违规次数', default=0, help_text='Western Electric规则违规数')
    violation_details = models.TextField('违规详情', blank=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'quality_analysis_spc_analysis'
        verbose_name = 'SPC质量分析'
        verbose_name_plural = 'SPC质量分析'
        ordering = ['-period_start']
        unique_together = ['product', 'process', 'parameter_name', 'period_start']
        indexes = [
            models.Index(fields=['product', 'process', '-period_start']),
            models.Index(fields=['-cpk']),
            models.Index(fields=['is_capable', '-period_start']),
            models.Index(fields=['device', '-period_start']),
        ]
    
    def __str__(self):
        return f"{self.product.product_code} - {self.process} - CPK:{self.cpk} - {self.period_start}"
    
    def save(self, *args, **kwargs):
        # 自动评估过程能力
        if self.cpk is not None:
            self.is_capable = self.cpk >= 1.33
        
        # 计算西格玛水平 (简化公式)
        if self.cpk is not None:
            self.sigma_level = round(self.cpk * 3, 2)
        
        super().save(*args, **kwargs)
    
    @property
    def capability_level(self):
        """获取能力等级描述"""
        if self.cpk is None:
            return '未评估'
        elif self.cpk >= 1.67:
            return '优秀 (CPK≥1.67)'
        elif self.cpk >= 1.33:
            return '良好 (1.33≤CPK<1.67)'
        elif self.cpk >= 1.0:
            return '一般 (1.0≤CPK<1.33)'
        elif self.cpk >= 0.67:
            return '较差 (0.67≤CPK<1.0)'
        else:
            return '不足 (CPK<0.67)'
