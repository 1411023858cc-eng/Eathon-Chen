"""
不良分析器
"""
from django.db.models import Count
from apps.production_data.models import TestRecord, TestParameter


class DefectAnalyzer:
    """不良分析器"""
    
    @staticmethod
    def get_pareto_analysis(parameter_name=None, days=30):
        """
        Pareto分析(80/20法则)
        :param parameter_name: 参数名称(可选)
        :param days: 分析天数
        :return: Pareto数据
        """
        from datetime import datetime, timedelta
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # 获取超差参数统计
        query = TestParameter.objects.filter(
            is_out_of_spec=True,
            test_record__tested_at__range=[start_date, end_date]
        )
        
        if parameter_name:
            query = query.filter(parameter_name=parameter_name)
        
        pareto_data = query.values('parameter_name').annotate(
            count=Count('id')
        ).order_by('-count')
        
        total = sum(item['count'] for item in pareto_data)
        
        # 计算累积百分比
        cumulative = 0
        result = []
        for item in pareto_data:
            cumulative += item['count']
            result.append({
                'parameter': item['parameter_name'],
                'count': item['count'],
                'percentage': round((item['count'] / total * 100) if total > 0 else 0, 2),
                'cumulative_percentage': round((cumulative / total * 100) if total > 0 else 0, 2),
            })
        
        return result
    
    @staticmethod
    def get_defect_trend(days=30):
        """
        不良趋势分析
        :param days: 分析天数
        :return: 每日不良趋势
        """
        from datetime import datetime, timedelta
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        records = TestRecord.objects.filter(
            tested_at__range=[start_date, end_date]
        ).extra(
            select={'date': "DATE(tested_at)"}
        ).values('date').annotate(
            total=Count('id'),
            defects=Count('id', filter=TestRecord.test_result == 'fail')
        ).order_by('date')
        
        return list(records)
