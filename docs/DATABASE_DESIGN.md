# MES平台MySQL数据库模型设计文档

## 📊 数据库概览

本数据库设计基于Django ORM实现,包含**4大模块**,共**12个核心表**,覆盖生产测试、设备管理、质量分析等完整业务流程。

### 模块划分
1. **生产数据模块** (production_data) - 5个表
2. **设备管理模块** (devices) - 4个表  
3. **质量分析模块** (quality_analysis) - 4个表
4. **API核心模块** (api_core) - 无数据表

---

## 🏭 一、生产数据模块 (production_data)

### 1.1 ProductionLine - 生产线表

**业务用途**: 管理工厂的生产线信息,支持多产线并行生产

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| line_code | CharField(50) | 生产线编号 | UNIQUE, INDEX |
| line_name | CharField(200) | 生产线名称 | - |
| description | TextField | 描述 | NULL |
| is_active | BooleanField | 是否激活 | DEFAULT=True |
| created_at | DateTimeField | 创建时间 | AUTO |
| updated_at | DateTimeField | 更新时间 | AUTO |

**示例数据**:
```python
{
    "line_code": "LINE-A01",
    "line_name": "A线-组装车间",
    "description": "主要产品组装线"
}
```

---

### 1.2 WorkStation - 工位表

**业务用途**: 记录生产线上的各个工位/工作站,支持工位级别的精细化管理

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| station_code | CharField(50) | 工位编号 | UNIQUE, INDEX |
| station_name | CharField(200) | 工位名称 | - |
| production_line_id | ForeignKey | 所属生产线 | FK → ProductionLine, INDEX |
| description | TextField | 描述 | NULL |
| is_active | BooleanField | 是否激活 | DEFAULT=True |
| created_at | DateTimeField | 创建时间 | AUTO |
| updated_at | DateTimeField | 更新时间 | AUTO |

**关联关系**: 
- 多对一: WorkStation → ProductionLine (多个工位属于一条产线)

---

### 1.3 Product - 产品表

**业务用途**: 管理产品型号和规格信息

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| product_code | CharField(100) | 产品编号 | UNIQUE, INDEX |
| product_name | CharField(200) | 产品名称 | - |
| specification | TextField | 规格说明 | NULL |
| category | CharField(100) | 产品分类 | NULL |
| is_active | BooleanField | 是否激活 | DEFAULT=True |
| created_at | DateTimeField | 创建时间 | AUTO |
| updated_at | DateTimeField | 更新时间 | AUTO |

---

### 1.4 TestRecord - 生产测试记录表 ⭐核心表

**业务用途**: 
- 记录每次生产测试的完整信息
- 统计良品/不良品数量
- 计算OEE(设备综合效率)
- 支持质量追溯和分析

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| device_id | ForeignKey | 设备 | FK → Device, INDEX |
| product_id | ForeignKey | 产品 | FK → Product, NULL, INDEX |
| production_line_id | ForeignKey | 生产线 | FK → ProductionLine, NULL, INDEX |
| work_station_id | ForeignKey | 工位 | FK → WorkStation, NULL, INDEX |
| product_batch | CharField(100) | 产品批次 | INDEX |
| test_result | CharField(20) | 测试结果 | pass/fail/pending, INDEX |
| good_count | IntegerField | 良品数量 | DEFAULT=0 |
| bad_count | IntegerField | 不良品数量 | DEFAULT=0 |
| total_count | IntegerField | 总数量 | AUTO(good+bad) |
| oee | FloatField | 设备综合效率(%) | 0-100, NULL, INDEX |
| availability | FloatField | 可用率(%) | NULL |
| performance | FloatField | 性能率(%) | NULL |
| quality_rate | FloatField | 质量率(%) | AUTO计算 |
| defect_type | CharField(100) | 不良类型代码 | NULL |
| defect_description | TextField | 不良描述 | NULL |
| tested_at | DateTimeField | 测试时间 | INDEX |
| start_time | DateTimeField | 开始时间 | NULL |
| end_time | DateTimeField | 结束时间 | NULL |
| duration_seconds | IntegerField | 持续时间(秒) | NULL |
| operator | CharField(100) | 操作员 | NULL |
| supervisor | CharField(100) | 主管 | NULL |
| shift | CharField(20) | 班次 | 早/中/晚班 |
| remarks | TextField | 备注 | NULL |
| created_at | DateTimeField | 创建时间 | AUTO |
| updated_at | DateTimeField | 更新时间 | AUTO |

