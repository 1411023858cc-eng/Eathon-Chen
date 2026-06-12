"""
MES平台API接口测试脚本

用法:
    python manage.py shell < scripts/test_api_endpoints.py

或者先启动Django服务器后运行:
    python manage.py runserver
    python scripts/test_api_endpoints.py --http
"""

import os
import sys
import django
import json
from datetime import datetime, timedelta

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mes_platform.settings.development')
django.setup()

from apps.production_data.models import TestRecord, ProductionLine, Product
from apps.devices.models import Device, DeviceType, DevicePerformanceStats
from apps.quality_analysis.models import SPCAnalysis, DefectStatistics, DefectType
from django.utils import timezone


def setup_test_data():
    """创建测试数据"""
    print("=" * 80)
    print("Step 1: 创建测试基础数据")
    print("=" * 80)
    
    # 创建设备类型
    device_type, _ = DeviceType.objects.get_or_create(
        name='测试仪',
        defaults={'description': '电气测试设备'}
    )
    
    # 创建10台测试设备
    devices = []
    for i in range(1, 11):
        device, created = Device.objects.get_or_create(
            device_code=f'DEV-{i:03d}',
            defaults={
                'device_name': f'测试仪-{i:03d}',
                'device_type': device_type,
                'status': 'running' if i % 3 != 0 else 'stopped'
            }
        )
        devices.append(device)
        
        # 创建设备性能统计
        stats, _ = DevicePerformanceStats.objects.update_or_create(
            device=device,
            stats_date=datetime.now().date(),
            defaults={
                'status': 'running' if i % 3 != 0 else 'stopped',
                'oee_avg': 80 + (i % 20),
                'yield_avg': 95 + (i % 5),
                'last_update': timezone.now()
            }
        )
    
    print(f"✓ 创建了{len(devices)}台设备")
    
    # 创建产品
    products = []
    for i in range(1, 4):
        product, created = Product.objects.get_or_create(
            product_code=f'PROD-{i:03d}',
            defaults={
                'product_name': f'产品{i}',
                'specification': f'规格{i}'
            }
        )
        products.append(product)
    
    print(f"✓ 创建了{len(products)}个产品")
    
    # 创建不良类型
    defect_types = []
    defect_data = [
        ('DEF-001', '外观缺陷'),
        ('DEF-002', '尺寸超差'),
        ('DEF-003', '功能失效'),
        ('DEF-004', '材料不良'),
        ('DEF-005', '其他'),
    ]
    
    for code, name in defect_data:
        dt, _ = DefectType.objects.get_or_create(
            code=code,
            defaults={'name': name}
        )
        defect_types.append(dt)
    
    print(f"✓ 创建了{len(defect_types)}种不良类型")
    
    # 创建测试记录(最近7天)
    print("\n创建测试记录...")
    test_records_count = 0
    for day_offset in range(7):
        test_date = timezone.now().date() - timedelta(days=day_offset)
        
        for device in devices[:5]:  # 前5台设备
            for product in products:
                # 每天每台设备每个产品生成3条记录
                for hour in [9, 14, 18]:
                    tested_at = datetime.combine(test_date, datetime.min.time()) + timedelta(hours=hour)
                    
                    good_count = 90 + (device.id % 10)
                    bad_count = 5 + (device.id % 5)
                    oee = 80 + (device.id % 15) + (hour % 3)
                    
                    record = TestRecord.objects.create(
                        device=device,
                        product=product,
                        product_batch=f'BATCH-{test_date.strftime("%Y%m%d")}-{device.id}',
                        good_count=good_count,
                        bad_count=bad_count,
                        oee=oee,
                        quality_rate=round((good_count / (good_count + bad_count)) * 100, 2),
                        defect_type=f'DEF-00{(device.id % 5) + 1}' if bad_count > 0 else '',
                        tested_at=tested_at
                    )
                    test_records_count += 1
    
    print(f"✓ 创建了{test_records_count}条测试记录")
    
    # 创建SPC分析数据
    print("\n创建SPC分析数据...")
    spc_count = 0
    for product in products[:2]:  # 前2个产品
        for process in ['voltage', 'current']:
            for day_offset in range(7):
                period_start = timezone.now().date() - timedelta(days=day_offset)
                period_end = period_start + timedelta(days=1)
                
                mean = 220 + (product.id * 2) + (day_offset % 3)
                std = 3 + (product.id % 2)
                cpk = 1.3 + (day_offset % 5) / 10
                
                spc = SPCAnalysis.objects.create(
                    product=product,
                    process=process,
                    parameter_name=f'test_{process}',
                    usl=230,
                    lsl=210,
                    mean=mean,
                    std=std,
                    ucl=mean + 3*std,
                    lcl=mean - 3*std,
                    cl=mean,
                    cpk=cpk,
                    cp=cpk + 0.1,
                    cpu=cpk + 0.05,
                    cpl=cpk - 0.05,
                    sigma_level=cpk * 3,
                    is_capable=cpk >= 1.33,
                    is_stable=True,
                    sample_size=120,
                    period_start=datetime.combine(period_start, datetime.min.time()),
                    period_end=datetime.combine(period_end, datetime.min.time()) - timedelta(seconds=1),
                    period_type='daily'
                )
                spc_count += 1
    
    print(f"✓ 创建了{spc_count}条SPC分析记录")
    
    # 创建不良统计数据
    print("\n创建不良统计数据...")
    defect_stat_count = 0
    today = timezone.now().date()
    
    for device in devices[:5]:
        total_defects = 0
        stats_list = []
        
        for i, dt in enumerate(defect_types):
            count = 100 - (i * 20) + (device.id % 10)
            total_defects += count
            
            stat = DefectStatistics.objects.create(
                defect_type=dt,
                device=device,
                count=count,
                total_defects_in_period=500,  # 假设总数
                period_type='daily',
                period_start=datetime.combine(today, datetime.min.time()),
                period_end=datetime.combine(today, datetime.max.time()),
            )
            stats_list.append(stat)
            defect_stat_count += 1
        
        # 更新占比
        for stat in stats_list:
            stat.ratio = round((stat.count / total_defects) * 100, 2) if total_defects > 0 else 0
            stat.save()
    
    print(f"✓ 创建了{defect_stat_count}条不良统计记录")
    
    print("\n" + "=" * 80)
    print("测试数据创建完成!")
    print("=" * 80)
    
    return {
        'devices': devices,
        'products': products,
        'defect_types': defect_types,
    }


