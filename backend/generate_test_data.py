"""
生成测试数据脚本
用法: python generate_test_data.py
"""
import os
import sys
import django
from datetime import datetime, timedelta
import random

# 设置Django环境
sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mes_platform.settings.development')
django.setup()

from apps.devices.models import Device, DeviceType
from apps.production_data.models import ProductionLine, Product, TestRecord, TestParameter
from apps.quality_analysis.models import DefectType

def generate_test_data():
    """生成测试数据"""
    print("=" * 60)
    print("开始生成测试数据...")
    print("=" * 60)
    
    # 1. 创建设备类型
    print("\n[1/5] 创建设备类型...")
    device_types = [
        {'name': 'SMT贴片机'},
        {'name': '回流焊'},
        {'name': 'AOI检测'},
        {'name': 'ICT测试'},
        {'name': 'FCT测试'},
    ]
    
    for dt_data in device_types:
        DeviceType.objects.get_or_create(**dt_data)
    print(f"OK 创建了 {len(device_types)} 个设备类型")
    
    # 2. 创建产线
    print("\n[2/5] 创建产线...")
    lines = [
        {'line_code': 'LINE-A', 'line_name': 'SMT生产线A'},
        {'line_code': 'LINE-B', 'line_name': 'SMT生产线B'},
        {'line_code': 'LINE-C', 'line_name': '组装线C'},
    ]
    
    for line_data in lines:
        ProductionLine.objects.get_or_create(**line_data)
    print(f"OK 创建了 {len(lines)} 条产线")
    
    # 3. 创建产品
    print("\n[3/5] 创建产品...")
    products = [
        {'product_code': 'PROD-001', 'product_name': '智能手机主板'},
        {'product_code': 'PROD-002', 'product_name': '平板电脑主板'},
        {'product_code': 'PROD-003', 'product_name': '物联网模块'},
    ]
    
    for prod_data in products:
        Product.objects.get_or_create(**prod_data)
    print(f"OK 创建了 {len(products)} 个产品")
    
    # 4. 创建设备
    print("\n[4/5] 创建设备...")
    devices = []
    for i in range(1, 11):
        device_type = DeviceType.objects.all()[i % len(DeviceType.objects.all())]
        
        device, created = Device.objects.get_or_create(
            device_code=f'DEV-{i:03d}',
            defaults={
                'device_name': f'{device_type.name}-{i}',
                'device_type': device_type,
                'status': random.choice(['online', 'offline', 'maintenance']),
                'ip_address': f'192.168.1.{100+i}',
            }
        )
        if created:
            devices.append(device)
    
    print(f"OK 创建了 {len(devices)} 个设备")
    
    # 5. 创建测试记录
    print("\n[5/5] 创建测试记录(最近7天)...")
    test_records_count = 0
    
    # 获取所有设备和产品
    all_devices = list(Device.objects.all())
    all_products = list(Product.objects.all())
    
    # 生成过去7天的数据
    for day_offset in range(7):
        test_date = datetime.now() - timedelta(days=day_offset)
        
        # 每天生成约50-100条记录
        num_records = random.randint(50, 100)
        
        for _ in range(num_records):
            device = random.choice(all_devices)
            product = random.choice(all_products)
            
            # 随机测试结果
            test_result = random.choices(
                ['pass', 'fail'],
                weights=[95, 5],  # 95%通过率
                k=1
            )[0]
            
            # 创建测试记录
            record = TestRecord.objects.create(
                device=device,
                test_result=test_result,
                tested_at=test_date - timedelta(
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59),
                    seconds=random.randint(0, 59)
                ),
            )
            
            # 创建测试参数
            params = [
                ('Voltage_V', round(random.uniform(3.2, 3.4), 3)),
                ('Current_mA', round(random.uniform(500, 1500), 2)),
                ('Frequency_MHz', round(random.uniform(99.5, 100.5), 2)),
                ('Temperature_C', round(random.uniform(20, 30), 1)),
            ]
            
            for param_name, param_value in params:
                TestParameter.objects.create(
                    test_record=record,
                    parameter_name=param_name,
                    parameter_value=param_value,
                )
            
            test_records_count += 1
        
        print(f"  OK {test_date.strftime('%Y-%m-%d')}: 生成了 {num_records} 条记录")
    
    print(f"\nOK 总共创建了 {test_records_count} 条测试记录")
    
    # 6. 创建不良类型
    print("\n[6/6] 创建不良类型...")
    defect_types = [
        {'code': 'DEF-001', 'name': '焊接不良', 'category': '工艺'},
        {'code': 'DEF-002', 'name': '元件缺失', 'category': '装配'},
        {'code': 'DEF-003', 'name': '短路', 'category': '电气'},
        {'code': 'DEF-004', 'name': '开路', 'category': '电气'},
        {'code': 'DEF-005', 'name': '虚焊', 'category': '工艺'},
        {'code': 'DEF-006', 'name': '偏移', 'category': '位置'},
    ]
    
    for defect_data in defect_types:
        DefectType.objects.get_or_create(**defect_data)
    print(f"OK 创建了 {len(defect_types)} 个不良类型")
    
    print("\n" + "=" * 60)
    print("SUCCESS 测试数据生成完成!")
    print("=" * 60)
    print(f"\n数据统计:")
    print(f"  - 设备类型: {DeviceType.objects.count()}")
    print(f"  - 产线: {ProductionLine.objects.count()}")
    print(f"  - 产品: {Product.objects.count()}")
    print(f"  - 设备: {Device.objects.count()}")
    print(f"  - 测试记录: {TestRecord.objects.count()}")
    print(f"  - 测试参数: {TestParameter.objects.count()}")
    print(f"  - 不良类型: {DefectType.objects.count()}")
    print("\n现在可以访问 http://localhost:8001/ 查看数据!")

if __name__ == '__main__':
    try:
        generate_test_data()
    except Exception as e:
        print(f"\nERROR 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
