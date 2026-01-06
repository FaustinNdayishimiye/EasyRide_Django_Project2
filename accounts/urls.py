from django.urls import path, include
from . import views

app_name = 'accounts'

urlpatterns = [
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),
    path('add-details/', views.add_details, name='add_details'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('customer-dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('admin-users/', views.admin_users, name='admin_users'),
    path('admin-users/add/', views.admin_user_add, name='admin_user_add'),
    path('admin-users/edit/<int:pk>/', views.admin_user_edit, name='admin_user_edit'),
    path('admin-users/password/<int:pk>/', views.admin_user_password_reset, name='admin_user_password_reset'),
    path('admin-users/delete/<int:pk>/', views.admin_user_delete, name='admin_user_delete'),
    path('admin-roles/', views.admin_roles, name='admin_roles'),
    path('admin-cars/', views.admin_cars, name='admin_cars'),
    path('admin-cars/add/', views.admin_car_add, name='admin_car_add'),
    path('admin-cars/edit/<int:pk>/', views.admin_car_edit, name='admin_car_edit'),
    path('admin-cars/delete/<int:pk>/', views.admin_car_delete, name='admin_car_delete'),
    path('admin-availability/', views.admin_availability, name='admin_availability'),
    path('admin-bookings/', views.admin_bookings, name='admin_bookings'),
    path('admin-approvals/', views.admin_approvals, name='admin_approvals'),
    path('admin-bookings/approve/<int:pk>/', views.admin_booking_approve, name='admin_booking_approve'),
    path('admin-bookings/reject/<int:pk>/', views.admin_booking_reject, name='admin_booking_reject'),
    path('admin-reports/', views.admin_reports, name='admin_reports'),

    path('', include('django.contrib.auth.urls')), #Login, logout, etc.
]
