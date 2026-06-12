"""
API限流器
"""
from rest_framework.throttling import SimpleRateThrottle


class AnonRateThrottle(SimpleRateThrottle):
    """匿名用户限流"""
    scope = 'anon'
    
    def get_cache_key(self, request, view):
        return self.get_ident(request)


class UserRateThrottle(SimpleRateThrottle):
    """认证用户限流"""
    scope = 'user'
    
    def get_cache_key(self, request, view):
        if request.user.is_authenticated:
            return f'throttle_user_{request.user.pk}'
        return None
