from django.urls import path, include  
from . import views
from . import views_api
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

schema_view = get_schema_view(
    openapi.Info(
        title="Cafe Tortotoro API",
        default_version='v1',
        description="API для управления кондитерской Tortotoro",
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path('admin/', views.admin_panel, name='admin_panel'),
    path('admin/users/', views.admin_users, name='admin_users'),
    path('admin/users/create/', views.admin_user_create, name='admin_user_create'),
    path('admin/orders/', views.admin_orders, name='admin_orders'),
    path('admin/orders/create/', views.admin_order_create, name='admin_order_create'),
    path('admin/shifts/', views.admin_shifts, name='admin_shifts'),
    path('admin/shifts/create/', views.admin_shift_create, name='admin_shift_create'),
    path('admin/shifts/modal/', views.admin_shift_modal, name='admin_shift_modal'),
    path('chef/orders/', views.chef_orders, name='chef_orders'),
    path('login/', views.login_page, name='login'),
    path('', views.index, name='index'),
    
]

from rest_framework.routers import DefaultRouter
router = DefaultRouter()
router.register(r'auth', views_api.AuthViewSet, basename='auth')
router.register(r'users', views_api.UserViewSet)
router.register(r'shifts', views_api.ShiftViewSet)
router.register(r'dishes', views_api.DishViewSet)
router.register(r'orders', views_api.OrderViewSet)
router.register(r'order-items', views_api.OrderItemViewSet)

urlpatterns += router.urls