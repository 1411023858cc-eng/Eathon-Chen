"""
数据模拟视图
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .services import DataSimulationService


class StartSimulationView(APIView):
    """启动数据模拟"""
    
    def post(self, request):
        duration = int(request.data.get('duration_minutes', 60))
        interval = int(request.data.get('interval_seconds', 30))
        
        # 注意:实际生产中应使用Celery异步任务
        count = DataSimulationService.simulate_production_data(duration, interval)
        
        return Response({
            'message': f'模拟完成,生成了 {count} 条测试记录',
            'count': count,
        })
