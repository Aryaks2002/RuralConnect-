from django.contrib.auth.mixins import UserPassesTestMixin, LoginRequiredMixin
from django.core.exceptions import PermissionDenied

class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Mixin that ensures the user is both authenticated and is staff.
    Similar to LoginRequiredMixin but also checks is_staff.
    """
    def test_func(self):
        return self.request.user.is_staff

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied("You do not have permission to access this page.")

class CitizenRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Mixin that ensures the user is authenticated but is NOT staff.
    Used for citizen-only views.
    """
    def test_func(self):
        return not self.request.user.is_staff

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied("This page is for citizens only.")
