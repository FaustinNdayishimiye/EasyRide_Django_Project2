from django.urls import path
from . import views

app_name = 'cars'

urlpatterns = [
    path('available/', views.available_cars, name='available_cars'),
    path('car/<int:car_id>/', views.car_detail, name='car_detail')
]
