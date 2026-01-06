from django.urls import path
from django.contrib.auth.views import LoginView
from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.customer_register, name="customer_register"),

    path(
        "login/", LoginView.as_view(template_name='accounts/login.html'), name= "login",
    ),

    path("logout/", views.user_logout, name="logout"),
    path("dashboard/", views.customer_dashboard, name="customer_dashboard"),
]
