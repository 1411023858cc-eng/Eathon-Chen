"""
生产数据服务
"""
from django.db.models import Count, Avg, Q
from datetime import datetime, timedelta
from .models import TestRecord


class ProductionDataService:
    """生产数据服务"""
    
    @staticmethod
    def get_production_statistics(start_date=None, end_date=None):
        """获取生产统计信息"""
        if not start_date:
            start_date = datetime.now() - timedelta(days=7)
        if not end_date:
            end_date = datetime.now()
        
        records = TestRecord.objects.filter(
            tested_at__range=[start_date, end_date]
        )
        
        total = records.count()
        passed = records.filter(test_result='pass').count()
        failed = records.filter(test_result='fail').count()
        
        return {
            'total': total,
            'passed': passed,
            'failed': failed,
            'pass_rate': round((passed / total * 100) if total > 0 else 0, 2),
            'fail_rate': round((failed / total * 100) if total > 0 else 0, 2),
        }
    
    @staticmethod
    def get_daily_production_trend(days=30):
        """获取每日生产趋势"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        records = TestRecord.objects.filter(
            tested_at__range=[start_date, end_date]
        ).extra(
            select={'date': "DATE(tested_at)"}
        ).values('date').annotate(
            total=Count('id'),
            passed=Count('id', filter=Q(test_result='pass')),
            failed=Count('id', filter=Q(test_result='fail'))
        ).order_by('date')
        
        return list(records)
