"""
数据模拟与ETL模块 - 快速测试脚本

用法:
    python manage.py shell < scripts/test_data_simulation.py
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mes_platform.settings.development')
django.setup()

from datetime import datetime
from apps.data_simulation.services import DataSimulationService
from apps.etl_processor.transformers import ETLPipeline
from apps.devices.models import Device, DeviceType
from apps.production_data.models import ProductionLine, Product


def setup_test_data():
    """创建测试基础数据"""
    print("=" * 60)
    print("Step 1: 创建基础数据")
    print("=" * 60)
    
    # 创建设备类型
    device_type, _ = DeviceType.objects.get_or_create(
        name='测试仪',
        defaults={'description': '电气测试设备'}
    )
    
    # 创建120台设备
    devices = []
    for i in range(1, 121):
        device, created = Device.objects.get_or_create(
            device_code=f'DEV-{i:03d}',
            defaults={
                'device_name': f'测试仪-{i:03d}',
                'device_type': device_type,
                'status': 'online',
                'is_active': True
            }
        )
        devices.append(device)
        if created:
            print(f"  ✓ 创建设备: {device.device_code}")
    
    # 创建产品
    product, _ = Product.objects.get_or_create(
        product_code='PROD-001',
        defaults={
            'product_name': '智能控制器A型',
            'is_active': True
        }
    )
    
    # 创建生产线
    line, _ = ProductionLine.objects.get_or_create(
        line_code='LINE-A01',
        defaults={
            'line_name': 'A线-组装车间',
            'is_active': True
        }
    )
    
    print(f"\n✓ 基础数据准备完成:")
    print(f"  - 设备: {len(devices)}台")
    print(f"  - 产品: {product.product_code}")
    print(f"  - 产线: {line.line_code}")
    
    return devices, product, line


def test_data_generation():
    """测试数据生成"""
    print("\n" + "=" * 60)
    print("Step 2: 测试数据生成")
    print("=" * 60)
    
    # 生成一批数据
    timestamp = datetime.now()
    records = DataSimulationService.generate_batch_records(
        batch_size=10,  # 测试用10条
        timestamp=timestamp
    )
    
    print(f"\n✓ 生成了 {len(records)} 条数据")
    print(f"\n示例数据:")
    if records:
        sample = records[0]
        for key, value in list(sample.items())[:10]:
            print(f"  {key}: {value}")


def test_etl_pipeline():
    """测试ETL流程"""
    print("\n" + "=" * 60)
    print("Step 3: 测试ETL处理")
    print("=" * 60)
    
    # 生成测试数据
    raw_records = DataSimulationService.generate_batch_records(
        batch_size=20,
        timestamp=datetime.now()
    )
    
    print(f"\n原始数据: {len(raw_records)}条")
    
    # 添加一些异常数据用于测试清洗
    raw_records.append({
        'device_id': 1,
        'product_id': 1,
        'oee': 150,  # 异常OEE
        'good_count': 100,
        'bad_count': -5,  # 异常负数
        'tested_at': datetime.now(),
    })
    
    raw_records.append({
        'device_id': 1,
        'product_id': 1,
        'oee': 85,
        'good_count': 100,
        'bad_count': 0,
        'tested_at': datetime.now(),
    })  # 重复数据
    
    print(f"加入异常数据后: {len(raw_records)}条")
    
    # ETL处理
    etl_pipeline = ETLPipeline()
    result = etl_pipeline.process(raw_records)
    
    print(f"\n✓ ETL处理结果:")
    print(f"  - 总数: {result['total']}")
    print(f"  - 有效: {result['valid']}")
    print(f"  - 无效: {result['invalid']}")
    print(f"  - 去重: {result['duplicates']}")
    print(f"  - 入库: {result['loaded']}")
    print(f"  - 错误: {result['errors']}")
    print(f"  - 耗时: {result['duration']}s")


def test_performance():
    """性能测试"""
    print("\n" + "=" * 60)
    print("Step 4: 性能测试")
    print("=" * 60)
    
    import time
    
    # 测试生成速度
    start = time.time()
    records = DataSimulationService.generate_batch_records(
        batch_size=120,
        timestamp=datetime.now()
    )
    gen_time = time.time() - start
    
    print(f"\n✓ 生成120条数据耗时: {gen_time:.3f}s")
    print(f"  吞吐量: {120/gen_time:.0f}条/秒")
    
    # 测试ETL速度
    start = time.time()
    etl_pipeline = ETLPipeline()
    result = etl_pipeline.process(records)
    etl_time = time.time() - start
    
    print(f"\n✓ ETL处理120条数据耗时: {etl_time:.3f}s")
    print(f"  吞吐量: {120/etl_time:.0f}条/秒")
    print(f"  成功入库: {result['loaded']}条")
    
    # 预估日产量
    total_time = gen_time + etl_time
    daily_capacity = (86400 / total_time) * 120
    print(f"\n📊 预估日产量: {daily_capacity:,.0f}条")


def main():
    """主测试流程"""
    print("\n" + "🚀" * 30)
    print("MES平台数据模拟与ETL模块 - 测试套件")
    print("🚀" * 30 + "\n")
    
    try:
        # Step 1: 创建基础数据
        devices, product, line = setup_test_data()
        
        # Step 2: 测试数据生成
        test_data_generation()
        
        # Step 3: 测试ETL流程
        test_etl_pipeline()
        
        # Step 4: 性能测试
        test_performance()
        
        print("\n" + "=" * 60)
        print("✅ 所有测试完成!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