def test_realtime_data_api():
    """测试实时数据接口"""
    print("\n" + "=" * 80)
    print("测试接口: GET /api/realtime/data")
    print("=" * 80)
    
    from apps.api_core.views import RealtimeDataView
    from rest_framework.request import Request
    from rest_framework.test import APIRequestFactory
    
    factory = APIRequestFactory()
    
    # 测试1: 获取最新10条数据
    print("\n[测试1] 获取最新10条数据")
    request = factory.get('/api/realtime/data', {'limit': 10})
    view = RealtimeDataView.as_view()
    response = view(request)
    
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.data, ensure_ascii=False, indent=2)[:500]}...")
    
    # 测试2: 按设备筛选
    print("\n[测试2] 按设备ID=1筛选")
    request = factory.get('/api/realtime/data', {'device_id': 1, 'limit': 5})
    response = view(request)
    
    print(f"状态码: {response.status_code}")
    print(f"返回记录数: {len(response.data.get('data', []))}")


def test_oee_trend_api():
    """测试OEE趋势接口"""
    print("\n" + "=" * 80)
    print("测试接口: GET /api/oee/trend")
    print("=" * 80)
    
    from apps.api_core.views import OEETrendView
    from rest_framework.test import APIRequestFactory
    
    factory = APIRequestFactory()
    
    # 测试1: 查询设备1的OEE趋势
    print("\n[测试1] 查询设备1最近7天的OEE趋势")
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=7)
    
    request = factory.get('/api/oee/trend', {
        'device_id': 1,
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'interval': 'day'
    })
    
    view = OEETrendView.as_view()
    response = view(request)
    
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.data.get('data', {})
        print(f"设备: {data.get('device_code')}")
        print(f"趋势数据点数: {len(data.get('trend', []))}")
        if data.get('trend'):
            print(f"第一条数据: {json.dumps(data['trend'][0], ensure_ascii=False)}")


