"""
自定义异常处理
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


class APIException(Exception):
    """API基础异常类"""
    default_code = 'error'
    default_detail = '发生错误'
    
    def __init__(self, detail=None, code=None):
        self.detail = detail or self.default_detail
        self.code = code or self.default_code


class ValidationError(APIException):
    """验证错误"""
    default_code = 'validation_error'
    default_detail = '数据验证失败'


class NotFoundError(APIException):
    """资源未找到"""
    default_code = 'not_found'
    default_detail = '资源不存在'


class PermissionDeniedError(APIException):
    """权限拒绝"""
    default_code = 'permission_denied'
    default_detail = '没有权限执行此操作'


def custom_exception_handler(exc, context):
    """自定义异常处理器"""
    # 调用默认的异常处理器
    response = exception_handler(exc, context)
    
    # 如果是API异常
    if isinstance(exc, APIException):
        return Response({
            'error': {
                'code': exc.code,
                'message': str(exc.detail),
            }
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 如果response是None,说明是未处理的异常
    if response is None:
        return Response({
            'error': {
                'code': 'internal_error',
                'message': '服务器内部错误',
            }
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    # 标准DRF异常
    return Response({
        'error': {
            'code': response.status_code,
            'message': str(response.data.get('detail', '未知错误')),
        }
    }, status=response.status_code)