**索引设计**:
```python
indexes = [
    ('device', '-tested_at'),      # 设备维度查询
    ('product', '-tested_at'),     # 产品维度查询
    ('production_line', '-tested_at'),  # 产线维度查询
    ('work_station', '-tested_at'),     # 工位维度查询
    ('product_batch'),             # 批次追溯
    ('test_result'),               # 结果筛选
    ('-oee'),                      # OEE排序
]
```

**自动计算逻辑**:
```python
def save(self):
    # 总数 = 良品 + 不良品
    self.total_count = self.good_count + self.bad_count
    
    # 质量率 = 良品 / 总数 * 100
    if self.total_count > 0:
        self.quality_rate = (self.good_count / self.total_count) * 100
    
    # OEE = 可用率 × 性能率 × 质量率 / 10000
    if self.availability and self.performance and self.quality_rate:
        self.oee = (self.availability * self.performance * self.quality_rate) / 10000
```

**示例数据**:
```python
{
    "device_id": 1,
    "product_id": 5,
    "production_line_id": 2,
    "work_station_id": 8,
    "product_batch": "BATCH-20260612-001",
    "test_result": "pass",
    "good_count": 95,
    "bad_count": 5,
    "total_count": 100,
    "oee": 85.5,
    "availability": 95.0,
    "performance": 92.0,
    "quality_rate": 95.0,
    "tested_at": "2026-06-12 10:30:00"
}
```

---

### 1.5 TestParameter - 测试参数表

**业务用途**: 存储每个测试记录的详细参数值(电压、电流、温度等)

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| test_record_id | ForeignKey | 测试记录 | FK → TestRecord, CASCADE, INDEX |
| parameter_name | CharField(100) | 参数名称 | voltage/current等 |
| parameter_value | FloatField | 参数值 | - |
| unit | CharField(50) | 单位 | V/A/°C等 |
| standard_min | FloatField | 标准下限 | NULL |
| standard_max | FloatField | 标准上限 | NULL |
| is_out_of_spec | BooleanField | 是否超差 | AUTO判断 |

**关联关系**: 
- 一对多: TestRecord → TestParameter (一个测试记录有多个参数)

**自动超差判断**:
```python
def save(self):
    if self.standard_min and self.standard_max:
        self.is_out_of_spec = not (self.standard_min <= self.parameter_value <= self.standard_max)
```

---

## 🔧 二、设备管理模块 (devices)

### 2.1 DeviceType - 设备类型表

**业务用途**: 分类管理不同类型的设备

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| name | CharField(100) | 类型名称 | UNIQUE |
| description | TextField | 描述 | NULL |
| created_at | DateTimeField | 创建时间 | AUTO |
| updated_at | DateTimeField | 更新时间 | AUTO |

---

### 2.2 Device - 设备表

**业务用途**: 管理所有生产设备的基础信息

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| device_code | CharField(50) | 设备编号 | UNIQUE, INDEX |
| device_name | CharField(200) | 设备名称 | - |
| device_type_id | ForeignKey | 设备类型 | FK → DeviceType |
| status | CharField(20) | 状态 | online/offline/maintenance/error, INDEX |
| ip_address | GenericIPAddressField | IP地址 | NULL |
| location | CharField(200) | 位置 | NULL |
| manufacturer | CharField(200) | 制造商 | NULL |
| model | CharField(100) | 型号 | NULL |
| install_date | DateField | 安装日期 | NULL |
| last_maintenance_date | DateField | 最后维护日期 | NULL |
| is_active | BooleanField | 是否激活 | DEFAULT=True |
| created_at | DateTimeField | 创建时间 | AUTO |
| updated_at | DateTimeField | 更新时间 | AUTO |

---

### 2.3 DeviceStatusHistory - 设备状态历史表

**业务用途**: 记录设备状态变更历史,用于故障分析和维护追溯

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| device_id | ForeignKey | 设备 | FK → Device, CASCADE, INDEX |
| old_status | CharField(20) | 旧状态 | - |
| new_status | CharField(20) | 新状态 | - |
| changed_at | DateTimeField | 变更时间 | AUTO, INDEX |
| changed_by | CharField(100) | 操作人 | NULL |
| remark | TextField | 备注 | NULL |