def test_yield_trend_api():
    """测试良率趋势接口"""
    print("\n" + "=" * 80)
    print("测试接口: GET /api/yield/trend")
    print("=" * 80)
    
    from apps.api_core.views import YieldTrendView
    from rest_framework.test import APIRequestFactory
    
    factory = APIRequestFactory()
    
    # 测试1: 查询最近7天的良率趋势
    print("\n[测试1] 查询最近7天的良率趋势")
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=7)
    
    request = factory.get('/api/yield/trend', {
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat()
    })
    
    view = YieldTrendView.as_view()
    response = view(request)
    
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.data.get('data', {})
        print(f"趋势数据天数: {len(data.get('trend', []))}")


def test_spc_data_api():
    """测试SPC数据接口"""
    print("\n" + "=" * 80)
    print("测试接口: GET /api/spc/data")
    print("=" * 80)
    
    from apps.api_core.views import SPCDataView
    from rest_framework.test import APIRequestFactory
    
    factory = APIRequestFactory()
    
    # 测试1: 查询产品1的电压工艺SPC数据
    print("\n[测试1] 查询产品1的电压工艺SPC数据")
    request = factory.get('/api/spc/data', {
        'product_id': 1,
        'process': 'voltage'
    })
    
    view = SPCDataView.as_view()
    response = view(request)
    
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.data.get('data', {})
        print(f"产品: {data.get('product_code')}")
        print(f"工艺: {data.get('process')}")
        print(f"SPC数据点数: {len(data.get('spc_data', []))}")
        if data.get('spc_data'):
            first = data['spc_data'][0]
            print(f"第一条CPK: {first.get('cpk')}, 是否有能力: {first.get('is_capable')}")


def test_defect_pareto_api():
    """测试不良Pareto接口"""
    print("\n" + "=" * 80)
    print("测试接口: GET /api/defect/pareto")
    print("=" * 80)
    
    from apps.api_core.views import DefectParetoView
    from rest_framework.test import APIRequestFactory
    
    factory = APIRequestFactory()
    
    # 测试1: 查询今天的不良Pareto分析
    print("\n[测试1] 查询今天的不良Pareto分析")
    request = factory.get('/api/defect/pareto', {
        'period_type': 'daily',
        'date': datetime.now().date().isoformat()
    })
    
    view = DefectParetoView.as_view()
    response = view(request)
    
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.data.get('data', {})
        print(f"总不良数: {data.get('total_defects')}")
        print(f"不良类型数: {len(data.get('pareto', []))}")
        
        pareto = data.get('pareto', [])
        if pareto:
            print("\nPareto分析结果:")
            for item in pareto[:3]:  # 显示前3种
                print(f"  {item['defect_name']}: {item['count']}个 "
                      f"(占比{item['ratio']}%, 累积{item['cumulative_ratio']}%)")


def test_device_status_api():
    """测试设备状态接口"""
    print("\n" + "=" * 80)
    print("测试接口: GET /api/device/status")
    print("=" * 80)
    
    from apps.api_core.views import DeviceStatusView
    from rest_framework.test import APIRequestFactory
    
    factory = APIRequestFactory()
    
    # 测试1: 获取第1页设备状态
    print("\n[测试1] 获取第1页设备状态(每页5条)")
    request = factory.get('/api/device/status', {
        'page': 1,
        'page_size': 5
    })
    
    view = DeviceStatusView.as_view()
    response = view(request)
    
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.data.get('data', {})
        print(f"总设备数: {data.get('count')}")
        print(f"当前页: {data.get('page')}/{data.get('total_pages')}")
        print(f"本页设备数: {len(data.get('results', []))}")
        
        results = data.get('results', [])
        if results:
            print("\n设备状态:")
            for device in results:
                print(f"  {device['device_code']}: {device['status_display']} "
                      f"(健康度:{device['health_score']})")
    
    # 测试2: 筛选运行中的设备
    print("\n[测试2] 筛选运行中的设备")
    request = factory.get('/api/device/status', {
        'status': 'running',
        'page': 1,
        'page_size': 10
    })
    
    response = view(request)
    if response.status_code == 200:
        data = response.data.get('data', {})
        print(f"运行中设备数: {data.get('count')}")


def main():
    """主函数"""
    print("\n" + "=" * 80)
    print("MES平台API接口测试")
    print("=" * 80)
    
    # 创建测试数据
    test_data = setup_test_data()
    
    # 测试所有API接口
    try:
        test_realtime_data_api()
        test_oee_trend_api()
        test_yield_trend_api()
        test_spc_data_api()
        test_defect_pareto_api()
        test_device_status_api()
        
        print("\n" + "=" * 80)
        print("✅ 所有API接口测试完成!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
