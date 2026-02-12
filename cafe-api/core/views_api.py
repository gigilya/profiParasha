from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import authenticate
from .models import User, Shift, Dish, Order, OrderItem
from .serializers import (
    UserSerializer, LoginSerializer, ShiftSerializer,
    DishSerializer, OrderSerializer, OrderItemSerializer
)
from .permissions import IsAdmin, IsChef, IsWaiter, IsStaff, IsOrderWaiter
from .jwt_utils import create_access_token, create_refresh_token

class AuthViewSet(viewsets.GenericViewSet):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer  # ← ЭТО ВАЖНО!
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        
        access_token = create_access_token(user)
        refresh_token = create_refresh_token(user)
        
        return Response({
            'access': access_token,
            'refresh': refresh_token,
            'user': UserSerializer(user).data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]
    
    @action(detail=True, methods=['patch'])
    def toggle_active(self, request, pk=None):
        user = self.get_object()
        user.is_active = not user.is_active
        user.save()
        serializer = self.get_serializer(user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def available_for_shift(self, request):
        staff = User.objects.filter(role__in=['chef', 'waiter'], is_active=True)
        serializer = self.get_serializer(staff, many=True)
        return Response(serializer.data)

class ShiftViewSet(viewsets.ModelViewSet):
    queryset = Shift.objects.all()
    serializer_class = ShiftSerializer
    permission_classes = [IsAdmin]
    
    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        shift = self.get_object()
        if not shift.is_active:
            return Response({'detail': 'Смена уже закрыта'}, status=status.HTTP_400_BAD_REQUEST)
        shift.close()
        serializer = self.get_serializer(shift)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsStaff])
    def current(self, request):
        shift = Shift.objects.filter(staff=request.user, is_active=True).first()
        if shift:
            serializer = self.get_serializer(shift)
            return Response(serializer.data)
        return Response({'detail': 'Нет активной смены'}, status=status.HTTP_404_NOT_FOUND)

class DishViewSet(viewsets.ModelViewSet):
    queryset = Dish.objects.all()
    serializer_class = DishSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsStaff()]
        return [IsAdmin()]
    
    def get_queryset(self):
        if self.request.user.role == 'waiter':
            return Dish.objects.filter(is_available=True)
        return Dish.objects.all()
    
    @action(detail=True, methods=['patch'], permission_classes=[IsAdmin])
    def toggle_availability(self, request, pk=None):
        dish = self.get_object()
        dish.is_available = not dish.is_available
        dish.save()
        serializer = self.get_serializer(dish)
        return Response(serializer.data)

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    
    def get_permissions(self):
        if self.action == 'create':
            return [IsWaiter()]
        return [IsStaff()]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Order.objects.all()
        current_shift = Shift.objects.filter(staff=user, is_active=True).first()
        if not current_shift:
            return Order.objects.none()
        if user.role == 'chef':
            return Order.objects.filter(shift=current_shift).exclude(status__in=['paid', 'cancelled'])
        if user.role == 'waiter':
            return Order.objects.filter(waiter=user)
        return Order.objects.none()
    
    def perform_create(self, serializer):
        current_shift = Shift.objects.filter(staff=self.request.user, is_active=True).first()
        if not current_shift:
            from rest_framework.serializers import ValidationError
            raise ValidationError({'shift': 'У вас нет активной смены'})
        serializer.save(waiter=self.request.user, shift=current_shift)
    
    @action(detail=True, methods=['patch'], permission_classes=[IsChef | IsAdmin])
    def status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get('status')
        if not new_status:
            return Response({'detail': 'Не указан статус'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = new_status
        order.save()
        return Response(self.get_serializer(order).data)
    
    @action(detail=True, methods=['patch'], permission_classes=[IsOrderWaiter])
    def payment(self, request, pk=None):
        order = self.get_object()
        action_type = request.data.get('action')
        if action_type not in ['paid', 'cancelled']:
            return Response({'detail': 'Допустимые действия: paid, cancelled'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = action_type
        order.save()
        return Response(self.get_serializer(order).data)

class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    permission_classes = [IsChef | IsAdmin]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return OrderItem.objects.all()
        current_shift = Shift.objects.filter(staff=user, is_active=True).first()
        if current_shift:
            return OrderItem.objects.filter(order__shift=current_shift)
        return OrderItem.objects.none()
    
    @action(detail=True, methods=['patch'])
    def status(self, request, pk=None):
        item = self.get_object()
        new_status = request.data.get('status')
        if not new_status:
            return Response({'detail': 'Не указан статус'}, status=status.HTTP_400_BAD_REQUEST)
        item.status = new_status
        item.save()
        return Response(self.get_serializer(item).data) 
class DashboardView(generics.GenericAPIView): 
    permission_classes = [IsAdmin] 
    def get(self, request): 
        from django.db.models import Count, Sum 
        from django.utils import timezone 
        today = timezone.now().date() 
        active_shifts = Shift.objects.filter(is_active=True) 
        today_orders = Order.objects.filter(created_at__date=today) 
        stats = { 
            'staff': { 
                'total': User.objects.filter(role__in=['chef', 'waiter'], is_active=True).count(), 
                'active_now': User.objects.filter(shifts__is_active=True, is_active=True).distinct().count(), 
            }, 
            'shifts': { 
                'active': active_shifts.count(), 
            }, 
            'orders': { 
                'today': today_orders.count(), 
                'pending': today_orders.filter(status='pending').count(), 
                'preparing': today_orders.filter(status='preparing').count(), 
                'ready': today_orders.filter(status='ready').count(), 
                'revenue': today_orders.filter(status='paid').aggregate(total=Sum('total_price'))['total'] or 0, 
            } 
        } 
        recent_orders = Order.objects.order_by('-created_at')[:10] 
        return Response({ 
            'stats': stats, 
            'recent_orders': OrderSerializer(recent_orders, many=True).data, 
            'active_shifts': ShiftSerializer(active_shifts, many=True).data, 
        }) 