**索引**: `(device, -changed_at)` - 快速查询设备状态历史

---

### 2.4 DevicePerformanceStats - 设备性能统计表 ⭐新增

**业务用途**: 
- 记录设备的实时状态和性能指标
- 统计平均OEE和良率
- 支持设备健康度监控
- 用于设备维护决策

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| device_id | OneToOneField | 设备 | FK → Device, CASCADE, UNIQUE |
| status | CharField(20) | 当前状态 | running/stopped/idle/error等, INDEX |
| status_description | TextField | 状态描述 | NULL |
| oee_avg | FloatField | 平均OEE(%) | 最近30天, NULL, INDEX |
| yield_avg | FloatField | 平均良率(%) | 最近30天, NULL, INDEX |
| availability_avg | FloatField | 平均可用率(%) | NULL |
| performance_avg | FloatField | 平均性能率(%) | NULL |
| quality_avg | FloatField | 平均质量率(%) | NULL |
| total_run_time | FloatField | 总运行时间(小时) | DEFAULT=0 |
| total_idle_time | FloatField | 总待机时间(小时) | DEFAULT=0 |
| total_down_time | FloatField | 总停机时间(小时) | DEFAULT=0 |
| total_production | IntegerField | 总产量 | DEFAULT=0 |
| total_defects | IntegerField | 总不良数 | DEFAULT=0 |
| last_update | DateTimeField | 最后更新时间 | AUTO, INDEX |
| last_running_time | DateTimeField | 最后运行时间 | NULL |
| last_stop_time | DateTimeField | 最后停机时间 | NULL |
| stats_date | DateField | 统计日期 | INDEX |
| created_at | DateTimeField | 创建时间 | AUTO |
| updated_at | DateTimeField | 更新时间 | AUTO |

**唯一约束**: `(device, stats_date)` - 每台设备每天一条统计记录

**健康度计算**:
```python
@property
def health_score(self):
    """设备健康度 (0-100分)"""
    if not self.oee_avg:
        return 0
    # OEE权重60%, 良率权重40%
    yield_weight = self.yield_avg or 100
    return (self.oee_avg * 0.6) + (yield_weight * 0.4)
```

**示例数据**:
```python
{
    "device_id": 1,
    "status": "running",
    "oee_avg": 85.5,
    "yield_avg": 97.2,
    "total_run_time": 1250.5,
    "total_production": 50000,
    "total_defects": 1200,
    "stats_date": "2026-06-12",
    "health_score": 90.18  # 自动计算
}
```

---

## 📈 三、质量分析模块 (quality_analysis)

### 3.1 DefectType - 不良类型表

**业务用途**: 定义和管理不良类型分类

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| code | CharField(50) | 不良代码 | UNIQUE |
| name | CharField(200) | 不良名称 | - |
| category | CharField(100) | 分类 | NULL |
| description | TextField | 描述 | NULL |
| is_active | BooleanField | 是否激活 | DEFAULT=True |
| created_at | DateTimeField | 创建时间 | AUTO |

**示例不良类型**:
- `DEF-001`: 外观缺陷
- `DEF-002`: 尺寸超差
- `DEF-003`: 功能失效
- `DEF-004`: 材料不良

---

### 3.2 QualityAlert - 质量告警表

**业务用途**: 记录质量异常告警,支持分级管理和确认机制

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| alert_level | CharField(20) | 告警级别 | info/warning/critical, INDEX |
| alert_type | CharField(100) | 告警类型 | - |
| message | TextField | 告警信息 | - |
| related_device | CharField(50) | 相关设备 | NULL |
| related_batch | CharField(100) | 相关批次 | NULL |
| is_acknowledged | BooleanField | 是否已确认 | DEFAULT=False, INDEX |
| acknowledged_by | CharField(100) | 确认人 | NULL |
| acknowledged_at | DateTimeField | 确认时间 | NULL |
| created_at | DateTimeField | 创建时间 | AUTO, INDEX |

---

### 3.3 DefectStatistics - 不良分类统计表 ⭐新增

