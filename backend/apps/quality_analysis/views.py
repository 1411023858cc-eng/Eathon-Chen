"""
质量分析视图
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import viewsets
from .models import DefectType, QualityAlert
from .spc_engine import SPCEngine
from .defect_analyzer import DefectAnalyzer
from apps.production_data.models import TestParameter


class SPCAnalysisView(APIView):
    """SPC分析视图"""
    
    def get(self, request):
        """获取SPC分析数据"""
        parameter_name = request.query_params.get('parameter', 'voltage')
        days = int(request.query_params.get('days', 30))
        
        # 获取参数值
        from datetime import datetime, timedelta
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        parameters = TestParameter.objects.filter(
            parameter_name=parameter_name,
            test_record__tested_at__range=[start_date, end_date]
        ).select_related('test_record')
        
        values = [p.parameter_value for p in parameters]
        
        if not values:
            return Response({'error': '没有数据'})
        
        # 获取规格限(从第一个参数获取)
        first_param = parameters.first()
        usl = first_param.standard_max or 0
        lsl = first_param.standard_min or 0
        
        # 计算CPK
        cpk, cpu, cpl = SPCEngine.calculate_cpk(values, usl, lsl)
        
        # 计算控制限
        ucl, cl, lcl = SPCEngine.calculate_control_limits(values)
        
        # 检测违规
        violations = SPCEngine.detect_western_electric_violations(values, ucl, lcl, cl)
        
        # 直方图数据
        histogram = SPCEngine.calculate_histogram_data(values)
        
        return Response({
            'cpk': cpk,
            'cpu': cpu,
            'cpl': cpl,
            'control_limits': {
                'ucl': ucl,
                'cl': cl,
                'lcl': lcl,
            },
            'violations': violations,
            'histogram': histogram,
            'data_points': values[:100],  # 限制返回数量
        })


class DefectParetoView(APIView):
    """不良Pareto分析视图"""
    
    def get(self, request):
        """获取Pareto分析数据"""
        parameter = request.query_params.get('parameter')
        days = int(request.query_params.get('days', 30))
        
        pareto_data = DefectAnalyzer.get_pareto_analysis(parameter, days)
        
        return Response(pareto_data)


class DefectTrendView(APIView):
    """不良趋势视图"""
    
    def get(self, request):
        """获取不良趋势数据"""
        days = int(request.query_params.get('days', 30))
        
        trend_data = DefectAnalyzer.get_defect_trend(days)
        
        return Response(trend_data)


class QualityAlertViewSet(viewsets.ModelViewSet):
    """质量告警视图集"""
    queryset = QualityAlert.objects.all()
    serializer_class = None  # 需要创建序列化器
    filterset_fields = ['alert_level', 'is_acknowledged']
    ordering_fields = ['-created_at']
    ordering = ['-created_at']
