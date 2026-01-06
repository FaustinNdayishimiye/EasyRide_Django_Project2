from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from .forms import CustomerRegistrationForm
from cars.models import Car

 
def customer_register(request):
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully. Please log in.")
            return redirect('accounts:login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomerRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})

 
def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.is_staff:
                return redirect('/admin/')
            return redirect('accounts:customer_dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

 
@login_required(login_url='accounts:login')
def user_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('accounts:login')


@login_required(login_url='accounts:login')
def customer_dashboard(request):
    if request.user.is_staff:
        return redirect('/admin/')
    available_cars = Car.objects.filter(is_available=True)
    return render(request, 'accounts/customer_dashboard.html', {'cars': available_cars})