**业务用途**: 
- 统计各不良类型的数量和比例
- 支持Pareto分析(80/20法则)
- 按时间段和设备维度统计
- 用于质量改进决策

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| defect_type_id | ForeignKey | 不良类型 | FK → DefectType, INDEX |
| device_id | ForeignKey | 设备 | FK → Device, NULL, INDEX |
| production_line_id | ForeignKey | 生产线 | FK → ProductionLine, NULL |
| product_id | ForeignKey | 产品 | FK → Product, NULL, INDEX |
| count | IntegerField | 不良数量 | DEFAULT=0, INDEX |
| ratio | FloatField | 占比(%) | NULL |
| total_defects_in_period | IntegerField | 周期内总不良数 | DEFAULT=0 |
| period_type | CharField(20) | 统计周期 | hourly/daily/weekly/monthly, INDEX |
| period_start | DateTimeField | 周期开始 | INDEX |
| period_end | DateTimeField | 周期结束 | INDEX |
| rank | IntegerField | 排名 | DEFAULT=0 |
| cumulative_ratio | FloatField | 累积占比(%) | NULL |
| created_at | DateTimeField | 创建时间 | AUTO |
| updated_at | DateTimeField | 更新时间 | AUTO |

**唯一约束**: `(defect_type, period_start, device)` - 同一周期同一设备同一不良类型唯一

**自动计算**:
```python
def save(self):
    # 占比 = 该不良数量 / 总不良数 * 100
    if self.total_defects_in_period > 0:
        self.ratio = (self.count / self.total_defects_in_period) * 100
```

**Pareto分析示例**:
```python
[
    {"defect_type": "外观缺陷", "count": 450, "ratio": 45.0, "cumulative_ratio": 45.0},
    {"defect_type": "尺寸超差", "count": 280, "ratio": 28.0, "cumulative_ratio": 73.0},
    {"defect_type": "功能失效", "count": 150, "ratio": 15.0, "cumulative_ratio": 88.0},
    {"defect_type": "其他", "count": 120, "ratio": 12.0, "cumulative_ratio": 100.0}
]
```

---

### 3.4 SPCAnalysis - SPC质量分析表 ⭐核心表

**业务用途**: 
- 存储SPC统计分析结果
- 记录过程能力指标(CP/CPK)
- 保存控制限(UCL/LCL)和统计参数
- 支持质量趋势分析和预警

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | BigAutoField | 主键ID | PK |
| product_id | ForeignKey | 产品 | FK → Product, INDEX |
| device_id | ForeignKey | 设备 | FK → Device, NULL, INDEX |
| production_line_id | ForeignKey | 生产线 | FK → ProductionLine, NULL |
| process | CharField(50) | 工艺过程 | voltage/current等, INDEX |
| parameter_name | CharField(100) | 参数名称 | - |
| usl | FloatField | 规格上限(USL) | NULL |
| lsl | FloatField | 规格下限(LSL) | NULL |
| target | FloatField | 目标值 | NULL |
| sample_size | IntegerField | 样本数量 | DEFAULT=0 |
| mean | FloatField | 平均值 | NULL |
| std | FloatField | 标准差 | NULL |
| median | FloatField | 中位数 | NULL |
| min_value | FloatField | 最小值 | NULL |
| max_value | FloatField | 最大值 | NULL |
| ucl | FloatField | 控制上限(UCL) | NULL |
| lcl | FloatField | 控制下限(LCL) | NULL |
| cl | FloatField | 中心线(CL) | NULL |
| cp | FloatField | 过程能力指数(CP) | NULL, INDEX |
| cpk | FloatField | 过程能力指数(CPK) | NULL, INDEX |
| pp | FloatField | 过程性能指数(PP) | NULL |
| ppk | FloatField | 过程性能指数(PPK) | NULL |
| cpu | FloatField | 上侧过程能力 | NULL |
| cpl | FloatField | 下侧过程能力 | NULL |
| sigma_level | FloatField | 西格玛水平 | NULL |
| ppm | FloatField | 百万缺陷率 | NULL |
| period_type | CharField(20) | 统计周期 | daily/weekly等 |
| period_start | DateTimeField | 周期开始 | INDEX |
| period_end | DateTimeField | 周期结束 | INDEX |
| is_capable | BooleanField | 过程是否有能力 | CPK≥1.33, INDEX |
| is_stable | BooleanField | 过程是否稳定 | 无失控点 |
| assessment | TextField | 评估结论 | NULL |
| violation_count | IntegerField | 违规次数 | DEFAULT=0 |
| violation_details | TextField | 违规详情 | NULL |
| created_at | DateTimeField | 创建时间 | AUTO |
| updated_at | DateTimeField | 更新时间 | AUTO |

