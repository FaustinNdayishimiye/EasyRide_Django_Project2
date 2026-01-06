# import uuid
from django.db import models


class Car(models.Model):
    # id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    is_available = models.BooleanField(default=True)
    daily_price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to='cars/', blank=True, null=True)

    def __str__(self):
        return self.name
