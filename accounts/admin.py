from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .forms import CustomUserCreationForm, CustomUserChangeForm
from .models import User

class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = User
    list_display = ['email', 'full_name', 'role', 'is_staff', 'two_factor_enabled']
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('full_name', 'phone', 'role', 'two_factor_enabled', 'two_factor_secret', 'two_factor_verified', 'current_otp', 'otp_generated_time')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('full_name', 'email', 'phone')}),
    )
    ordering = ['email']

admin.site.register(User, CustomUserAdmin)
