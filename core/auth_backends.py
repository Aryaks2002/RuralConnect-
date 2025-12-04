from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

class RoleBasedAuthBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        User = get_user_model()
        try:
            # Use email field instead of username
            user = User.objects.get(email=username)  # username parameter contains email
            if user.check_password(password):
                # Check if the user is trying to access admin area
                is_admin_url = request.path.startswith('/admin') or 'admin' in request.path
                
                # Prevent regular users from accessing admin pages
                if is_admin_url and not user.is_staff:
                    return None
                
                # Prevent admin from accessing user-only pages
                if not is_admin_url and user.is_staff and 'login' not in request.path:
                    return None
                    
                return user
        except User.DoesNotExist:
            return None
        
    def get_user(self, user_id):
        User = get_user_model()
        try:
            user = User.objects.get(pk=user_id)
            return user
        except User.DoesNotExist:
            return None
            
    def has_perm(self, user_obj, perm, obj=None):
        # Admin users have all permissions
        if user_obj.is_staff:
            return True
        
        # Regular users only have permissions for user actions
        user_perms = ['can_submit_complaint', 'can_submit_feedback', 
                     'can_volunteer', 'can_donate', 'can_view_alerts']
        return perm in user_perms
