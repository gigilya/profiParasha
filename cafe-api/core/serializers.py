import re 
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Shift, Dish, Order, OrderItem
from .validators import validate_cyrillic, validate_password_strength, validate_table_number, validate_persons_count

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password_strength])
    password_confirm = serializers.CharField(write_only=True, required=True)
    full_name = serializers.CharField(read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    status_display = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'first_name', 'last_name', 'full_name',
            'role', 'role_display', 'status_display',
            'password', 'password_confirm', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'is_active']
        extra_kwargs = {
            'first_name': {'validators': [validate_cyrillic]},
            'last_name': {'validators': [validate_cyrillic]},
        }
    
    def get_status_display(self, obj):
        return "Активен" if obj.is_active else "Уволен"
    
    def validate(self, data):
        if 'password' in data and 'password_confirm' in data:
            if data['password'] != data['password_confirm']:
                raise serializers.ValidationError({
                    "password_confirm": "Пароли не совпадают"
                })
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm', None)
        password = validated_data.pop('password')
        
        username = f"{validated_data['last_name']}_{validated_data['first_name']}".lower()
        username = re.sub(r'[^a-z0-9_]', '', username)
        
        base_username = username
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}_{counter}"
            counter += 1
        
        user = User.objects.create_user(
            username=username,  # ← ТОЛЬКО ЗДЕСЬ
            password=password,
            **validated_data
        )
        return user

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, data):
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            raise serializers.ValidationError("Необходимо указать логин и пароль")
        
        user = authenticate(username=username, password=password)
        if not user:
            raise serializers.ValidationError("Неверный логин или пароль")
        
        if not user.is_active:
            raise serializers.ValidationError("Пользователь уволен или деактивирован")
        
        data['user'] = user
        return data

class ShiftSerializer(serializers.ModelSerializer):
    staff = UserSerializer(many=True, read_only=True)
    staff_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=User.objects.filter(is_active=True),
        write_only=True,
        source='staff'
    )
    orders_count = serializers.SerializerMethodField()
    staff_count = serializers.SerializerMethodField()
    is_active = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Shift
        fields = [
            'id', 'name', 'staff', 'staff_ids', 'staff_count',
            'start_time', 'end_time', 'is_active', 'orders_count'
        ]
    
    def get_orders_count(self, obj):
        return obj.orders.count()
    
    def get_staff_count(self, obj):
        return obj.staff.count()
    
    def validate(self, data):
        if 'staff' in data and len(data['staff']) == 0:
            raise serializers.ValidationError({
                "staff": "Необходимо выбрать хотя бы одного сотрудника"
            })
        return data

class DishSerializer(serializers.ModelSerializer):
    availability_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Dish
        fields = [
            'id', 'name', 'description', 'price', 'category',
            'is_available', 'availability_display', 'preparation_time'
        ]
    
    def get_availability_display(self, obj):
        return "Доступно" if obj.is_available else "Недоступно"

class OrderItemSerializer(serializers.ModelSerializer):
    dish_name = serializers.CharField(source='dish.name', read_only=True)
    dish_price = serializers.DecimalField(source='dish.price', max_digits=10, decimal_places=2, read_only=True)
    total_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = OrderItem
        fields = [
            'id', 'dish', 'dish_name', 'dish_price', 'quantity',
            'status', 'status_display', 'notes', 'total_price'
        ]

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    order_items = OrderItemSerializer(many=True, write_only=True, required=True)
    waiter_name = serializers.CharField(source='waiter.full_name', read_only=True)
    waiter_id = serializers.PrimaryKeyRelatedField(source='waiter', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    shift_name = serializers.CharField(source='shift.name', read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'shift', 'shift_name', 'table_number', 'persons_count',
            'waiter', 'waiter_id', 'waiter_name', 'status', 'status_display',
            'total_price', 'items', 'order_items', 'created_at', 'updated_at'
        ]
        read_only_fields = ['total_price', 'created_at', 'updated_at']
        extra_kwargs = {
            'table_number': {'validators': [validate_table_number]},
            'persons_count': {'validators': [validate_persons_count]},
        }
    
    def create(self, validated_data):
        order_items_data = validated_data.pop('order_items')
        order = Order.objects.create(**validated_data)
        
        total = 0
        for item_data in order_items_data:
            item = OrderItem.objects.create(order=order, **item_data)
            total += item.total_price
        
        order.total_price = total
        order.save()
        return order
    
    def validate(self, data):
        request = self.context.get('request')
        
        # Проверка активной смены
        shift = data.get('shift')
        if shift and not shift.is_active:
            raise serializers.ValidationError({
                "shift": "Смена закрыта. Невозможно создать заказ."
            })
        
        # Проверка доступности блюд
        if 'order_items' in data:
            for item in data['order_items']:
                dish = item.get('dish')
                if dish and not dish.is_available:
                    raise serializers.ValidationError({
                        "order_items": f"Блюдо '{dish.name}' недоступно для заказа"
                    })
        
        return data

class OrderStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Order.STATUS_CHOICES)
    
    def validate_status(self, value):
        order = self.context.get('order')
        user = self.context.get('request').user
        
        valid_transitions = {
            'pending': ['preparing', 'cancelled'],
            'preparing': ['ready', 'cancelled'],
            'ready': ['served', 'cancelled'],
            'served': ['paid'],
        }
        
        if order.status in valid_transitions:
            if value not in valid_transitions[order.status]:
                raise serializers.ValidationError(
                    f"Невозможно изменить статус с '{order.get_status_display()}' "
                    f"на '{dict(Order.STATUS_CHOICES)[value]}'"
                )
        else:
            if order.status in ['paid', 'cancelled']:
                raise serializers.ValidationError(
                    f"Заказ уже {order.get_status_display().lower()}"
                )
        
        return value

class OrderItemStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=OrderItem.STATUS_CHOICES)
    
    def validate_status(self, value):
        order_item = self.context.get('order_item')
        
        valid_transitions = {
            'waiting': ['preparing'],
            'preparing': ['ready'],
            'ready': [],
        }
        
        if order_item.status in valid_transitions:
            if value not in valid_transitions[order_item.status]:
                raise serializers.ValidationError(
                    f"Невозможно изменить статус с '{order_item.get_status_display()}' "
                    f"на '{dict(OrderItem.STATUS_CHOICES)[value]}'"
                )
        
        return value