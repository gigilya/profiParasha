from django.shortcuts import render
from django.contrib.auth.decorators import login_required

# Администратор
@login_required
def admin_panel(request):
    return render(request, 'admin.html')

@login_required
def admin_users(request):
    return render(request, 'admin-user.html')

@login_required
def admin_user_create(request):
    return render(request, 'admin-user-create.html')

@login_required
def admin_orders(request):
    return render(request, 'admin-orders.html')

@login_required
def admin_order_create(request):
    return render(request, 'admin-order-create.html')

@login_required
def admin_shifts(request):
    return render(request, 'admin-shift.html')

@login_required
def admin_shift_create(request):
    return render(request, 'admin-shift-create.html')

@login_required
def admin_shift_modal(request):
    return render(request, 'admin-shift-modal.html')

# Повар
@login_required
def chef_orders(request):
    return render(request, 'povar-orders.html')

# Логин
def login_page(request):
    return render(request, 'login.html')

# Главная
def index(request):
    return render(request, 'login.html')