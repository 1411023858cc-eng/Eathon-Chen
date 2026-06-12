# MES平台数据库模型 - 快速参考

## 📊 核心表清单 (12个表)

### 生产数据模块 (5个表)
1. `production_data_production_line` - 生产线
2. `production_data_work_station` - 工位
3. `production_data_product` - 产品
4. `production_data_test_record` ⭐ - **生产测试记录(核心)**
5. `production_data_test_parameter` - 测试参数

### 设备管理模块 (4个表)
6. `devices_device_type` - 设备类型
7. `devices_device` - 设备
8. `devices_device_status_history` - 设备状态历史
9. `devices_device_performance_stats` ⭐ - **设备性能统计**

### 质量分析模块 (4个表)
10. `quality_analysis_defect_type` - 不良类型
11. `quality_analysis_quality_alert` - 质量告警
12. `quality_analysis_defect_statistics` ⭐ - **不良分类统计**
13. `quality_analysis_spc_analysis` ⭐ - **SPC质量分析**

---

## 🔑 关键字段速查

### TestRecord (生产测试记录)
```python
# 核心字段
device_id          # 设备FK
product_id         # 产品FK
production_line_id # 生产线FK
work_station_id    # 工位FK
product_batch      # 批次号
good_count         # 良品数
bad_count          # 不良品数
oee                # OEE(%)
tested_at          # 测试时间
```

### DevicePerformanceStats (设备性能)
```python
device_id     # 设备FK(OneToOne)
status        # 运行/停机/异常
oee_avg       # 平均OEE
yield_avg     # 平均良率
stats_date    # 统计日期
health_score  # 健康度(自动计算)
```

### DefectStatistics (不良统计)
```python
defect_type_id    # 不良类型FK
count             # 不良数量
ratio             # 占比%
period_type       # 周期类型
period_start      # 周期开始
cumulative_ratio  # Pareto累积%
```

### SPCAnalysis (SPC分析)
```python
product_id      # 产品FK
process         # 工艺过程
mean            # 平均值
std             # 标准差
ucl/lcl/cl      # 控制限
cp/cpk          # 过程能力
sigma_level     # 西格玛水平
is_capable      # 是否有能力(CPK≥1.33)
```

---

## 🔗 关联关系

```
ProductionLine (1) ──→ (N) WorkStation
DeviceType (1) ──────→ (N) Device
Product (1) ─────────→ (N) TestRecord
Device (1) ──────────→ (N) TestRecord
TestRecord (1) ──────→ (N) TestParameter
Device (1) ──────────→ (1) DevicePerformanceStats
DefectType (1) ──────→ (N) DefectStatistics
```

---

## 💡 常用查询示例

### Django ORM查询

```python
from apps.production_data.models import TestRecord, ProductionLine
from apps.devices.models import Device
from apps.quality_analysis.models import SPCAnalysis

# 1. 查询设备今日测试记录
TestRecord.objects.filter(
    device=device,
    tested_at__date=today
).order_by('-tested_at')

# 2. 计算产线平均OEE
from django.db.models import Avg
ProductionLine.objects.annotate(
    avg_oee=Avg('test_records__oee')
)

# 3. 获取SPK分析
SPCAnalysis.objects.filter(
    product=product,
    process='voltage',
    period_start__gte=last_7_days
).order_by('-period_start')

# 4. Pareto分析
from apps.quality_analysis.models import DefectStatistics
DefectStatistics.objects.filter(
    period_type='daily',
    period_start=today
).order_by('-count')[:10]
```

---

## 📈 关键指标计算公式

### OEE (设备综合效率)
```
OEE = 可用率 × 性能率 × 质量率 / 10000

可用率 = 运行时间 / 计划时间 × 100
性能率 = 实际产量 / 理论产量 × 100
质量率 = 良品数 / 总产量 × 100
```

### CPK (过程能力指数)
```
CPK = min(CPU, CPL)

CPU = (USL - Mean) / (3 × Std)
CPL = (Mean - LSL) / (3 × Std)

判定标准:
- CPK ≥ 1.67: 优秀
- 1.33 ≤ CPK < 1.67: 良好
- 1.0 ≤ CPK < 1.33: 一般
- CPK < 1.0: 需要改进
```

### 设备健康度
```
health_score = OEE × 0.6 + 良率 × 0.4

范围: 0-100分
```

---

## 🚀 快速开始

### 1. 创建迁移
```bash
cd backend
python manage.py makemigrations production_data devices quality_analysis
```

### 2. 执行迁移
```bash
python manage.py migrate
```

### 3. 创建初始数据
```python
# 在Django Shell中
from apps.devices.models import DeviceType, Device
from apps.production_data.models import ProductionLine, Product

# 创建设备类型
DeviceType.objects.create(name='测试仪', description='电气测试设备')

# 创建生产线
ProductionLine.objects.create(
    line_code='LINE-A01',
    line_name='A线-组装车间'
)

# 创建产品
Product.objects.create(
    product_code='PROD-001',
    product_name='产品型号A'
)
```

### 4. 录入测试数据
```python
from apps.production_data.models import TestRecord
from datetime import datetime

TestRecord.objects.create(
    device=device,
    product=product,
    production_line=line,
    product_batch='BATCH-20260612-001',
    good_count=95,
    bad_count=5,
    oee=85.5,
    tested_at=datetime.now()
)
```

---

## 📚 相关文档

- [完整数据库设计文档](./DATABASE_DESIGN.md)
- [项目架构说明](../README.md)
- [快速开始指南](./QUICKSTART.md)

---

**提示**: 所有模型都包含中文注释和详细的docstring,可直接查看models.py文件获取更多信息。
