"""
数据库模型使用示例

本文件展示如何使用Django ORM操作MES平台的各个数据表
"""

from datetime import datetime, timedelta
from django.utils import timezone
from apps.production_data.models import ProductionLine, WorkStation, Product, TestRecord
from apps.devices.models import Device, DeviceType, DevicePerformanceStats
from apps.quality_analysis.models import DefectType, DefectStatistics, SPCAnalysis


# ==================== 1. 基础数据创建 ====================

def create_basic_data():
    """创建基础数据(生产线、设备、产品等)"""
    
    # 创建设备类型
    device_type = DeviceType.objects.create(
        name='电气测试仪',
        description='用于产品电气性能测试'
    )
    
    # 创建生产线
    production_line = ProductionLine.objects.create(
        line_code='LINE-A01',
        line_name='A线-组装车间',
        description='主要产品组装线'
    )
    
    # 创建工位
    work_station = WorkStation.objects.create(
        station_code='WS-001',
        station_name='测试工位1',
        production_line=production_line,
        description='最终测试工位'
    )
    
    # 创建设备
    device = Device.objects.create(
        device_code='DEV-001',
        device_name='测试仪-001',
        device_type=device_type,
        status='online',
        ip_address='192.168.1.100',
        location='A线-工位1'
    )
    
    # 创建产品
    product = Product.objects.create(
        product_code='PROD-001',
        product_name='智能控制器A型',
        specification='额定电压220V, 电流10A',
        category='控制器'
    )
    
    # 创建不良类型
    defect_type = DefectType.objects.create(
        code='DEF-001',
        name='外观缺陷',
        category='外观类',
        description='产品表面划痕、污渍等'
    )
    
    return {
        'device': device,
        'product': product,
        'line': production_line,
        'station': work_station,
        'defect_type': defect_type
    }


# ==================== 2. 生产测试记录 ====================

def create_test_record(device, product, line, station):
    """创建生产测试记录"""
    
    test_record = TestRecord.objects.create(
        device=device,
        product=product,
        production_line=line,
        work_station=station,
        product_batch=f"BATCH-{datetime.now().strftime('%Y%m%d')}-001",
        test_result='pass',
        good_count=95,
        bad_count=5,
        # total_count会自动计算为100
        oee=85.5,
        availability=95.0,
        performance=92.0,
        # quality_rate会自动计算为95.0%
        defect_type='',
        tested_at=timezone.now(),
        operator='张三',
        shift='早班',
        remarks='正常生产'
    )
    
    print(f"创建测试记录: {test_record}")
    print(f"总数: {test_record.total_count}, 良率: {test_record.yield_rate}%")
    
    return test_record


def query_test_records(device, days=7):
    """查询设备的测试记录"""
    
    start_date = timezone.now() - timedelta(days=days)
    
    records = TestRecord.objects.filter(
        device=device,
        tested_at__gte=start_date
    ).select_related('product', 'production_line').order_by('-tested_at')
    
    print(f"查询到 {records.count()} 条测试记录")
    
    for record in records[:10]:  # 显示前10条
        print(f"  - {record.tested_at}: 良品{record.good_count}, "
              f"不良{record.bad_count}, OEE={record.oee}%")
    
    return records


# ==================== 3. 设备性能统计 ====================

def update_device_performance(device):
    """更新设备性能统计"""
    
    today = timezone.now().date()
    
    # 获取或创建设备性能统计
    stats, created = DevicePerformanceStats.objects.get_or_create(
        device=device,
        stats_date=today,
        defaults={
            'status': 'running',
            'oee_avg': 0,
            'yield_avg': 0,
        }
    )
    
    # 计算今日平均OEE和良率
    today_records = TestRecord.objects.filter(
        device=device,
        tested_at__date=today
    )
    
    if today_records.exists():
        avg_oee = today_records.aggregate(
            avg_oee=models.Avg('oee'),
            avg_yield=models.Avg('quality_rate')
        )
        
        stats.oee_avg = avg_oee['avg_oee'] or 0
        stats.yield_avg = avg_oee['avg_yield'] or 0
        stats.total_production = sum(r.total_count for r in today_records)
        stats.total_defects = sum(r.bad_count for r in today_records)
        stats.save()
        
        print(f"设备 {device.device_code} 今日统计:")
        print(f"  平均OEE: {stats.oee_avg:.2f}%")
        print(f"  平均良率: {stats.yield_avg:.2f}%")
        print(f"  健康度: {stats.health_score:.2f}")
    
    return stats


# ==================== 4. 不良统计分析 ====================

def create_defect_statistics(defect_type, device, period_start):
    """创建不良统计数据"""
    
    period_end = period_start + timedelta(days=1)
    
    # 统计该周期内的不良数量
    count = TestRecord.objects.filter(
        device=device,
        tested_at__range=[period_start, period_end],
        defect_type=defect_type.code
    ).aggregate(total_bad=models.Sum('bad_count'))['total_bad'] or 0
    
    # 统计周期内总不良数
    total_defects = TestRecord.objects.filter(
        device=device,
        tested_at__range=[period_start, period_end]
    ).aggregate(total_bad=models.Sum('bad_count'))['total_bad'] or 0
    
    stats = DefectStatistics.objects.create(
        defect_type=defect_type,
        device=device,
        count=count,
        total_defects_in_period=total_defects,
        period_type='daily',
        period_start=period_start,
        period_end=period_end,
        rank=1  # 需要后续计算排名
    )
    
    print(f"不良统计: {defect_type.name} - {count}个, 占比{stats.ratio}%")
    
    return stats


