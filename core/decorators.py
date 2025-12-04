from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages
from functools import wraps
from django.core.exceptions import PermissionDenied

def citizen_required(view_func):
    """
    Decorator for views that checks if the user is logged in and is NOT staff.
    Used to protect citizen-only views.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please log in to access this page.')
            return redirect('login')
        if request.user.is_staff:
            messages.warning(request, 'This page is for citizens only. Redirecting to admin dashboard.')
            return redirect('admin_dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def admin_required(view_func):
    """
    Decorator for views that checks if the user is logged in and has appropriate admin access.
    Requires either staff status or superuser status.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            # Save the URL they were trying to access
            next_url = request.get_full_path()
            messages.error(request, 'Please log in with administrative credentials.')
            return redirect(f"{reverse('admin_login')}?next={next_url}")
        
        # Check if user has admin privileges
        if not (request.user.is_staff or request.user.is_superuser):
            messages.error(request, 'Access denied. You do not have administrative privileges.')
            return redirect('home')
        
        # Verify session hasn't expired
        if not request.session.get_expiry_age():
            messages.error(request, 'Your session has expired. Please log in again.')
            return redirect('admin_login')
        
        # Update session activity
        request.session.modified = True
            
        return view_func(request, *args, **kwargs)
    return _wrapped_view
