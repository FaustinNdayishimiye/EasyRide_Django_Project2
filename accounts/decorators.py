from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect
from .models import User

def admin_required(view_func):
    def wrapper_func(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if request.user.role == User.Role.ADMIN:
            return view_func(request, *args, **kwargs)
        else:
            return redirect('home')  # Redirect to home/dashboard if not admin
    return wrapper_func

def customer_required(view_func):
    def wrapper_func(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if request.user.role == User.Role.CUSTOMER:
            return view_func(request, *args, **kwargs)
        else:
            return redirect('home')  # Redirect to home/dashboard if not customer
    return wrapper_func


