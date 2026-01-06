from django import forms
from .models import Vehicle
from .models import Booking

class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ['make', 'model', 'year', 'price_per_day', 'status', 'license_plate', 'image']
        widgets = {
            'make': forms.TextInput(attrs={'class': 'w-full px-3 py-2 border rounded-lg', 'placeholder': 'e.g. Toyota'}),
            'model': forms.TextInput(attrs={'class': 'w-full px-3 py-2 border rounded-lg', 'placeholder': 'e.g. Camry'}),
            'year': forms.NumberInput(attrs={'class': 'w-full px-3 py-2 border rounded-lg'}),
            'license_plate': forms.TextInput(attrs={'class': 'w-full px-3 py-2 border rounded-lg'}),
            'price_per_day': forms.NumberInput(attrs={'class': 'w-full px-3 py-2 border rounded-lg', 'step': '0.01'}),
            'status': forms.Select(attrs={'class': 'w-full px-3 py-2 border rounded-lg'}),
            'image': forms.FileInput(attrs={'class': 'w-full px-3 py-2 border rounded-lg'}),
        }



class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['vehicle', 'pickup_location', 'drop_off_location', 'start_date', 'end_date', 'driving_license', 'passport_id']
        widgets = {
            'vehicle': forms.Select(attrs={'class': 'form-control'}),
            'pickup_location': forms.Select(attrs={'class': 'form-control'}),
            'drop_off_location': forms.Select(attrs={'class': 'form-control'}),
            'start_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'driving_license': forms.TextInput(attrs={'class': 'form-control'}),
            'passport_id': forms.TextInput(attrs={'class': 'form-control'}),
        }