def get_pareto_analysis(device, days=1):
    """获取Pareto分析数据"""
    
    start_date = timezone.now() - timedelta(days=days)
    
    # 按不良类型统计
    pareto_data = DefectStatistics.objects.filter(
        device=device,
        period_start__gte=start_date
    ).select_related('defect_type').order_by('-count')
    
    print("Pareto分析结果:")
    cumulative = 0
    for item in pareto_data:
        cumulative += item.ratio or 0
        print(f"  {item.defect_type.name}: {item.count}个 "
              f"({item.ratio}%), 累积{cumulative:.1f}%")
    
    return pareto_data


# ==================== 5. SPC质量分析 ====================

def create_spc_analysis(product, device, process='voltage'):
    """创建SPC分析记录"""
    
    from apps.quality_analysis.spc_engine import SPCEngine
    import numpy as np
    
    # 获取最近的测试参数数据
    from apps.production_data.models import TestParameter
    
    parameters = TestParameter.objects.filter(
        parameter_name=process,
        test_record__product=product,
        test_record__tested_at__gte=timezone.now() - timedelta(days=7)
    ).values_list('parameter_value', flat=True)
    
    if not parameters:
        print("没有足够的数据进行SPC分析")
        return None
    
    values = list(parameters)
    
    # 规格限
    usl = 230
    lsl = 210
    
    # 计算统计参数
    mean = np.mean(values)
    std = np.std(values, ddof=1)
    
    # 计算CPK
    cpk, cpu, cpl = SPCEngine.calculate_cpk(values, usl, lsl)
    
    # 计算控制限
    ucl, cl, lcl = SPCEngine.calculate_control_limits(values)
    
    # 创建SPC分析记录
    spc = SPCAnalysis.objects.create(
        product=product,
        device=device,
        process=process,
        parameter_name='输出电压',
        usl=usl,
        lsl=lsl,
        target=220,
        sample_size=len(values),
        mean=mean,
        std=std,
        ucl=ucl,
        lcl=lcl,
        cl=cl,
        cpk=cpk,
        cpu=cpu,
        cpl=cpl,
        cp=(usl - lsl) / (6 * std) if std > 0 else 0,
        period_type='daily',
        period_start=timezone.now() - timedelta(days=1),
        period_end=timezone.now(),
        assessment=f"过程能力{'良好' if cpk and cpk >= 1.33 else '需要改进'}"
    )
    
    print(f"SPC分析结果:")
    print(f"  平均值: {mean:.2f}")
    print(f"  标准差: {std:.2f}")
    print(f"  CPK: {cpk:.3f}")
    print(f"  能力等级: {spc.capability_level}")
    
    return spc


# ==================== 6. 综合查询示例 ====================

def dashboard_statistics():
    """Dashboard统计数据"""
    from django.db.models import Avg, Sum, Count, Q
    
    today = timezone.now().date()
    
    # 今日产量
    today_production = TestRecord.objects.filter(
        tested_at__date=today
    ).aggregate(
        total=Sum('total_count'),
        good=Sum('good_count'),
        bad=Sum('bad_count')
    )
    
    # 今日平均OEE
    avg_oee = TestRecord.objects.filter(
        tested_at__date=today
    ).aggregate(avg_oee=Avg('oee'))['avg_oee'] or 0
    
    # 设备状态统计
    device_stats = Device.objects.aggregate(
        total=Count('id'),
        online=Count('id', filter=Q(status='online')),
        offline=Count('id', filter=Q(status='offline')),
        error=Count('id', filter=Q(status='error'))
    )
    
    print("=" * 50)
    print("Dashboard 统计数据")
    print("=" * 50)
    print(f"今日产量: {today_production['total']}")
    print(f"  良品: {today_production['good']}")
    print(f"  不良: {today_production['bad']}")
    print(f"平均OEE: {avg_oee:.2f}%")
    print(f"设备总数: {device_stats['total']}")
    print(f"  在线: {device_stats['online']}")
    print(f"  离线: {device_stats['offline']}")
    print(f"  故障: {device_stats['error']}")
    print("=" * 50)


# ==================== 使用示例 ====================

if __name__ == '__main__':
    # 需要在Django环境中运行
    # python manage.py shell < examples/model_usage_examples.py
    
    print("创建基础数据...")
    data = create_basic_data()
    
    print("\n创建测试记录...")
    test_record = create_test_record(
        data['device'],
        data['product'],
        data['line'],
        data['station']
    )
    
    print("\n查询测试记录...")
    query_test_records(data['device'])
    
    print("\n更新设备性能...")
    update_device_performance(data['device'])
    
    print("\n创建不良统计...")
    create_defect_statistics(
        data['defect_type'],
        data['device'],
        timezone.now() - timedelta(days=1)
    )
    
    print("\nPareto分析...")
    get_pareto_analysis(data['device'])
    
    print("\nSPC分析...")
    create_spc_analysis(data['product'], data['device'])
    
    print("\nDashboard统计...")
    dashboard_statistics()
    
    print("\n✅ 所有示例执行完成!")
