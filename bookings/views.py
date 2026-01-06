<<<<<<< HEAD
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import BookingForm

@login_required
def create_booking(request):
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.customer = request.user
            booking.save()
            return redirect('home') # TODO: Create a success page or redirect home
    else:
        form = BookingForm()
    return render(request, 'bookings/booking_form.html', {'form': form})
=======
from django.shortcuts import render

# Create your views here.
>>>>>>> gh-collab
