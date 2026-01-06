from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from .forms import SignUpForm, AddDetailsForm, CustomUserChangeForm

from django.contrib import messages


from .decorators import admin_required, customer_required

from bookings.models import Booking, Vehicle
from django.contrib.auth import get_user_model

def register(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            # user = form.save()
            # login(request, user) # Removed auto-login
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('accounts:login')
    else:
        form = SignUpForm()
    return render(request, 'accounts/register.html', {'form': form})



@admin_required
def admin_dashboard(request):
    User = get_user_model()
    
    total_cars = Vehicle.objects.count()
    total_bookings = Booking.objects.count()
    pending_approvals = Booking.objects.filter(status='PENDING').count()
    active_rentals = Vehicle.objects.filter(status='RENTED').count()
    
    recent_bookings = Booking.objects.select_related('customer', 'vehicle').order_by('-start_date')[:5]

    context = {
        'total_cars': total_cars,
        'total_bookings': total_bookings,
        'pending_approvals': pending_approvals,
        'active_rentals': active_rentals,
        'recent_bookings': recent_bookings,
    }
    return render(request, 'accounts/admin_dashboard.html', context)

@admin_required
def admin_users(request):
    User = get_user_model()
    query = request.GET.get('q')
    if query:
        users = User.objects.filter(
            models.Q(email__icontains=query) | 
            models.Q(full_name__icontains=query) |
            models.Q(username__icontains=query)
        )
    else:
        users = User.objects.all()
    
    return render(request, 'accounts/admin_users.html', {'active_section': 'users', 'users': users, 'search_query': query})

from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

@admin_required
def admin_roles(request):
    # handle Role Creation
    if request.method == 'POST' and 'new_role_name' in request.POST:
        new_role_name = request.POST.get('new_role_name').strip()
        if new_role_name:
            Group.objects.get_or_create(name=new_role_name)
        return redirect('accounts:admin_roles')

    # Ensure default groups exist (optional fallback, good for init)
    default_roles = ['Admin', 'Customer', 'Driver']
    for role in default_roles:
        Group.objects.get_or_create(name=role)

    all_groups = Group.objects.all().order_by('name')
    
    # helper to get codename from 'app.codename' string
    def get_perm(app_code):
        try:
            app, codename = app_code.split('.')
            return Permission.objects.filter(content_type__app_label=app, codename=codename).first()
        except ValueError:
            return None

    # Define the Matrix Structure
    matrix_data = [
        {
            'category': 'Car Management',
            'icon': 'car',
            'permissions': [
                {'label': 'View available cars', 'codename': 'bookings.view_vehicle'},
                {'label': 'Add new cars', 'codename': 'bookings.add_vehicle'},
                {'label': 'Edit/Delete cars', 'codename': 'bookings.change_vehicle'},
                # {'label': 'Delete cars', 'codename': 'bookings.delete_vehicle'},
            ]
        },
        {
            'category': 'Booking Management',
            'icon': 'calendar',
            'permissions': [
                {'label': 'Create booking', 'codename': 'bookings.add_booking'},
                {'label': 'Approve/Reject bookings', 'codename': 'bookings.change_booking'},
                {'label': 'View history', 'codename': 'bookings.view_booking'},
            ]
        },
        {
            'category': 'User Management',
            'icon': 'users',
            'permissions': [
                {'label': 'Manage users', 'codename': 'accounts.change_user'},
                {'label': 'Delete users', 'codename': 'accounts.delete_user'},
            ]
        }
    ]

    if request.method == 'POST':
        # Processing permissions
        # Iterate over all groups and all permissions to see what's checked
        for group in all_groups:
            for section in matrix_data:
                for perm_row in section['permissions']:
                    perm_obj = get_perm(perm_row['codename'])
                    if not perm_obj: continue

                    # Checkbox name format: perm_{group_id}_{codename}
                    field_name = f"perm_{group.id}_{perm_row['codename']}"
                    is_checked = request.POST.get(field_name) == 'on'
                    
                    if is_checked:
                        group.permissions.add(perm_obj)
                    else:
                        group.permissions.remove(perm_obj)
        
        return redirect('accounts:admin_roles')

    # Prepare data for template
    rendered_matrix = []
    for section in matrix_data:
        rendered_section = {
            'category': section['category'],
            'icon': section['icon'],
            'rows': []
        }
        for perm_row in section['permissions']:
            perm_obj = get_perm(perm_row['codename'])
            row_data = {
                'label': perm_row['label'],
                'codename': perm_row['codename'],
                'group_states': [] # list of { 'group_id': id, 'has_perm': bool }
            }
            for group in all_groups:
                has_perm = False
                if perm_obj:
                    has_perm = group.permissions.filter(id=perm_obj.id).exists()
                row_data['group_states'].append({
                    'group_id': group.id,
                    'has_perm': has_perm
                })
            rendered_section['rows'].append(row_data)
        rendered_matrix.append(rendered_section)

    context = {
        'matrix': rendered_matrix,
        'all_groups': all_groups,
        'active_section': 'roles'
    }
    return render(request, 'accounts/admin_roles.html', context)

@admin_required
def admin_user_add(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('accounts:admin_users')
    else:
        form = SignUpForm()
    return render(request, 'accounts/admin_user_form.html', {'form': form, 'title': 'Add User', 'active_section': 'users'})

@admin_required
def admin_user_edit(request, pk):
    User = get_user_model()
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('accounts:admin_users')
    else:
        form = CustomUserChangeForm(instance=user)
    return render(request, 'accounts/admin_user_form.html', {'form': form, 'title': 'Edit User', 'active_section': 'users'})

@admin_required
def admin_user_delete(request, pk):
    User = get_user_model()
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.delete()
        return redirect('accounts:admin_users')
    return render(request, 'accounts/generic_confirm_delete.html', {
        'object_name': f"User: {user.email}", 
        'cancel_url': request.META.get('HTTP_REFERER', '/accounts/admin-users/'),
        'active_section': 'users'
    })

from django.contrib.auth.forms import AdminPasswordChangeForm

@admin_required
def admin_user_password_reset(request, pk):
    User = get_user_model()
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = AdminPasswordChangeForm(user, request.POST)
        if form.is_valid():
            form.save()
            return redirect('accounts:admin_user_edit', pk=pk)
    else:
        form = AdminPasswordChangeForm(user)
    return render(request, 'accounts/admin_user_form.html', {
        'form': form, 
        'title': f'Change Password for {user.email}', 
        'active_section': 'users'
    })

from bookings.models import Booking, Vehicle
from bookings.forms import VehicleForm
from django.contrib.auth import get_user_model
from django.db.models import Q

@admin_required
def admin_cars(request):
    cars = Vehicle.objects.all()
    return render(request, 'accounts/admin_cars.html', {'active_section': 'cars', 'cars': cars})

@admin_required
def admin_car_add(request):
    if request.method == 'POST':
        form = VehicleForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('accounts:admin_cars')
    else:
        form = VehicleForm()
    return render(request, 'accounts/admin_car_form.html', {'form': form, 'title': 'Add Car', 'active_section': 'cars'})

@admin_required
def admin_car_edit(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == 'POST':
        form = VehicleForm(request.POST, request.FILES, instance=vehicle)
        if form.is_valid():
            form.save()
            return redirect('accounts:admin_cars')
    else:
        form = VehicleForm(instance=vehicle)
    return render(request, 'accounts/admin_car_form.html', {'form': form, 'title': 'Edit Car', 'active_section': 'cars'})

@admin_required
def admin_car_delete(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == 'POST':
        vehicle.delete()
        return redirect('accounts:admin_cars')
    return render(request, 'accounts/generic_confirm_delete.html', {
        'object_name': f"Vehicle: {vehicle.make} {vehicle.model}",
        'cancel_url': '/accounts/admin-cars/',
        'active_section': 'cars'
    })

@admin_required
def admin_availability(request):
    available = Vehicle.objects.filter(status='AVAILABLE').count()
    rented = Vehicle.objects.filter(status='RENTED').count()
    maintenance = Vehicle.objects.filter(status='MAINTENANCE').count()
    context = {
        'active_section': 'availability',
        'available': available,
        'rented': rented,
        'maintenance': maintenance
    }
    return render(request, 'accounts/admin_availability.html', context)

@admin_required
def admin_bookings(request):
    status_filter = request.GET.get('status', 'ALL')
    
    if status_filter == 'ALL':
        bookings = Booking.objects.all().select_related('customer', 'vehicle').order_by('-start_date')
    else:
        bookings = Booking.objects.filter(status=status_filter).select_related('customer', 'vehicle').order_by('-start_date')

    context = {
        'active_section': 'bookings',
        'bookings': bookings,
        'current_filter': status_filter
    }
    return render(request, 'accounts/admin_bookings.html', context)

@admin_required
def admin_approvals(request):
    bookings = Booking.objects.filter(status='PENDING').select_related('customer', 'vehicle').order_by('start_date')
    return render(request, 'accounts/admin_approvals.html', {'active_section': 'approvals', 'bookings': bookings})

@admin_required
def admin_booking_approve(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == 'POST':
        booking.status = 'CONFIRMED'
        booking.save()
        # Update car status to RENTED? Ideally yes, but logic might be complex if dates overap. 
        # For now, simplistic approach:
        booking.vehicle.status = 'RENTED' 
        booking.vehicle.save()
    return redirect(request.META.get('HTTP_REFERER', 'accounts:admin_approvals'))

@admin_required
def admin_booking_reject(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == 'POST':
        booking.status = 'CANCELLED'
        booking.save()
    return redirect(request.META.get('HTTP_REFERER', 'accounts:admin_approvals'))

@admin_required
def admin_reports(request):
    return render(request, 'accounts/admin_reports.html', {'active_section': 'reports'})

@customer_required
def customer_dashboard(request):
    return render(request, 'accounts/customer_dashboard.html')

from django.contrib.auth import logout as auth_logout

def logout_view(request):
    if request.method == 'POST':
        auth_logout(request)
        return redirect('home')
    return render(request, 'registration/logout_confirmation.html')

def add_details(request):
    if request.method == 'POST':
        form = AddDetailsForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            if request.user.role == get_user_model().Role.ADMIN:
                return redirect('accounts:admin_dashboard')
            return redirect('accounts:customer_dashboard')
    else:
        form = AddDetailsForm(instance=request.user)
    return render(request, 'accounts/add_details.html', {'form': form})

