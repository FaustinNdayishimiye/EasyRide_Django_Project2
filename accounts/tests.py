from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

class RoleManagementTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = get_user_model().objects.create_user(
            username='admin@test.com',
            email='admin@test.com',
            password='password123',
            role='ADMIN' # Assuming User.Role.ADMIN value is 'ADMIN'
        )
        self.client.login(email='admin@test.com', password='password123')
        
        # Ensure default groups exist
        self.admin_group = Group.objects.create(name='Admin')
        self.customer_group = Group.objects.create(name='Customer')

        # Create a dummy permission strictly for testing logic if needed, 
        # but we should rely on real ones found in views.py if possible.
        # Let's verify 'bookings.view_vehicle' exists or create it.
        # Ideally, we rely on migrated permissions.
        # For test isolation, let's create a dummy permission we know about.
        content_type = ContentType.objects.get_for_model(get_user_model())
        self.perm = Permission.objects.create(
            codename='can_test_stuff',
            name='Can Test Stuff',
            content_type=content_type,
        )

    def test_admin_roles_view_access(self):
        response = self.client.get(reverse('accounts:admin_roles'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/admin_roles.html')
        self.assertIn('all_groups', response.context)

    def test_create_new_role(self):
        response = self.client.post(reverse('accounts:admin_roles'), {
            'new_role_name': 'Manager'
        })
        self.assertEqual(response.status_code, 302) # Redirects properly
        self.assertTrue(Group.objects.filter(name='Manager').exists())

    def test_assign_permissions(self):
        # We need to target a permission logic used in views.py.
        # The view looks for specific codenames like 'bookings.view_vehicle'.
        # We must mock or ensure 'bookings' app exists. 
        # Alternatively, we can inject a simpler test by checking if we can modify the VIEW's matrix_data in the test? No.
        # Let's just create the actual permission expected by the view.
        from bookings.models import Vehicle # Ensure app is loaded
        ct = ContentType.objects.get_for_model(Vehicle)
        perm = Permission.objects.get(codename='view_vehicle', content_type=ct)
        
        # Test Input: Check 'view_vehicle' for 'Customer'
        # Format: perm_{group_id}_{codename}
        field_name = f"perm_{self.customer_group.id}_bookings.view_vehicle" # Note: key construction in view
        
        # Submit form
        response = self.client.post(reverse('accounts:admin_roles'), {
            field_name: 'on'
        })
        
        self.assertEqual(response.status_code, 302)
        
        # Refresh group from DB
        self.customer_group.refresh_from_db()
        self.assertTrue(self.customer_group.permissions.filter(id=perm.id).exists())

    def test_remove_permissions(self):
        # Setup: give permission first
        from bookings.models import Vehicle
        ct = ContentType.objects.get_for_model(Vehicle)
        perm = Permission.objects.get(codename='view_vehicle', content_type=ct)
        self.customer_group.permissions.add(perm)
        
        # Submit form WITHOUT the checkbox (simulating unchecked)
        # However, we must send OTHER checkboxes if we want them to stay? 
        # The view iterates over ALL permissions. If a checkbox is missing (not in POST) AND checks name, 
        # `request.POST.get(field_name) == 'on'` will be False.
        # So sending empty POST should clear everything?
        # Wait, the view iterates `for group in all_groups: for section...`
        # yes, if not present in POST, it removes.
        
        # BEWARE: This means sending a partial form clears other permissions!
        # This is how the current implementation works (classic HTML form behavior for checkboxes).
        # So testing empty post should clear 'view_vehicle'.
        
        response = self.client.post(reverse('accounts:admin_roles'), {})
        self.assertEqual(response.status_code, 302)
        
        self.customer_group.refresh_from_db()
        self.assertFalse(self.customer_group.permissions.filter(id=perm.id).exists())
