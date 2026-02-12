import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone

class UserManager(BaseUserManager):
    def create_user(self, username, first_name, last_name, password=None, role='waiter'):
        if not username:
            raise ValueError('У пользователя должен быть username')
        if not first_name:
            raise ValueError('У пользователя должно быть имя')
        if not last_name:
            raise ValueError('У пользователя должна быть фамилия')
        
        user = self.model(
            username=username,
            first_name=first_name,
            last_name=last_name,
            role=role
        )
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, username, first_name, last_name, password=None):
        user = self.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            password=password,
            role='admin'
        )
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user

class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('admin', 'Администратор'),
        ('chef', 'Повар'),
        ('waiter', 'Официант'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=50, unique=True, verbose_name='Логин')
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='waiter', verbose_name='Роль')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    is_staff = models.BooleanField(default=False, verbose_name='Персонал')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    
    objects = UserManager()
    
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.get_role_display()})"
    
    @property
    def full_name(self):
        return f"{self.last_name} {self.first_name}"

class Shift(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, verbose_name='Название смены')
    staff = models.ManyToManyField(User, related_name='shifts', verbose_name='Сотрудники')
    start_time = models.DateTimeField(auto_now_add=True, verbose_name='Начало смены')
    end_time = models.DateTimeField(null=True, blank=True, verbose_name='Окончание смены')
    is_active = models.BooleanField(default=True, verbose_name='Активна')
    
    class Meta:
        verbose_name = 'Смена'
        verbose_name_plural = 'Смены'
        ordering = ['-start_time']
    
    def __str__(self):
        return f"{self.name} ({self.start_time.strftime('%d.%m.%Y %H:%M')})"
    
    def close(self):
        self.end_time = timezone.now()
        self.is_active = False
        self.save()

class Dish(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    category = models.CharField(max_length=100, verbose_name='Категория')
    is_available = models.BooleanField(default=True, verbose_name='Доступно')
    preparation_time = models.PositiveIntegerField(default=15, verbose_name='Время приготовления (мин)')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Блюдо'
        verbose_name_plural = 'Блюда'
        ordering = ['category', 'name']
    
    def __str__(self):
        return self.name

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Принят'),
        ('preparing', 'В работе'),
        ('ready', 'Готов'),
        ('served', 'Подано'),
        ('paid', 'Оплачен'),
        ('cancelled', 'Отменен'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    shift = models.ForeignKey(Shift, on_delete=models.CASCADE, related_name='orders', verbose_name='Смена')
    table_number = models.PositiveIntegerField(verbose_name='Номер столика')
    persons_count = models.PositiveIntegerField(default=1, verbose_name='Количество персон')
    waiter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='orders', verbose_name='Официант')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Статус')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Сумма')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлен')
    
    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Заказ #{str(self.id).split('-')[0]} - Стол {self.table_number}"
    
    def calculate_total(self):
        return sum(item.total_price for item in self.items.all())

class OrderItem(models.Model):
    STATUS_CHOICES = [
        ('waiting', 'В ожидании'),
        ('preparing', 'Готовится'),
        ('ready', 'Готово'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='Заказ')
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, verbose_name='Блюдо')
    quantity = models.PositiveIntegerField(default=1, verbose_name='Количество')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='waiting', verbose_name='Статус')
    notes = models.TextField(blank=True, verbose_name='Примечание')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'
    
    def __str__(self):
        return f"{self.dish.name} x{self.quantity}"
    
    @property
    def total_price(self):
        return self.dish.price * self.quantity