**唯一约束**: `(product, process, parameter_name, period_start)`

**自动计算**:
```python
def save(self):
    # 过程能力评估
    if self.cpk is not None:
        self.is_capable = self.cpk >= 1.33  # CPK≥1.33为有能力
    
    # 西格玛水平
    if self.cpk is not None:
        self.sigma_level = self.cpk * 3
```

**能力等级判定**:
| CPK范围 | 等级 | 说明 |
|---------|------|------|
| CPK ≥ 1.67 | 优秀 | 过程能力充分 |
| 1.33 ≤ CPK < 1.67 | 良好 | 过程能力足够 |
| 1.0 ≤ CPK < 1.33 | 一般 | 需要改进 |
| 0.67 ≤ CPK < 1.0 | 较差 | 过程能力不足 |
| CPK < 0.67 | 不足 | 需要立即改善 |

**示例数据**:
```python
{
    "product_id": 5,
    "process": "voltage",
    "parameter_name": "输出电压",
    "usl": 230,
    "lsl": 210,
    "target": 220,
    "sample_size": 100,
    "mean": 220.5,
    "std": 3.2,
    "ucl": 230.1,
    "lcl": 210.9,
    "cl": 220.5,
    "cp": 1.56,
    "cpk": 1.48,
    "cpu": 1.56,
    "cpl": 1.48,
    "sigma_level": 4.44,
    "ppm": 6.8,
    "is_capable": True,
    "is_stable": True,
    "assessment": "过程能力良好,建议保持当前工艺参数",
    "period_start": "2026-06-12 00:00:00",
    "period_end": "2026-06-12 23:59:59"
}
```

---

## 🔗 四、表关联关系图

```
┌─────────────────┐
│  ProductionLine  │ ←── 生产线
└────────┬────────┘
         │ 1:N
         ▼
┌─────────────────┐       ┌──────────────┐
│   WorkStation    │       │   DeviceType  │ ←── 设备类型
└────────┬────────┘       └───────┬──────┘
         │ 1:N                    │ 1:N
         ▼                        ▼
┌─────────────────┐       ┌──────────────┐
│     Product      │       │    Device     │ ←── 设备
└────────┬────────┘       └───┬────┬─────┘
         │                    │    │ 1:1
         │ 1:N                │    ▼
         └────────────────────┼──► DevicePerformanceStats
                              │       (设备性能统计)
                              │ 1:N
                              ▼
                     ┌─────────────────┐
                     │  TestRecord      │ ←── ⭐核心测试记录
                     └────────┬────────┘
                              │ 1:N
                              ▼
                     ┌─────────────────┐
                     │ TestParameter   │ ←── 测试参数
                     └─────────────────┘

┌─────────────────┐
│   DefectType     │ ←── 不良类型
└────────┬────────┘
         │ 1:N
         ▼
┌─────────────────┐
│DefectStatistics  │ ←── 不良统计(Pareto)
└─────────────────┘

┌─────────────────┐
│ SPCAnalysis      │ ←── ⭐SPC质量分析
└─────────────────┘

┌─────────────────┐
│ QualityAlert     │ ←── 质量告警
└─────────────────┘
```

---

## 📋 五、关键业务场景SQL示例

### 5.1 查询某设备今日OEE

```sql
SELECT 
    d.device_code,
    d.device_name,
    tr.tested_at,
    tr.oee,
    tr.good_count,
    tr.bad_count,
    tr.quality_rate
FROM production_data_test_record tr
JOIN devices_device d ON tr.device_id = d.id
WHERE d.device_code = 'DEV-001'
  AND DATE(tr.tested_at) = CURDATE()
ORDER BY tr.tested_at DESC;
```

### 5.2 计算产线每日平均OEE

