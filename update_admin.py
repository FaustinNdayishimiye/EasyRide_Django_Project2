import os
import django
import sys

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'EasyRide_Django_Project2.settings')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

def update_admin_credentials():
    email = 'admin@gmail.com'
    password = 'admin123'
    
    # Check if user with this email already exists
    try:
        user = User.objects.get(email=email)
        print(f"User with email {email} found. Updating password...")
        user.set_password(password)
        # Ensure it's an admin
        if user.role != 'ADMIN':
             print("Warning: User exists but is not ADMIN. Promoting to ADMIN.")
             user.role = 'ADMIN'
             user.is_staff = True
             user.is_superuser = True
        user.save()
        print("Credentials updated successfully.")
        
    except User.DoesNotExist:
        # If not found by email, maybe we have another admin we want to rename?
        # Or just create a new one?
        # Let's try to find an existing Superuser/Admin first to avoid duplicates if the user just wants to rename.
        existing_admin = User.objects.filter(role='ADMIN').first()
        if existing_admin:
            print(f"Found existing admin '{existing_admin.email}'. Updating to new credentials...")
            existing_admin.email = email
            existing_admin.username = email # We use email as username
            existing_admin.set_password(password)
            existing_admin.save()
            print("Existing admin updated successfully.")
        else:
            print("No existing admin found. Creating new admin user...")
            User.objects.create_superuser(
                username=email,
                email=email,
                password=password,
                role='ADMIN'
            )
            print("New admin user created successfully.")

if __name__ == '__main__':
    update_admin_credentials()
