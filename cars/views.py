from django.shortcuts import render, get_object_or_404
from .models import Car
from django.contrib.auth.decorators import login_required


def car_detail(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    context = {
        'car': car
    }
    return render(request, 'cars/car_detail.html', context)


@login_required(login_url='accounts:login')
def available_cars(request):
    cars = Car.objects.filter(is_available=True)
    return render(request, 'cars/customer_dashboard.html', {'cars': cars})
