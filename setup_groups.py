import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'EasyRide_Django_Project2.settings')
django.setup()

from django.contrib.auth.models import Group

ROLES = ['Admin', 'Customer', 'Driver']

def setup_groups():
    for role in ROLES:
        group, created = Group.objects.get_or_create(name=role)
        if created:
            print(f"Created group: {role}")
        else:
            print(f"Group already exists: {role}")

if __name__ == '__main__':
    setup_groups()