```sql
SELECT 
    pl.line_code,
    pl.line_name,
    DATE(tr.tested_at) as date,
    AVG(tr.oee) as avg_oee,
    AVG(tr.quality_rate) as avg_yield,
    SUM(tr.good_count) as total_good,
    SUM(tr.bad_count) as total_bad
FROM production_data_test_record tr
JOIN production_data_production_line pl ON tr.production_line_id = pl.id
WHERE tr.tested_at >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
GROUP BY pl.line_code, DATE(tr.tested_at)
ORDER BY date DESC;
```

### 5.3 Pareto不良分析

```sql
SELECT 
    dt.code,
    dt.name,
    ds.count,
    ds.ratio,
    ds.cumulative_ratio,
    ds.rank
FROM quality_analysis_defect_statistics ds
JOIN quality_analysis_defect_type dt ON ds.defect_type_id = dt.id
WHERE ds.period_type = 'daily'
  AND ds.period_start = CURDATE()
  AND ds.device_id = 1
ORDER BY ds.count DESC;
```

### 5.4 SPC过程能力分析

```sql
SELECT 
    p.product_code,
    sa.process,
    sa.parameter_name,
    sa.mean,
    sa.std,
    sa.cpk,
    sa.cp,
    sa.sigma_level,
    sa.is_capable,
    sa.period_start
FROM quality_analysis_spc_analysis sa
JOIN production_data_product p ON sa.product_id = p.id
WHERE sa.product_id = 5
  AND sa.process = 'voltage'
  AND sa.period_start >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
ORDER BY sa.period_start DESC;
```

### 5.5 设备健康度排行

```sql
SELECT 
    d.device_code,
    d.device_name,
    dps.status,
    dps.oee_avg,
    dps.yield_avg,
    dps.health_score,
    dps.last_update
FROM devices_device_performance_stats dps
JOIN devices_device d ON dps.device_id = d.id
WHERE dps.stats_date = CURDATE()
ORDER BY dps.health_score DESC
LIMIT 10;
```

---

## 🎯 六、性能优化建议

### 6.1 索引策略
- ✅ 时间字段建立降序索引 (`-tested_at`, `-period_start`)
- ✅ 外键字段建立索引 (`device_id`, `product_id`)
- ✅ 高频查询字段建立联合索引
- ✅ 避免过度索引影响写入性能

### 6.2 分区表建议
对于大数据量表,建议按月分区:
```sql
ALTER TABLE production_data_test_record 
PARTITION BY RANGE (TO_DAYS(tested_at)) (
    PARTITION p202601 VALUES LESS THAN (TO_DAYS('2026-02-01')),
    PARTITION p202602 VALUES LESS THAN (TO_DAYS('2026-03-01')),
    ...
);
```

### 6.3 读写分离
- 主库: 写入操作 (INSERT/UPDATE/DELETE)
- 从库: 查询操作 (SELECT)
- Django Router配置实现自动路由

### 6.4 缓存策略
- Redis缓存热点数据 (设备状态、最新OEE)
- 缓存TTL: 5-30分钟
- 实时更新通过WebSocket推送

---

## 📝 七、Django迁移命令

```bash
# 生成迁移文件
cd backend
python manage.py makemigrations production_data devices quality_analysis

# 执行迁移
python manage.py migrate

# 查看迁移状态
python manage.py showmigrations

# 回滚迁移
python manage.py migrate production_data 0001
```

---

## 🔐 八、数据安全建议

1. **备份策略**: 每日全量备份 + binlog增量备份
2. **权限控制**: 应用账号仅授予必要权限
3. **敏感数据**: 操作员姓名等考虑加密存储
4. **审计日志**: 关键操作记录审计日志
5. **软删除**: 重要数据使用`deleted_at`字段标记删除

---

## ✨ 总结

本数据库设计具有以下特点:

✅ **完整性**: 覆盖生产、设备、质量全流程  
✅ **规范性**: 遵循Django ORM最佳实践  
✅ **可扩展**: 预留扩展字段,支持业务增长  
✅ **高性能**: 合理的索引设计和分区策略  
✅ **易维护**: 清晰的表结构和中文注释  

**下一步**: 
1. 执行数据库迁移
2. 导入初始数据(设备类型、不良类型等)
3. 开发数据录入接口
4. 实现统计分析服务
