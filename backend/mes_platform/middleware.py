"""
自定义中间件
"""
import time
import logging

logger = logging.getLogger(__name__)


class RequestTimingMiddleware:
    """请求计时中间件"""
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.time()
        response = self.get_response(request)
        duration = time.time() - start_time
        
        # 记录慢查询
        if duration > 1.0:
            logger.warning(f"Slow request: {request.method} {request.path} took {duration:.2f}s")
        
        response['X-Response-Time'] = f"{duration:.4f}s"
        return response


class SecurityHeadersMiddleware:
    """安全头中间件"""
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # 添加安全头
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        
        return response
