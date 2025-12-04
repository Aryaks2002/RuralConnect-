from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User

class AccessControlTests(TestCase):
    def setUp(self):
        # Create a regular user
        self.user = User.objects.create_user(
            username='citizen',
            password='testpass123',
            email='citizen@example.com'
        )
        
        # Create an admin user
        self.admin = User.objects.create_user(
            username='admin',
            password='adminpass123',
            email='admin@example.com',
            is_staff=True
        )
        
        # Create test client
        self.client = Client()
        
    def test_public_pages_access(self):
        """Test that public pages are accessible without login"""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        
    def test_citizen_pages_require_login(self):
        """Test that citizen pages require login"""
        # Try accessing citizen dashboard without login
        response = self.client.get(reverse('user_dashboard'))
        self.assertEqual(response.status_code, 302)  # Should redirect to login
        
        # Login as citizen and try again
        self.client.login(username='citizen', password='testpass123')
        response = self.client.get(reverse('user_dashboard'))
        self.assertEqual(response.status_code, 200)
        
    def test_admin_pages_require_staff(self):
        """Test that admin pages require staff privileges"""
        # Try accessing admin dashboard without login
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 302)  # Should redirect to login
        
        # Login as regular user and try again
        self.client.login(username='citizen', password='testpass123')
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 403)  # Should get forbidden
        
        # Login as admin and try again
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)  # Should succeed
        
    def test_login_redirect_by_role(self):
        """Test that users are redirected to appropriate dashboard after login"""
        # Login as citizen
        response = self.client.post(reverse('login'), {
            'username': 'citizen',
            'password': 'testpass123'
        }, follow=True)
        self.assertRedirects(response, reverse('user_dashboard'))
        
        # Login as admin
        response = self.client.post(reverse('login'), {
            'username': 'admin',
            'password': 'adminpass123'
        }, follow=True)
        self.assertRedirects(response, reverse('admin_dashboard'))
        
    def test_admin_cannot_access_citizen_dashboard(self):
        """Test that admin users are redirected from citizen dashboard to admin dashboard"""
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get(reverse('user_dashboard'))
        self.assertRedirects(response, reverse('admin_dashboard'))
        
    def test_logout_redirect(self):
        """Test that logout redirects to home page"""
        self.client.login(username='citizen', password='testpass123')
        response = self.client.get(reverse('logout'))
        self.assertRedirects(response, reverse('home'))
