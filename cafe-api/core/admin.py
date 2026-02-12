from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Shift, Dish, Order, OrderItem

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'last_name', 'first_name', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['username', 'first_name', 'last_name']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Личная информация', {'fields': ('first_name', 'last_name', 'role')}),
        ('Права доступа', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
        ('Даты', {'fields': ('created_at',)}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'first_name', 'last_name', 'role', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ['created_at']

@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = ['name', 'start_time', 'end_time', 'is_active', 'staff_count']
    list_filter = ['is_active', 'start_time']
    search_fields = ['name']
    filter_horizontal = ['staff']
    
    def staff_count(self, obj):
        return obj.staff.count()
    staff_count.short_description = 'Количество сотрудников'

@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'is_available', 'preparation_time']
    list_filter = ['category', 'is_available']
    search_fields = ['name', 'description']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id_short', 'table_number', 'shift', 'waiter', 'status', 'total_price', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['table_number']
    readonly_fields = ['total_price', 'created_at', 'updated_at']
    
    def id_short(self, obj):
        return str(obj.id).split('-')[0]
    id_short.short_description = 'ID'

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['dish', 'order', 'quantity', 'status', 'total_price']
    list_filter = ['status']
    search_fields = ['dish__name']