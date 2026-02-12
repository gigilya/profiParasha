from rest_framework import permissions

class IsAdmin(permissions.BasePermission):
    """Доступ только для администратора"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'admin'

class IsChef(permissions.BasePermission):
    """Доступ только для повара"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'chef'

class IsWaiter(permissions.BasePermission):
    """Доступ только для официанта"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'waiter'

class IsStaff(permissions.BasePermission):
    """Доступ для всех сотрудников"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['admin', 'chef', 'waiter']

class IsAdminOrReadOnly(permissions.BasePermission):
    """Админ может редактировать, остальные только читать"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        return request.user.is_authenticated and request.user.role == 'admin'

class IsOrderWaiter(permissions.BasePermission):
    """Проверка, что пользователь - официант, создавший заказ"""
    def has_object_permission(self, request, view, obj):
        if request.method in ['PUT', 'PATCH']:
            if request.user.role == 'waiter':
                return obj.waiter == request.user
            return request.user.role == 'admin'
        return True

class IsShiftStaff(permissions.BasePermission):
    """Проверка, что пользователь работает в текущей смене"""
    def has_permission(self, request, view):
        if request.user.role == 'admin':
            return True
        
        if 'shift_id' in view.kwargs:
            shift_id = view.kwargs['shift_id']
            from .models import Shift
            try:
                shift = Shift.objects.get(id=shift_id)
                return request.user in shift.staff.all()
            except Shift.DoesNotExist:
                return False
        return True