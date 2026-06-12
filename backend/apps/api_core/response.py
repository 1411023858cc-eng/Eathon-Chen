"""
统一API响应格式
所有接口返回统一的JSON格式: {code, msg, data}
"""
from rest_framework.response import Response
from rest_framework import status


class APIResponse:
    """统一API响应类"""
    
    @staticmethod
    def success(data=None, msg='操作成功', code=200):
        """
        成功响应
        
        Args:
            data: 响应数据
            msg: 响应消息
            code: 状态码
        
        Returns:
            DRF Response对象
        """
        return Response({
            'code': code,
            'msg': msg,
            'data': data
        }, status=status.HTTP_200_OK)
    
    @staticmethod
    def error(msg='操作失败', code=400, data=None):
        """
        错误响应
        
        Args:
            msg: 错误消息
            code: 错误码
            data: 附加数据
        
        Returns:
            DRF Response对象
        """
        return Response({
            'code': code,
            'msg': msg,
            'data': data
        }, status=status.HTTP_400_BAD_REQUEST)
    
    @staticmethod
    def not_found(msg='资源不存在', code=404):
        """资源未找到"""
        return Response({
            'code': code,
            'msg': msg,
            'data': None
        }, status=status.HTTP_404_NOT_FOUND)
    
    @staticmethod
    def server_error(msg='服务器内部错误', code=500):
        """服务器错误"""
        return Response({
            'code': code,
            'msg': msg,
            'data': None
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @staticmethod
    def paginated_success(queryset, serializer_class, page_obj, msg='查询成功'):
        """
        分页成功响应
        
        Args:
            queryset: 查询集
            serializer_class: 序列化器类
            page_obj: 分页对象
            msg: 响应消息
        
        Returns:
            DRF Response对象
        """
        serializer = serializer_class(page_obj.object_list, many=True)
        
        return Response({
            'code': 200,
            'msg': msg,
            'data': {
                'results': serializer.data,
                'count': queryset.count(),
                'page': page_obj.number,
                'page_size': page_obj.paginator.per_page,
                'total_pages': page_obj.paginator.num_pages,
                'has_next': page_obj.has_next(),
                'has_previous': page_obj.has_previous(),
            }
        }, status=status.HTTP_200_OK)
