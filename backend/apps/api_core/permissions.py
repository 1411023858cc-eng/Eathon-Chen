"""
权限控制
"""
from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """管理员权限"""
    message = '需要管理员权限'
    
    def has_permission(self, request, view):
        return request.user and request.user.is_staff


class IsOperator(BasePermission):
    """操作员权限"""
    message = '需要操作员权限'
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
