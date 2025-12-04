from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy

class RoleLoginView(LoginView):
    template_name = 'core/login.html'
    
    def get_success_url(self):
        if self.request.user.is_staff:
            return reverse_lazy('admin_dashboard')
        return reverse_lazy('user_dashboard')
